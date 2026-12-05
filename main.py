#!/usr/bin/env python3
"""Today's News in One Image - Sunday 6 December 2026.

Writes one newspaper front page (PNG, 1024x1024, < 1 MiB) to
/output/entry.png summarising the world news of Sunday 6 December 2026.

Stdlib only: the PNG is encoded by hand (struct + zlib) and all type is
drawn with a 5x7 bitmap font defined below as data in this file.
No network, no randomness, no clock: the same run always writes the
same bytes.

Layout variants: MF_VARIANT=a (default), b or c. Output path:
MF_OUT, default /output/entry.png.
"""

import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font ----
# A 5x7 bitmap font, written by hand for this entry.  Each glyph is 7 rows
# of 5 cells; '#' is ink, '.' is blank.  All printable ASCII used on the
# page is covered, plus the pound sign and an em dash.
FONT = {
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    ',': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    '-': (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    '/': ("....#", "....#", "...#.", "...#.", "..#..", "..#..", ".#..."),
    '0': (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    'a': (".....", ".....", ".###.", "....#", ".####", "#...#", ".####"),
    'b': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    'c': (".....", ".....", ".###.", "#....", "#....", "#...#", ".###."),
    'd': ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    'e': (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    'f': ("..##.", ".#..#", ".#...", "####.", ".#...", ".#...", ".#..."),
    'g': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    'h': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'i': (".....", "..#..", ".....", ".##..", "..#..", "..#..", ".###."),
    'j': (".....", "...#.", ".....", "..##.", "...#.", "...#.", "...#."),
    'k': ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    'l': (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'm': (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    'n': (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'o': (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    'p': (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    'q': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    'r': (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    's': (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    't': (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    'u': (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    'v': (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'w': (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    'x': (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    'y': (".....", ".....", "#...#", "#...#", "#...#", ".####", "....#"),
    'z': (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    '&': (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    '%': ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    '+': (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    '=': (".....", ".....", ".###.", ".....", ".###.", ".....", "....."),
    '*': (".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "....."),
    '$': ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    '\u00a3': ("..##.", ".#..#", ".#...", "####.", ".#...", ".#...", "####."),
    '\u2014': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
}

# ------------------------------------------------------------- canvas -----
PAPER = (247, 242, 231)
INK = (26, 26, 26)
RED = (163, 30, 34)
GREY = (110, 105, 95)
LIGHT_GREY = (200, 194, 182)


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            self.px[base:base + (x1 - x0) * 3] = bytes(c) * (x1 - x0)

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def thick_line(self, x0, y0, x1, y1, c, t=2):
        for k in range(t):
            self.line(x0, y0 + k, x1, y1 + k, c)

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            half = int((r * r - (yy - cy) ** 2) ** 0.5) if abs(yy - cy) <= r else 0
            self.rect(cx - half, yy, half * 2 + 1, 1, c)

    def ring(self, cx, cy, r, c, t=2):
        for k in range(t):
            rr = r - k
            for yy in range(cy - rr, cy + rr + 1):
                half = int((rr * rr - (yy - cy) ** 2) ** 0.5) if abs(yy - cy) <= rr else 0
                self.set(cx - half, yy, c)
                self.set(cx + half, yy, c)

    def poly(self, pts, c):
        """Scanline fill of a simple polygon."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.rect(int(xs[k]), y, max(1, int(xs[k + 1]) - int(xs[k])), 1, c)


# -------------------------------------------------------------- text ------
def text_w(s, scale):
    return len(s) * 6 * scale


def draw_text(cv, x, y, s, scale, color, bold=False):
    """Draw text; y is the top. Returns the x just past the text."""
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[' '])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == '#':
                    px = cx + col * scale
                    py = y + row * scale
                    cv.rect(px, py, scale, scale, color)
                    if bold:
                        cv.rect(px + max(1, scale // 2), py, scale, scale, color)
        cx += 6 * scale
    return cx


def draw_centered(cv, cx, y, s, scale, color, bold=False):
    draw_text(cv, cx - text_w(s, scale) // 2, y, s, scale, color, bold)


def wrap(s, width, scale):
    """Greedy word wrap; returns a list of lines fitting width px."""
    max_chars = max(1, width // (6 * scale))
    lines = []
    for para in s.split('\n'):
        words = para.split(' ')
        cur = ''
        for wd in words:
            trial = wd if not cur else cur + ' ' + wd
            if len(trial) <= max_chars:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = wd
                while len(cur) > max_chars:
                    lines.append(cur[:max_chars])
                    cur = cur[max_chars:]
        if cur:
            lines.append(cur)
    return lines


def draw_para(cv, x, y, s, width, scale, color, leading=None, bold=False):
    """Draw a wrapped paragraph; returns the y just past the last line."""
    lh = leading if leading is not None else 7 * scale + 3
    for ln in wrap(s, width, scale):
        draw_text(cv, x, y, ln, scale, color, bold)
        y += lh
    return y

# -------------------------------------------------------------- png ------
def _chunk(kind, data):
    out = struct.pack('>I', len(data)) + kind + data
    out += struct.pack('>I', zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(path, cv):
    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    data = _chunk(b'IHDR', ihdr)
    data += _chunk(b'IDAT', zlib.compress(bytes(raw), 9))
    data += _chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + data)


# ------------------------------------------------------------ scenes ------
def scene_reko(cv, x, y, w, h):
    """Reko Diq mine camp: desert, mountains, headframe, helicopter."""
    sky = (216, 228, 233)
    sand = (214, 178, 120)
    sand2 = (198, 158, 100)
    rock = (150, 110, 80)
    rock2 = (122, 88, 62)
    dark = (58, 48, 40)
    cv.rect(x, y, w, h, sky)
    cv.circle(x + int(w * 0.82), y + int(h * 0.24), max(10, h // 7), (240, 214, 130))
    cv.poly([(x, y + h // 2), (x + int(w * 0.30), y + int(h * 0.24)),
             (x + int(w * 0.55), y + h // 2)], rock2)
    cv.poly([(x + int(w * 0.40), y + h // 2), (x + int(w * 0.68), y + int(h * 0.20)),
             (x + w, y + h // 2)], rock)
    cv.rect(x, y + h // 2, w, h - h // 2, sand)
    cv.rect(x, y + int(h * 0.62), w, 3, sand2)
    # mine headframe (A-frame tower)
    bx, by = x + int(w * 0.16), y + int(h * 0.52)
    cv.thick_line(bx, by + int(h * 0.42), bx + 16, by, dark, 4)
    cv.thick_line(bx + 34, by + int(h * 0.42), bx + 18, by, dark, 4)
    cv.rect(bx + 8, by - 8, 20, 10, dark)
    cv.line(bx + 4, by + int(h * 0.30), bx + 30, by + int(h * 0.30), dark)
    cv.line(bx + 8, by + int(h * 0.16), bx + 26, by + int(h * 0.16), dark)
    cv.rect(bx + 2, by + int(h * 0.42) - 6, 30, 6, dark)
    # camp buildings
    cv.rect(x + int(w * 0.52), y + int(h * 0.66), int(w * 0.20), int(h * 0.16), (232, 222, 200))
    cv.rect(x + int(w * 0.52), y + int(h * 0.66), int(w * 0.20), 4, dark)
    cv.rect(x + int(w * 0.76), y + int(h * 0.70), int(w * 0.16), int(h * 0.12), (210, 196, 168))
    cv.rect(x + int(w * 0.76), y + int(h * 0.70), int(w * 0.16), 4, dark)
    # helicopter, in the sky above the camp
    hx, hy = x + int(w * 0.52), y + int(h * 0.08)
    cv.rect(hx, hy, 44, 14, (70, 74, 78))
    cv.rect(hx + 40, hy + 4, 32, 6, (70, 74, 78))
    cv.rect(hx + 68, hy - 1, 7, 14, (70, 74, 78))
    cv.line(hx - 12, hy - 5, hx + 58, hy - 5, (40, 40, 40))
    cv.line(hx + 10, hy + 14, hx + 5, hy + 24, (40, 40, 40))
    cv.line(hx + 30, hy + 14, hx + 35, hy + 24, (40, 40, 40))
    cv.rect(hx + 8, hy + 3, 12, 8, (150, 190, 205))
    # dust puffs
    for dx, dy, r in ((0.30, 0.78, 5), (0.42, 0.84, 7), (0.62, 0.88, 5), (0.88, 0.80, 6)):
        cv.circle(x + int(w * dx), y + int(h * dy), r, (226, 200, 150))


def scene_thai(cv, x, y, w, h):
    """Bangkok royal procession: tiered golden roof, chariot wheel."""
    deep = (122, 20, 26)
    gold = (201, 162, 39)
    gold2 = (232, 196, 90)
    cream = (246, 236, 210)
    cv.rect(x, y, w, h, deep)
    cv.rect(x, y + int(h * 0.72), w, h - int(h * 0.72), (74, 12, 16))
    # tiered roof: stacked trapezoids with dark gaps between tiers
    cx = x + w // 2
    base = y + int(h * 0.66)
    tiers = ((0.88, 0.16), (0.64, 0.15), (0.42, 0.14))
    top = base
    for rw, rh in tiers:
        th = int(h * rh)
        tw = int(w * rw)
        yb = top
        yt = top - th
        cv.poly([(cx - tw // 2, yb), (cx - tw // 4, yt),
                 (cx + tw // 4, yt), (cx + tw // 2, yb)], gold)
        cv.rect(cx - tw // 2, yb - 3, tw, 4, gold2)
        top = yt - int(h * 0.05)
    # spire on the top tier
    cv.poly([(cx - 6, top + 4), (cx, top - int(h * 0.16)),
             (cx + 6, top + 4)], gold2)
    cv.circle(cx, top - int(h * 0.16), 4, gold2)
    # chariot wheel
    wx, wy = x + int(w * 0.15), y + int(h * 0.80)
    cv.ring(wx, wy, 15, gold2, 3)
    for a in range(0, 360, 45):
        import math
        r = 15
        cv.line(wx, wy, wx + int(r * math.cos(math.radians(a))),
                wy + int(r * math.sin(math.radians(a))), gold2)
    cv.circle(wx, wy, 3, gold2)
    # marching figures with spears
    for i in range(4):
        fx = x + int(w * (0.52 + 0.11 * i))
        fy = y + int(h * 0.82)
        cv.line(fx + 2, fy - 10, fx + 2, fy - 22, gold2)
        cv.circle(fx + 2, fy - 6, 3, cream)
        cv.rect(fx, fy - 2, 5, 14, cream)
    # gold dots
    for dx in (0.08, 0.30, 0.92, 0.70):
        cv.circle(x + int(w * dx), y + int(h * 0.14), 3, gold2)


def scene_manchester(cv, x, y, w, h):
    """Manchester Airport station: train in the station opening."""
    sky = (196, 208, 218)
    steel = (70, 95, 120)
    steel2 = (52, 72, 94)
    plat = (140, 134, 124)
    cv.rect(x, y, w, h, sky)
    # station building
    cv.rect(x, y + int(h * 0.30), w, int(h * 0.58), steel2)
    cv.rect(x, y + int(h * 0.30), w, 5, steel)
    # dark opening holding the train
    ox = x + int(w * 0.12)
    ow = int(w * 0.76)
    cv.rect(ox, y + int(h * 0.42), ow, int(h * 0.46), (24, 30, 38))
    # clock above the opening
    cv.circle(x + w // 2, y + int(h * 0.36), max(7, h // 10), (246, 242, 231))
    cv.ring(x + w // 2, y + int(h * 0.36), max(7, h // 10), INK, 2)
    cv.line(x + w // 2, y + int(h * 0.36), x + w // 2, y + int(h * 0.36) - 5, INK)
    cv.line(x + w // 2, y + int(h * 0.36), x + w // 2 + 4, y + int(h * 0.36), INK)
    # train front
    tx, ty = ox + 8, y + int(h * 0.54)
    tw, th = ow - 16, int(h * 0.32)
    cv.rect(tx, ty, tw, th, (232, 60, 60))
    cv.rect(tx, ty, tw, 4, (30, 30, 30))
    cv.rect(tx + 8, ty + 10, tw - 16, max(8, int(th * 0.36)), (30, 42, 56))
    cv.rect(tx + 10, ty + 10, 4, max(8, int(th * 0.36)), (180, 210, 225))
    cv.circle(tx + 12, ty + th - 9, 4, (255, 220, 120))
    cv.circle(tx + tw - 12, ty + th - 9, 4, (255, 220, 120))
    cv.rect(tx - 4, ty + th - 4, tw + 8, 3, (30, 30, 30))
    # platform + sign
    cv.rect(x, y + int(h * 0.88), w, h - int(h * 0.88), plat)
    cv.rect(x + int(w * 0.06), y + int(h * 0.08), int(w * 0.52), int(h * 0.13), (30, 30, 30))
    cv.rect(x + int(w * 0.06), y + int(h * 0.08), 4, int(h * 0.13), RED)


def scene_mitla(cv, x, y, w, h):
    """Mitla Festival of Light: night sky, string lights, tree, arch."""
    night = (30, 35, 66)
    wall = (64, 52, 84)
    cv.rect(x, y, w, h, night)
    # stars
    for sx, sy in ((0.08, 0.12), (0.22, 0.06), (0.38, 0.16), (0.55, 0.08),
                   (0.70, 0.14), (0.85, 0.07), (0.93, 0.20), (0.48, 0.22)):
        cv.circle(x + int(w * sx), y + int(h * sy), 2, (240, 236, 210))
    cv.circle(x + int(w * 0.82), y + int(h * 0.16), 9, (244, 230, 170))
    # string lights (two swags)
    cols = [(255, 190, 80), (255, 90, 90), (120, 220, 140), (120, 180, 255)]
    for sw in range(2):
        y0 = y + int(h * (0.30 + 0.16 * sw))
        sag = int(h * 0.10)
        n = 9
        prev = None
        for i in range(n + 1):
            t = i / n
            px = x + int(w * (0.04 + 0.92 * t))
            py = y0 + int(sag * 4 * t * (1 - t))
            if prev is not None:
                cv.line(prev[0], prev[1], px, py, (150, 150, 170))
            prev = (px, py)
            cv.circle(px, py + 3, 3, cols[i % 4])
    # church arch silhouette
    ax, ay = x + int(w * 0.62), y + int(h * 0.52)
    cv.rect(ax, ay, int(w * 0.30), int(h * 0.40), wall)
    cv.poly([(ax, ay), (ax + int(w * 0.15), ay - int(h * 0.12)),
             (ax + int(w * 0.30), ay)], wall)
    cv.circle(ax + int(w * 0.15), ay + int(h * 0.10), 8, (255, 190, 80))
    # christmas tree
    tx = x + int(w * 0.18)
    ty = y + int(h * 0.58)
    cv.poly([(tx - 26, ty + 44), (tx, ty), (tx + 26, ty + 44)], (28, 110, 60))
    cv.poly([(tx - 20, ty + 26), (tx, ty - 8), (tx + 20, ty + 26)], (36, 134, 74))
    cv.rect(tx - 3, ty + 44, 6, 10, (90, 60, 30))
    for ox, oy, oc in ((-12, 34, (255, 90, 90)), (10, 30, (255, 190, 80)),
                       (0, 14, (120, 180, 255)), (-6, 44, (255, 220, 120))):
        cv.circle(tx + ox, ty + oy, 3, oc)
    cv.circle(tx, ty - 12, 4, (255, 220, 120))
    cv.rect(x, y + int(h * 0.92), w, h - int(h * 0.92), (20, 24, 48))


SCENES = {
    'reko': scene_reko,
    'thai': scene_thai,
    'manchester': scene_manchester,
    'mitla': scene_mitla,
}

# ------------------------------------------------------------ stories -----
DATE = "6 December 2026"

LEAD = {
    'kicker': "PAKISTAN - HOSTAGE CRISIS",
    'headline': "STANDOFF AT REKO DIQ MINE ENTERS SECOND DAY",
    'deck': "Gunmen still hold about two dozen miners at the copper and gold "
            "camp in Balochistan. More than 950 people have been brought to "
            "safety; five were killed.",
    'body': "Gunmen stormed the camp before dawn on Saturday, killing four "
            "civilians and a security guard. Two Australians and two South "
            "Africans are among the hostages still held. Troops cleared most "
            "of the camp and pressed the rescue on Sunday. The Balochistan "
            "Liberation Front claimed the attack.",
    'source': "Sources: AP, AAP, The Times",
    'scene': 'reko',
}

CARDS = [
    {
        'kicker': "THAILAND - ROYAL CEREMONY",
        'headline': "PALACE SHUT FOR ROYAL REHEARSAL",
        'body': "The Grand Palace shut today for a rehearsal of the "
                "processions for Queen Sirikit's royal cremation, on "
                "16 December. 16 roads shut.",
        'source': "The Nation",
        'scene': 'thai',
    },
    {
        'kicker': "BRITAIN - TRAVEL",
        'headline': "STATION SHUT FOR 29 HOURS",
        'body': "Manchester Airport station shut today as Network Rail starts "
                "a 115 million pound upgrade. No trains call for 29 hours; "
                "services resume on Monday 7 December.",
        'source': "National Rail",
        'scene': 'manchester',
    },
    {
        'kicker': "MEXICO - CHRISTMAS",
        'headline': "FESTIVAL OF LIGHT OPENS IN MITLA",
        'body': "Mitla in Oaxaca switches on its Festival of Light, Culture "
                "and Tradition today, with illuminated walks, live shows, an "
                "ice rink and train rides until 6 January.",
        'source': "Heraldo de Mexico",
        'scene': 'mitla',
    },
]

SPORT = ("SPORT TODAY  -  Tottenham host Arsenal in the North London derby, "
         "16.30 GMT; UK Snooker final today. Sources: TNT Sports, BBC  -  "
         "6 December 2026")

# ------------------------------------------------------------ layout ------
M = 28
CW = W - 2 * M  # 968 content width


def masthead(cv):
    draw_centered(cv, W // 2, 22, "THE SUNDAY EDITION", 7, INK, bold=True)
    draw_centered(cv, W // 2, 82, "SUNDAY, 6 DECEMBER 2026  -  WORLD NEWS IN ONE PAGE",
                  2, GREY)
    cv.hline(M, 112, CW, INK)
    cv.hline(M, 116, CW, INK)


def footer(cv):
    cv.hline(M, 986, CW, LIGHT_GREY)
    draw_centered(cv, W // 2, 993, "Every story names its source and the date: 6 December 2026.",
                  2, GREY)


def sport_strip(cv, y, h=58):
    cv.rect(M, y, CW, h, INK)
    lines = wrap(SPORT, CW - 32, 2)
    yy = y + 8
    for ln in lines[:2]:
        draw_text(cv, M + 16, yy, ln, 2, PAPER)
        yy += 20


def lead_block(cv, y, h, text_w_px):
    """Lead: kicker, headline, deck, body left, scene right."""
    k = LEAD['kicker']
    draw_text(cv, M, y, k, 2, RED, bold=True)
    y += 30
    hl = wrap(LEAD['headline'], text_w_px, 5)
    for ln in hl:
        draw_text(cv, M, y, ln, 5, INK, bold=True)
        y += 43
    y += 4
    y = draw_para(cv, M, y, LEAD['deck'], text_w_px, 3, INK, leading=25)
    return y


def story_card(cv, x, y, w, card, scene_h=96):
    SCENES[card['scene']](cv, x, y, w, scene_h)
    yy = y + scene_h + 10
    draw_text(cv, x, yy, card['kicker'], 2, RED, bold=True)
    yy += 26
    for ln in wrap(card['headline'], w, 3):
        draw_text(cv, x, yy, ln, 3, INK, bold=True)
        yy += 24
    yy += 2
    yy = draw_para(cv, x, yy, card['body'], w, 2, INK, leading=18)
    yy += 6
    draw_text(cv, x, yy, "Source: " + card['source'], 2, GREY)
    yy += 18
    draw_text(cv, x, yy, DATE, 2, GREY)
    return yy + 20


def render_a(cv):
    masthead(cv)
    # Lead across the full width, scene at the right of the body.
    y = 132
    y = lead_block(cv, y, 0, CW)
    y += 8
    body_top = y
    SCENES[LEAD['scene']](cv, M + 600, body_top, CW - 600, 208)
    y = draw_para(cv, M, body_top, LEAD['body'], 572, 2, INK, leading=18)
    y += 10
    draw_text(cv, M, y, LEAD['source'] + "  -  " + DATE, 2, GREY)
    y = body_top + 208 + 14
    cv.hline(M, y, CW, INK)
    y += 16
    # Three cards in a row.
    cw = (CW - 2 * 16) // 3
    for i, card in enumerate(CARDS):
        story_card(cv, M + i * (cw + 16), y, cw, card)
    sport_strip(cv, 922, 58)
    footer(cv)


def render_b(cv):
    """Lead is Thailand (royal visual); Reko Diq becomes the right column."""
    masthead(cv)
    y = 132
    thai = CARDS[0]
    draw_text(cv, M, y, thai['kicker'], 2, RED, bold=True)
    y += 30
    for ln in wrap(thai['headline'], 560, 5):
        draw_text(cv, M, y, ln, 5, INK, bold=True)
        y += 43
    y += 4
    y = draw_para(cv, M, y,
                  "The Grand Palace and Wat Phra Kaew closed today for a "
                  "full-scale rehearsal of the processions for Queen "
                  "Sirikit's royal cremation. Troops march from 6.30am; 16 "
                  "roads shut. The cremation is on 16 December.",
                  560, 3, INK, leading=25)
    y += 8
    draw_text(cv, M, y, "Source: " + thai['source'] + "  -  " + DATE, 2, GREY)
    SCENES['thai'](cv, M + 600, 132, CW - 600, 300)
    # Right column: the Reko Diq lead, smaller.
    rx = M + 600
    ry = 448
    draw_text(cv, rx, ry, LEAD['kicker'], 2, RED, bold=True)
    ry += 26
    for ln in wrap("STANDOFF AT REKO DIQ MINE", CW - 600, 3):
        draw_text(cv, rx, ry, ln, 3, INK, bold=True)
        ry += 24
    ry += 2
    ry = draw_para(cv, rx, ry, LEAD['deck'] + " " + LEAD['body'],
                   CW - 600, 2, INK, leading=18)
    ry += 6
    draw_text(cv, rx, ry, LEAD['source'] + "  -  " + DATE, 2, GREY)
    y = 612
    cv.hline(M, y, CW, INK)
    y += 16
    cw = (CW - 2 * 16) // 3
    rest = [CARDS[1], CARDS[2]]
    for i, card in enumerate(rest):
        story_card(cv, M + i * (cw + 16), y, cw, card)
    # Third slot: a sport card instead of a scene card.
    sx = M + 2 * (cw + 16)
    draw_text(cv, sx, y, "SPORT TODAY", 2, RED, bold=True)
    yy = y + 26
    for ln in wrap("TOTTENHAM HOST ARSENAL IN DERBY", cw, 3):
        draw_text(cv, sx, yy, ln, 3, INK, bold=True)
        yy += 24
    yy += 2
    yy = draw_para(cv, sx, yy,
                   "Arsenal, top of the Premier League, visit Tottenham at "
                   "16.30 GMT. Newcastle host Sunderland and Everton play "
                   "Fulham at 2pm; the UK Snooker Championship final is "
                   "played today.",
                   cw, 2, INK, leading=18)
    yy += 6
    draw_text(cv, sx, yy, "Sources: TNT Sports, BBC", 2, GREY)
    yy += 18
    draw_text(cv, sx, yy, DATE, 2, GREY)
    sport_strip(cv, 916, 58)
    footer(cv)


def render_c(cv):
    """Lead with a wide panorama scene under the headline; 2x2 grid below."""
    masthead(cv)
    y = 132
    draw_text(cv, M, y, LEAD['kicker'], 2, RED, bold=True)
    y += 30
    for ln in wrap(LEAD['headline'], CW, 5):
        draw_text(cv, M, y, ln, 5, INK, bold=True)
        y += 43
    y += 2
    SCENES['reko'](cv, M, y, CW, 150)
    y += 162
    y = draw_para(cv, M, y, LEAD['deck'] + " " + LEAD['body'], CW, 2, INK,
                  leading=18)
    y += 8
    draw_text(cv, M, y, LEAD['source'] + "  -  " + DATE, 2, GREY)
    y += 30
    cv.hline(M, y, CW, INK)
    y += 14
    cw = (CW - 16) // 2
    ch = 150
    for i, card in enumerate(CARDS):
        x = M + (i % 2) * (cw + 16)
        yy = y + (i // 2) * (ch + 14)
        SCENES[card['scene']](cv, x, yy, 150, 104)
        tx = x + 164
        tw = cw - 164
        draw_text(cv, tx, yy, card['kicker'], 2, RED, bold=True)
        yy2 = yy + 26
        for ln in wrap(card['headline'], tw, 3):
            draw_text(cv, tx, yy2, ln, 3, INK, bold=True)
            yy2 += 24
        yy2 += 2
        yy2 = draw_para(cv, tx, yy2, card['body'], tw, 2, INK, leading=18)
        yy2 += 6
        draw_text(cv, tx, yy2, "Source: " + card['source'], 2, GREY)
        yy2 += 18
        draw_text(cv, tx, yy2, DATE, 2, GREY)
    sport_strip(cv, 916, 58)
    footer(cv)


RENDERERS = {'a': render_a, 'b': render_b, 'c': render_c}


def main():
    variant = os.environ.get('MF_VARIANT', 'a').lower()
    if variant not in RENDERERS:
        variant = 'a'
    out = os.environ.get('MF_OUT', '/output/entry.png')
    cv = Canvas(W, H, PAPER)
    RENDERERS[variant](cv)
    parent = os.path.dirname(out)
    if parent:
        os.makedirs(parent, exist_ok=True)
    write_png(out, cv)
    import hashlib
    data = open(out, 'rb').read()
    print("variant:", variant)
    print("path:", out)
    print("size:", len(data), "bytes")
    print("dimensions:", W, "x", H)
    print("sha256:", hashlib.sha256(data).hexdigest())


if __name__ == '__main__':
    main()
