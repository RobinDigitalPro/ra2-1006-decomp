"""Recreate the retail ambiguity flags of named VC6 /GR hierarchy descriptors."""
from pathlib import Path
import struct

from game_data import relocate
from vendor.coffmatch import Obj


# Unit, type, class hierarchy descriptor RVA, base array RVA, retail flags, base count.
HIERARCHIES = (
    ("abstract", "AbstractClass", 0x3b31a0, 0x3b3178, 1, 8),
    ("animtype", "AnimTypeClass", 0x3b3aa8, 0x3b3a78, 1, 11),
    ("bullettype", "BulletTypeClass", 0x3b4760, 0x3b4730, 1, 11),
    ("fog", "FoggedObjectClass", 0x3b8450, 0x3b8428, 1, 9),
    ("isotype", "IsometricTileTypeClass", 0x3bcac8, 0x3bca98, 1, 11),
    ("objtype", "ObjectTypeClass", 0x3bf4b8, 0x3bf488, 5, 10),
    ("overtype", "OverlayTypeClass", 0x3bf628, 0x3bf5f8, 5, 11),
    ("script", "ScriptClass", 0x3c0e70, 0x3c0e48, 1, 9),
    ("smudtype", "SmudgeTypeClass", 0x3c16f8, 0x3c16c8, 5, 11),
    ("tagtype", "TagTypeClass", 0x3c3908, 0x3c38d8, 1, 10),
    ("tiberium", "TiberiumClass", 0x3c43f0, 0x3c43c0, 1, 10),
    ("tube", "TubeClass", 0x3c46e8, 0x3c46c0, 1, 9),
    ("weapon", "WeaponTypeClass", 0x3c6078, 0x3c6048, 1, 10),
)


def game_hierarchies(objdir):
    for unit, name, rva, bases, flags, count in HIERARCHIES:
        obj = Obj((Path(objdir) / (unit + ".obj")).read_bytes())
        symbol = "??_R3" + name + "@@8"
        matches = [s for s in obj.by_index.values() if s["name"] == symbol and s["section"] > 0]
        if len(matches) != 1 or matches[0]["value"] != 0:
            raise ValueError(f"{unit}: missing unique RTTI hierarchy {symbol}")
        section = obj.sections[matches[0]["section"] - 1]
        if section["name"] != ".rdata$r" or len(section["raw"]) != 16:
            raise ValueError(f"{unit}: malformed hierarchy descriptor {symbol}")
        bindings = [(12, "??_R2" + name + "@@8", bases)]
        data = bytearray(relocate(obj, section, 0, 16, bindings))
        signature, compiled_flags, compiled_count = struct.unpack_from("<3I", data)
        if signature != 0 or compiled_count != count or compiled_flags not in (1, 5):
            raise ValueError(f"{unit}: unexpected VC6 hierarchy fields {symbol}")
        # VC6 can choose a different CHD_AMBIGUOUS bit at different compile paths.
        struct.pack_into("<I", data, 4, flags)
        yield rva, bytes(data), "cpp_rtti_hierarchy"
