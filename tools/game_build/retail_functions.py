"""Bind freshly compiled C++ contributions using the 1.006 retail symbol catalog."""
from hashlib import sha256
import json
from pathlib import Path
import struct

from verify_units import Unit

IMAGE_BASE = 0x400000


def contribution(unit, row):
    start, end, number, section = unit.extent(row)
    body = row['body_bytes']
    emitted = section['raw'][start:end]
    if len(emitted) == row['full_extent_bytes'] and emitted[body:] == b'\x90' * (len(emitted) - body):
        emitted = emitted[:body]
    if not emitted or len(emitted) > row['full_extent_bytes']:
        raise ValueError(f'emitted {len(emitted)} bytes in slot of {row["full_extent_bytes"]}')
    expected = {r['offset']: r for r in row['relocations']}
    fixes = []
    for pos, index, kind in section['relocs']:
        if not start <= pos < end:
            continue
        off = pos - start
        if kind not in (6,20) or off + 4 > len(emitted):
            raise ValueError(f'unsupported relocation {kind} at {off}')
        sym = unit.obj.by_index[index]
        local = sym['section'] == number and sym['storage'] in (3,6) and start <= sym['value'] < end
        name = '$local' if local else sym['name']
        binding = expected.get(off)
        addend, = struct.unpack_from('<I', emitted, off)
        if not binding or (kind, name, addend) != (binding['kind'], binding['symbol'], binding['addend'] & 0xffffffff):
            raise ValueError(f'unknown binding for {name} at {off}')
        address = row['entry'] + sym['value'] - start if local else binding['target']
        if address != binding['target']:
            raise ValueError('inconsistent local symbol target')
        fixes.append((off, address, kind))
    if {r[0] for r in fixes} != set(expected):
        raise ValueError('object and catalog relocation sites differ')
    return emitted, fixes


def load(manifests, objdir):
    records, failures = [], []
    for path in sorted((manifests / 'catalog/populations').glob('rebuild-*.json')):
        rows = json.loads(path.read_bytes())['regions']
        source = Path(rows[0]['source'])
        obj_path = objdir / (source.stem + '.obj')
        unit = Unit(obj_path) if obj_path.is_file() else None
        ids = [s['value'] for s in unit.obj.by_index.values() if s['name'] == '@comp.id'
               and s['section'] == -1 and s['storage'] == 3] if unit else []
        if unit and len(ids) != 1:
            raise ValueError(f'expected one COFF @comp.id in {obj_path}')
        for row in rows:
            if row['source'] != source.as_posix():
                raise ValueError(f'inconsistent sources in {path}')
            entry = row['entry'] - IMAGE_BASE
            item = dict(rva=entry, symbol=row['symbol'], unit=source.stem, body=row['body_bytes'],
                        extent=row['full_extent_bytes'], code=b'', relocs=[], padding=0,
                        compiler_id=ids[0] if ids else None)
            try:
                if unit is None:
                    raise ValueError('object missing')
                item['code'], item['relocs'] = contribution(unit, row)
            except (KeyError, ValueError) as exc:
                failures.append(dict(rva=entry, unit=source.stem, reason=str(exc)))
            padding = row['padding_bytes']
            if sha256(b'\x90' * padding).hexdigest() == row['padding_sha256']:
                item['padding'] = padding
            records.append(item)
    if len(records) != 18018 or len({r['rva'] for r in records}) != len(records):
        raise ValueError(f'expected 18018 unique catalog claims, found {len(records)}')
    return sorted(records, key=lambda r: r['rva']), failures

