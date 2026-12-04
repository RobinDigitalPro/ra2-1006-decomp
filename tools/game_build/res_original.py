"""Recreate private RC inputs from the content in the user's verified 1.006 copy.

The public script owns the layout. Only text values and artwork come from the
reference. VC6 RC rebuilds each dialog, menu, version tree and icon directory.
No reference leaf or resource directory is serialized as a .res record.
"""
import hashlib
import struct

import res_lib
import res_make_art
import res_text


def original_header(table, leaves):
    dialogs = {}
    menus = {}
    versions = {}
    for (kind, name, lang), leaf in leaves.items():
        if lang != 0x409:
            raise ValueError(f'unexpected resource language {lang:#x}')
        if kind == 5:
            dialogs[name] = res_lib.parse_dialog(leaf['data'])
        elif kind == 4:
            menus[name] = res_lib.parse_menu(leaf['data'])['items']
        elif kind == 16:
            versions = {n['key']: n['value'][:2 * (n['wValueLength'] - 1)].decode('utf-16le')
                        for n in res_lib.parse_version(leaf['data']) if n['depth'] >= 3 and n['wType'] == 1}

    lines = []
    for row in table['slots']:
        kind = row['kind']
        if kind == 'caption':
            value = dialogs[row['dialog']]['title']
        elif kind == 'control':
            item = dialogs[row['dialog']]['items'][row['index'] - 1]
            if item['id'] not in (row['control_id'], row['control_id'] & 0xffff, row['control_id'] & 0xffffffff):
                raise ValueError(f"control ID mismatch: {row['slot']}")
            value = item['text']
        elif kind == 'menu':
            item = menus[row['menu']][row['index'] - 1]
            if item['id'] != row.get('control_id'):
                raise ValueError(f"menu ID mismatch: {row['slot']}")
            value = item['text']
        elif kind == 'version':
            value = versions[row['key']]
        else:
            raise ValueError(f'unknown resource slot kind: {kind}')
        if len(value.encode('utf-16le')) != row['length'] * 2:
            raise ValueError(f"resource text length mismatch: {row['slot']}")
        # The build invokes RC with the matching /c 1252 switch.
        quoted = value.replace('\\', '\\\\').replace('"', '""').replace('\n', '\\n').replace('\r', '\\r').replace('\t', '\\t')
        suffix = '\\0' if kind == 'version' else ''
        lines.append(f'#define {row["slot"]} "{quoted}{suffix}"')
    return ('\r\n'.join(lines) + '\r\n').encode('cp1252')


def original_art(leaves):
    """Populate our ICO/CUR inputs with the original palette, XOR pixels and AND mask."""
    groups = {(14, 93): 'program.ico', (14, 160): 'box_checked.ico', (14, 161): 'box_unchecked.ico',
              (14, 162): 'box_greyed.ico', (12, 104): 'pointer.cur'}
    art = res_make_art.build()
    for (group_type, name), file_name in groups.items():
        template = bytearray(art[file_name])
        entries = res_lib.structure(leaves[group_type, name, 0x409])[0]['entries']
        if len(entries) != struct.unpack_from('<H', template, 4)[0]:
            raise ValueError(f'wrong image count for group {name}')
        cursor = group_type == 12
        for index, entry in enumerate(entries):
            leaf = leaves[1 if cursor else 3, entry[-1], 0x409]
            offset = 6 + 16 * index
            dib_size, dib = struct.unpack_from('<II', template, offset + 8)
            header = 4 if cursor else 0  # cursor leaves prefix their DIB with a hotspot
            pixels, end = res_lib.payload_spans(leaf)[0]
            if dib_size != end - header or template[dib:dib + 40] != leaf['data'][header:pixels]:
                raise ValueError(f'image format differs for group {name}, image {index}')
            template[dib + 40:dib + dib_size] = leaf['data'][pixels:end]
        art[file_name] = bytes(template)
    return art


def inputs(game, text_table, header_path):
    leaves = {res_lib.leaf_key(x): x for x in res_lib.pe_resources(game)}
    table = res_text.load(text_table)
    header = original_header(table, leaves)
    header_path.write_bytes(header)
    hashes = dict(table_sha256=hashlib.sha256(text_table.read_bytes()).hexdigest(),
                  header_sha256=hashlib.sha256(header).hexdigest(), slots=len(table['slots']), trimmed=0)
    return hashes, original_art(leaves), leaves
