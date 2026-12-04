"""Link selected DB declarations from the separately supplied pinned 1.001 assembly."""
import csv
from hashlib import sha256
from pathlib import Path
import re


SOURCE_SHA256 = "86eda3450ef474ac4965c325c11b2327b3272c2f748ec7c8232bafc305806ed0"
DB = re.compile(r"^(_RetailResidual\d+) db ([0-9A-Fa-f]{2,3}h(?:, [0-9A-Fa-f]{2,3}h)*)$", re.MULTILINE)
PUBLIC = re.compile(r"^PUBLIC (_RetailResidual\d+)$", re.MULTILINE)


def contributions(source, manifest):
    """Yield (RVA, data, category) for whole, bracket-validated public DB labels."""
    content = Path(source).read_bytes().replace(b"\r\n", b"\n")
    if sha256(content).hexdigest() != SOURCE_SHA256:
        raise ValueError("1.001 residual source SHA-256 mismatch (normalized LF)")
    source_text = content.decode("ascii")
    labels = dict(DB.findall(source_text))
    public = set(PUBLIC.findall(source_text))
    seen = set()
    previous_end = 0
    with Path(manifest).open(encoding="utf-8", newline="") as stream:
        for record in csv.DictReader(stream, delimiter="\t"):
            label = record["label"]
            if label not in public or label not in labels or label in seen:
                raise ValueError(f"unavailable or duplicate public DB label {label}")
            seen.add(label)
            data = bytes(int(word[:-1], 16) for word in labels[label].split(", "))
            size = int(record["size"])
            old, new, left, new_left, right, new_right = (
                int(record[key], 16) for key in
                ("rva_1001", "rva_1006", "left_1001", "left_1006", "right_1001", "right_1006"))
            if not (size == len(data) and left <= old < old + size <= right and
                    right - left <= 12288 and
                    new - old == new_left - left == new_right - right and
                    new >= previous_end):
                raise ValueError(f"inconsistent translation, ordering, or bounds for {label}")
            previous_end = new + size
            yield new, data, "external_1001_asm_fallback"

