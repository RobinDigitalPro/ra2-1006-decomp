"""Place source, library and generated contributions into VC6 COFF sections."""
from bisect import bisect_left
from collections import defaultdict
from itertools import groupby
import json

from retail_imports import rdata_inputs

from ordered_coff import BSS, CODE, DATA, RDATA, write_object

BASE = 0x400000


class Layout:
    def __init__(self, facts):
        self.facts = facts
        self.sections = {s['name']: s for s in facts['sections']}
        self.buffers = {}
        self.owners = {}
        self.categories = ['unprovided']
        for name in ('.text', '.rdata', '.data'):
            s = self.sections[name]
            size = min(s['raw_size'], s['virtual_size'])
            self.buffers[name] = bytearray(size)
            self.owners[name] = bytearray(size)
        self.starts = {self.sections['.text']['rva'], facts['entry_rva']}
        self.relocations = defaultdict(list)
        self.compiler_units = {}

    def category(self, name):
        if name not in self.categories:
            self.categories.append(name)
        return self.categories.index(name)

    def add(self, rva, data, category):
        if not data:
            return
        for name, buf in self.buffers.items():
            off = rva - self.sections[name]['rva']
            if 0 <= off <= off + len(data) <= len(buf):
                break
        else:
            raise ValueError(f'{category} outside initialized sections at {rva:#x} ({len(data)} bytes)')
        owners = self.owners[name]
        end = off + len(data)
        code = self.category(category)
        if any(owners[off:end]):
            for i, value in enumerate(data, off):
                if owners[i] and buf[i] != value:
                    raise ValueError(f'{category} conflicts with {self.categories[owners[i]]} at {rva+i-off:#x}')
                if not owners[i]:
                    buf[i], owners[i] = value, code
        else:
            buf[off:end] = data
            owners[off:end] = bytes([code]) * len(data)
        if name == '.text' and category not in ('compiler alignment', 'linker alignment'):
            self.starts.add(rva)

    def add_functions(self, functions):
        for row in functions:
            rva = row['rva']
            self.starts.add(rva)
            self.add(rva, row['code'], 'compiled game')
            if row['padding']:
                self.add(rva + row['body'], b'\x90' * row['padding'], 'compiler alignment')
            self.relocations[rva] = row['relocs']
            self.compiler_units[rva] = row['unit'], row['compiler_id']

    def objects(self, out):
        text = self.sections['.text']
        buf = self.buffers['.text']
        starts = sorted(self.starts)
        ends = starts[1:] + [text['rva'] + len(buf)]
        targets = sorted({t for fixes in self.relocations.values() for _,t,_ in fixes})
        defined = set()
        def labels(start, size):
            lo = bisect_left(targets, start + BASE)
            hi = bisect_left(targets, start + BASE + size)
            picked = targets[lo:hi]
            defined.update(picked)
            return [(t, t - (BASE + start)) for t in picked]

        ordered = ['F%06X' % (BASE + start) for start in starts]
        objects = []
        groups = defaultdict(list)
        for start,end in zip(starts,ends):
            owner = self.compiler_units.get(start, (None,None))
            groups[owner].append((start,end))
        for (unit,compiler_id),spans in groups.items():
            sections, symbols = [], {}
            for start, end in spans:
                key = 'F%06X' % (BASE + start)
                off = start - text['rva']
                content = buf[off:off + end - start]
                fixes = self.relocations.get(start, [])
                if any(pos + 4 > len(content) for pos,_,_ in fixes):
                    raise ValueError(f'relocation crosses section at {start:#x}')
                sections.append(('.text', '_' + key, content, CODE, fixes))
                symbols[len(sections)] = labels(start, len(content))
            path = out / ('unit-' + unit + '.obj' if unit else 'other-code.obj')
            write_object(path, sections, symbols, compiler_id=compiler_id)
            objects.append(path)
        # Native LINK coalesces .bss following .data and omits the virtual tail on disk.
        sections, rva_fixes, ranges = rdata_inputs(
            self.buffers['.rdata'], self.sections['.rdata']['rva'], self.facts)
        symbols = {i: labels(lo, hi-lo) for i, (lo, hi) in enumerate(ranges, 1)}
        s = self.sections['.data']
        content = self.buffers['.data']
        sections.append(('.data', None, content, DATA, []))
        symbols[len(sections)] = labels(s['rva'], len(content))
        bss = s['virtual_size'] - len(self.buffers['.data'])
        sections.append(('.bss', None, bss, BSS, []))
        symbols[len(sections)] = labels(s['rva'] + s['raw_size'], bss)
        if set(targets) - defined - {0}:
            raise ValueError(f'unmapped COFF targets: {sorted(set(targets)-defined-{0})}')
        path = out / 'data.obj'
        write_object(path, sections, symbols, absolute=[0] if 0 in targets else [], section_rvas=rva_fixes)
        objects.append(path)
        (out / 'retail.ord').write_text('\n'.join(ordered) + '\n', encoding='ascii')
        return objects

    def mark_unavailable(self, extent, category):
        rva,size = extent
        for name,owners in self.owners.items():
            pos = rva - self.sections[name]['rva']
            if 0 <= pos <= pos+size <= len(owners):
                tag = self.category(category)
                for i in range(pos,pos+size):
                    if not owners[i]:
                        owners[i] = tag
                return

    def align_code(self, manifests, receipts):
        # Reserve known missing contributions before inferring compiler/linker
        # padding. A short omitted archive routine can look like an alignment gap.
        for item in receipts:
            if item.get('unplaced'):
                self.mark_unavailable((item['rva'],item['size']), 'unprovided '+item['category'])
        ledger = json.loads((manifests/'library.json').read_bytes())
        for item in ledger['skipped_other']:
            self.mark_unavailable((int(item['entry'],16)-BASE,item['bytes']), 'unprovided isolated thunk')
        owners = self.owners['.text']
        text_base = self.sections['.text']['rva']
        fill = self.category('linker alignment')
        spans = []
        cursor = 0
        for key, group in groupby(owners):
            size = sum(1 for _ in group)
            spans.append((cursor,cursor+size,key))
            cursor += size
        for i,(start,end,key) in enumerate(spans):
            if key or not i or i+1 == len(spans):
                continue
            left = self.categories[spans[i-1][2]]
            right = self.categories[spans[i+1][2]]
            if left.startswith('unprovided') or right.startswith('unprovided'):
                continue
            # Port of 1.001 retail_pe.write_text_padding: the shortest power
            # of two wider than the gap must align the next placed contribution.
            size = end-start
            align = 1 << size.bit_length()
            if align <= 64 and (end+text_base) % align == 0:
                self.buffers['.text'][start:end] = b'\xcc' * size
                owners[start:end] = bytes([fill]) * size

    def file_ownership(self, size):
        owners = bytearray(size)
        def assign(start, length, category):
            owners[start:start+length] = bytes([self.category(category)]) * length
        assign(0, self.facts['raw_header_size'], 'PE headers')
        for s in self.sections.values():
            start, size = s['raw'], s['raw_size']
            assign(start, size, 'file alignment')
            if s['name'] in self.owners:
                segment = self.owners[s['name']]
                owners[start:start+len(segment)] = segment
            else:
                assign(start, s['virtual_size'], 'resources')
        misc = self.facts['debug_misc']
        assign(misc['offset'], misc['length'], 'MISC trailer')
        return owners

