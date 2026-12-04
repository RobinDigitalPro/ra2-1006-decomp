"""res_make_art.py - write our own icon / cursor files for ra2_1006.rc (deterministic, generated, no retail pixels).

GPL-3.0-or-later, part of the RA2 1.006 reconstruction build tools.  build_game.py --res own calls build() and writes the
files into its build folder; run this script by hand only to look at the art.

Writes into <out>/art/:
  program.ico        group 93 (IDI_SUN / CC_ICON, the window-class icon): 16x16 and 32x32, 8 bpp, own 256-colour palette,
                     a simple geometric design (blue disc, light ring, three stacked orange bars) drawn by formula.
  box_checked.ico    group 160 (IDI_CHECKED):   16x16, 4 bpp, own 16-colour palette, square box with a check mark.
  box_unchecked.ico  group 161 (IDI_UNCHECKED): same, empty box.
  box_greyed.ico     group 162 (IDI_GREYED):    same, grey filled box.
  pointer.cur        group 104 (IDC_CURSOR1 / CC_CURSOR, the class cursor): 32x32 monochrome arrow, hotspot (1, 0).

Functional facts kept equal to the original (docs/BUILD.md, "Resources"): image count per group, width / height, bit depth, colour count,
planes, hotspot, and the BITMAPINFOHEADER size fields (biSizeImage, biClrUsed) so that every leaf has the retail byte size.
Everything else (palette, XOR pixels, AND mask) is ours.

Usage: python -I res_make_art.py --out RES_DIR      (re-running gives identical files; sha256 is printed)
"""
import argparse
import hashlib
import math
import struct
from pathlib import Path


def bih(w, h, bpp, size_image, clr_used):
    return struct.pack('<IiiHHIIiiII', 40, w, 2 * h, 1, bpp, 0, size_image, 0, 0, clr_used, 0)


def rows_bottom_up(w, h, f):
    return [[f(x, h - 1 - y) for x in range(w)] for y in range(h)]


def pack(rows, bpp):
    out = bytearray()
    for r in rows:
        bits, line = 0, bytearray()
        acc = 0
        for v in r:
            acc = (acc << bpp) | v
            bits += bpp
            if bits == 8:
                line.append(acc)
                acc = bits = 0
        if bits:
            line.append(acc << (8 - bits))
        while len(line) % 4:
            line.append(0)
        out += line
    return bytes(out)


# ------------------------------------------------------------------------------------------------ program icon (8 bpp)
def palette256():
    pal = bytearray()
    for i in range(256):                       # our own ramp: 0..63 blue, 64..127 grey, 128..191 orange, 192..255 green
        k, t = divmod(i, 64)
        t = t * 4
        rgb = [(t // 4, t // 2, t), (t, t, t), (t, t * 5 // 8, t // 8), (t // 4, t, t // 3)][k]
        pal += bytes((rgb[2], rgb[1], rgb[0], 0))   # RGBQUAD = B, G, R, 0
    return bytes(pal)


def program_image(n, size_image, clr_used):
    c = (n - 1) / 2.0

    def px(x, y):
        dx, dy = x - c, y - c
        r = math.hypot(dx, dy) / (n / 2.0)
        for k, half in enumerate((0.40, 0.30, 0.20)):      # three stacked orange bars, widest at the bottom ("levels")
            yc = c + n * (0.20 - 0.20 * k)
            if abs(y - yc) < n * 0.065 and abs(dx) <= n * half / 1.6:
                return 128 + 60
        if 0.70 <= r < 0.92:
            return 64 + 58                         # light ring
        if r < 0.70:
            return 20 + int(40 * (1 - r))          # blue disc, darker outward
        return 0
    xor = pack(rows_bottom_up(n, n, px), 8)
    mask = pack(rows_bottom_up(n, n, lambda x, y: 1 if math.hypot(x - c, y - c) / (n / 2.0) >= 0.92 else 0), 1)
    return bih(n, n, 8, size_image, clr_used) + palette256() + xor + mask


# ------------------------------------------------------------------------------------------------ check boxes (4 bpp)
PAL16 = [(0, 0, 0), (40, 40, 40), (96, 96, 96), (160, 160, 160), (208, 208, 208), (255, 255, 255), (20, 60, 140),
         (40, 110, 210), (20, 120, 40), (60, 190, 80), (150, 60, 20), (230, 120, 40), (120, 20, 120), (200, 60, 200),
         (120, 120, 20), (220, 220, 60)]


def box_image(kind):
    def px(x, y):
        if not (2 <= x <= 13 and 2 <= y <= 13):
            return 0
        if x in (2, 13) or y in (2, 13):
            return 1                                # frame
        if kind == 'greyed':
            return 3
        if kind == 'checked':
            # check mark: short stroke down-right from (4,8) to (6,10), long stroke up-right to (11,5)
            if (4 <= x <= 6 and y - x == 4) or (6 <= x <= 11 and x + y == 16) or (4 <= x <= 6 and y - x == 3) or \
               (6 <= x <= 11 and x + y == 15):
                return 8
        return 5                                    # white inside
    pal = b''.join(bytes((b, g, r, 0)) for r, g, b in PAL16)
    xor = pack(rows_bottom_up(16, 16, px), 4)
    mask = pack(rows_bottom_up(16, 16, lambda x, y: 0 if (2 <= x <= 13 and 2 <= y <= 13) else 1), 1)
    return bih(16, 16, 4, 192, 0) + pal + xor + mask


# ------------------------------------------------------------------------------------------------ pointer cursor (1 bpp)
def pointer_image():
    def inside(x, y):                               # own arrow: a slim triangle from the tip (1,0) plus a short tail
        if y <= 17 and 1 <= x <= 1 + y * 0.55:
            return True
        return 18 <= y <= 24 and 1 + (y - 18) * 0.4 + 3 <= x <= 1 + (y - 18) * 0.4 + 5

    def edge(x, y):
        return inside(x, y) and not (inside(x - 1, y) and inside(x + 1, y) and inside(x, y - 1) and inside(x, y + 1))
    # XOR: 1 = white; AND: 0 = opaque.  Black outline, white fill.
    xor = pack(rows_bottom_up(32, 32, lambda x, y: 1 if inside(x, y) and not edge(x, y) else 0), 1)
    mask = pack(rows_bottom_up(32, 32, lambda x, y: 0 if inside(x, y) else 1), 1)
    pal = bytes((0, 0, 0, 0, 255, 255, 255, 0))
    return bih(32, 32, 1, 256, 0) + pal + xor + mask


# ------------------------------------------------------------------------------------------------ files
def ico(images, kind=1, hot=None):
    """images: [(w, h, colorcount, bpp, data)]; kind 1 = .ico, 2 = .cur (planes/bitcount fields carry the hotspot)."""
    out = bytearray(struct.pack('<HHH', 0, kind, len(images)))
    off = 6 + 16 * len(images)
    for w, h, cc, bpp, data in images:
        a, b = (1, bpp) if kind == 1 else hot
        out += struct.pack('<BBBBHHII', w & 0xff, h & 0xff, cc, 0, a, b, len(data), off)
        off += len(data)
    for *_, data in images:
        out += data
    return bytes(out)


def build():
    return {
        'program.ico': ico([(16, 16, 0, 8, program_image(16, 320, 0)), (32, 32, 0, 8, program_image(32, 1152, 256))]),
        'box_checked.ico': ico([(16, 16, 16, 4, box_image('checked'))]),
        'box_unchecked.ico': ico([(16, 16, 16, 4, box_image('unchecked'))]),
        'box_greyed.ico': ico([(16, 16, 16, 4, box_image('greyed'))]),
        'pointer.cur': ico([(32, 32, 0, 1, pointer_image())], kind=2, hot=(1, 0)),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    d = Path(a.out) / 'art'
    d.mkdir(parents=True, exist_ok=True)
    for name, data in build().items():
        (d / name).write_bytes(data)
        print(name, len(data), hashlib.sha256(data).hexdigest())


if __name__ == '__main__':
    main()
