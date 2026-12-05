"""Link the 1.006 retail layout using VC6 and freshly compiled game objects.

The optional verifier runs only after GAME.EXE has been written. The default
own-resource build never opens a reference executable.
"""
import argparse
from collections import Counter
import csv
import json
from itertools import groupby
from pathlib import Path

import game_data
import residual_signed_slots
import residual_source
import retail_extras
from retail_functions import load
from retail_native import digest, finish, run, verify_map, verify_operands
from retail_sections import Layout
import steam_distribution
import steam_pe
from retail_headers import stripped_records


def inventory(out, layout, image, records, reference):
    owners = layout.file_ownership(len(image))
    counts = Counter(owners)
    diffs = Counter()
    if reference is not None:
        if len(image) != len(reference):
            raise ValueError('image length differs from normalized Steam layout')
        diffs.update(owners[i] for i,(a,b) in enumerate(zip(image, reference)) if a != b)
    intervals = [(0,layout.facts['raw_header_size'],'headers')]
    intervals.extend((s['raw'],s['raw']+s['raw_size'],s['name']) for s in layout.sections.values())
    misc = layout.facts['debug_misc']
    intervals.append((misc['offset'], len(image), 'trailer'))
    section_rows = []
    with (out/'placement-ranges.csv').open('w',newline='',encoding='utf-8') as fp:
        wr = csv.writer(fp)
        wr.writerow(['section','file_offset','size','category','equal','different'])
        for start,end,name in intervals:
            if reference is not None:
                different = sum(a!=b for a,b in zip(image[start:end],reference[start:end]))
            section_rows.append(dict(section=name,offset=start,size=end-start,
                                     equal=end-start-different if reference is not None else None,
                                     different=different if reference is not None else None))
            offset = start
            for key, group in groupby(owners[start:end]):
                length = sum(1 for _ in group)
                if reference is not None:
                    different = sum(a!=b for a,b in zip(image[offset:offset+length],reference[offset:offset+length]))
                wr.writerow([name,hex(offset),length,layout.categories[key],
                             length-different if reference is not None else '',different if reference is not None else ''])
                offset += length
    rows = []
    for code,category in enumerate(layout.categories):
        if counts[code]:
            rows.append(dict(category=category,size=counts[code],
                             equal=counts[code]-diffs[code] if reference is not None else None,
                             different=diffs[code] if reference is not None else None))
    bodies = Counter()
    text = layout.sections['.text']
    with (out/'placement-functions.csv').open('w',newline='',encoding='utf-8') as fp:
        wr = csv.writer(fp)
        wr.writerow(['unit','rva','symbol','expected_size','emitted_size','relocations','linked_status','different_bytes'])
        for row in records:
            rva = row['rva']
            pos = text['raw'] + rva - text['rva']
            size = row['body']
            status, different = 'placed' if row['code'] else 'missing', ''
            if reference is not None and row['code']:
                different = sum(a!=b for a,b in zip(image[pos:pos+size],reference[pos:pos+size]))
                status = 'different' if different or size != len(row['code']) else 'exact'
            bodies[status] += 1
            wr.writerow([row['unit'],hex(rva),row['symbol'],size,len(row['code']),len(row['relocs']),status,different])
    return dict(sections=section_rows,categories=rows,functions=dict(bodies),
                equal=len(image)-sum(diffs.values()) if reference is not None else None,
                different=sum(diffs.values()) if reference is not None else None)


def build(options):
    repo = options.repo.resolve()
    out = options.out.resolve()
    vc6 = options.vc6.resolve()
    if options.res == 'own' and options.resource_reference:
        raise ValueError('--resource-reference applies only to original resources')
    upstream = repo/'src/upstream/meastes'
    manifests = repo/'metadata/upstream/manifests'
    names = {name + '.obj' for name in json.loads((manifests / 'units.json').read_bytes())}
    names.update('data1001_' + path.stem + '.obj' for path in (repo / 'src/game/data1001').glob('*.cpp'))
    missing = sorted(name for name in names if not (options.objects / name).is_file())
    if missing:
        raise ValueError(f'Incomplete compile: {len(missing)} of {len(names)} objects missing from '
                         f'{options.objects} (first: {", ".join(missing[:8])}). Finish compile_units.py before linking.')
    out.mkdir(parents=True, exist_ok=False)
    parts = steam_pe.build_parts(upstream, out, vc6, options.res, options.resource_reference)
    layout = Layout(parts['facts'])
    records, failures = load(manifests, options.objects)
    if failures:
        (out/'placement-failures.json').write_text(json.dumps(failures,indent=2),encoding='utf-8')
        raise ValueError(f'{len(failures)} required game functions could not be bound; see placement-failures.json')
    layout.add_functions(records)
    for record in retail_extras.contributions(upstream, out/'extras', vc6, options.uasm,
                                               extra_libraries=options.extra_library, manifests=manifests):
        layout.add(*record)
    for record in game_data.iter_contributions(manifests,options.objects):
        layout.add(*record)
    source_1001 = options.residual_source or repo / residual_source.SUBSET_PATH
    parts_1001 = list(residual_source.contributions(source_1001, repo/'metadata/game-residual-brackets.tsv'))
    for record in parts_1001 + residual_signed_slots.contributions(parts_1001):
        layout.add(*record)
    for record in parts['contributions']:
        layout.add(*record)
    for record in stripped_records(parts['facts']):
        layout.add(*record)
    receipts = json.loads((out/'extras/extras.json').read_bytes())
    layout.align_code(manifests,receipts)
    objects = layout.objects(out)
    native, receipt = run(out,objects,parts['resource'],vc6,options.linker,parts['facts'])
    targets = {t for fixes in layout.relocations.values() for _,t,_ in fixes}
    receipt.update(verify_map(out,layout.starts,targets))
    units = {unit:compiler_id for unit,compiler_id in layout.compiler_units.values()}
    receipt['compiled_code_units'] = len(units)
    receipt['copied_compiler_ids'] = {'0x%08x' % k:v for k,v in sorted(Counter(units.values()).items())}
    receipt['native_input_objects'] = len(objects)
    receipt['verified_native_operands'] = verify_operands(native,records,layout.sections['.text'])
    native, receipt['steam_distribution'] = steam_distribution.reproduce(native, repo/'metadata/steam_patches.json', layout.sections['.text'], records)
    image = finish(native,parts['facts'],parts['trailer'],receipt)
    (out/'GAME.EXE').write_bytes(image)
    # The reference read is deliberately after the file write.
    reference = steam_pe.normalized_reference(options.verify) if options.verify else None
    receipt.update(resource_mode=options.res,size=len(image),sha256=digest(image),
                   reference_sha256=digest(reference) if reference is not None else None,
                   inventory=inventory(out,layout,image,records,reference))
    (out/'link-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('repo','objects','vc6','out'):
        parser.add_argument('--'+name,required=True,type=Path)
    for name in ('linker','uasm','resource-reference','verify'):
        parser.add_argument('--'+name,type=Path)
    parser.add_argument('--residual-source', type=Path,
                        help='override the bundled 1.001 labels with the pinned upstream assembly')
    parser.add_argument('--extra-library',type=Path,action='append',default=[])
    parser.add_argument('--res',choices=('own','original'),default='own')
    options = parser.parse_args()
    receipt = build(options)
    print(json.dumps({key:receipt[key] for key in ('sha256','size','verified_native_operands')}))


if __name__ == '__main__':
    main()

