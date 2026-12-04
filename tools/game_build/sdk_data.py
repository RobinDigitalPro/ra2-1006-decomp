"""Lay out named DirectX GUIDs and verified unrelocated SDK/CRT object data."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
import struct
from vendor.coffmatch import Obj


def guid_values(repo):
    values = {}
    paths = ("directx_guids.cpp", "data/directx_layout_guids.cpp")
    for path in paths:
        source = (repo / "src/game" / path).read_text(encoding="utf-8-sig")
        for fields in re.findall(r"^DEFINE_GUID\(([^)]+)\);", source, re.MULTILINE):
            name, *numbers = fields.split(",")
            value = struct.pack("<IHH8B", *(int(n.strip().rstrip("LlUu"), 0) for n in numbers))
            if name in values and values[name] != value:
                raise ValueError(f"Conflicting GUID {name}")
            values[name] = value
    return values


def contributions(repo, directories, archive_members):
    layout = json.loads((repo / "metadata/sdk-data.json").read_bytes())
    ids = guid_values(repo)
    for rva, symbol in layout["guids"]:
        yield rva, ids[symbol], "DirectX GUID source"
    for archive in layout["archives"]:
        paths = (directory / archive["file"] for directory in directories)
        path = next((p for p in paths if p.is_file() and
                     hashlib.sha256(p.read_bytes()).hexdigest() == archive["sha256"]), None)
        if path is None:
            raise ValueError(f"Pinned data archive required: {archive['file']}")
        rows = defaultdict(list)
        for row in archive["rows"]:
            rows[row[0]].append(row)
        for index, (member, body) in enumerate(archive_members(path)):
            if index not in rows:
                continue
            obj = Obj(body)
            for _, name, sec, start, size, rva, digest in rows.pop(index):
                section = obj.sections[sec - 1]
                data = section["raw"][start:start + size]
                if name != member or len(data) != size or hashlib.sha256(data).hexdigest() != digest:
                    raise ValueError(f"Archive data identity mismatch in {member}")
                if any(p < start + size and p + 4 > start for p, _, _ in section["relocs"]):
                    raise ValueError(f"Unexpected relocation in {member}")
                yield rva, data, "SDK archive data"
        if rows:
            raise ValueError(f"Missing members in {path.name}")

    crt = json.loads((repo / "metadata/crt-coff-data.json").read_bytes())
    for rva, symbol in crt["guids"]:
        yield rva, ids[symbol], "DirectX GUID source"
    for archive in crt["archives"]:
        paths = (directory / archive["file"] for directory in directories)
        path = next((p for p in paths if p.is_file() and
                     hashlib.sha256(p.read_bytes()).hexdigest() == archive["sha256"]), None)
        if path is None:
            raise ValueError(f"Pinned data archive required: {archive['file']}")
        rows = defaultdict(list)
        for row in archive["sections"]:
            rows[row["member_index"]].append(row)
        for index, (member, body) in enumerate(archive_members(path)):
            if index not in rows:
                continue
            obj = Obj(body)
            for row in rows.pop(index):
                if row["member"] != member:
                    raise ValueError(f"Unexpected member {member} at index {index}")
                yield row["rva"], relocated_data(obj, row), "SDK archive data"
        if rows:
            raise ValueError(f"Missing members in {path.name}")


def relocated_data(obj, row):
    sec_no = row["section"]
    section = obj.sections[sec_no - 1]
    owners = {sym["name"] for sym in obj.by_index.values()
              if sym["section"] == sec_no and sym["value"] == 0}
    if (section["name"] != row["section_name"] or row["owner"] not in owners
            or section["size"] != row["size"]):
        raise ValueError(f"Incorrect COFF section for {row['owner']}")
    data = bytearray(section["raw"])
    relocs = section["relocs"]
    if len(relocs) != len(row["dir32"]):
        raise ValueError(f"Unexpected relocation count for {row['owner']}")
    for (offset, index, kind), (expected, symbol, target_rva) in zip(relocs, row["dir32"]):
        if kind != 6 or offset != expected or obj.by_index[index]["name"] != symbol:
            raise ValueError(f"Unexpected relocation in {row['owner']} at {offset:#x}")
        addend, = struct.unpack_from("<I", data, offset)
        struct.pack_into("<I", data, offset, (0x400000 + target_rva + addend) & 0xffffffff)
    if hashlib.sha256(data).hexdigest() != row["sha256"]:
        raise ValueError(f"Relocated COFF data mismatch for {row['owner']}")
    return data
