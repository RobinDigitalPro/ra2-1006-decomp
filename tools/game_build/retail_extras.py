"""1.006 private-library and handwritten assembly contributions at retail RVAs.

Receipts contain hashes and addresses only. There is no image input. The
community ledger supplies fixed-layout addresses for real COFF relocations.
The RTM libcmt alternative is tested per section against the SP3 ledger.
"""
from collections import defaultdict
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import struct
import subprocess

from vendor.coffmatch import Obj
import sdk_data
import retail_tail_data


IMAGE_BASE = 0x400000
RTM_LIBCMT = '1ef9c27b4f76031e40fcbdf7d518adc4969f90d6a00dd1ea88697907268c1b2b'
UASM = 'eea725407610dd690fd91e64227c5eb1ca66f34d32d86b6cb3c8f5ff22b3f55b'


def digest(data):
    return sha256(data).hexdigest()


def archive_members(path):
    archive = path.read_bytes()
    if not archive.startswith(b'!<arch>\n'):
        raise ValueError(f'not a COFF archive: {path.name}')
    cursor = 8
    strings = b''
    while cursor < len(archive):
        header = archive[cursor:cursor + 60]
        if len(header) != 60 or header[58:] != b'`\n':
            raise ValueError(f'bad archive member header in {path.name}')
        name = header[:16].rstrip()
        size = int(header[48:58].strip(b' \0'))
        start = cursor + 60
        body = archive[start:start + size]
        if len(body) != size:
            raise ValueError('truncated archive member')
        cursor = start + size + size % 2
        if name == b'//':
            strings = body
        elif name not in (b'/', b''):
            if name.startswith(b'/'):
                index = int(name[1:])
                name = strings[index:strings.index(b'\0', index)]
            yield name.rstrip(b'/').decode('latin1').split('\\')[-1], body


def import_identity(member):
    if len(member) < 22 or member[:4] != b'\0\0\xff\xff':
        return None
    symbol, dll = (s.decode('latin1') for s in member[20:].split(b'\0')[:2])
    ordinal, flags = struct.unpack_from('<HH', member, 16)
    naming = (flags >> 2) & 7
    if naming == 0:
        imported = f'#{ordinal}'
    elif naming == 1:
        imported = symbol
    elif naming in (2, 3):
        imported = symbol[1:] if symbol[:1] in ('_', '@', '?') else symbol
        if naming == 3:
            imported = imported.split('@')[0]
    else:
        raise ValueError(f'unsupported import name type {naming}')
    return symbol, f'{dll}!{imported}'


def relocate(section, start, row, symbols, bindings, scope):
    length = row['bytes']
    end = start + length
    if start < 0 or end > len(section['raw']):
        return None
    actual = sorted((offset - start, kind) for offset, _, kind in section['relocs']
                    if start <= offset < end)
    expected = sorted((rel['offset'], rel['type']) for rel in row['relocations'])
    if actual != expected:
        return None
    data = bytearray(section['raw'][start:end])
    va = int(row.get('entry') or row['address'], 16)
    for offset, index, kind in section['relocs']:
        if not start <= offset < end:
            continue
        off = offset - start
        if kind not in (6, 20) or off + 4 > len(data):
            raise ValueError('unsupported COFF relocation')
        sym = symbols[index]
        key = sym['name']
        local = sym.get('section', 0) > 0 and sym['storage'] != 2
        if local:
            key = f"{sym['section']}/{key}"
        addend = struct.unpack_from('<i', data, off)[0]
        if (sym.get('section', 0) > 0 and sym['section'] == section.get('number')
                and start <= sym['value'] + addend < end):
            operand = va + sym['value'] + addend - start
        elif sym.get('section') == -1:
            operand = sym['value'] + addend
        else:
            namespace = scope if local else 'extern'
            address = bindings.get(namespace, {}).get(key)
            if address is None:
                return None
            operand = int(address, 16) + IMAGE_BASE + addend
        if kind == 20:
            operand -= va + off + 4
        struct.pack_into('<I', data, off, operand & 0xffffffff)
    if 'source' in row or digest(data) == row['sha256']:
        return bytes(data)
    return None


def section_data(obj, row, is_data, bindings, scope):
    for number, sec in enumerate(obj.sections, 1):
        sec['number'] = number
    if is_data:
        sections = [obj.sections[row['section_number'] - 1]] if len(obj.sections) >= row['section_number'] else []
    else:
        code = [sec for sec in obj.sections if sec['chars'] & 0x20 and sec['size']]
        sections = code[row['section_index']:row['section_index'] + 1]
    for sec in sections:
        if sec['name'] == row['section'] and len(sec['raw']) == row['bytes']:
            return relocate(sec, 0, row, obj.by_index, bindings, scope)
    return None


def find_archive(row, directories):
    pinned = row['sha256']
    fallback = None
    for directory in directories:
        path = directory / row['name']
        if path.is_file():
            observed = digest(path.read_bytes())
            if observed == pinned:
                return path, observed
            if row['name'] == 'LIBCMT.LIB' and observed == RTM_LIBCMT:
                fallback = path, observed
    return fallback or (None, None)


def library_parts(ledger, directories, receipts, bindings):
    rows_by_archive = defaultdict(list)
    for is_data, key in ((False, 'regions'), (True, 'data_regions')):
        for row in ledger[key]:
            rows_by_archive[row['archive_sha256']].append((is_data, row))
    for archive in ledger['archives']:
        path, observed = find_archive(archive, directories)
        members = list(archive_members(path)) if path else []
        names = defaultdict(list)
        for i, (name, _) in enumerate(members):
            names[name.lower()].append(i)
        parsed = {}
        for is_data, row in rows_by_archive[archive['sha256']]:
            member_override = bindings.get('archive_sections', {}).get(row.get('entry') or row['address'])
            if member_override:
                row = dict(row, member=member_override[0])
                row['section_number' if is_data else 'section_index'] = member_override[1]
            address = int(row['address' if is_data else 'entry'], 16) - IMAGE_BASE
            scope = archive['name'] + '/' + row['member']
            data = None
            if not path:
                reason = 'pinned archive unavailable'
            elif row.get('kind') == 'linker-import-thunk':
                reason = 'short import object identity mismatch'
                member = members[row['member_index']][1]
                identity = import_identity(member)
                if identity and identity[0] == row['symbols'][0] and identity[1].lower() == row['import_'].lower():
                    template = dict(raw=b'\xff\x25\0\0\0\0', relocs=[(2, 0, 6)])
                    syms = {0: dict(name='__imp_' + identity[0], storage=2)}
                    data = relocate(template, 0, row, syms, bindings, scope)
            else:
                reason = 'matching archive member section unavailable'
                indices = ([row['member_index']] if observed == row['archive_sha256'] and not member_override
                           else names[row['member'].lower()])
                for i in indices:
                    name, member = members[i]
                    if name.lower() != row['member'].lower():
                        continue
                    if i not in parsed:
                        parsed[i] = Obj(member)
                    data = section_data(parsed[i], row, is_data, bindings, scope)
                    if data is not None:
                        break
            category = 'library data' if is_data else 'library code'
            if row.get('kind') == 'linker-import-thunk':
                category = 'import thunk'
            receipt = dict(rva=address, category=category, size=row['bytes'], sha256=row['sha256'],
                           member=row['member'], archive=archive['name'], archive_sha256=observed)
            if data is None:
                receipt['unplaced'] = reason
            receipts.append(receipt)
            if data is not None:
                yield address, data, category


def source_bytes(path, expected):
    data = path.read_bytes()
    for candidate in (data, data.replace(b'\r\n', b'\n')):
        if digest(candidate) == expected:
            return candidate
    raise ValueError(f'assembly input differs from manifest: {path}')


def uasm_view(source, data):
    # UASM requires an explicit close before nesting the second full segment
    # and an explicit word type on indirect signed loads of Vector3i16.
    if source == 'asm/winasm.asm':
        data = data.replace(b'_TEXT$mycode segment', b'_TEXT$mmx ends\n_TEXT$mycode segment')
        # MASM chooses MOVQ's store form for register-to-register copies.
        def encode_movq(match):
            dst, src = map(int, match.groups())
            return f'db 0Fh,07Fh,{0xc0 + src * 8 + dst}'.encode()
        data = re.sub(rb'\bmovq\s+mm([0-7])\s*,\s*mm([0-7])\b', encode_movq, data, flags=re.I)
    if source in ('asm/ra2asm/winasm.asm', 'asm/winasm.asm'):
        data = re.sub(rb'(movsx\s+\w+,\s*)(\[esi \+ TRANSFORM_COMPONENT)', rb'\1word ptr \2', data)
    if source == 'asm/unvq_asm.asm':
        # MASM treats the first unscaled register as the SIB index, UASM
        # chooses the second. Multiplying the first register by 1 forces
        # the same SIB role, preserving the original effective address.
        data = re.sub(rb'\[(e(?:ax|bx|cx|dx|si|di))\s*\+\s*(e(?:ax|bx|cx|dx|si|di))(?=[+\s\]])',
                      rb'[\2 + \1*1', data, flags=re.I)
    if source in ('asm/soscodec.asm', 'asm/vqa_sos.asm', 'asm/winasm.asm', 'asm/ra2asm/winasm.asm'):
        macros = b"""R2Count = 0
R2Mark macro number:req, boundary:req
 public R2AlignA&number, R2AlignZ&number
 R2AlignA&number label near
 align boundary
 R2AlignZ&number label near
endm
R2Pad macro boundary:req
 R2Count = R2Count + 1
 R2Mark %R2Count, boundary
endm
"""
        data = macros + re.sub(rb'^([ \t]*)align([ \t]+[0-9]+)', rb'\1R2Pad\2',
                              data, flags=re.I | re.M)
    return data


def parse_assembly_obj(data):
    # UASM can leave bytes after the NUL in a long COFF section name.
    # Normalize those unused bytes before passing the header to the VC6 reader.
    data = bytearray(data)
    count = struct.unpack_from('<H', data, 2)[0]
    opt_size = struct.unpack_from('<H', data, 16)[0]
    for pos in range(20 + opt_size, 20 + opt_size + 40 * count, 40):
        if data[pos:pos + 1] == b'/':
            field = data[pos:pos + 8].split(b'\0', 1)[0]
            data[pos:pos + 8] = field.ljust(8, b'\0')
    return Obj(bytes(data))


def masm_alignment(size):
    # MASM's i386 instruction sequences for ALIGN. Five bytes use ADD EAX,0.
    def lea(reg, displacement):
        mode = 1 if displacement == 1 else 2
        modrm = mode * 64 + reg * 8 + reg
        return bytes([0x8d, modrm]) + (b'\x24' if reg == 4 else b'') + bytes(displacement)
    remainder = (b'', b'\x90', b'\x8b\xff', lea(1, 1), lea(4, 1),
                 b'\x05' + bytes(4), lea(3, 4))
    runs, tail = divmod(size, 7)
    return lea(4, 4) * runs + remainder[tail]


def normalize_alignments(obj, symbols):
    for name, a in symbols.items():
        if 'R2AlignA' not in name:
            continue
        z = symbols[name.replace('R2AlignA', 'R2AlignZ')]
        sec = obj.sections[a['section'] - 1]
        if sec['chars'] & 0x20 and z['section'] == a['section']:
            first, last = a['value'], z['value']
            raw = sec['raw']
            sec['raw'] = raw[:first] + masm_alignment(last - first) + raw[last:]


def assembly_fragments(obj, symbols, source, rows, bindings):
    for number, sec in enumerate(obj.sections, 1):
        if sec['name'] != '.data' or sec['relocs'] or not sec['raw']:
            continue
        anchors = {}
        for sym in symbols.values():
            if sym['section'] != number:
                continue
            local = sym['storage'] != 2
            key = f"{number}/{sym['name']}" if local else sym['name']
            address = bindings.get(source if local else 'extern', {}).get(key)
            if address is not None:
                base = int(address, 16) - sym['value']
                if anchors.setdefault(sym['value'], base) != base:
                    raise ValueError(f'conflicting assembly data anchors in {source}')
        if not anchors:
            continue
        first = 0
        base = anchors[min(anchors)]
        for offset, next_base in sorted(anchors.items()):
            if base != next_base:
                yield base + first, sec['raw'][first:offset], 'assembly data', sec['name']
                first, base = offset, next_base
        yield base + first, sec['raw'][first:], 'assembly data', sec['name']
    if source == 'asm/winasm.asm':
        by_name = {r['symbol']: r for r in rows}
        sequence = ('_Draw_Voxel_Regular_ASM', '_Draw_Voxel_Reverse_ASM', '_Draw_Voxel_Regular_UNUSED_ASM')
        for previous, following in zip(sequence, sequence[1:]):
            row = by_name[previous]
            start = int(row['entry'], 16) - IMAGE_BASE + row['bytes']
            end = int(by_name[following]['entry'], 16) - IMAGE_BASE
            if (start + 31) & ~31 == end and start < end:
                yield start, masm_alignment(end - start), 'assembly alignment', following
        symbol = symbols['__Int3']
        sec = obj.sections[symbol['section'] - 1]
        if symbol['value'] + 1 == len(sec['raw']):
            start = int(by_name['_Asm_Interpolate']['entry'], 16) - IMAGE_BASE - 1
            yield start, sec['raw'][-1:], 'assembly local procedure', '__Int3'


def assembly_parts(upstream, work, assembler, ledger, receipts, bindings):
    by_file = defaultdict(list)
    for row in ledger['regions']:
        by_file[row['source']].append(row)
    if assembler:
        asm_hash = digest(assembler.read_bytes())
        if asm_hash not in (UASM, ledger['assembler']['ML.EXE']):
            raise ValueError('unrecognized assembler SHA-256')
        if os.name == 'nt':
            import ctypes
            kernel = ctypes.windll.kernel32
            kernel.SetErrorMode(kernel.GetErrorMode() | 0x8001)
    for source, rows in by_file.items():
        path = upstream / source
        directory = work / Path(source).with_suffix('')
        directory.mkdir(parents=True, exist_ok=True)
        obj = None
        failure = 'assembler unavailable'
        if assembler:
            src = directory / path.name
            contents = source_bytes(path, rows[0]['source_sha256'])
            src.write_bytes(uasm_view(source, contents) if asm_hash == UASM else contents)
            for name, checksum in ledger['includes'].items():
                (directory / Path(name).name).write_bytes(source_bytes(upstream / name, checksum))
            args = ['-nologo', '-c', '-coff', '-Cx', '-Foout.obj', src.name]
            if asm_hash == UASM:
                args = ['-q', '-coff', '-Zg', '-X', '-Cx', '-Foout.obj', src.name]
            else:
                args = ['/' + arg[1:] if arg.startswith('-') else arg for arg in args]
            out = directory / 'out.obj'
            out.unlink(missing_ok=True)
            result = subprocess.run([str(assembler.resolve()), *args], cwd=directory,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
            (directory / 'assembler.log').write_bytes(result.stdout)
            if result.returncode & 0xffffffff in (0xc0000135, 0xc0000139, 0xc000007b):
                raise RuntimeError(f'Windows assembler loader failed: {result.returncode:#x}')
            if result.returncode == 0 and out.exists():
                obj = parse_assembly_obj(out.read_bytes())
                failure = 'assembled bytes or relocation layout differ'
            else:
                failure = f'assembler failed ({result.returncode}); see private assembler.log'
        if obj:
            for number, sec in enumerate(obj.sections, 1):
                sec['number'] = number
        symbols = {symbol['name']: symbol for symbol in obj.by_index.values()
                   if symbol['section'] > 0} if obj else {}
        if obj:
            if asm_hash == UASM:
                normalize_alignments(obj, symbols)
            for address, data, category, member in assembly_fragments(obj, symbols, source, rows, bindings):
                receipts.append(dict(rva=address, category=category, member=member, source=source,
                                     size=len(data), sha256=digest(data)))
                yield address, data, category
        for row in rows:
            address = int(row['entry'], 16) - IMAGE_BASE
            symbol = symbols.get(row['symbol'])
            data = None
            if symbol:
                section = obj.sections[symbol['section'] - 1]
                if section['name'] == row['section']:
                    data = relocate(section, symbol['value'], row, obj.by_index, bindings, source)
            category = 'revised assembly' if row.get('revised') else 'handwritten assembly'
            receipt = dict(rva=address, category=category, size=row['bytes'], sha256=row['sha256'],
                           member=row['symbol'], source=source)
            if data is not None and digest(data) != row['sha256']:
                category = 'different ' + category
                receipt.update(category=category, built_sha256=digest(data))
            if data is None:
                receipt['unplaced'] = failure
            receipts.append(receipt)
            if data is not None:
                yield address, data, category


def contributions(upstream, work, vc6, uasm=None, *, extra_libraries=(), manifests=None):
    """Yield (retail RVA, bytes, category) and write a private audit JSON."""
    upstream, work, vc6 = map(Path, (upstream, work, vc6))
    work.mkdir(parents=True, exist_ok=True)
    libdirs = [*map(Path, extra_libraries), vc6 / 'VC98' / 'LIB', vc6 / 'LIB']
    manifests = Path(manifests) if manifests else upstream / 'manifests'
    library = json.loads((manifests / 'library.json').read_bytes())
    assembly = json.loads((manifests / 'assembly.json').read_bytes())
    receipts = []
    bindings = json.loads((Path(__file__).with_name('extra_symbol_rvas.json')).read_bytes())
    yield from library_parts(library, libdirs, receipts, bindings)
    yield from retail_tail_data.contributions(manifests.parents[2])
    yield from sdk_data.contributions(manifests.parents[2], libdirs, archive_members)
    yield from assembly_parts(upstream, work, Path(uasm) if uasm else None, assembly, receipts, bindings)
    (work / 'extras.json').write_text(json.dumps(receipts, indent=1) + '\n', encoding='utf-8')
