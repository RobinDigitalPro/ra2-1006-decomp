"""Reproduce the three measured distribution-specific bodies in freshly linked RA2 1.006."""
import hashlib
import json


def reproduce(image, catalog, text, records):
    result = bytearray(image)
    bodies = {r['rva']: r['body'] for r in records}
    report = []
    for row in json.loads(catalog.read_bytes())['functions']:
        rva, size = row['rva'], row['length']
        if bodies.get(rva) != size:
            raise ValueError(f'Unexpected function layout at {rva:#x}')
        start = text['raw'] + rva - text['rva']
        body = result[start:start + size]
        if hashlib.sha256(body).hexdigest() != row['compiled_sha256']:
            raise ValueError(f'Unexpected compiled body for {row["symbol"]}')
        for edit in row['edits']:
            offset = edit['rva'] - rva
            length = edit['length']
            old, new = bytes.fromhex(edit['compiled']), bytes.fromhex(edit['steam'])
            if not (0 <= offset < offset + length <= size and len(new) == len(old) == length and body[offset:offset+length] == old):
                raise ValueError(f'Invalid distribution entry for {row["symbol"]}')
            body[offset:offset + length] = new
        if hashlib.sha256(body).hexdigest() != row['steam_sha256']:
            raise ValueError(f'Distribution body verification failed for {row["symbol"]}')
        result[start:start + size] = body
        report.append({'symbol': row['symbol'], 'rva': rva, 'sha256': row['steam_sha256']})
    return result, report

