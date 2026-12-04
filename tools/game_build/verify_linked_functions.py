"""Compare compiled function bodies by RVA in two linked images and the Steam reference."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import struct
from verify_release import reference


class Image:
    def __init__(self, data):
        self.data = data
        pe, = struct.unpack_from("<I", data, 60)
        if data[pe:pe + 4] != b"PE\0\0":
            raise ValueError("Invalid PE signature")
        count, = struct.unpack_from("<H", data, pe + 6)
        optional_size, = struct.unpack_from("<H", data, pe + 20)
        table = pe + 24 + optional_size
        self.sections = []
        for i in range(count):
            virtual_size, start, size, offset = struct.unpack_from("<IIII", data, table + i*40 + 8)
            self.sections.append((start, size, offset))

    def body(self, rva, length):
        for start, size, offset in self.sections:
            if start <= rva and rva + length <= start + size:
                pos = offset + rva - start
                body = self.data[pos:pos + length]
                if len(body) == length:
                    return body
        return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("matrix", "target", "build_a", "build_b", "out"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    target = Image(reference(args.target))
    builds = [Image(path.read_bytes()) for path in (args.build_a, args.build_b)]
    counts = dict(functions=0, exact_a=0, exact_b=0, missing_a=0, missing_b=0,
                  different_bytes_a=0, different_bytes_b=0, disagreeing_bodies=0)
    with args.matrix.open(encoding="utf-8-sig", newline="") as src, args.out.open("w", newline="", encoding="utf-8") as dest:
        writer = csv.writer(dest, delimiter="\t", lineterminator="\n")
        writer.writerow(["unit", "rva", "symbol", "length", "build_a_diff", "build_b_diff", "a_equals_b"])
        for row in csv.DictReader(src, delimiter="\t"):
            length = int(row["body_bytes"])
            rva = int(row["rva"], 0)
            original = target.body(rva, length)
            if original is None or hashlib.sha256(original).hexdigest() != row["steam_sha256"]:
                raise ValueError(f"Object matrix reference mismatch at {rva:#x}")
            bodies = [image.body(rva, length) for image in builds]
            diffs = []
            for side, body in zip(("a", "b"), bodies):
                if body is None:
                    counts["missing_" + side] += 1
                    diffs.append("missing")
                else:
                    diff = sum(a != b for a, b in zip(body, original))
                    counts["exact_" + side] += diff == 0
                    counts["different_bytes_" + side] += diff
                    diffs.append(diff)
            repeat = bodies[0] is not None and bodies[0] == bodies[1]
            counts["functions"] += 1
            counts["disagreeing_bodies"] += not repeat
            writer.writerow([row["unit"], row["rva"], row["symbol"], length, *diffs, repeat])
    print(json.dumps(counts, indent=2))


if __name__ == "__main__":
    main()
