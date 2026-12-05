"""Run native VC6 LINK and validate its section layout and symbol placement."""
import hashlib
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess

from verify_kit import check, read, MANIFESTS, NATIVE_TOOLS
from retail_headers import historical_rich, image_checksum, stripped_records


def digest(data):
    return hashlib.sha256(data).hexdigest()


def sections(data):
    pe, = struct.unpack_from('<I', data, 0x3c)
    machine, count, _, _, _, optsize, _ = struct.unpack_from('<HHIIIHH', data, pe+4)
    if data[pe:pe+4] != b'PE\0\0' or machine != 0x14c:
        raise ValueError('native output is not an i386 PE')
    opt = pe+24
    rows = []
    for i in range(count):
        name,vsize,va,rsize,raw,_,_,_,_,flags = struct.unpack_from('<8s6I2HI', data, opt+optsize+40*i)
        rows.append(dict(name=name.rstrip(b'\0').decode('ascii'), rva=va,
                         virtual_size=vsize, raw=raw, raw_size=rsize, characteristics=flags))
    return pe,opt,rows


def run(out, objects, resource, vc6, linker, facts):
    rtm = vc6 / 'VC98' / 'BIN'
    tool = out / 'link-tools'
    tool.mkdir()
    chosen = linker or rtm / 'LINK.EXE'
    active = tool / 'LINK.EXE'
    shutil.copyfile(chosen, active)
    pins = read(MANIFESTS / 'toolchain.json')
    if digest(active.read_bytes()) not in (NATIVE_TOOLS['LINK.EXE.sp3_8447'], pins['linker']['LINK.EXE']):
        raise ValueError(f'Unrecognized VC6 LINK.EXE: {chosen}')
    pdb = vc6 / 'COMMON/MSDEV98/BIN/MSPDB60.DLL'
    for name, source, expected in [('MSPDB60.DLL', pdb, pins['compiler']['MSPDB60.DLL']),
                                   ('CVTRES.EXE', rtm / 'CVTRES.EXE', NATIVE_TOOLS['CVTRES.EXE']),
                                   ('REBASE.EXE', rtm / 'REBASE.EXE', NATIVE_TOOLS['REBASE.EXE'])]:
        shutil.copyfile(source, tool / name)
        check(tool / name, expected)
    env = {'SystemRoot': os.environ['SystemRoot'], 'PATH': str(tool),
           'TEMP': str(out), 'TMP': str(out)}
    rsp = out / 'link.rsp'
    args = ['/nologo','/machine:i386','/nodefaultlib','/incremental:no','/fixed','/opt:noref,noicf',
            '/subsystem:windows,4.0','/filealign:4096','/base:0x400000',
            '/entry:F%06X' % (facts['image_base'] + facts['entry_rva']),'/map:game.map',
            '/debug','/pdb:none','/debugtype:fpo','/order:@retail.ord','/out:native.exe']
    rsp.write_text('\n'.join(args + [p.name for p in objects] + ['"' + resource.relative_to(out).as_posix() + '"']) + '\n', encoding='ascii')
    result = subprocess.run([str(active), '@link.rsp'], cwd=out, env=env, capture_output=True, timeout=600)
    log = result.stdout + result.stderr
    (out/'native-link.log').write_bytes(log)
    if result.returncode or b'warning LNK' in log:
        raise ValueError(f'Native LINK returned {result.returncode}: {log[:1800].decode("cp1252","replace")}')
    native_path = out/'native.exe'
    as_linked = native_path.read_bytes()
    # REBASE writes a separate DBG and sets IMAGE_FILE_DEBUG_STRIPPED. Verify
    # both products, including the debug record, before historical stamping.
    symbols = out/'symbols'
    symbols.mkdir()
    split_path = out/'TSUN.exe'
    shutil.copyfile(native_path, split_path)
    splitter = tool/'REBASE.EXE'
    command = [str(splitter), '-b', hex(facts['image_base']), '-a', '-x', 'symbols', split_path.name]
    split = subprocess.run(command, cwd=out, env=env, capture_output=True, timeout=180)
    (out/'native-split.log').write_bytes(split.stdout + split.stderr)
    debug_file = symbols/'exe'/'TSUN.dbg'
    if split.returncode or not debug_file.is_file():
        raise ValueError(f'REBASE split failed ({split.returncode}), see native-split.log')
    separate = debug_file.read_bytes()
    native = split_path.read_bytes()
    pe,opt,rows = sections(native)
    flags, = struct.unpack_from('<H', native, pe+22)
    if len(separate) < 48 or separate[:2] != b'DI' or not flags & 0x200:
        raise ValueError('invalid native split DBG header or IMAGE_FILE_DEBUG_STRIPPED flag')
    if rows != facts['sections']:
        raise ValueError(f'native section layout differs: {rows}')
    for offset,expected in [(16,facts['entry_rva']), (28,facts['image_base']), (32,facts['alignment']),
                            (36,facts['file_alignment']), (56,facts['size_of_image']), (60,facts['raw_header_size'])]:
        if struct.unpack_from('<I',native,opt+offset)[0] != expected:
            raise ValueError(f'native optional header field {offset} differs')
    checked = {}
    for row in facts['directories']:
        index = row['index']
        expected = (row['rva'], row['size'])
        for data in (as_linked, native):
            _, header, _ = sections(data)
            actual = struct.unpack_from('<II', data, header+96+8*index)
            if actual != expected:
                raise ValueError(f'native directory {index} is {actual}, wanted {expected}')
        checked[index] = list(expected)
    return native, dict(linker_sha256=digest(active.read_bytes()), native_sha256=digest(as_linked),
                        native_directories=checked, split_sha256=digest(native), separate_dbg_size=len(separate),
                        rebase_sha256=digest(splitter.read_bytes()),
                        sections=rows, entry_rva=facts['entry_rva'], version=list(native[opt+2:opt+4]))


def verify_map(out, starts, targets):
    pattern = re.compile(r'^\s*\w{4}:\w{8}\s+(_F[0-9A-F]{6}|A[0-9A-F]{7})\s+([0-9a-fA-F]{8})\b',re.M)
    placements = set()
    anchors = set()
    for name,value in pattern.findall((out/'game.map').read_text(encoding='cp1252')):
        if name[0] == '_':
            expected = int(name[2:],16)
            placements.add(expected)
        else:
            expected = int(name[1:],16)
            anchors.add(expected)
        if int(value,16) != expected:
            raise ValueError(f'{name} linked at {value}, wanted {expected:08x}')
    # VC6 lists section-defined publics in /MAP. Its absolute __except_list=0
    # binding has no section and is checked through every relocated operand.
    if placements != {rva+0x400000 for rva in starts} or anchors != set(targets)-{0}:
        raise ValueError(f'native map did not prove all keys and targets: keys {len(placements)}, anchors {len(anchors)}, missing targets {sorted(set(targets)-anchors)[:8]}')
    return dict(order_keys=len(placements), target_labels=len(anchors))


def verify_operands(native, functions, text):
    count = 0
    for row in functions:
        for offset, target, kind in row['relocs']:
            addend, = struct.unpack_from('<I', row['code'], offset)
            origin = 0x400000 + row['rva'] + offset + 4 if kind == 20 else 0
            expected = (target + addend - origin) & 0xffffffff
            pos = text['raw'] + row['rva'] - text['rva'] + offset
            observed, = struct.unpack_from('<I', native, pos)
            if observed != expected:
                raise ValueError(f'native relocation differs at {row["rva"]+offset:#x}, {observed:#x} vs {expected:#x}')
            count += 1
    return count


def finish(native, facts, trailer, receipt):
    image = bytearray(native)
    receipt['rich'] = historical_rich(image, facts)
    pe,opt,_ = sections(image)
    struct.pack_into('<I',image,pe+8, facts['timestamp'])
    if struct.unpack_from('<II', image, opt+96+8*4) != (0,0):
        raise ValueError('unexpected certificate in native output')
    misc = facts['debug_misc']
    if len(image) != misc['offset'] + misc['length'] or len(trailer) != misc['length']:
        raise ValueError('unexpected debug MISC trailer extent')
    # .rdata has identical file and virtual offsets for this image. Validate
    # the native DEBUG_DIRECTORY, then substitute the historical timestamp and
    # filename fields. The two inactive pre-split rows have structured inputs.
    flags, stamp, major, minor, kind, size, rva, raw = struct.unpack_from('<IIHHIIII', image, misc['rva'])
    if (flags, major, minor, kind, size, rva, raw) != (0, 0, 0, 4, len(trailer), 0, misc['offset']):
        raise ValueError('native debug MISC directory differs from target layout')
    struct.pack_into('<I', image, misc['rva']+4, facts['timestamp'])
    for address, record, _ in stripped_records(facts):
        image[address:address+len(record)] = record
    # IMAGE_DEBUG_MISC has two DWORDs, the Unicode byte and three reserved
    # bytes. REBASE can leave process-dependent values in the reserved bytes.
    if image[raw:raw+9] != trailer[:9] or trailer[9:12] != bytes(3):
        raise ValueError('native MISC header differs from portable filename record')
    image[raw+9:raw+12] = bytes(3)
    image[raw+12:] = trailer[12:]
    # The PE checksum is our own: the ImageHlp checksum of this finished file
    # (Steam distribution edits applied, no certificate). The signed Steam file
    # stores the value computed over the signed file instead; the comparison
    # target (steam_pe.normalized_reference) recomputes it the same way.
    checksum = image_checksum(image)
    struct.pack_into('<I', image, opt+64, checksum)
    if image_checksum(image) != checksum:
        raise ValueError('checksum calculation unexpectedly includes the stored field')
    receipt['checksum'] = dict(method='image checksum of the finished unsigned file',
                               value=checksum)
    return bytes(image)
