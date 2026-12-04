"""res_lib.py - shared readers for our own-resource tools (GPL-3.0-or-later, part of the RA2 1.006 reconstruction build tools).

Pure parsing helpers, no side effects, no retail content:
  parse_res(bytes)        -> [leaf]     32-bit .res file (RC.EXE output, or a .res written by level2_build_exe.py `res`)
  pe_resources(bytes)     -> [leaf]     every resource leaf of a PE image (GAME.EXE), read-only
  parse_dialog(bytes)     -> dict       DIALOG / DIALOGEX template (header, font, items)
  structure(leaf)         -> (struct, texts)   the functional skeleton of a leaf with every text / pixel replaced by its length,
                                         plus the list of text / pixel payloads (for the 'content differs' check)
  leaf = dict(type=int|str, name=int|str, lang=int, data=bytes)

Usage: imported by build_game.py (same folder).  python -I is fine: the tools put their own folder
on sys.path explicitly.
"""
import hashlib
import json
import struct

TYPE_NAMES = {1: 'CURSOR', 3: 'ICON', 4: 'MENU', 5: 'DIALOG', 12: 'GROUP_CURSOR', 14: 'GROUP_ICON', 16: 'VERSION'}


def sha(b):
    return hashlib.sha256(b).hexdigest()


# ---------------------------------------------------------------------------------------------------------------- .res / PE
def _rd_id(d, p):
    w = struct.unpack_from('<H', d, p)[0]
    if w == 0xffff:
        return struct.unpack_from('<H', d, p + 2)[0], p + 4
    s = p
    while struct.unpack_from('<H', d, p)[0]:
        p += 2
    return d[s:p].decode('utf-16le'), p + 2


def parse_res(d):
    p, out = 0, []
    while p + 8 <= len(d):
        dsz, hsz = struct.unpack_from('<II', d, p)
        q = p + 8
        typ, q = _rd_id(d, q)
        name, q = _rd_id(d, q)
        q = (q + 3) & ~3
        _dver, flags, lang, _ver, _ch = struct.unpack_from('<IHHII', d, q)
        if not (typ == 0 and name == 0 and dsz == 0):
            out.append(dict(type=typ, name=name, lang=lang, flags=flags, data=bytes(d[p + hsz:p + hsz + dsz])))
        p = (p + hsz + dsz + 3) & ~3
    return out


def pe_resources(d):
    """All resource leaves of a PE image, read-only (type, name, lang, data) in directory order."""
    e = struct.unpack_from('<I', d, 0x3c)[0]
    if d[e:e + 4] != b'PE\0\0':
        raise SystemExit('not a PE image')
    nsec = struct.unpack_from('<H', d, e + 6)[0]
    osz = struct.unpack_from('<H', d, e + 20)[0]
    oh = e + 24
    rva_res = struct.unpack_from('<I', d, oh + 96 + 8 * 2)[0]
    secs = []
    for i in range(nsec):
        s = oh + osz + 40 * i
        vsz, va, rsz, raw = struct.unpack_from('<IIII', d, s + 8)
        secs.append((va, max(vsz, rsz), raw))

    def off(rva):
        for va, sz, raw in secs:
            if va <= rva < va + sz:
                return raw + rva - va
        raise SystemExit('rva %#x outside sections' % rva)
    if not rva_res:
        return []
    base = off(rva_res)

    def key(n):
        if n & 0x80000000:
            p = base + (n & 0x7fffffff)
            k = struct.unpack_from('<H', d, p)[0]
            return d[p + 2:p + 2 + 2 * k].decode('utf-16le')
        return n
    out = []

    def walk(o, path):
        nn, ni = struct.unpack_from('<HH', d, base + o + 12)
        for k in range(nn + ni):
            n, t = struct.unpack_from('<II', d, base + o + 16 + 8 * k)
            if t & 0x80000000:
                walk(t & 0x7fffffff, path + [key(n)])
            else:
                drva, dsz, _cp, _ = struct.unpack_from('<IIII', d, base + t)
                typ, name, lang = path + [key(n)]
                out.append(dict(type=typ, name=name, lang=lang, rva=drva, data=bytes(d[off(drva):off(drva) + dsz])))
    walk(0, [])
    return out


# ---------------------------------------------------------------------------------------------------------------- dialogs
def _sz_or_ord(d, p):
    w = struct.unpack_from('<H', d, p)[0]
    if w == 0:
        return '', p + 2
    if w == 0xffff:
        return struct.unpack_from('<H', d, p + 2)[0], p + 4
    s = p
    while struct.unpack_from('<H', d, p)[0]:
        p += 2
    return d[s:p].decode('utf-16le'), p + 2


def parse_dialog(d):
    ex = struct.unpack_from('<HH', d, 0) == (1, 0xffff)
    r = dict(ex=ex)
    if ex:
        _v, _s, helpid, exstyle, style, n, x, y, cx, cy = struct.unpack_from('<HHIIIHhhhh', d, 0)
        p = 26
    else:
        style, exstyle, n, x, y, cx, cy = struct.unpack_from('<IIHhhhh', d, 0)
        helpid, p = 0, 18
    r.update(style=style, exstyle=exstyle, helpid=helpid, n=n, x=x, y=y, cx=cx, cy=cy)
    spans = []
    r['menu'], p = _sz_or_ord(d, p)
    r['cls'], p = _sz_or_ord(d, p)
    q = p
    r['title'], p = _sz_or_ord(d, p)
    if isinstance(r['title'], str) and r['title']:
        spans.append((q, p - 2))
    r['font'] = None
    if style & 0x40:                                   # DS_SETFONT
        if ex:
            pt, wt, it, cs = struct.unpack_from('<HHBB', d, p)
            p += 6
        else:
            pt, wt, it, cs = struct.unpack_from('<H', d, p)[0], None, None, None
            p += 2
        face, p = _sz_or_ord(d, p)
        r['font'] = dict(points=pt, weight=wt, italic=it, charset=cs, face=face)
    items = []
    for _ in range(n):
        p = (p + 3) & ~3
        if ex:
            hid, exs, st, x, y, cx, cy, cid = struct.unpack_from('<IIIhhhhI', d, p)
            p += 24
        else:
            st, exs, x, y, cx, cy, cid = struct.unpack_from('<IIhhhhH', d, p)
            p += 18
            hid = 0
        it = dict(helpid=hid, exstyle=exs, style=st, x=x, y=y, cx=cx, cy=cy, id=cid)
        it['cls'], p = _sz_or_ord(d, p)
        q = p
        it['text'], p = _sz_or_ord(d, p)
        if isinstance(it['text'], str) and it['text']:
            spans.append((q, p - 2))
        nx = struct.unpack_from('<H', d, p)[0]
        p += 2
        it['extra'] = d[p:p + nx]
        p += nx
        items.append(it)
    r['items'] = items
    r['end'] = p
    r['spans'] = spans
    return r


def _txt(v):
    """A text / ordinal field reduced to its functional skeleton: ordinals stay, strings become their UTF-16 length."""
    return v if isinstance(v, int) else dict(len=len(v))


# ---------------------------------------------------------------------------------------------------------------- menu / version
def parse_menu(d):
    ver, hsz = struct.unpack_from('<HH', d, 0)
    p, items = 4 + hsz, []
    while p < len(d):
        fl = struct.unpack_from('<H', d, p)[0]
        p += 2
        mid = None
        if not fl & 0x10:                                  # MF_POPUP has no id
            mid = struct.unpack_from('<H', d, p)[0]
            p += 2
        s = p
        while struct.unpack_from('<H', d, p)[0]:
            p += 2
        items.append(dict(flags=fl, id=mid, text=d[s:p].decode('utf-16le'), span=(s, p)))
        p += 2
    return dict(version=ver, header=hsz, items=items)


def parse_version(d):
    """VS_VERSIONINFO tree -> list of nodes (depth, wLength, wValueLength, wType, key, value) with value raw bytes."""
    nodes = []

    def node(p, depth):
        wl, vl, ty = struct.unpack_from('<HHH', d, p)
        q = s = p + 6
        while struct.unpack_from('<H', d, q)[0]:
            q += 2
        key = d[s:q].decode('utf-16le')
        q = (q + 2 + 3) & ~3
        end = p + wl
        if depth == 0:
            val = d[q:q + vl]
            q = (q + vl + 3) & ~3
            kids = True
        elif ty == 1 and depth >= 3:                       # String: value runs to the node end (incl. null + pad)
            val = d[q:end]
            kids = False
        elif key == 'Translation' or (ty == 0 and depth >= 2):
            val = d[q:q + vl]
            kids = False
        else:
            val = b''
            kids = True
        nodes.append(dict(depth=depth, wLength=wl, wValueLength=vl, wType=ty, key=key, value=val,
                          span=(q, q + 2 * max(vl - 1, 0)) if (ty == 1 and depth >= 3) else None))
        if kids:
            while q < end:
                q = (node(q, depth + 1) + 3) & ~3
        return end
    node(0, 0)
    return nodes


# ---------------------------------------------------------------------------------------------------------------- skeleton
def structure(leaf):
    """(skeleton, payloads): skeleton = every functional field, with each text / pixel payload replaced by its length; payloads =
    the replaced content (text strings, palette + pixel bytes), used only to check that our content differs from retail."""
    t, d = leaf['type'], leaf['data']
    if t == 5:
        r = parse_dialog(d)
        sk = {k: r[k] for k in ('ex', 'style', 'exstyle', 'helpid', 'n', 'x', 'y', 'cx', 'cy')}
        sk.update(menu=_txt(r['menu']), cls=r['cls'], title=_txt(r['title']), font=r['font'], end=r['end'], size=len(d))
        sk['items'] = [dict({k: it[k] for k in ('helpid', 'exstyle', 'style', 'x', 'y', 'cx', 'cy', 'id', 'cls')},
                            text=_txt(it['text']), extra=len(it['extra'])) for it in r['items']]
        pay = [r['title']] + [it['text'] for it in r['items']]
        pay = [p for p in pay if isinstance(p, str) and p]
        return sk, pay
    if t in (3, 1):
        hot = list(struct.unpack_from('<HH', d, 0)) if t == 1 else None
        o = 4 if t == 1 else 0
        bih = list(struct.unpack_from('<IiiHHIIiiII', d, o))
        return dict(hotspot=hot, bitmapinfoheader=bih, size=len(d)), [d[o + 40:]]
    if t in (14, 12):
        r, ty, n = struct.unpack_from('<HHH', d, 0)
        ents = [list(struct.unpack_from('<BBBBHHIH' if t == 14 else '<HHHHIH', d, 6 + 14 * i)) for i in range(n)]
        return dict(reserved=r, kind=ty, count=n, entries=ents, size=len(d)), []
    if t == 4:
        m = parse_menu(d)
        sk = dict(version=m['version'], header=m['header'], size=len(d),
                  items=[dict(flags=i['flags'], id=i['id'], text=dict(len=len(i['text']))) for i in m['items']])
        return sk, [i['text'] for i in m['items'] if i['text']]
    if t == 16:
        nodes = parse_version(d)
        sk, pay = [], []
        for n in nodes:
            row = {k: n[k] for k in ('depth', 'wLength', 'wValueLength', 'wType', 'key')}
            if n['depth'] >= 3 and n['wType'] == 1:
                row['value'] = dict(len=len(n['value']))
                if n['value'].strip(b'\0'):
                    pay.append(n['value'].decode('utf-16le', 'replace'))
            else:
                row['value'] = n['value'].hex()      # fixed info / translation: numeric facts
            sk.append(row)
        return dict(nodes=sk, size=len(d)), pay
    return dict(size=len(d)), [d]


def payload_spans(leaf):
    """Byte ranges of a leaf that hold replaceable content (texts without their terminator, palette + pixels).  Every byte
    outside these ranges is a functional / format byte and must be identical to retail."""
    t, d = leaf['type'], leaf['data']
    if t == 5:
        return parse_dialog(d)['spans']
    if t == 4:
        return [i['span'] for i in parse_menu(d)['items'] if i['span'][1] > i['span'][0]]
    if t == 16:
        return [n['span'] for n in parse_version(d) if n['span'] and n['span'][1] > n['span'][0]]
    if t in (3, 1):
        return [((4 if t == 1 else 0) + 40, len(d))]
    return []


def outside_spans_equal(a, b, spans):
    """True when a and b have equal length and equal bytes outside spans."""
    if len(a) != len(b):
        return False
    m = bytearray(len(a))
    for s, e in spans:
        m[s:e] = b'\x01' * (e - s)
    return all(m[i] or a[i] == b[i] for i in range(len(a)))


def skeleton_hash(sk):
    return sha(json.dumps(sk, sort_keys=True, separators=(',', ':')).encode())


def leaf_key(leaf):
    return (leaf['type'], leaf['name'], leaf['lang'])
