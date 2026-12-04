"""Compile the 1.006 C++ catalog with a job-private, pinned VC6 SP3 compiler."""
import argparse
import concurrent.futures
import ctypes
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import threading

from verify_kit import UNUSED_HEADERS
from compiler_view import PROFILE, compiler_environment, mapped_root, source_copy, stage_headers
from game_data import check_hierarchies, hierarchy_recipes
from retained_game_data import compile_retained


# VC6 /GR hierarchy records depend on the exact current directory.
# These fixed spellings passed all recorded hierarchy checks under R:\\work.
UNIT_DIRECTORIES = {
    "anim": "retry_anim_",
    "blight": "retry_blight_",
    "builtype": "retry_builtype_",
    "houstype": "retry_houstype_",
    "isotile": "retry_isotile_",
    "jumpjet": "retry_jumpjet_",
    "loco": "retry_loco_______________",
    "rocket": "retry_rocket_",
    "script": "retry_script_____",
    "smudge": "retry_smudge_",
    "super": "retry_super__",
    "suprtype": "retry_suprtype_",
    "tag": "retry_tag_",
    "taskforc": "retry_taskforc_",
    "terrain": "retry_terrain_",
    "vein": "retry_vein___"
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def comp_id(obj):
    with obj.open("rb") as f:
        header = f.read(20)
        arch, sections, _, table, count, optional, _ = struct.unpack("<HHIIIHH", header)
        if arch != 0x14c or not sections or optional:
            raise ValueError(f"{obj}: expected i386 COFF")
        f.seek(table)
        entries = f.read(count * 18)
    pos = 0
    while pos < len(entries):
        name, value, section, _, _, aux = struct.unpack_from("<8sIhHBB", entries, pos)
        if section == -1 and name == b"@comp.id":
            return value
        pos += 18 * (1 + aux)
    raise ValueError(f"{obj}: missing @comp.id")


def publish_object(obj, target):
    # VC6 writes wall-clock seconds to IMAGE_FILE_HEADER.TimeDateStamp. This
    # field is outside the sections, relocations and symbol table.
    with obj.open("r+b") as stream:
        stream.seek(4)
        stream.write(bytes(4))
    obj.replace(target)


def provision(manifests, rtm, sp3, out):
    pinned = read(manifests / "toolchain.json")["compiler"]
    folder = out / "compiler"
    folder.mkdir()
    for name in ("CL.EXE", "MSPDB60.DLL", "C1.DLL", "C1XX.DLL", "C2.DLL"):
        if name == "CL.EXE":
            origin = rtm / "VC98/BIN" / name
        elif name == "MSPDB60.DLL":
            origin = rtm / "COMMON/MSDEV98/BIN" / name
        else:
            origin = sp3 / name
        dest = folder / name
        shutil.copyfile(origin, dest)
        if sha(dest) != sha(origin) or sha(dest) != pinned[name]:
            raise ValueError(f"Incorrect component {dest}")
    return folder / "CL.EXE"


def compile_units(upstream, manifests, overrides, rtm, sp3, out, jobs):
    # Fail before touching anything on non-Windows systems or a reused directory.
    if os.name != "nt":
        raise RuntimeError("This driver requires native Windows")
    if jobs < 1:
        raise ValueError("jobs must be positive")
    ctypes.windll.kernel32.SetErrorMode(0x8003)
    out.mkdir(parents=True, exist_ok=False)
    with mapped_root(out) as view:
        compile_view(upstream, manifests, overrides, rtm, sp3, out, view, jobs)


def compile_view(upstream, manifests, overrides, rtm, sp3, out, view, jobs):
    compiler = provision(manifests, rtm, sp3, view)
    hierarchies = hierarchy_recipes(manifests)
    unit_map = read(manifests / "units.json")
    if len(unit_map) != 454:
        raise ValueError("Wrong 1.006 unit manifest")
    logs, objects, work = out / "logs", out / "obj", view / "work"
    for folder in (logs, objects, work):
        folder.mkdir()
    stop = threading.Event()
    env = compiler_environment(compiler)

    def invoke(args, cwd, log):
        child_env = dict(env, TEMP=str(cwd), TMP=str(cwd))
        with log.open("wb") as stream:
            try:
                status = subprocess.run([str(compiler), *args], cwd=cwd, env=child_env,
                                        stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT,
                                        timeout=420, creationflags=subprocess.CREATE_NO_WINDOW).returncode
            except (OSError, subprocess.TimeoutExpired) as exc:
                stop.set()
                stream.write(f"\nCould not run {compiler}: {exc}\n".encode("utf-8"))
                raise
            if status:
                stop.set()
                stream.write(f"\nCL.EXE exit 0x{status & 0xffffffff:08x}\n".encode("ascii"))
                raise RuntimeError(f"CL.EXE exit 0x{status & 0xffffffff:08x}, see {log}")

    probe = work / "probe.cpp"
    probe.write_text("int plus_three(int value) { return value + 3; }\n", encoding="ascii")
    invoke(["/nologo", "/c", "/TP", "/Foprobe.obj", "probe.cpp"], work, logs / "probe.log")
    probe_id = comp_id(work / "probe.obj")
    if probe_id & 0xffff != 8447:
        raise ValueError("SP3 smoke object has the wrong @comp.id")
    smoke = dict(profile=PROFILE, compiler=str(compiler), compiler_copy=str(out / "compiler" / compiler.name), sha256=sha(compiler), mspdb60_sha256=sha(compiler.parent / "MSPDB60.DLL"),
                 smoke_i386=True, smoke_sha256=sha(work / "probe.obj"), comp_id=hex(probe_id))
    (out / "preflight.json").write_text(json.dumps(smoke, indent=2))
    print("Preflight passed:", json.dumps(smoke), flush=True)
    # Private directories prevent temporary-file and debug record collisions. The
    # compiler sees the same relative source, object and header names in both builds.
    shutil.copytree(upstream / "include", work / "include", copy_function=source_copy)
    pins = read(manifests / "toolchain.json")
    # MSHTML.H differs between RTM kits and is not included by these units.
    stage_headers(rtm / "VC98/INCLUDE", work / "sdk", pins["sdk_headers"]["files"], UNUSED_HEADERS)
    stage_headers(rtm / "VC98/ATL/INCLUDE", work / "atl", pins["atl_headers"]["files"])
    allowed = {"/O1", "/O2", "/Ob1", "/Ob2", "/G5", "/G6", "/Gy", "/Gr", "/GR", "/Z7"}
    def one(spec):
        unit, record = spec
        if stop.is_set():
            return
        if not re.fullmatch(r"[a-z0-9_]+", unit) or record["source"] != "src/" + unit + ".cpp":
            raise ValueError(f"Unsupported source path {record['source']}")
        flags = record["options"]
        if not set(flags) <= allowed:
            raise ValueError(f"Unexpected compiler options for {unit}: {flags}")
        src = upstream / record["source"]
        override = overrides / src.name if overrides else None
        overridden = bool(override and override.is_file())
        if overridden:
            src = override
        flags = ["/nologo", "/c", "/TP", "/GX-", "/W3", "/DNDEBUG", "/DWIN32", *flags,
                 r"/I..\include", r"/I..\sdk", r"/I..\atl", "/Foaccepted.obj", "accepted.cpp"]
        dirname = UNIT_DIRECTORIES.get(unit, unit)
        cwd = work / dirname
        cwd.mkdir()
        source_copy(src, cwd / "accepted.cpp")
        invoke(flags, cwd, logs / (dirname + ".log"))
        obj = cwd / "accepted.obj"
        check_hierarchies(obj, hierarchies.get(unit, ()))
        value = comp_id(obj)
        if value != probe_id:
            stop.set()
            raise ValueError(f"{obj}: unexpected @comp.id 0x{value:08x}")
        target = objects / (unit + ".obj")
        publish_object(obj, target)
        return dict(unit=unit, source=record["source"], override=overridden, source_sha256=sha(src), staged_source_sha256=sha(cwd / "accepted.cpp"),
                    work_directory=dirname, options=record["options"], object_sha256=sha(target), object_bytes=target.stat().st_size,
                    comp_id=hex(value))
    receipts = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
        futures = [pool.submit(one, spec) for spec in sorted(unit_map.items())]
        try:
            for future in concurrent.futures.as_completed(futures):
                receipt = future.result()
                if receipt:
                    receipts.append(receipt)
                if len(receipts) and len(receipts) % 80 == 0:
                    print(f"{len(receipts)} / {len(unit_map)}", flush=True)
        except BaseException:
            stop.set()
            for future in futures:
                future.cancel()
            raise
    if len(receipts) != len(unit_map):
        raise RuntimeError("Incomplete compilation")
    compile_retained(upstream.parents[1] / "game" / "data1001", work, logs, objects, invoke, probe_id, comp_id, publish_object)
    (out / "units.json").write_text(json.dumps(sorted(receipts, key=lambda r: r["unit"]), indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream", type=Path, required=True)
    parser.add_argument("--manifests", type=Path, required=True, help="metadata/upstream/manifests")
    parser.add_argument("--overrides", type=Path)
    parser.add_argument("--vc6", type=Path, required=True, help="RTM kit containing VC98 and COMMON")
    parser.add_argument("--sp3", type=Path, required=True, help="directory containing the pinned SP3 compiler DLLs")
    parser.add_argument("--out", type=Path, required=True, help="new, private output directory")
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    compile_units(args.upstream.resolve(), args.manifests.resolve(), args.overrides.resolve() if args.overrides else None,
                  args.vc6.resolve(), args.sp3.resolve(), args.out.resolve(), args.jobs)


if __name__ == "__main__":
    main()

