"""Verify resource layout and every non-replaceable byte in the .rsrc section."""
import argparse
import json
from pathlib import Path
import struct
from res_lib import leaf_key, payload_spans, pe_resources, structure
from steam_pe import unsigned_reference


def section(image):
    nt, = struct.unpack_from("<I", image, 60)
    count, = struct.unpack_from("<H", image, nt + 6)
    optional, = struct.unpack_from("<H", image, nt + 20)
    for i in range(count):
        start = nt + 24 + optional + 40 * i
        if image[start:start + 8].rstrip(b"\0") == b".rsrc":
            return struct.unpack_from("<IIII", image, start + 8)
    raise ValueError("Missing .rsrc")


def compare(reference, image):
    layout = section(reference)
    if layout != section(image):
        raise ValueError("Resource section size or placement differs")
    _, rva, size, offset = layout
    original = pe_resources(reference)
    built = pe_resources(image)
    if not original or len(original) != len(built):
        raise ValueError("Resource leaf count differs or is zero")
    allowed = bytearray(size)
    for a, b in zip(original, built):
        if (leaf_key(a), a["rva"], len(a["data"])) != (leaf_key(b), b["rva"], len(b["data"])):
            raise ValueError(f"Different resource identity or extent at {leaf_key(a)}")
        if structure(a)[0] != structure(b)[0]:
            raise ValueError(f"Different resource structure at {leaf_key(a)}")
        for low, high in payload_spans(a):
            first = a["rva"] - rva + low
            end = a["rva"] - rva + high
            if not 0 <= first <= end <= size:
                raise ValueError("Payload outside resource section")
            allowed[first:end] = bytes([1]) * (end - first)
    a = reference[offset:offset + size]
    b = image[offset:offset + size]
    if len(a) != size or len(b) != size:
        raise ValueError("Incomplete resource section")
    differences = [i for i in range(size) if a[i] != b[i]]
    return dict(leaves=len(original), section_bytes=size, differences=len(differences),
                outside_payload=sum(not allowed[i] for i in differences))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("image", type=Path)
    parser.add_argument("--original", action="store_true")
    args = parser.parse_args()
    result = compare(unsigned_reference(args.reference), args.image.read_bytes())
    print(json.dumps(result, indent=2))
    raise SystemExit(int(bool(result["outside_payload"] or (args.original and result["differences"]))))
