"""Split structured import contributions into VC6 COFF import subsections."""

import struct

from ordered_coff import DATA, RDATA


def rdata_inputs(content, start, facts):
    """Return sections and DIR32NB fixups, relative to their target sections."""
    directories = {d['index']: d for d in facts['directories']}
    iat, imports = directories[12], directories[1]
    descriptors = imports['rva']
    ilt = descriptors + imports['size']
    names = ilt + iat['size']
    # VC6 lays out .idata$5 first, ordinary .rdata next and the four
    # remaining .idata groups last. Import groups require writable COFF flags.
    # /DEBUGTYPE:FPO reserves the aligned MISC row and a second 28-byte
    # IMAGE_DEBUG_DIRECTORY. LINK owns both rows even with no FPO payload.
    debug_start = (start + iat['size'] + 7) & ~7
    if debug_start != directories[6]['rva'] or directories[6]['size'] != 28:
        raise ValueError('unexpected debug directory placement')
    ranges = [
        ('.idata$5', start, start + iat['size'], DATA),
        ('.rdata', debug_start + 2 * 28, descriptors, RDATA),
        ('.idata$2', descriptors, ilt - 20, DATA),
        ('.idata$3', ilt - 20, ilt, DATA),
        ('.idata$4', ilt, names, DATA),
        ('.idata$6', names, start + len(content), DATA),
    ]
    if iat['rva'] != start or imports['size'] % 20 or any(a >= b for _, a, b, _ in ranges):
        raise ValueError('invalid native VC6 import layout')
    sections, fixes = [], {}
    for index, (name, lo, hi, flags) in enumerate(ranges, 1):
        data = bytearray(content[lo - start:hi - start])
        pointers = {}
        if name == '.idata$2':
            for offset in range(0, len(data), 20):
                pointers.update({offset: '.idata$4', offset + 12: '.idata$6', offset + 16: '.idata$5'})
        elif name == '.idata$3' and any(data):
            raise ValueError('nonzero terminal import descriptor')
        elif name in ('.idata$4', '.idata$5'):
            for offset in range(0, len(data), 4):
                value, = struct.unpack_from('<I', data, offset)
                if value and not value & 0x80000000:
                    pointers[offset] = '.idata$6'
        fixups = []
        for offset, target_name in pointers.items():
            target_index = next(i for i, row in enumerate(ranges, 1) if row[0] == target_name)
            _, base, limit, _ = ranges[target_index - 1]
            value, = struct.unpack_from('<I', data, offset)
            if not base <= value < limit:
                raise ValueError(f'import field {lo + offset:#x} outside {target_name}')
            struct.pack_into('<I', data, offset, value - base)
            fixups.append((offset, target_index))
        fixes[index] = fixups
        sections.append((name, None, data, flags, []))
    return sections, fixes, [(a, b) for _, a, b, _ in ranges]
