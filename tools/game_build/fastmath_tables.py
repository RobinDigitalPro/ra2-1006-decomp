"""Emit the five labelled DWORD tables in the project's fastmathtab.asm."""
from pathlib import Path
import re
import struct


TABLE_WORDS = {
    "sin_tab": 10244,
    "asin_tab": 4100,
    "tan_tab": 4100,
    "atan_tab": 4098,
    "sqrt_tab": 16386,
}
SOURCE = Path(__file__).resolve().parents[2] / "src/game/asm/fastmathtab.asm"


def tables():
    """Read MASM DD integer literals, excluding the unrelated 1.001 globals."""
    sections = {}
    current = None
    for line in SOURCE.read_text(encoding="ascii").splitlines():
        statement = line.partition(";")[0].strip()
        if not statement:
            continue
        fields = statement.split(None, 2)
        if len(fields) == 3 and fields[1].lower() == "dd":
            name, _, operands = fields
            current = None
            if name in TABLE_WORDS:
                if name in sections:
                    raise ValueError(f"duplicate fast-math table {name}")
                current = sections[name] = []
        elif fields[0].lower() == "dd" and current is not None:
            operands = statement.split(None, 1)[1]
        else:
            current = None
            continue
        if current is None:
            continue
        for token in operands.split(","):
            token = token.strip()
            if re.fullmatch(r"[0-9][0-9A-Fa-f]*[Hh]", token):
                current.append(int(token[:-1], 16))
            elif token.isdecimal():
                current.append(int(token))
            else:
                raise ValueError(f"unsupported fast-math DWORD {token!r}")

    data = bytearray()
    for name, count in TABLE_WORDS.items():
        words = sections.get(name, [])
        if len(words) != count:
            raise ValueError(f"{name} has {len(words)} DWORDs, expected {count}")
        data.extend(struct.pack(f"<{count}I", *words))
    return bytes(data)

def retained_prefix():
    """Rule-22 storage ending at sin_tab in 1.001 and 1.006."""
    source = SOURCE.read_text(encoding="ascii")
    definition = re.search(
        r"^Global_7E98F8[ \t]+dd[ \t]+(\d+),[ \t]+(\d+)[ \t]+dup[ \t]*\((\d+)\)"
        r"\s*^sin_tab[ \t]+dd\b", source, re.MULTILINE | re.IGNORECASE)
    if definition is None:
        raise ValueError("Missing labelled fast-math prefix before sin_tab")
    first, count, repeated = map(int, definition.groups())
    if count + 1 != 515:
        raise ValueError("Fast-math prefix must occupy 515 DWORDs")
    return struct.pack("<I", first) + struct.pack("<I", repeated) * count
