"""Apply the 1.006 Westwood build stamp to the two compiled globals."""
from datetime import datetime
import struct
from pathlib import Path

from vendor.coffmatch import Obj


def build_stamps(objdir):
    obj = Obj((Path(objdir) / "globals.obj").read_bytes())
    # globals.cpp owns these 64-byte arrays. winstub.cpp reads the build
    # number and FILETIME at +28, and the zero-terminated builder at +32.
    fields = (
        ("?BuildNumber@@3PADA", 0x3D88E4, b"Insert1Build2Number3Here4   "),
        ("?BuildDate@@3PADA", 0x3D8924, b"Insert1Build2Date3Here4     "),
    )
    for name, rva, prefix in fields:
        symbols = [s for s in obj.by_index.values() if s["name"] == name and s["section"] > 0]
        if len(symbols) != 1:
            raise ValueError(f"Missing unique build-stamp definition {name}")
        sym = symbols[0]
        raw = obj.sections[sym["section"] - 1]["raw"]
        value = bytearray(raw[sym["value"]:sym["value"] + 64])
        if value != prefix + b"xxxx" + b" " * 31 + b"\0":
            raise ValueError(f"Unexpected unversioned build-stamp field {name}")
        if name == "?BuildNumber@@3PADA":
            struct.pack_into("<I", value, 28, 39)
            builder = b"gsmallwoo\0"
            value[32:32 + len(builder)] = builder
        else:
            utc = datetime(2001, 6, 6, 16, 26, 10)
            delta = utc - datetime(1601, 1, 1)
            ticks = (delta.days * 86400 + delta.seconds) * 10_000_000
            struct.pack_into("<Q", value, 28, ticks)
        yield rva, bytes(value), "westwood_build_stamp"

