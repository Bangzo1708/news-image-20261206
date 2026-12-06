#!/usr/bin/env python3
"""news-image-20261206: sums up Sunday 6 December 2026 world news in one image.

Hand-drawn with Python 3.13 standard library only. No network, no randomness,
no clock: the same bytes come out of every run. Writes one PNG to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

Design: a newspaper front page. Masthead names the day, one lead story with a
drawn scene, five more stories in a grid, each with its own small drawn scene
and a headline a viewer can read from the image alone.

Stories (all first reported on 6 December 2026):
  1. Firing squad executes Fort Hood gunman Nidal Hasan (Texas, USA)
  2. Tunnel fire in Fujian, China kills 26
  3. Gunmen kill 8 at a Barrick gold mine in Balochistan, Pakistan
  4. US F-16 down near the Strait of Hormuz, pilot rescued
  5. Trump names UN envoy Mike Waltz White House press secretary
  6. Wake Forest stuns Miami 34-31 in the final ACC title game
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 234)
INK = (20, 24, 34)
NAVY = (20, 33, 61)
GOLD = (201, 162, 39)
RED = (178, 34, 34)
BLUE = (38, 84, 138)
SKY = (168, 205, 232)
CREAM = (255, 251, 240)
GREY = (120, 120, 112)
DARKGREY = (70, 70, 66)
ORANGE = (224, 122, 40)
GREEN = (46, 125, 50)
FIELD = (58, 140, 66)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 cells, '#' = on, '.' = off. Hand-written here.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".....", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", "..#..", ".....", ".....", ".....", "....."),
    "(": ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ")": ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    "/": ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "%": ("##..#", "##.#.", "..#..", ".#...", "#..##", "#..##", "....."),
}

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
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

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def ring(self, cx, cy, r, c, t=2):
        for yy in range(cy - r - t, cy + r + t + 1):
            for xx in range(cx - r - t, cx + r + t + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if (r - t) ** 2 <= d <= (r + t) ** 2:
                    self.set(xx, yy, c)

    def tri(self, x0, y0, x1, y1, x2, y2, c):
        # filled triangle via scanline interpolation
        pts = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts
        def edge(xa, ya, xb, yb, y):
            if yb == ya:
                return xa
            return xa + (xb - xa) * (y - ya) / (yb - ya)
        for y in range(ay, cy + 1):
            if y < by:
                xa = edge(ax, ay, bx, by, y)
                xb = edge(ax, ay, cx, cy, y)
            else:
                xa = edge(bx, by, cx, cy, y)
                xb = edge(ax, ay, cx, cy, y)
            for x in range(int(min(xa, xb)), int(max(xa, xb)) + 1):
                self.set(x, y, c)

    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s.upper():
            g = FONT.get(ch, FONT[" "])
            for r, row in enumerate(g):
                for col, cell in enumerate(row):
                    if cell == "#":
                        self.rect(cx + col * scale, y + r * scale, scale, scale, c)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale

    def center(self, cx, y, s, scale, c):
        self.text(cx - self.text_w(s, scale) // 2, y, s, scale, c)

    def wrap(self, x, y, s, scale, c, max_w, leading=10):
        words = s.split()
        line, cy = "", y
        for w in words:
            trial = (line + " " + w).strip()
            if self.text_w(trial, scale) <= max_w or not line:
                line = trial
            else:
                self.text(x, cy, line, scale, c)
                cy += 7 * scale + leading
                line = w
        if line:
            self.text(x, cy, line, scale, c)
        return cy + 7 * scale

# ---------------------------------------------------------------- PNG encode
def png_bytes(cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))

# ---------------------------------------------------------------- story scenes
# Each scene draws inside the box (x, y, w, h). Simple flat shapes, no text.

def scene_flag(cv, x, y, w, h):
    """Fort Hood: US flag at half-mast over the base, grey dawn sky."""
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + w - 26, y + 22, 15, (250, 214, 130))
    cv.rect(x, y + h - 26, w, 26, (90, 96, 84))          # ground
    cv.rect(x + 14, y + h - 52, w // 3, 26, DARKGREY)     # base building
    cv.rect(x + 14, y + h - 58, w // 3, 6, INK)
    cv.rect(x + w // 2, y + h - 62, w // 4, 36, (120, 118, 110))
    pole_x = x + w - 34
    cv.rect(pole_x, y + 12, 4, h - 38, INK)               # flagpole
    fx, fy = pole_x - 62, y + 22                           # flag, half-mast
    cv.rect(fx, fy, 58, 34, WHITE)
    for i in range(7):
        cv.rect(fx, fy + i * 5, 58, 2, RED if i % 2 == 0 else WHITE)
    cv.rect(fx, fy, 24, 18, NAVY)
    for r in range(3):
        for c in range(4):
            cv.set(fx + 3 + c * 6, fy + 3 + r * 6, WHITE)
    cv.rect(pole_x - 2, y + 10, 8, 4, GOLD)               # finial

def scene_tunnel(cv, x, y, w, h):
    """Fujian tunnel fire: dark mouth, orange glow, road with a truck."""
    cv.rect(x, y, w, h, (44, 44, 52))
    cv.rect(x, y, w, h // 3, (60, 62, 70))
    # tunnel mouth, kept strictly inside the scene box
    mx, my, mw, mh = x + w // 6, y + h // 4, w * 2 // 3, h * 3 // 4
    cv.rect(mx, my, mw, mh, BLACK)
    # small arch cap on top of the mouth
    cx = mx + mw // 2
    cv.circle(cx, my, mw // 6, BLACK)
    cv.rect(mx, my, mw, mw // 6, BLACK)
    # fire glow deep inside the mouth
    fy = my + mh - 26
    cv.circle(cx, fy, 20, ORANGE)
    cv.circle(cx, fy, 12, (255, 190, 60))
    cv.circle(cx, fy, 6, (255, 240, 160))
    cv.tri(cx - 8, fy - 12, cx + 8, fy - 12, cx, fy - 34, ORANGE)
    cv.tri(cx - 4, fy - 10, cx + 4, fy - 10, cx, fy - 24, (255, 190, 60))
    # smoke puffs inside the top of the mouth
    cv.circle(cx - 30, my + 14, 8, GREY)
    cv.circle(cx + 28, my + 10, 9, GREY)
    cv.circle(cx + 8, my + 6, 7, (150, 150, 145))
    # road + truck
    cv.rect(x, y + h - 12, w, 12, (70, 70, 74))
    cv.rect(x + 12, y + h - 26, 34, 14, RED)
    cv.rect(x + 46, y + h - 22, 12, 10, BLUE)
    cv.circle(x + 20, y + h - 12, 4, BLACK)
    cv.circle(x + 38, y + h - 12, 4, BLACK)
    cv.circle(x + 52, y + h - 12, 4, BLACK)

def scene_mine(cv, x, y, w, h):
    """Balochistan gold mine: mountains, mine entrance, warning sign."""
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + w - 24, y + 20, 13, (250, 214, 130))
    cv.tri(x, y + h, x + w // 3, y + 18, x + w * 2 // 3, y + h, (120, 110, 96))
    cv.tri(x + w // 3, y + h, x + w * 2 // 3, y + 8, x + w, y + h, (96, 88, 76))
    cv.tri(x + w * 2 // 3 - 14, y + 30, x + w * 2 // 3 + 14, y + 30,
           x + w * 2 // 3, y + 8, WHITE)
    cv.rect(x, y + h - 24, w, 24, (150, 128, 92))         # rocky ground
    # mine entrance
    ex, ey = x + w // 2 - 22, y + h - 52
    cv.rect(ex, ey, 44, 28, (60, 52, 44))
    cv.circle(ex + 22, ey, 22, (60, 52, 44))
    cv.rect(ex, ey + 12, 44, 16, BLACK)
    cv.circle(ex + 22, ey + 12, 12, BLACK)
    cv.rect(ex + 22, ey + 12, 22, 16, BLACK)
    # gold nuggets
    cv.circle(ex - 26, ey + 22, 5, GOLD)
    cv.circle(ex - 16, ey + 24, 4, GOLD)
    cv.circle(ex + 52, ey + 22, 5, GOLD)
    # warning triangle
    tx, ty = x + w - 34, y + h - 46
    cv.tri(tx, ty + 26, tx + 13, ty, tx + 26, ty + 26, GOLD)
    cv.tri(tx + 4, ty + 22, tx + 13, ty + 7, tx + 22, ty + 22, BLACK)
    cv.rect(tx + 12, ty + 11, 3, 8, GOLD)
    cv.rect(tx + 12, ty + 21, 3, 3, GOLD)

def scene_jet(cv, x, y, w, h):
    """F-16 down near Hormuz: jet over waves, parachute, rescue boat."""
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + 24, y + 20, 14, (250, 214, 130))
    for i in range(3):
        cv.circle(x + 30 + i * 34, y + 26, 8, WHITE)
    # sea
    cv.rect(x, y + h * 2 // 3, w, h // 3, BLUE)
    for i in range(4):
        cv.rect(x + 6 + i * 30, y + h * 2 // 3 + 8 + (i % 2) * 8, 22, 3, WHITE)
    # jet diving, nose down-right
    jx, jy = x + w // 2, y + h // 3
    cv.tri(jx - 34, jy + 6, jx + 30, jy - 12, jx + 6, jy + 14, (90, 96, 104))
    cv.tri(jx - 10, jy - 2, jx + 8, jy - 26, jx + 16, jy + 2, (70, 76, 84))
    cv.tri(jx - 22, jy + 12, jx - 4, jy + 30, jx + 2, jy + 10, (70, 76, 84))
    cv.rect(jx + 24, jy - 10, 8, 5, ORANGE)              # afterburner flame
    # parachute + pilot
    px, py = x + w - 34, y + 18
    cv.circle(px, py, 14, RED)
    cv.rect(px - 14, py, 28, 3, RED)
    cv.line(px - 12, py + 2, px - 3, py + 24, INK)
    cv.line(px + 12, py + 2, px + 3, py + 24, INK)
    cv.circle(px, py + 28, 4, INK)
    # rescue boat
    bx, by = x + 14, y + h - 26
    cv.tri(bx, by, bx + 40, by, bx + 32, by + 10, ORANGE)
    cv.rect(bx + 8, by - 8, 16, 8, WHITE)
    cv.rect(bx + 14, by - 16, 3, 8, INK)

def scene_podium(cv, x, y, w, h):
    """White House podium: columns, seal, microphones."""
    cv.rect(x, y, w, h, NAVY)
    cv.rect(x, y, w, 10, GOLD)
    # columns
    for cx in (x + 12, x + w - 26):
        cv.rect(cx, y + 16, 14, h - 40, CREAM)
        cv.rect(cx - 3, y + 14, 20, 5, CREAM)
        cv.rect(cx - 3, y + h - 28, 20, 5, CREAM)
    # podium
    px, py, pw, ph = x + w // 2 - 30, y + h - 52, 60, 34
    cv.rect(px, py, pw, ph, (90, 60, 40))
    cv.rect(px - 4, py - 6, pw + 8, 8, (110, 76, 48))
    cv.circle(px + pw // 2, py + 16, 10, GOLD)
    cv.circle(px + pw // 2, py + 16, 6, NAVY)
    # speaker silhouette
    cv.circle(px + pw // 2, py - 22, 9, INK)
    cv.rect(px + pw // 2 - 12, py - 14, 24, 16, INK)
    # microphones
    cv.line(px + 8, py - 4, px + 16, py - 18, INK)
    cv.line(px + pw - 8, py - 4, px + pw - 16, py - 18, INK)
    cv.circle(px + 16, py - 20, 3, BLACK)
    cv.circle(px + pw - 16, py - 20, 3, BLACK)
    # stars above
    for sx in (x + w // 2 - 40, x + w // 2, x + w // 2 + 40):
        cv.set(sx, y + 26, GOLD)
        cv.rect(sx - 1, y + 25, 3, 3, GOLD)

def scene_football(cv, x, y, w, h):
    """ACC title game: green field, yard lines, ball, goalposts."""
    cv.rect(x, y, w, h, FIELD)
    for i in range(5):
        cv.rect(x, y + i * (h // 5), w, h // 10, (52, 128, 58))
    for i in range(1, 5):
        cv.vline(x + i * (w // 5), y, h, WHITE)
    # goalposts
    cv.rect(x + 6, y + 8, 3, 22, (255, 220, 60))
    cv.rect(x + w - 9, y + 8, 3, 22, (255, 220, 60))
    cv.hline(x + 6, y + 8, w - 12, (255, 220, 60))
    # football
    bx, by = x + w // 2, y + h // 2
    cv.circle(bx, by, 16, (150, 90, 40))
    cv.rect(bx - 16, by - 8, 32, 16, (150, 90, 40))
    cv.circle(bx, by, 12, (165, 100, 48))
    cv.hline(bx - 8, by, 16, WHITE)
    for i in range(-2, 3):
        cv.vline(bx + i * 3, by - 3, 6, WHITE)
    # scoreboard
    cv.rect(x + w // 2 - 34, y + 6, 68, 16, INK)
    cv.text(x + w // 2 - 30, y + 9, "34-31", 1, GOLD)
    # players: two simple figures
    for px, col in ((x + 22, WHITE), (x + w - 30, RED)):
        cv.circle(px, y + h - 34, 6, col)
        cv.rect(px - 4, y + h - 28, 8, 16, col)

# ---------------------------------------------------------------- story data
# (headline, summary, scene function)
STORIES = [
    ("FIRING SQUAD EXECUTES FORT HOOD GUNMAN",
     "Ex-Army Maj. Nidal Hasan put to death in Texas for the 2009 massacre of 13 people.",
     scene_flag),
    ("TUNNEL FIRE IN CHINA KILLS 26",
     "A truck blaze traps drivers in the Jikeng tunnel in Fujian on the expressway.",
     scene_tunnel),
    ("GUNMEN KILL 8 AT PAKISTAN GOLD MINE",
     "Attackers storm a Barrick mine camp in Balochistan; Australians and South Africans among the dead.",
     scene_mine),
    ("US F-16 DOWN NEAR STRAIT OF HORMUZ",
     "Jet crashes in tense Gulf waters; the pilot is rescued as US-Iran strains rise.",
     scene_jet),
    ("TRUMP NAMES WALTZ PRESS SECRETARY",
     "UN envoy Mike Waltz takes the White House podium from 1 January 2027.",
     scene_podium),
    ("WAKE FOREST STUNS MIAMI 34-31",
     "Demon Deacons win the last ACC title game ever; Miami falls short again.",
     scene_football),
]

def masthead(cv, y=0, h=118):
    cv.rect(0, y, W, h, NAVY)
    cv.rect(0, y + h - 6, W, 6, GOLD)
    cv.center(W // 2, y + 14, "THE WORLD IN ONE DAY", 5, WHITE)
    cv.center(W // 2, y + 62, "SUNDAY 6 DECEMBER 2026", 4, GOLD)
    cv.center(W // 2, y + 94, "SIX STORIES THAT DEFINED THE DAY", 2, (200, 210, 225))

def footer(cv, y):
    cv.rect(0, y, W, H - y, NAVY)
    cv.center(W // 2, y + 12,
              "FROM TEXAS TO FUJIAN, BALOCHISTAN TO THE STRAIT OF HORMUZ",
              2, (200, 210, 225))
    cv.center(W // 2, y + 34, "SUNDAY 6 DECEMBER 2026", 2, GOLD)

def story_card(cv, x, y, w, h, story, head_scale=2, sum_scale=1):
    head, summ, scene = story
    cv.rect(x, y, w, h, CREAM)
    cv.rect(x, y, w, 3, RED)
    sh = h // 2 - 8
    scene(cv, x + 8, y + 10, w - 16, sh)
    ty = y + 10 + sh + 12
    cv.wrap(x + 10, ty, head, head_scale, INK, w - 20, leading=4)
    nlines = max(1, (len(head) * 6 * head_scale) // (w - 20) + 1)
    sy = ty + nlines * (7 * head_scale + 4) + 2
    cv.wrap(x + 10, sy, summ, sum_scale, DARKGREY, w - 20, leading=6)

# ---------------------------------------------------------------- variants
def variant_frontpage(cv):
    """V1: newspaper front page. Lead story big, five more in a grid."""
    masthead(cv)
    lead = STORIES[0]
    # lead block: left, wide
    lx, ly, lw, lh = 24, 140, 620, 330
    cv.rect(lx, ly, lw, lh, CREAM)
    cv.rect(lx, ly, lw, 4, RED)
    scene_flag(cv, lx + 12, ly + 12, lw - 24, 168)
    cv.wrap(lx + 14, ly + 196, lead[0], 3, INK, lw - 28, leading=6)
    cv.wrap(lx + 14, ly + 196 + 2 * (7 * 3 + 6) + 4, lead[1], 2, DARKGREY,
            lw - 28, leading=6)
    # right column: stories 2 and 3
    rx, rw = 668, 332
    story_card(cv, rx, 140, rw, 160, STORIES[1], head_scale=2, sum_scale=1)
    story_card(cv, rx, 310, rw, 160, STORIES[2], head_scale=2, sum_scale=1)
    # bottom row: stories 4, 5, 6
    bw, gap = 312, 20
    for i, s in enumerate(STORIES[3:]):
        story_card(cv, 24 + i * (bw + gap), 494, bw, 330, s,
                   head_scale=2, sum_scale=1)
    footer(cv, 852)

def variant_globe(cv):
    """V2: big globe on top, six story cards in two rows below."""
    masthead(cv)
    # globe
    gx, gy, gr = W // 2, 300, 128
    cv.circle(gx, gy, gr, BLUE)
    cv.circle(gx, gy, gr, SKY)
    cv.ring(gx, gy, gr, NAVY, 3)
    # continents (blobs)
    cv.circle(gx - 52, gy - 30, 34, GREEN)
    cv.circle(gx - 20, gy - 44, 22, GREEN)
    cv.circle(gx + 44, gy + 10, 30, GREEN)
    cv.circle(gx + 66, gy - 34, 18, GREEN)
    cv.circle(gx - 60, gy + 52, 20, GREEN)
    cv.circle(gx + 8, gy + 56, 16, GREEN)
    cv.rect(gx - 90, gy - 84, 180, 8, WHITE)      # ice cap hint
    cv.center(W // 2, gy + gr + 22, "ONE DAY, ONE PLANET", 3, NAVY)
    cv.center(W // 2, gy + gr + 52, "SUNDAY 6 DECEMBER 2026", 2, RED)
    # six cards, 3 x 2
    cw, ch, gap = 312, 218, 20
    for i, s in enumerate(STORIES):
        cx = 24 + (i % 3) * (cw + gap)
        cy = 520 + (i // 3) * (ch + 14)
        story_card(cv, cx, cy, cw, ch, s, head_scale=2, sum_scale=1)
    footer(cv, 972)

def variant_panels(cv):
    """V3: six equal panels, 2 rows x 3 columns, masthead on top."""
    masthead(cv)
    cw, ch, gap = 312, 330, 20
    for i, s in enumerate(STORIES):
        cx = 24 + (i % 3) * (cw + gap)
        cy = 140 + (i // 3) * (ch + 14)
        story_card(cv, cx, cy, cw, ch, s, head_scale=2, sum_scale=1)
    footer(cv, 852)

VARIANTS = {1: variant_frontpage, 2: variant_globe, 3: variant_panels}

# ---------------------------------------------------------------- main
def main():
    variant = int(os.environ.get("NEWS_VARIANT", "3"))
    fn = VARIANTS.get(variant, variant_frontpage)
    cv = Canvas(W, H, PAPER)
    fn(cv)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png_bytes(cv))

if __name__ == "__main__":
    main()
