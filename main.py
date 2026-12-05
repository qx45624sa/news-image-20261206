#!/usr/bin/env python3
"""The world in one day: Sunday 6 December 2026, drawn as one image.

Reads data.json (23 real, sourced stories from 6 Dec 2026) from the
same directory and renders a 1024x1024 PNG to output/entry.png
(or $MAKEFUN_OUTPUT_DIR / $OUTPUT_PATH, else ./output/entry.png).

Deterministic, offline, STANDARD LIBRARY ONLY. The PNG writer
(zlib + struct CRCs), the 5x7 bitmap typeface (stored as hex rows)
and the hand-drawn world map are all implemented in this file.
No Pillow, no downloaded fonts, no network, no clock, no
randomness -- two runs write byte-identical files.

Run:  python3 main.py
"""

import json
import math
import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ------------------------------------------------------------------ colours
PAPER = (250, 246, 238)     # warm paper background
INK = (24, 31, 43)          # near-black text
NAVY = (15, 35, 61)         # header band
NAVY2 = (38, 64, 96)        # header sub-strip
SEA = (190, 216, 232)       # map ocean
SHORE = (233, 214, 163)     # map land fill
COAST = (150, 122, 66)      # map land outline
GRAT = (165, 196, 214)      # map graticule
MARK = (178, 34, 22)        # story markers
WHITE = (255, 255, 255)
GREY = (96, 104, 116)
DIVIDER = (196, 188, 172)
GOLD = (255, 214, 130)
LEADBAR = (178, 34, 22)

SECTIONS = [
    ("WAR & SECURITY", (178, 34, 22)),
    ("POLITICS & DIPLOMACY", (29, 78, 137)),
    ("ECONOMY & TECHNOLOGY", (30, 122, 52)),
    ("CLIMATE & SCIENCE", (14, 124, 123)),
    ("SPORT, CULTURE & SOCIETY", (122, 74, 18)),
]

# ------------------------------------------------------------------- glyphs
# 5x7 bitmap typeface, each glyph as 7 rows of 5 bits stored as ints.
# Bit 4 is the leftmost pixel of the row.
GLYPHS = {
    "A": [0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11],
    "B": [0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E],
    "C": [0x0E, 0x11, 0x10, 0x10, 0x10, 0x10, 0x0E],
    "D": [0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E],
    "E": [0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F],
    "F": [0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10],
    "G": [0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F],
    "H": [0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11],
    "I": [0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E],
    "J": [0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C],
    "K": [0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11],
    "L": [0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F],
    "M": [0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11],
    "N": [0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11],
    "O": [0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E],
    "P": [0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10],
    "Q": [0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D],
    "R": [0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11],
    "S": [0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E],
    "T": [0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04],
    "U": [0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E],
    "V": [0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04],
    "W": [0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11],
    "X": [0x11, 0x0A, 0x04, 0x04, 0x04, 0x0A, 0x11],
    "Y": [0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04],
    "Z": [0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F],
    "0": [0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E],
    "1": [0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E],
    "2": [0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F],
    "3": [0x1E, 0x01, 0x01, 0x0E, 0x01, 0x01, 0x1E],
    "4": [0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02],
    "5": [0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E],
    "6": [0x0E, 0x10, 0x10, 0x1E, 0x11, 0x11, 0x0E],
    "7": [0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08],
    "8": [0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E],
    "9": [0x0E, 0x11, 0x11, 0x0F, 0x01, 0x01, 0x0E],
    " ": [0, 0, 0, 0, 0, 0, 0],
    ".": [0, 0, 0, 0, 0, 0x06, 0x06],
    ",": [0, 0, 0, 0, 0x06, 0x06, 0x04],
    ":": [0, 0x06, 0x06, 0, 0x06, 0x06, 0],
    ";": [0, 0x06, 0x06, 0, 0x06, 0x06, 0x04],
    "!": [0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04],
    "?": [0x0E, 0x11, 0x01, 0x02, 0x04, 0, 0x04],
    "'": [0x04, 0x04, 0x08, 0, 0, 0, 0],
    "-": [0, 0, 0, 0x1F, 0, 0, 0],
    "/": [0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10],
    "(": [0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02],
    ")": [0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08],
    "%": [0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13],
    "&": [0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D],
    "+": [0, 0x04, 0x04, 0x1F, 0x04, 0x04, 0],
    "=": [0, 0, 0x1F, 0, 0x1F, 0, 0],
    '"': [0x0A, 0x0A, 0, 0, 0, 0, 0],
    "$": [0x04, 0x0F, 0x15, 0x0E, 0x15, 0x1E, 0x04],
}

MISSING = GLYPHS["?"]

_SUBS = {"\u2013": "-", "\u2014": "-", "\u2019": "'",
         "\u00e9": "E", "\u00f1": "N", "\u00e7": "C", "\u00a3": "L",
         "\u00fc": "U", "\u00dc": "U", "\u00f6": "O", "\u00e4": "A",
         "\u00e0": "A", "\u00e8": "E", "\u00ea": "E", "\u00ee": "I"}


def normalise(text):
    """Uppercase, ASCII-only, keep only glyphs we can draw."""
    out = []
    for ch in text.upper():
        if ch in GLYPHS:
            out.append(ch)
        elif ch in _SUBS:
            out.append(_SUBS[ch])
        else:
            out.append("?")
    return "".join(out)


def glyph_width(text, scale):
    return len(text) * 6 * scale - scale


# ------------------------------------------------------------------ picture
class Picture:
    """An RGB raster we draw on with plain integer ops."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(bytes(bg) * (w * h))

    def put(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = bytes(colour)

    def box(self, x0, y0, x1, y1, colour):
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(self.w, x1)
        y1 = min(self.h, y1)
        for y in range(y0, y1):
            base = (y * self.w + x0) * 3
            self.buf[base:base + (x1 - x0) * 3] = bytes(colour) * (x1 - x0)

    def hbar(self, x0, x1, y, colour):
        if 0 <= y < self.h:
            x0 = max(0, x0)
            x1 = min(self.w, x1)
            if x1 > x0:
                base = (y * self.w + x0) * 3
                self.buf[base:base + (x1 - x0) * 3] = bytes(colour) * (x1 - x0)

    def vbar(self, x, y0, y1, colour):
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h, y1)):
                i = (y * self.w + x) * 3
                self.buf[i:i + 3] = bytes(colour)

    def segment(self, x0, y0, x1, y1, colour):
        """Bresenham line."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.put(x0, y0, colour)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def spot(self, cx, cy, r, colour):
        for dy in range(-r, r + 1):
            half = int((r * r - dy * dy) ** 0.5)
            self.hbar(cx - half, cx + half + 1, cy + dy, colour)

    def circle(self, cx, cy, r, colour):
        for deg in range(360):
            a = math.radians(deg)
            self.put(cx + int(r * math.cos(a) + 0.5),
                     cy + int(r * math.sin(a) + 0.5), colour)

    def fill_shape(self, pts, colour):
        """Scanline fill of a polygon given as [(x, y), ...]."""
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
            for j in range(0, len(xs) - 1, 2):
                self.hbar(int(xs[j]), int(xs[j + 1]) + 1, y, colour)

    def trace_shape(self, pts, colour):
        n = len(pts)
        for i in range(n):
            self.segment(pts[i][0], pts[i][1],
                         pts[(i + 1) % n][0], pts[(i + 1) % n][1], colour)

    def draw_text(self, x, y, s, scale, colour):
        s = normalise(s)
        cx = x
        for ch in s:
            rows = GLYPHS.get(ch, MISSING)
            for ry in range(7):
                bits = rows[ry]
                for rx in range(5):
                    if bits & (1 << (4 - rx)):
                        self.box(cx + rx * scale, y + ry * scale,
                                 cx + rx * scale + scale,
                                 y + ry * scale + scale, colour)
            cx += 6 * scale
        return cx

    def text_right(self, right, y, s, scale, colour):
        return self.draw_text(right - glyph_width(normalise(s), scale),
                              y, s, scale, colour)

    def text_centre(self, cx, y, s, scale, colour):
        return self.draw_text(cx - glyph_width(normalise(s), scale) // 2,
                              y, s, scale, colour)


def split_lines(text, scale, max_w):
    """Greedy word wrap; every line is at most max_w px wide."""
    words = normalise(text).split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if glyph_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# --------------------------------------------------------------------- png
def _chunk(kind, data):
    body = kind + data
    return (struct.pack(">I", len(data)) + body
            + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))


def write_png(pic):
    raw = bytearray()
    for y in range(pic.h):
        raw.append(0)
        raw += pic.buf[y * pic.w * 3:(y + 1) * pic.w * 3]
    ihdr = struct.pack(">IIBBBBB", pic.w, pic.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(bytes(raw), 6))
            + _chunk(b"IEND", b""))


# -------------------------------------------------------------- world map
# Coarse continent outlines as (lon, lat) points, equirectangular.
# Drawn from general geography; simplified but recognisable.
LANDMASSES = [
    # North America
    [(-168, 66), (-152, 60), (-140, 60), (-130, 54), (-124, 42),
     (-120, 34), (-114, 29), (-106, 24), (-97, 16), (-90, 14),
     (-83, 9), (-79, 9), (-83, 13), (-88, 15), (-94, 17), (-97, 24),
     (-93, 30), (-86, 30), (-81, 26), (-79, 32), (-74, 38), (-70, 42),
     (-65, 44), (-58, 47), (-55, 49), (-60, 52), (-65, 58), (-70, 60),
     (-78, 62), (-85, 66), (-93, 66), (-100, 69), (-115, 69),
     (-130, 69), (-145, 70), (-160, 70)],
    # Greenland
    [(-58, 64), (-52, 60), (-43, 60), (-38, 65), (-30, 68), (-22, 70),
     (-20, 74), (-30, 77), (-45, 76), (-56, 74), (-60, 70)],
    # South America
    [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-76, -12), (-71, -18),
     (-70, -24), (-71, -32), (-73, -40), (-74, -48), (-70, -54),
     (-66, -55), (-68, -50), (-64, -43), (-59, -38), (-53, -33),
     (-48, -27), (-41, -22), (-38, -15), (-35, -8), (-38, -4),
     (-44, -2), (-50, 0), (-54, 5), (-59, 8), (-64, 10), (-70, 12),
     (-76, 10)],
    # Africa
    [(-6, 35), (-10, 31), (-15, 27), (-17, 20), (-17, 14), (-13, 8),
     (-8, 5), (-3, 5), (2, 6), (8, 4), (9, 0), (12, -3), (13, -8),
     (12, -14), (13, -20), (15, -27), (18, -33), (20, -35), (27, -33),
     (32, -28), (35, -23), (39, -17), (40, -10), (42, -4), (47, 0),
     (51, 3), (51, 10), (46, 11), (42, 13), (39, 18), (37, 22),
     (34, 27), (32, 31), (26, 32), (20, 33), (14, 33), (9, 34),
     (3, 35), (-2, 35)],
    # Eurasia
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (4, 53), (8, 57),
     (10, 59), (18, 56), (21, 59), (24, 61), (21, 65), (18, 69),
     (25, 71), (32, 69), (42, 68), (52, 68), (62, 69), (72, 72),
     (82, 74), (95, 76), (105, 77), (113, 74), (122, 73), (130, 72),
     (140, 72), (150, 70), (158, 69), (162, 66), (170, 66), (178, 65),
     (178, 62), (170, 60), (162, 58), (158, 52), (156, 57), (150, 59),
     (142, 59), (140, 54), (137, 47), (132, 43), (127, 40), (125, 38),
     (121, 35), (120, 30), (118, 25), (112, 22), (108, 19), (106, 10),
     (103, 8), (100, 8), (98, 14), (95, 16), (92, 21), (89, 22),
     (86, 20), (81, 16), (78, 9), (76, 10), (74, 15), (71, 20),
     (68, 23), (65, 25), (61, 25), (57, 26), (54, 27), (52, 29),
     (49, 30), (50, 26), (53, 25), (56, 26), (59, 23), (57, 18),
     (54, 17), (51, 15), (47, 14), (44, 13), (42, 15), (40, 20),
     (38, 22), (36, 27), (35, 30), (34, 31), (36, 36), (32, 36),
     (28, 37), (24, 38), (20, 40), (16, 40), (13, 43), (10, 44),
     (7, 44), (4, 43), (1, 40), (-2, 37), (-6, 36)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (119, -34), (124, -33),
     (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
     (145, -38), (147, -39), (150, -37), (153, -31), (153, -27),
     (150, -23), (146, -19), (142, -14), (142, -11), (140, -17),
     (136, -15), (132, -12), (130, -13), (126, -14), (122, -17),
     (118, -20)],
    # United Kingdom
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53),
     (1, 51), (-3, 50)],
    # Japan
    [(130, 31), (132, 33), (135, 34), (137, 35), (139, 36), (140, 38),
     (141, 41), (143, 42), (144, 44), (142, 45), (140, 42), (139, 38),
     (137, 37), (135, 35), (133, 34), (131, 33)],
    # Indonesia (Sumatra / Java / Borneo, merged)
    [(95, 5), (98, 3), (100, 0), (103, -3), (106, -6), (110, -7),
     (114, -8), (118, -9), (120, -10), (119, -5), (117, 0), (115, 2),
     (112, 5), (108, 6), (105, 6), (102, 5)],
    # New Zealand
    [(167, -45), (170, -43), (173, -41), (175, -38), (177, -38),
     (174, -41), (171, -43), (168, -46)],
    # Madagascar
    [(44, -16), (47, -15), (50, -16), (49, -20), (47, -24), (45, -25),
     (43, -22), (43, -18)],
    # Iceland
    [(-22, 64), (-18, 63), (-14, 64), (-15, 66), (-20, 66), (-24, 65)],
]

# Map frame: x 28..996, y 94..310 (lat 84..-58).
MAP_X0, MAP_X1, MAP_Y0, MAP_Y1 = 28, 996, 94, 310
LAT_TOP, LAT_BOT = 84.0, -58.0


def project(lon, lat):
    x = MAP_X0 + (lon + 180.0) / 360.0 * (MAP_X1 - MAP_X0)
    y = MAP_Y0 + (LAT_TOP - lat) / (LAT_TOP - LAT_BOT) * (MAP_Y1 - MAP_Y0)
    return int(x + 0.5), int(y + 0.5)


def paint_map(pic, stories):
    pic.box(MAP_X0, MAP_Y0, MAP_X1, MAP_Y1, SEA)
    for lon in range(-150, 181, 30):
        x, _ = project(lon, 0)
        pic.vbar(x, MAP_Y0, MAP_Y1, GRAT)
    for lat in range(-30, 61, 30):
        _, y = project(0, lat)
        pic.hbar(MAP_X0, MAP_X1, y, GRAT)
    _, yeq = project(0, 0)
    pic.hbar(MAP_X0, MAP_X1, yeq, (140, 178, 198))
    for poly in LANDMASSES:
        pts = [project(lon, lat) for lon, lat in poly]
        pic.fill_shape(pts, SHORE)
        pic.trace_shape(pts, COAST)
    pic.trace_shape([(MAP_X0, MAP_Y0), (MAP_X1, MAP_Y0),
                     (MAP_X1, MAP_Y1), (MAP_X0, MAP_Y1)], NAVY)
    # Numbered markers. When two true spots would collide, the marker
    # moves to the nearest free slot and a leader line points home.
    placed = []
    offsets = [(0, 0), (21, 0), (-21, 0), (0, -19), (0, 19), (21, -19),
               (-21, -19), (21, 19), (-21, 19), (42, 0), (-42, 0),
               (0, -38), (0, 38), (42, -19), (-42, -19), (42, 19),
               (-42, 19), (21, -38), (-21, -38), (21, 38), (-21, 38)]
    for s in stories:
        tx, ty = project(s["lon"], s["lat"])
        bx, by = tx, ty
        for dx, dy in offsets:
            cx, cy = tx + dx, ty + dy
            if all(abs(cx - px) >= 21 or abs(cy - py) >= 21
                   for px, py in placed):
                bx, by = cx, cy
                break
        placed.append((bx, by))
        if (bx, by) != (tx, ty):
            pic.segment(tx, ty, bx, by, MARK)
            pic.spot(tx, ty, 2, MARK)
        pic.spot(bx, by, 10, MARK)
        pic.circle(bx, by, 10, WHITE)
        num = str(s["n"])
        pic.draw_text(bx - glyph_width(num, 1) // 2, by - 3, num, 1, WHITE)
    return placed


# ------------------------------------------------------------------ layout
# Geometry: header 0-86, map 94-310, caption 314, sections from 332.
# Section bar 18px, 2px gap, lead card 60px, story rows 38px, 3px gap.
# Rows carry 2px of leading between the second headline line and the
# source line, so a wrapped headline never crowds its attribution.
ROW_H = 38
BAR_H = 18


def short_source(s):
    """'REUTERS - 5 DEC 2026' from the story's published field."""
    pub = s.get("published", "2026-12-05")
    day = "6 DEC 2026" if pub.startswith("2026-12-06") else "5 DEC 2026"
    return "%s - %s" % (s["source"].upper(), day)


def paint_header(pic, title, count):
    pic.box(0, 0, W, 64, NAVY)
    pic.box(0, 64, W, 86, NAVY2)
    pic.draw_text(28, 14, title, 4, WHITE)
    pic.text_right(W - 28, 22, "SUNDAY 6 DECEMBER 2026", 3, GOLD)
    pic.draw_text(28, 68, "%d STORIES FROM AROUND THE WORLD" % count, 2, WHITE)
    pic.text_right(W - 28, 68, "6 DEC 2026 IN AT LEAST ONE TIME ZONE",
                   2, GOLD)


def paint_lead(pic, y, story):
    """Full-width lead card: big headline, two fact lines, source line."""
    pic.box(28, y, W - 28, y + 60, (255, 252, 244))
    pic.box(28, y, 34, y + 60, LEADBAR)
    pic.draw_text(42, y + 1, story["headline"], 3, INK)
    facts = split_lines(story["fact"], 2, W - 28 - 42 - 8)
    ty = y + 23
    for ln in facts[:2]:
        pic.draw_text(42, ty, ln, 2, INK)
        ty += 14
    pic.draw_text(42, y + 52, "SOURCE: " + short_source(story), 1, GREY)
    return y + 60


def paint_story_row(pic, x, y, story, colour, col_w):
    pic.spot(x + 9, y + 12, 9, colour)
    num = str(story["n"])
    pic.draw_text(x + 9 - glyph_width(num, 1) // 2, y + 9, num, 1, WHITE)
    lines = split_lines(story["headline"], 2, col_w - 26)
    ty = y
    for ln in lines[:2]:
        pic.draw_text(x + 24, ty, ln, 2, INK)
        ty += 15
    pic.draw_text(x + 24, y + 31, short_source(story), 1, GREY)


def paint_sections(pic, stories):
    y = 332
    col_w = (W - 56 - 16) // 2
    x0 = 28
    for name, colour in SECTIONS:
        group = [s for s in stories if s["section"] == name]
        if not group:
            continue
        pic.box(x0, y, W - 28, y + BAR_H, colour)
        pic.draw_text(x0 + 8, y + 2, name, 2, WHITE)
        pic.text_right(W - 28 - 8, y + 2, str(len(group)) + " STORIES", 2,
                       WHITE)
        y += BAR_H + 2
        if name == "WAR & SECURITY":
            y = paint_lead(pic, y, group[0]) + 4
            group = group[1:]
        rows = (len(group) + 1) // 2
        for r in range(rows):
            for c in range(2):
                i = r * 2 + c
                if i >= len(group):
                    continue
                bx = x0 + c * (col_w + 16)
                paint_story_row(pic, bx, y, group[i], colour, col_w)
            y += ROW_H
        y += 3
    return y


def paint_footer(pic, end_y):
    div = max(end_y + 4, 960)
    pic.hbar(28, W - 28, div, DIVIDER)
    pic.text_centre(W // 2, div + 8,
                    "DATES ARE 6 DEC 2026 IN AT LEAST ONE TIME ZONE.",
                    2, GREY)
    pic.text_centre(W // 2, div + 24,
                    "FULL SOURCES IN NEWS.MD - DRAWN BY CODE, NO PHOTOGRAPHS.",
                    2, GREY)


# --------------------------------------------------------------------- main
def load_stories():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "data.json"), "r", encoding="utf-8") as f:
        data = json.load(f)
    return data, sorted(data["stories"], key=lambda s: s["n"])


def output_path():
    d = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get("OUTPUT_PATH")
    if d:
        if os.path.isdir(d) or d.endswith(("output", "out")):
            return os.path.join(d, "entry.png")
        return d
    if os.path.isdir("/output"):
        return "/output/entry.png"
    return os.path.join("output", "entry.png")


def main():
    data, stories = load_stories()
    pic = Picture(W, H, PAPER)
    paint_header(pic, data["title"], len(stories))
    placed = paint_map(pic, stories)
    pic.draw_text(28, 314,
                  "WHERE IT HAPPENED - EACH NUMBER MARKS A STORY", 2, NAVY)
    end_y = paint_sections(pic, stories)
    paint_footer(pic, end_y)
    blob = write_png(pic)
    path = output_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(blob)
    print("wrote %s (%d bytes) sections end y=%d" % (path, len(blob), end_y))
    print("markers: %s" % (placed,))
    return 0


if __name__ == "__main__":
    sys.exit(main())
