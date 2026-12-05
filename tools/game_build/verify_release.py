"""Verify the two finished native links against the pinned unsigned release (signature removed, PE checksum recomputed)."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys


SIGNED = "a48035e0e5532280836928cc821e45f31a648e0d644dc810d8067c45eefa9440"
UNSIGNED = "d30310a76307edcf79da1a57e239c6edd77ddf637a6a33e37592659add35ce30"
TARGET = "4825e8a8136da65aa153bb580518af695d427f1b735c236a8958f8576f66a0c5"
SIZE = 4485392


def digest(data):
    return hashlib.sha256(data).hexdigest()


def reference(path):
    data = path.read_bytes()
    signature = digest(data)
    if signature == UNSIGNED:
        return data
    if signature != SIGNED:
        raise ValueError("Unexpected reference SHA-256")
    pe = struct.unpack_from("<I", data, 60)[0]
    directory = pe + 24 + 96 + 8 * 4
    start, size = struct.unpack_from("<II", data, directory)
    if start != SIZE or start + size != len(data):
        raise ValueError("Unexpected certificate bounds")
    unsigned = bytearray(data[:start])
    struct.pack_into("<II", unsigned, directory, 0, 0)
    if digest(unsigned) != UNSIGNED:
        raise ValueError("Unexpected normalized SHA-256")
    return bytes(unsigned)


def normalized(path):
    """Unsigned reference with its PE checksum recomputed, as our build does."""
    from retail_headers import image_checksum
    image = bytearray(reference(path))
    pe = struct.unpack_from("<I", image, 60)[0]
    struct.pack_into("<I", image, pe + 24 + 64, image_checksum(image))
    if digest(image) != TARGET:
        raise ValueError("Unexpected target SHA-256")
    return bytes(image)


def measure(candidate, target):
    actual = candidate.read_bytes()
    matches = sum(a == b for a, b in zip(actual, target))
    common = min(len(actual), len(target))
    return dict(size=len(actual), sha256=digest(actual), equal_file_positions=matches,
                different_in_overlap=common - matches, missing=len(target) - common,
                extra=len(actual) - common, identical=actual == target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("build_a", type=Path)
    parser.add_argument("build_b", type=Path)
    parser.add_argument("--json", type=Path)
    args = parser.parse_args()
    if args.build_a.samefile(args.build_b):
        parser.error("Provide artifacts from two independent builds")
    target = normalized(args.reference)
    a, b = [measure(path, target) for path in (args.build_a, args.build_b)]
    repeat = a["sha256"] == b["sha256"]
    result = dict(target_sha256=digest(target), target_size=len(target),
                  build_a=a, build_b=b, reproducible_artifacts=repeat,
                  byte_identity=repeat and a["identical"] and b["identical"])
    report = json.dumps(result, indent=2)
    if args.json:
        args.json.write_text(report + "\n", encoding="utf-8")
    print(report)
    return 0 if result["byte_identity"] else 1


if __name__ == "__main__":
    sys.exit(main())
