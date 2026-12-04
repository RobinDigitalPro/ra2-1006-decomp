"""Infer omitted sign-extension lanes from the pinned 1.001 assembler labels."""
from struct import pack


def contributions(parts):
    """Use the audited eight-DWORD bracket immediately following TechnoClass::BodyShape."""
    base = 0x3acb30
    present = {address + offset: value for address, data, category in parts
               if category == "external_1001_asm_fallback" and base <= address < base + 32
               for offset, value in enumerate(data)}
    result = []
    for address in range(base, base + 32, 4):
        low = present[address]
        signed = int.from_bytes(bytes([low]), "little", signed=True)
        inferred = pack("<i", signed)
        for offset, value in enumerate(inferred):
            addr = address + offset
            if addr in present:
                if present[addr] != value:
                    raise ValueError("1.001 signed-DWORD pattern failed independent DB check")
            elif offset == 1 and address + 2 in present and address + 3 in present:
                result.append((addr, inferred[1:2], "external_1001_inferred_sign_extension"))
    if len(result) != 2:
        raise ValueError("unexpected retained coverage in eight TechnoClass-adjacent slots")
    return result
