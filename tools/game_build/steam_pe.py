"""Retail PE metadata, import layout and RC inputs for the unsigned Steam 1.006 image.

The default resources need the source tree and licensed VC6 RC. Original mode
additionally requires the user's exact signed Steam file or unsigned target.
The native linker consumes the generated .res. This module never executes it.
"""
import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess

from verify_kit import check, NATIVE_TOOLS
import res_lib
import res_make_art
import res_original
import res_text

ROOT = Path(__file__).resolve().parents[2]
RESOURCES = ROOT / 'src' / 'game' / 'res'
METADATA = ROOT / 'metadata'
SIGNED_SHA = 'a48035e0e5532280836928cc821e45f31a648e0d644dc810d8067c45eefa9440'
UNSIGNED_SHA = 'd30310a76307edcf79da1a57e239c6edd77ddf637a6a33e37592659add35ce30'


def read_facts():
    return json.loads((METADATA / 'steam_pe.json').read_text(encoding='utf-8'))


def unsigned_reference(path):
    data = Path(path).read_bytes()
    signature = hashlib.sha256(data).hexdigest()
    if signature == UNSIGNED_SHA:
        return data
    if signature != SIGNED_SHA:
        raise ValueError('reference SHA-256 differs from signed and unsigned 1.006')
    nt, = struct.unpack_from('<I', data, 0x3c)
    directory = nt + 24 + 96 + 8 * 4
    start, size = struct.unpack_from('<II', data, directory)
    if start + size != len(data):
        raise ValueError('certificate directory does not end at EOF')
    normalized = bytearray(data[:start])
    struct.pack_into('<II', normalized, directory, 0, 0)
    if hashlib.sha256(normalized).hexdigest() != UNSIGNED_SHA:
        raise ValueError('incorrect unsigned target digest')
    return bytes(normalized)


def normalized_reference(path):
    """The comparison target: the Steam file with its signature fully removed.

    The certificate is cut off and its directory zeroed (unsigned_reference),
    and the PE checksum is recomputed over the remaining file, as our build
    computes its own checksum.
    """
    from retail_headers import image_checksum
    image = bytearray(unsigned_reference(path))
    nt, = struct.unpack_from('<I', image, 0x3c)
    struct.pack_into('<I', image, nt + 24 + 64, image_checksum(image))
    return bytes(image)


def import_contributions():
    """Encode structured IMAGE_IMPORT_DESCRIPTOR, thunk, and name facts."""
    libraries = json.loads((METADATA / 'steam_imports.json').read_text(encoding='utf-8'))
    result = []
    def add(address, data):
        result.append((address, data, 'imports'))
    def aligned_name(name):
        text = name.encode('ascii') + b'\0'
        return text + b'\0' * (len(text) % 2)
    for library in libraries:
        add(library['descriptor_rva'], struct.pack('<5I', library['ilt_rva'], 0, 0,
            library['name_rva'], library['iat_rva']))
        add(library['name_rva'], aligned_name(library['dll']))
        thunks = []
        for index, item in enumerate(library['imports']):
            # Linker veneers for imports absent or differently named in the VC6 SDK.
            if 'thunk_rva' in item:
                slot_va = 0x400000 + library['iat_rva'] + 4 * index
                result.append((item['thunk_rva'], b'\xff\x25' + struct.pack('<I', slot_va), 'import-thunk'))
            if 'ordinal' in item:
                thunks.append(0x80000000 | item['ordinal'])
            else:
                thunks.append(item['name_rva'])
                add(item['name_rva'], struct.pack('<H', item['hint']) + aligned_name(item['name']))
        thunks.append(0)
        table = struct.pack(f'<{len(thunks)}I', *thunks)
        add(library['iat_rva'], table)
        add(library['ilt_rva'], table)
    add(libraries[-1]['descriptor_rva'] + 20, bytes(20))
    return sorted(result)


def debug_parts(facts):
    """IMAGE_DEBUG_DIRECTORY and the original MISC filename fields from names only."""
    misc = facts['debug_misc']
    directory = struct.pack('<IIHHIIII', 0, facts['timestamp'], 0, 0, 4,
                            misc['length'], 0, misc['offset'])
    # The historical MISC buffer kept a second executable name after the first NUL.
    names = (misc['name'] + '\0' + misc['previous_name_tail'] + '\0').encode('ascii')
    header = struct.pack('<IIB3x', 1, misc['length'], 0)
    return (misc['rva'], directory, 'debug-directory'), (header + names).ljust(misc['length'], b'\0')


def compile_resources(work, vc6, resource_mode, reference=None):
    if resource_mode not in ('own', 'original'):
        raise ValueError('resource mode must be own or original')
    folder = Path(work).resolve() / ('resources-' + resource_mode)
    folder.mkdir(parents=True, exist_ok=True)
    rc = RESOURCES / 'ra2_1006.rc'
    table = RESOURCES / 'ra2_1006_text.json'
    header = folder / 'ra2_1006_text.h'
    shutil.copyfile(rc, folder / rc.name)
    expected = None
    if resource_mode == 'own':
        res_text.write(table, header)
        artwork = res_make_art.build()
    else:
        if reference is None:
            raise ValueError('original resources require a verified local Steam reference')
        _, artwork, expected = res_original.inputs(unsigned_reference(reference), table, header)
    (folder / 'art').mkdir(exist_ok=True)
    for name, content in artwork.items():
        (folder / 'art' / name).write_bytes(content)
    rc_exe = Path(vc6).resolve() / 'COMMON' / 'MSDEV98' / 'BIN' / 'RC.EXE'
    for name in ('RC.EXE', 'RCDLL.DLL'):
        check(rc_exe.parent / name, NATIVE_TOOLS[name])
    env = {'SystemRoot': os.environ['SystemRoot'], 'PATH': str(rc_exe.parent),
           'TEMP': str(folder), 'TMP': str(folder)}
    output = folder / 'game.res'
    # Prevent accepting a prior build's .res if this invocation fails.
    if output.exists():
        output.unlink()
    cmd = [str(rc_exe), '/l', '0x409', '/c', '1252', '/fo', output.name, rc.name]
    proc = subprocess.run(cmd, cwd=folder, env=env, capture_output=True, timeout=300)
    if proc.returncode or not output.is_file():
        detail = proc.stdout + proc.stderr if resource_mode == 'own' else b''
        raise ValueError(f'VC6 RC failed ({proc.returncode}) {detail.decode("cp1252", "replace")}')
    leaves = res_lib.parse_res(output.read_bytes())
    rows = json.loads((RESOURCES / 'manifest.json').read_text(encoding='utf-8'))
    skeletons = {(r['type'], r['id'], r['language']): (r['size'], r['skeleton_sha256']) for r in rows}
    compiled = {res_lib.leaf_key(x): (len(x['data']), res_lib.skeleton_hash(res_lib.structure(x)[0])) for x in leaves}
    if compiled != skeletons or len(leaves) != len(skeletons):
        bad = [str(k) for k in sorted(set(compiled) | set(skeletons)) if compiled.get(k) != skeletons.get(k)]
        raise ValueError(f'resource skeleton mismatch: {", ".join(bad)}')
    if expected is not None and any(x['data'] != expected[res_lib.leaf_key(x)]['data'] for x in leaves):
        raise ValueError('RC original leaf content differs from verified reference')
    return output


def build_parts(upstream, work, vc6, resource_mode='own', reference=None):
    """Return generated RVA contributions, native .res, post-link MISC and PE facts.

    upstream is the pristine community source path used by the build driver.
    No upstream program or script participates in this resource/import step.
    """
    facts = read_facts()
    directory, trailer = debug_parts(facts)
    resources = compile_resources(work, vc6, resource_mode, reference)
    return dict(contributions=import_contributions() + [directory], resource=resources,
                trailer=trailer, facts=facts)

