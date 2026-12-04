"""Reproduce the recorded VC6 Rich census and verify the final PE checksum."""
import ctypes
from ctypes import wintypes
import struct


def rol32(value, count):
    shift = count % 32
    return ((value << shift) | (value >> (32 - shift))) & 0xFFFFFFFF


def rich_key(stub, producers):
    # The original 1.001 layout recipe excludes e_lfanew from the DOS sum.
    key = len(stub)
    key += sum(rol32(b, i) for i, b in enumerate(stub) if not 60 <= i < 64)
    key += sum(rol32(p << 16 | b, n) for p, b, n in producers)
    return key & 0xFFFFFFFF


def historical_rich(image, facts):
    old_nt, = struct.unpack_from('<I', image, 60)
    trailer = image.index(b'Rich', 64, old_nt - 4)
    native_key, = struct.unpack_from('<I', image, trailer + 4)
    dans, = struct.unpack('<I', b'DanS')
    start = image.index(struct.pack('<4I', dans ^ native_key, *([native_key]*3)), 64, trailer)
    native = []
    for product, count in struct.iter_unpack('<II', image[start+16:trailer]):
        identity = product ^ native_key
        native.append((identity >> 16, identity & 65535, count ^ native_key))
    if native_key != rich_key(image[:start], native) or any(image[trailer+8:old_nt]):
        raise ValueError('invalid native LINK Rich checksum or DOS stub padding')
    producers = [(r['product'], r['build'], r['count']) for r in facts['rich_producers']]
    key = rich_key(image[:start], producers)
    words = [dans, 0, 0, 0]
    for product, build, count in producers:
        words.extend((product << 16 | build, count))
    record = struct.pack(f'<{len(words)}I', *(w ^ key for w in words)) + struct.pack('<4sI', b'Rich', key)
    # The retained DOS stub is identical up to the Rich record. Build the
    # larger census and move only the native PE header and its section table.
    new_nt = facts['nt_header_offset']
    count, = struct.unpack_from('<H', image, old_nt + 6)
    opt_size, = struct.unpack_from('<H', image, old_nt + 20)
    size = 24 + opt_size + 40 * count
    header = bytes(image[old_nt:old_nt+size])
    if start+len(record) > new_nt or new_nt+size > facts['raw_header_size']:
        raise ValueError('historical header exceeds file-aligned space')
    if any(image[old_nt+size:facts['raw_header_size']]):
        raise ValueError('unexpected data after native section headers')
    image[start:facts['raw_header_size']] = bytes(facts['raw_header_size'] - start)
    image[start:start+len(record)] = record
    struct.pack_into('<I', image, 60, new_nt)
    image[new_nt:new_nt+size] = header
    return dict(native_producers=native, historical_producers=producers,
                native_key=hex(native_key), historical_key=hex(key),
                native_nt_offset=old_nt, historical_nt_offset=new_nt)


def stripped_records(facts):
    """Directory entries retained beyond the single active split-symbol row."""
    misc = facts['debug_misc']
    offset = misc['offset'] + misc['length']
    for i, row in enumerate(facts['stripped_debug_records'], 1):
        blob = struct.pack('<IIHHIIII', 0, facts['timestamp'], 0, 0, row['type'], row['size'], 0, offset)
        yield misc['rva'] + i*len(blob), blob, 'stripped debug directory'
        offset += row['size']


def image_checksum(image):
    """Use the Windows ImageHlp checksum over the complete unsigned build."""
    library = ctypes.WinDLL('imagehlp', use_last_error=True)
    checksum = library.CheckSumMappedFile
    checksum.argtypes = [ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD),
                         ctypes.POINTER(wintypes.DWORD)]
    checksum.restype = ctypes.c_void_p
    storage = (ctypes.c_ubyte * len(image)).from_buffer(image)
    previous, actual = wintypes.DWORD(), wintypes.DWORD()
    if not checksum(storage, len(image), ctypes.byref(previous), ctypes.byref(actual)):
        raise ctypes.WinError(ctypes.get_last_error())
    return actual.value
