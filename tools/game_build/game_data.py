"""Replay 1.006 COFF-data and address-table placements without a donor image.

The recipe selects ranges in fresh i386 objects. Its relocation bindings are
preferred-base RVAs keyed by the COFF reference's name. Every byte outside a
four-byte relocation operand comes from the compiled unit. Generated virtual
function tables and the five mathematical tables have separate provenance.
"""
import hashlib
import json
import struct
from pathlib import Path

from release_build_stamps import build_stamps
from fastmath_tables import retained_prefix, tables
from vendor.coffmatch import Obj


BASE = 0x400000
TABLES = (("sin", 10244), ("asin", 4100), ("tan", 4100),
          ("atan", 4098), ("sqrt", 16386))


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def relocate(obj, section, offset, length, bindings):
    result = bytearray(section["raw"][offset:offset + length])
    if len(result) != length:
        raise ValueError("COFF data section shorter than its recipe")
    found = []
    for pos, index, kind in section["relocs"]:
        if pos + 4 <= offset or pos >= offset + length:
            continue
        if kind != 6 or not offset <= pos <= offset + length - 4:
            raise ValueError("partial or unsupported i386 data relocation")
        name = obj.by_index[index]["name"]
        found.append((pos - offset, name))
    if found != [(p, name) for p, name, _ in bindings]:
        raise ValueError("COFF data relocation identities changed")
    for pos, _, target in bindings:
        addend, = struct.unpack_from("<I", result, pos)
        struct.pack_into("<I", result, pos, (BASE + target + addend) & 0xffffffff)
    return bytes(result)



def select_data(obj, row):
    secnum, start, length, rva, category, bindings, checksum = row
    # VC6 can reorder COMDAT sections in a new build directory. The old
    # ordinal is only a hint. Bounds, relocation identities and the recorded
    # digest must all match a single section of the compiled translation unit.

    def candidates():
        if 0 < secnum <= len(obj.sections):
            yield obj.sections[secnum - 1]
        yield from (section for index, section in enumerate(obj.sections, 1)
                    if index != secnum)

    for section in candidates():
        if not section["name"].startswith((".rdata", ".data", ".bss", ".CRT")) or section["size"] < start + length:
            continue
        try:
            data = relocate(obj, section, start, length, bindings)
        except ValueError:
            continue
        if digest(data) == checksum:
            return data
    raise ValueError(f"{category} has no matching compiled section at RVA {rva:#x}")


def hierarchy_recipes(manifests):
    recipe = json.loads((manifests.parents[1] / "game_data.json").read_bytes())
    # VC6 /GR may set the ambiguous-base flag differently when run in another
    # working directory. Check each published 16-byte class hierarchy record.
    return {unit: [row for row in rows
                   if row[4] == "cpp_rtti" and row[1:3] == [0, 16] and len(row[5]) == 1
                   and row[5][0][0] == 12 and row[5][0][1].startswith("??_R2")]
            for unit, rows in recipe["units"].items()}


def check_hierarchies(obj_path, rows):
    if rows:
        obj = Obj(obj_path.read_bytes())
        for row in rows:
            select_data(obj, row)


def iter_contributions(manifest_root, objdir):
    root = Path(manifest_root)
    recipe = json.loads((root.parents[1] / "game_data.json").read_bytes())
    if recipe["format"] != 1:
        raise ValueError("unknown game-data layout")
    for unit, rows in recipe["units"].items():
        obj = Obj((Path(objdir) / (unit + ".obj")).read_bytes())
        for row in rows:
            try:
                data = select_data(obj, row)
            except ValueError as exc:
                raise ValueError(f"{unit}.obj: {exc}") from exc
            yield row[3], data, row[4]
    for rva, entries in recipe["virtual_slots"]:
        yield rva, struct.pack(f"<{len(entries)}I", *(BASE + x for x in entries)), "vtable_slot_map"
    from retail_game_rtti import game_hierarchies
    yield from game_hierarchies(objdir)
    yield from build_stamps(objdir)
    # LinkGlobals.cpp (1.001) defines both names. ownrdraw.cpp in 1.006
    # references the same globals. Their placements are release-specific.
    for slot, literal, name in ((0x3E8D1C, 0x3E8DC4, "dbak6440.pcx"),
                                (0x3E8D3C, 0x3E8D50, "SDWRNANM.SHP")):
        yield slot, struct.pack("<I", BASE + literal), "ownerdraw_filename_pointer"
        yield literal, name.encode("ascii") + b"\0", "ownerdraw_filename"
    prefix = retained_prefix()
    yield recipe["fastmath_rva"] - len(prefix), prefix, "fastmath_prefix_unknown"
    values = tables()
    start = 0
    for name, count in TABLES:
        end = start + 4 * count
        yield recipe["fastmath_rva"] + start, values[start:end], "fastmath_" + name
        start = end
    if start != len(values):
        raise ValueError("incorrect fastmath table sizes")


