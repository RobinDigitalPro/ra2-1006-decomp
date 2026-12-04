"""Verify every 1.006 catalog body at its retail RVA in a private Steam PE.

Source of relocation sites, kinds, symbols and addends: freshly compiled i386 COFF.
Source of external symbol addresses: upstream's per-site 1.006 binding catalog.
Only names, counts, addresses and hashes are written to the report directory.
"""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / "vendor"))
from coffmatch import Obj

BASE = 0x400000
SIGNED = "a48035e0e5532280836928cc821e45f31a648e0d644dc810d8067c45eefa9440"
UNSIGNED = "d30310a76307edcf79da1a57e239c6edd77ddf637a6a33e37592659add35ce30"


def digest(data):
    return hashlib.sha256(data).hexdigest()


class SteamTarget:
    def __init__(self, path):
        data = bytearray(path.read_bytes())
        supplied = digest(data)
        if supplied not in (SIGNED, UNSIGNED):
            raise ValueError(f"Unrecognized Steam image: {supplied}")
        pe, = struct.unpack_from("<I", data, 0x3c)
        if data[pe:pe + 4] != b"PE\0\0":
            raise ValueError("Invalid PE signature")
        machine, count, _, _, _, opt_size, _ = struct.unpack_from("<HHIIIHH", data, pe + 4)
        opt = pe + 24
        if machine != 0x14c or struct.unpack_from("<H", data, opt)[0] != 0x10b or struct.unpack_from("<I", data, opt + 28)[0] != BASE:
            raise ValueError("Invalid target architecture or image base")
        if supplied == SIGNED:
            security = opt + 96 + 8 * 4
            offset, length = struct.unpack_from("<II", data, security)
            if offset != 4485392 or offset + length != len(data):
                raise ValueError("Invalid signature extent")
            del data[offset:]
            struct.pack_into("<II", data, security, 0, 0)
        if digest(data) != UNSIGNED:
            raise ValueError("Unexpected unsigned target digest")
        self.ranges = []
        for i in range(count):
            header = opt + opt_size + 40 * i
            name, _, rva, size, offset = struct.unpack_from("<8sIIII", data, header)
            if name.rstrip(b"\0") == b".text":
                self.ranges.append((rva, size, offset))
        self.data = data

    def extent(self, entry, size):
        rva = entry - BASE
        for start, span, raw in self.ranges:
            if start <= rva <= rva + size <= start + span:
                begin = raw + rva - start
                return self.data[begin:begin + size]
        raise ValueError(f"Invalid .text extent {entry:#x}+{size:#x}")


class Unit:
    def __init__(self, path):
        self.obj = Obj(path.read_bytes())
        self.symbols = defaultdict(list)
        self.starts = defaultdict(set)
        for sym in self.obj.by_index.values():
            section = sym["section"]
            if section < 1:
                continue
            desc = self.obj.sections[section - 1]
            if not (desc["chars"] & 0x20):
                continue
            if (sym["type"] & 0x30) == 0x20 and sym["storage"] in (2, 3):
                self.starts[section].add(sym["value"])
                self.symbols[sym["name"]].append(sym)

    def extent(self, row):
        hits = self.symbols[row["symbol"]]
        if len(hits) != 1:
            raise KeyError(f"function definitions {len(hits)}")
        sym = hits[0]
        start, section = sym["value"], sym["section"]
        sec = self.obj.sections[section - 1]
        end = min((n for n in self.starts[section] if n > start), default=len(sec["raw"]))
        return start, end, section, sec


def compare_body(unit, row, target):
    """Measure masked and fully resolved body independently, including extent failures."""
    try:
        start, end, secnum, sec = unit.extent(row)
    except KeyError as exc:
        return dict(masked="missing", resolved="missing", detail=exc.args[0])
    length = row["body_bytes"]
    full = row["full_extent_bytes"]
    emitted = sec["raw"][start:end]
    tail_ok = len(emitted) == full and emitted[length:] == b"\x90" * (full - length)
    if len(emitted) != length and not tail_ok:
        return dict(masked="different", resolved="different", emitted=len(emitted), detail="extent")
    raw = bytearray(emitted[:length])
    original = target.extent(row["entry"], length)
    resolved = bytearray(raw)
    mask = bytearray(length)
    expected = {e["offset"]: e for e in row["relocations"]}
    if len(expected) != len(row["relocations"]):
        raise ValueError("Repeated catalog relocation offset")
    actual_sites = set()
    problems = []
    unsupported = False
    for pos, index, kind in sec["relocs"]:
        if not start <= pos < end:
            continue
        off = pos - start
        if kind not in (6, 20) or off + 4 > length or any(mask[off:off+4]):
            unsupported = True
            problems.append(f"unsupported or overlapping site at {off:#x}")
            continue
        mask[off:off+4] = b"\1" * 4
        actual_sites.add(off)
        sym = unit.obj.by_index[index]
        binding = expected.get(off)
        addend, = struct.unpack_from("<I", raw, off)
        local = sym["section"] == secnum and sym["storage"] in (3, 6) and start <= sym["value"] < end
        name = "$local" if local else sym["name"]
        if not binding or (kind, name, addend) != (binding["kind"], binding["symbol"], binding["addend"] & 0xffffffff):
            problems.append(f"binding at {off:#x}")
            continue
        address = row["entry"] + sym["value"] - start if local else binding["target"]
        if address != binding["target"]:
            problems.append(f"local target at {off:#x}")
            continue
        value = (address + addend - (row["entry"] + off + 4 if kind == 20 else 0)) & 0xffffffff
        if value != binding["resolved"]:
            problems.append(f"receipt arithmetic at {off:#x}")
            continue
        struct.pack_into("<I", resolved, off, value)
    if actual_sites != set(expected):
        problems.append("catalog site set")
    masked_diff = sum(not ignored and a != b for ignored, a, b in zip(mask, raw, original))
    result = dict(masked="different" if unsupported or masked_diff else "exact", emitted=len(emitted),
                  actual_relocations=len(actual_sites), masked_diff=masked_diff)
    if problems:
        result.update(resolved="unresolved", detail=", ".join(problems[:4]))
        return result
    resolved_diff = sum(a != b for a,b in zip(resolved, original))
    actual_hash = digest(resolved)
    result.update(resolved="different" if resolved_diff else "exact", resolved_diff=resolved_diff,
                  resolved_sha256=actual_hash, community_exact=actual_hash == row["body_sha256"])
    return result


def verify(objects, manifests, target_path, out):
    target = SteamTarget(target_path)
    out.mkdir(parents=True, exist_ok=False)
    units = json.loads((manifests/"units.json").read_bytes())
    receipts = []
    for path in sorted((manifests/"catalog/populations").glob("rebuild-*.json")):
        pop = json.loads(path.read_bytes())
        name = Path(pop["regions"][0]["source"]).stem
        if name not in units:
            raise ValueError(f"Unknown catalog unit {name}")
        obj = objects / (name + ".obj")
        unit = Unit(obj) if obj.is_file() else None
        for row in pop["regions"]:
            if row["source"] != units[name]["source"]:
                raise ValueError(f"Incorrect source in {name}")
            steam_hash = digest(target.extent(row["entry"], row["body_bytes"]))
            r = dict(unit=name, symbol=row["symbol"], rva=f"0x{row['entry']-BASE:08x}",
                     body_bytes=row["body_bytes"], full_extent_bytes=row["full_extent_bytes"],
                     expected_relocations=len(row["relocations"]), steam_sha256=steam_hash)
            if unit is None:
                r.update(masked="missing", resolved="missing", detail="no object")
            else:
                r.update(compare_body(unit, row, target))
            receipts.append(r)
    if len(receipts) != 18018 or len({r["rva"] for r in receipts}) != 18018:
        raise ValueError("Expected 18,018 unique catalog entries")
    receipts.sort(key=lambda r:r["rva"])
    fields = ("unit", "rva", "symbol", "body_bytes", "full_extent_bytes", "emitted",
              "expected_relocations", "actual_relocations", "masked", "masked_diff",
              "resolved", "resolved_diff", "community_exact", "resolved_sha256", "steam_sha256", "detail")
    with (out / "functions.tsv").open("w", encoding="utf-8", newline="") as fp:
        writer = csv.DictWriter(fp, fields, dialect="excel-tab", lineterminator="\n")
        writer.writeheader()
        writer.writerows(receipts)
    summary = dict(target_sha256=UNSIGNED, population=len(receipts), units=len(units),
                   measured_units=len({r["unit"] for r in receipts}),
                   masked=dict(Counter(r["masked"] for r in receipts)),
                   resolved=dict(Counter(r["resolved"] for r in receipts)),
                   community_hash_exact=sum(r.get("community_exact", False) for r in receipts),
                   catalog_relocations=sum(r["expected_relocations"] for r in receipts),
                   validated_relocations=sum(r["actual_relocations"] for r in receipts if r["resolved"] in ("exact","different") and "resolved_diff" in r),
                   matrix_sha256=digest((out / "functions.tsv").read_bytes()))
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("objects", "manifests", "target", "out"):
        parser.add_argument("--"+key, type=Path, required=True)
    args = parser.parse_args()
    verify(args.objects, args.manifests, args.target, args.out)

