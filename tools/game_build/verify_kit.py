"""Check the exact tools, archives and headers used by the 1.006 Windows build."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFESTS = ROOT / "metadata/upstream/manifests"
UNUSED_HEADERS = {"MSHTML.H"}
NATIVE_TOOLS = {
    "LINK.EXE.sp3_8447": "9672e578fdfaa43bdb8e9c16071682988665cb90bba2904bf02f6a5576d8ffbc",
    "CVTRES.EXE": "5e8377423582f57a94432209405fc3a96615e1799cbfab62787bed6ff40f8fe5",
    "REBASE.EXE": "9386fd4597ea81ace760b2fe3d476708b20e19684f24384d13a56def053eb75f",
    "RC.EXE": "582d0e68739b1128199d0ffc12eb62f48a17a3216a791fd6be948ff9e2eb2ffa",
    "RCDLL.DLL": "5932342fc326b056988cebc710b414592b81c9ba18b9ae247b838a6021f2e434",
}
UASM = "eea725407610dd690fd91e64227c5eb1ca66f34d32d86b6cb3c8f5ff22b3f55b"


def read(path):
    return json.loads(path.read_bytes())


def check(path, expected):
    value = hashlib.sha256(path.read_bytes()).hexdigest()
    if value != expected:
        raise ValueError(f"{path}: expected SHA-256 {expected}, found {value}")


def inventories(vc6, sp3, linker, assembler, lib):
    pins = read(MANIFESTS / "toolchain.json")
    rtm = vc6 / "VC98"
    common = vc6 / "COMMON/MSDEV98/BIN"
    for name, digest in sorted(pins["compiler"].items()):
        parent = rtm / "BIN" if name == "CL.EXE" else common if name == "MSPDB60.DLL" else sp3
        yield "compiler", parent / name, digest, True
    for name, digest in NATIVE_TOOLS.items():
        path = linker if name.startswith("LINK.") else (common if name.startswith("RC") else rtm / "BIN") / name
        yield "native", path, digest, True
    yield "assembler", assembler, UASM, True
    archives = {(r["name"], r["sha256"]) for r in read(MANIFESTS / "library.json")["archives"]}
    archives.update((r["file"], r["sha256"]) for r in read(ROOT / "metadata/sdk-data.json")["archives"])
    sp3_libs = {("LIBCMT.LIB", pins["libraries"]["LIBCMT.LIB (VC6 SP3)"]),
                ("UUID.LIB", "f91ed09b3773b4538b0a881a85c6bb467c1ae4992d92883639a5d019294ac2fc")}
    for name, digest in sorted(archives):
        parent = lib if (name, digest) in sp3_libs else rtm / "LIB"
        yield "archive", parent / name, digest, True
    for group, folder in (("sdk_headers", "INCLUDE"), ("atl_headers", "ATL/INCLUDE")):
        for name, digest in sorted(pins[group]["files"].items()):
            yield group, rtm / folder / name, digest, (group != "sdk_headers" or name not in UNUSED_HEADERS)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vc6", type=Path, required=True)
    parser.add_argument("--sp3", type=Path, required=True, help="directory with C1/C1XX/C2")
    parser.add_argument("--linker", type=Path, help="defaults to LINK.EXE.sp3_8447 under --sp3")
    parser.add_argument("--extra-library", type=Path, help="defaults to LIB under --sp3")
    parser.add_argument("--uasm", type=Path, required=True)
    parser.add_argument("--report", type=Path, help="write the full per-file SHA-256 inventory as JSON")
    args = parser.parse_args()
    rows = []
    for group, path, expected, required in inventories(args.vc6, args.sp3,
            args.linker or args.sp3 / "LINK.EXE.sp3_8447", args.uasm, args.extra_library or args.sp3 / "LIB"):
        actual = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
        row = dict(group=group, path=str(path), required=required, expected=expected, actual=actual)
        rows.append(row)
        if expected != actual:
            print(f"{'REQUIRED' if required else 'unused'} {path}: expected {expected}, found {actual}")
    if args.report:
        args.report.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    failures = sum(row["required"] and row["actual"] != row["expected"] for row in rows)
    print(f"{sum(row['required'] for row in rows)} required files checked, {failures} failures")
    return bool(failures)


if __name__ == "__main__":
    raise SystemExit(main())
