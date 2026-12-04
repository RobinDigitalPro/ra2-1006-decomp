"""Write i386 COFF sections for the fixed 1.006 contribution order.

Each key is a public, pick-any COMDAT. Native LINK consumes /ORDER and writes
the final REL32/DIR32 values against section-defined address labels.
"""
import struct

CODE = 0x60101020  # byte-aligned code COMDAT
RDATA = 0x40100040
DATA = 0xC0100040
BSS = 0xC0100080


def write_object(path, sections, definitions=None, absolute=(), compiler_id=None, section_rvas=None):
    """sections: (section name, key or None, bytes or BSS size, flags, relocations)."""
    symtab = bytearray()
    headers = bytearray()
    storage = bytearray()
    base = 20 + 40 * len(sections)
    addresses = sorted({target for _, _, _, _, relocs in sections for _, target, _ in relocs})
    definitions = {} if definitions is None else definitions
    symbol_ids = {}
    section_ids = {}
    section_rvas = section_rvas or {}

    def symbol(name, value, section, typ, storage_class, aux=0):
        encoded = name.encode('ascii')
        if len(encoded) > 8:
            raise ValueError(f'COFF writer only uses short internal names: {name}')
        symtab.extend(struct.pack('<8sIhHBB', encoded, value, section, typ, storage_class, aux))

    if compiler_id is not None:
        symbol('@comp.id', compiler_id, -1, 0, 3)
    for number, (name, key, content, flags, relocs) in enumerate(sections, 1):
        size = content if isinstance(content, int) else len(content)
        section_ids[number] = len(symtab) // 18
        symbol(name, 0, number, 0, 3, 1)
        selection = 2 if key else 0
        count = len(relocs) + len(section_rvas.get(number, ()))
        symtab.extend(struct.pack('<IHHIhB3x', size, count, 0, 0, 0, selection))
        if key:
            symbol(key, 0, number, 0, 2)
        for address, offset in definitions.get(number, ()):
            symbol_ids[address] = len(symtab) // 18
            symbol('A%07X' % address, offset, number, 0, 2)
    for address in absolute:
        symbol_ids[address] = len(symtab) // 18
        symbol('A%07X' % address, address, -1, 0, 2)
    for address in addresses:
        if address not in symbol_ids:
            symbol_ids[address] = len(symtab) // 18
            symbol('A%07X' % address, 0, 0, 0, 2)

    for number, (name, key, content, flags, relocs) in enumerate(sections, 1):
        if isinstance(content, int):
            size = content
            raw = 0
        else:
            size = len(content)
            raw = base + len(storage)
            storage.extend(content)
        rvas = section_rvas.get(number, ())
        count = len(relocs) + len(rvas)
        relocation_offset = base + len(storage) if count else 0
        for offset, target, kind in relocs:
            storage.extend(struct.pack('<IIH', offset, symbol_ids[target], kind))
        for offset, section in rvas:
            storage.extend(struct.pack('<IIH', offset, section_ids[section], 7))  # IMAGE_REL_I386_DIR32NB
        headers.extend(struct.pack('<8s6I2HI', name.encode('ascii'), 0, 0, size, raw,
                                   relocation_offset, 0, count, 0, flags))
    header = struct.pack('<HHIIIHH', 0x14C, len(sections), 0, base + len(storage),
                         len(symtab) // 18, 0, 0)
    path.write_bytes(header + headers + storage + symtab + struct.pack('<I', 4))

