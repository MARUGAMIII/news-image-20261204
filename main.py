#!/usr/bin/env python3
"""THE WORLD TODAY -- one-page newspaper for Friday 4 December 2026.

Draws a 1024x1024 front page summing up the day's world news and writes it
to $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

Pure Python 3.13 standard library: the picture is painted pixel by pixel
into an RGB buffer and encoded to PNG by hand (zlib + struct), so the
program needs no network, no fonts on disk and no third-party package.
Two runs produce byte-identical output: fixed palette, fixed layout, fixed
zlib compression level, no clock, no randomness, no environment input other
than the output directory.
"""

import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 227)
INK = (26, 26, 26)
RED = (166, 25, 46)
BLUE = (29, 78, 137)
TEAL = (14, 110, 110)
GOLD = (201, 141, 32)
SKY = (168, 205, 226)
SEA = (46, 120, 140)
GREY = (120, 118, 110)
LIGHT = (232, 224, 203)
WHITE = (255, 255, 255)
GREEN = (46, 125, 62)


# ---------------------------------------------------------------- 5x7 font
# Each glyph is 7 rows of 5 bits, written as one string with "/" separators.
# Only capitals, digits and common punctuation are needed: every string the
# page prints is upper-cased before drawing.
FONT = {
    "A": "01110/10001/10001/11111/10001/10001/10001",
    "B": "11110/10001/10001/11110/10001/10001/11110",
    "C": "01110/10001/10000/10000/10000/10001/01110",
    "D": "11110/10001/10001/10001/10001/10001/11110",
    "E": "11111/10000/10000/11110/10000/10000/11111",
    "F": "11111/10000/10000/11110/10000/10000/10000",
    "G": "01110/10001/10000/10111/10001/10001/01111",
    "H": "10001/10001/10001/11111/10001/10001/10001",
    "I": "01110/00100/00100/00100/00100/00100/01110",
    "J": "00111/00010/00010/00010/00010/10010/01100",
    "K": "10001/10010/10100/11000/10100/10010/10001",
    "L": "10000/10000/10000/10000/10000/10000/11111",
    "M": "10001/11011/10101/10101/10001/10001/10001",
    "N": "10001/11001/10101/10011/10001/10001/10001",
    "O": "01110/10001/10001/10001/10001/10001/01110",
    "P": "11110/10001/10001/11110/10000/10000/10000",
    "Q": "01110/10001/10001/10001/10101/10010/01101",
    "R": "11110/10001/10001/11110/10100/10010/10001",
    "S": "01111/10000/10000/01110/00001/00001/11110",
    "T": "11111/00100/00100/00100/00100/00100/00100",
    "U": "10001/10001/10001/10001/10001/10001/01110",
    "V": "10001/10001/10001/10001/10001/01010/00100",
    "W": "10001/10001/10001/10101/10101/11011/10001",
    "X": "10001/10001/01010/00100/01010/10001/10001",
    "Y": "10001/10001/01010/00100/00100/00100/00100",
    "Z": "11111/00001/00010/00100/01000/10000/11111",
    "0": "01110/10001/10011/10101/11001/10001/01110",
    "1": "00100/01100/00100/00100/00100/00100/01110",
    "2": "01110/10001/00001/00110/01000/10000/11111",
    "3": "11111/00010/00100/00010/00001/10001/01110",
    "4": "00010/00110/01010/10010/11111/00010/00010",
    "5": "11111/10000/11110/00001/00001/10001/01110",
    "6": "00110/01000/10000/11110/10001/10001/01110",
    "7": "11111/00001/00010/00100/01000/01000/01000",
    "8": "01110/10001/10001/01110/10001/10001/01110",
    "9": "01110/10001/10001/01111/00001/00010/01100",
    " ": "00000/00000/00000/00000/00000/00000/00000",
    ".": "00000/00000/00000/00000/00000/01100/01100",
    ",": "00000/00000/00000/00000/01100/00100/01000",
    ":": "00000/01100/01100/00000/01100/01100/00000",
    ";": "00000/01100/01100/00000/01100/00100/01000",
    "!": "00100/00100/00100/00100/00100/00000/00100",
    "?": "01110/10001/00001/00110/00100/00000/00100",
    "-": "00000/00000/00000/01110/00000/00000/00000",
    "'": "00100/00100/01000/00000/00000/00000/00000",
    '"': "01010/01010/01010/00000/00000/00000/00000",
    "(": "00010/00100/01000/01000/01000/00100/00010",
    ")": "01000/00100/00010/00010/00010/00100/01000",
    "/": "00001/00010/00010/00100/01000/01000/10000",
    "%": "11001/11010/00010/00100/01000/01011/10011",
    "$": "00100/01111/10100/01110/00101/11110/00100",
    "&": "01100/10010/10100/01000/10101/10010/01101",
    "+": "00000/00100/00100/11111/00100/00100/00000",
    "=": "00000/00000/11111/00000/11111/00000/00000",
    "*": "00000/10101/01110/11111/01110/10101/00000",
    "#": "01010/01010/11111/01010/11111/01010/01010",
    "@": "01110/10001/10111/10101/10110/10000/01110",
    "_": "00000/00000/00000/00000/00000/00000/11111",
}


def glyph_rows(ch):
    """Return the 7 rows of bits for one character (blank if unknown)."""
    pattern = FONT.get(ch, FONT[" "])
    return pattern.split("/")


# ------------------------------------------------------------------ canvas
class Canvas:
    def __init__(self, width, height, colour):
        self.width = width
        self.height = height
        self.pixels = bytearray(colour * (width * height))

    def put(self, x, y, colour):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.pixels[i] = colour[0]
            self.pixels[i + 1] = colour[1]
            self.pixels[i + 2] = colour[2]

    def fill_rect(self, x, y, w, h, colour):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.width, x + w)
        y1 = min(self.height, y + h)
        for yy in range(y0, y1):
            base = (yy * self.width + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.pixels[i] = colour[0]
                self.pixels[i + 1] = colour[1]
                self.pixels[i + 2] = colour[2]

    def rect(self, x, y, w, h, colour, thick=1):
        self.fill_rect(x, y, w, thick, colour)
        self.fill_rect(x, y + h - thick, w, thick, colour)
        self.fill_rect(x, y, thick, h, colour)
        self.fill_rect(x + w - thick, y, thick, h, colour)

    def hline(self, x, y, w, colour, thick=1):
        self.fill_rect(x, y, w, thick, colour)

    def vline(self, x, y, h, colour, thick=1):
        self.fill_rect(x, y, thick, h, colour)

    def line(self, x0, y0, x1, y1, colour, thick=1):
        """Bresenham line with a square brush of the given thickness."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        half = thick // 2
        while True:
            self.fill_rect(x - half, y - half, thick, thick, colour)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def disc(self, cx, cy, r, colour):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.put(xx, yy, colour)

    def ring(self, cx, cy, r, colour, thick=3):
        for yy in range(cy - r - thick, cy + r + thick + 1):
            for xx in range(cx - r - thick, cx + r + thick + 1):
                d = ((xx - cx) ** 2 + (yy - cy) ** 2) ** 0.5
                if r - thick <= d <= r:
                    self.put(xx, yy, colour)

    def triangle(self, points, colour):
        """Fill a triangle by scanline: points is a list of 3 (x, y)."""
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        for yy in range(min(ys), max(ys) + 1):
            cuts = []
            for i in range(3):
                (ax, ay) = points[i]
                (bx, by) = points[(i + 1) % 3]
                if ay == by:
                    continue
                if min(ay, by) <= yy < max(ay, by) or yy == max(ys):
                    t = (yy - ay) / (by - ay)
                    cuts.append(ax + t * (bx - ax))
            if len(cuts) >= 2:
                self.fill_rect(int(min(cuts)), yy,
                               int(max(cuts)) - int(min(cuts)) + 1, 1, colour)


# -------------------------------------------------------------------- text
def text_width(text, scale):
    return len(text) * 6 * scale


def draw_text(c, x, y, text, scale, colour):
    """Draw one line of upper-case bitmap text; returns the x after it."""
    text = text.upper()
    cx = x
    for ch in text:
        rows = glyph_rows(ch)
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "1":
                    c.fill_rect(cx + rx * scale, y + ry * scale,
                                scale, scale, colour)
        cx += 6 * scale
    return cx


def draw_text_centred(c, cx, y, text, scale, colour):
    w = text_width(text, scale)
    draw_text(c, cx - w // 2, y, text, scale, colour)


def wrap_lines(text, scale, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = text.upper().split()
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if text_width(trial, scale) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_block(c, x, y, text, scale, colour, max_width, leading=None):
    """Draw a wrapped paragraph; returns the y just below the last line."""
    if leading is None:
        leading = 7 * scale + 3
    for line in wrap_lines(text, scale, max_width):
        draw_text(c, x, y, line, scale, colour)
        y += leading
    return y


# -------------------------------------------------------------- pictograms
def pict_plane(c, x, y, s, colour):
    """A small jet, nose to the right."""
    c.triangle([(x, y + 8 * s), (x + 26 * s, y + 4 * s),
                (x + 26 * s, y + 12 * s)], colour)
    c.fill_rect(x + 8 * s, y + 6 * s, 12 * s, 4 * s, colour)
    c.fill_rect(x + 12 * s, y + 2 * s, 4 * s, 4 * s, colour)
    c.fill_rect(x + 12 * s, y + 10 * s, 4 * s, 4 * s, colour)
    c.fill_rect(x + 2 * s, y + 7 * s, 4 * s, 2 * s, colour)


def pict_chip(c, x, y, s, colour):
    c.rect(x + 4 * s, y + 4 * s, 20 * s, 20 * s, colour, 2 * s)
    c.rect(x + 9 * s, y + 9 * s, 10 * s, 10 * s, colour, 2 * s)
    for i in range(4):
        c.fill_rect(x + (7 + i * 4) * s, y, 2 * s, 4 * s, colour)
        c.fill_rect(x + (7 + i * 4) * s, y + 24 * s, 2 * s, 4 * s, colour)
        c.fill_rect(x, y + (7 + i * 4) * s, 4 * s, 2 * s, colour)
        c.fill_rect(x + 24 * s, y + (7 + i * 4) * s, 4 * s, 2 * s, colour)


def pict_blast(c, x, y, s, colour):
    cx, cy = x + 14 * s, y + 14 * s
    for dx, dy in [(0, -13), (9, -9), (13, 0), (9, 9), (0, 13),
                   (-9, 9), (-13, 0), (-9, -9)]:
        c.line(cx, cy, cx + dx * s, cy + dy * s, colour, 2 * s)
    c.disc(cx, cy, 5 * s, colour)


def pict_drop(c, x, y, s, colour):
    c.triangle([(x + 14 * s, y), (x + 4 * s, y + 16 * s),
                (x + 24 * s, y + 16 * s)], colour)
    c.disc(x + 14 * s, y + 16 * s, 10 * s, colour)


def pict_pipeline(c, x, y, s, colour):
    c.fill_rect(x, y + 10 * s, 28 * s, 6 * s, colour)
    c.fill_rect(x + 8 * s, y + 4 * s, 4 * s, 18 * s, colour)
    c.ring(x + 10 * s, y + 4 * s, 4 * s, colour, 2 * s)
    c.fill_rect(x + 18 * s, y + 16 * s, 4 * s, 8 * s, colour)


def pict_stars(c, x, y, s, colour):
    for (dx, dy, r) in [(6, 6, 2), (20, 4, 2), (12, 12, 3), (22, 18, 2),
                        (4, 20, 2), (16, 24, 2)]:
        c.disc(x + dx * s, y + dy * s, r * s, colour)
    c.ring(x + 14 * s, y + 14 * s, 12 * s, colour, 2 * s)


def pict_coin(c, x, y, s, colour):
    c.disc(x + 14 * s, y + 14 * s, 13 * s, colour)
    c.ring(x + 14 * s, y + 14 * s, 13 * s, WHITE, 2 * s)
    draw_text(c, x + 10 * s, y + 9 * s, "B", 2 * s, WHITE)


def pict_ballot(c, x, y, s, colour):
    c.rect(x + 3 * s, y + 10 * s, 22 * s, 16 * s, colour, 2 * s)
    c.fill_rect(x + 10 * s, y + 6 * s, 8 * s, 3 * s, colour)
    c.line(x + 8 * s, y + 18 * s, x + 20 * s, y + 18 * s, colour, 2 * s)
    draw_text(c, x + 11 * s, y + 12 * s, "X", 1 * s, colour)


def pict_shield(c, x, y, s, colour):
    pts = [(x + 14 * s, y), (x + 26 * s, y + 5 * s),
           (x + 26 * s, y + 15 * s), (x + 14 * s, y + 28 * s),
           (x + 2 * s, y + 15 * s), (x + 2 * s, y + 5 * s)]
    for i in range(len(pts)):
        a = pts[i]
        b = pts[(i + 1) % len(pts)]
        c.line(a[0], a[1], b[0], b[1], colour, 2 * s)
    draw_text(c, x + 11 * s, y + 10 * s, "!", 1 * s, colour)


PICTOGRAMS = {
    "plane": pict_plane,
    "chip": pict_chip,
    "blast": pict_blast,
    "drop": pict_drop,
    "pipeline": pict_pipeline,
    "stars": pict_stars,
    "coin": pict_coin,
    "ballot": pict_ballot,
    "shield": pict_shield,
}


# ------------------------------------------------------------------- page
def draw_masthead(c):
    c.hline(24, 20, WIDTH - 48, INK, 4)
    draw_text_centred(c, WIDTH // 2, 34, "THE WORLD TODAY", 7, INK)
    draw_text_centred(c, WIDTH // 2, 92,
                      "FRIDAY, 4 DECEMBER 2026  -  ONE DAY, ONE PAGE", 2, RED)
    c.hline(24, 116, WIDTH - 48, INK, 2)
    draw_text_centred(
        c, WIDTH // 2, 128,
        "GAZA - CARACAS - KYIV - WASHINGTON - THE GULF - THE MARKETS",
        1, INK)
    c.hline(24, 146, WIDTH - 48, INK, 4)
    c.hline(24, 152, WIDTH - 48, GOLD, 2)


def draw_lead(c):
    x, y = 24, 162
    w, h = WIDTH - 48, 208
    c.rect(x, y, w, h, INK, 2)
    c.fill_rect(x + 2, y + 2, w - 4, 26, RED)
    draw_text(c, x + 14, y + 9, "LEAD  -  GAZA", 2, WHITE)
    draw_text(c, x + 430, y + 9, "500 TROOPS IN 60 DAYS", 2, WHITE)
    # Headline, left two thirds.
    draw_block(c, x + 14, y + 44, "500 TROOPS FOR GAZA", 4, INK, 600, 36)
    draw_block(c, x + 14, y + 124,
               "AN INTERNATIONAL STABILISATION FORCE IS PLANNED",
               2, INK, 600, 20)
    draw_block(
        c, x + 14, y + 152,
        "ABOUT 500 SOLDIERS FROM SEVERAL COUNTRIES ARE DUE TO ARRIVE "
        "IN GAZA WITHIN 60 DAYS, A US GENERAL OUTLINED THE DEPLOYMENT "
        "PLAN ON FRIDAY.",
        1, INK, 600, 12)
    # Illustration, right third: dawn sky, sun, sea, rooftops, flag.
    px, py = x + 640, y + 40
    pw, ph = w - 664, 156
    c.fill_rect(px, py, pw, ph, SKY)
    c.disc(px + pw - 52, py + 34, 20, GOLD)
    c.fill_rect(px, py + 96, pw, ph - 96, SEA)
    for i, bh in enumerate([52, 70, 44, 62, 38]):
        bx = px + 12 + i * 52
        c.fill_rect(bx, py + 96 - bh, 40, bh, GREY)
        c.fill_rect(bx + 8, py + 96 - bh - 12, 6, 12, INK)
    c.line(px + 18, py + 30, px + 18, py + 74, INK, 3)
    c.fill_rect(px + 18, py + 30, 34, 20, RED)
    c.fill_rect(px + 18, py + 30, 34, 7, WHITE)


STORIES = [
    ("VENEZUELA", RED, "plane",
     "GONZALEZ RETURNS AFTER TWO YEARS IN EXILE",
     "OPPOSITION LEADER EDMUNDO GONZALEZ URRUTIA, 77, LANDS IN "
     "VENEZUELA AFTER TWO YEARS IN SPAIN. CROWDS CHANT ELECTIONS NOW "
     "BESIDE NOBEL LAUREATE MARIA CORINA MACHADO, AFTER MADURO WAS "
     "REMOVED FROM POWER."),
    ("UNITED STATES", BLUE, "chip",
     "HUANG FACES SENATE OVER CHINA CHIPS",
     "NVIDIA CHIEF JENSEN HUANG IS GRILLED BY THE SENATE IN HIS FIRST "
     "TELEVISED HEARING SINCE THE MEGASPEED AFFAIR. HE ADMITS NVIDIA "
     "CHIPS WERE SMUGGLED TO CHINA, AND THAT THEY HELPED TRAIN CHINESE "
     "SATELLITE AI USED BY IRAN."),
    ("UKRAINE", RED, "blast",
     "KYIV HIT AS GERMAN EMBASSY IS DAMAGED",
     "RUSSIAN STRIKES KILL MORE CIVILIANS IN UKRAINE. A DRONE DAMAGES "
     "GERMANY'S EMBASSY IN KYIV, KILLING NATIONAL OPERA BASSIST "
     "OLEKSANDR MELNYK. BERLIN SUMMONS RUSSIA'S ENVOY AND PLEDGES MORE "
     "IRIS-T AIR DEFENCE MISSILES."),
    ("THE GULF", TEAL, "drop",
     "GULF SHIPPING ATTACKS RISE AS OIL FALLS",
     "ATTACKS NEAR OMAN'S MUSANDAM PENINSULA CLIMB AND MARITIME RISK "
     "IN THE GULF RISES, YET BRENT FALLS $2.39 TO $92.94 A BARREL AND "
     "WTI $2.63 TO $84.36 AS STOCKS BUILD AND US OUTPUT HITS A RECORD."),
    ("WASHINGTON", BLUE, "pipeline",
     "TRUMP SIGNS PERMIT OVERHAUL, TOUTS KEYSTONE XL",
     "DONALD TRUMP SIGNS A BIPARTISAN PERMITTING OVERHAUL INTO LAW ON "
     "THURSDAY AND USES THE EVENT TO PROMOTE THE KEYSTONE XL PIPELINE, "
     "PUTTING ENERGY PROJECTS BACK AT THE CENTRE OF THE AGENDA."),
    ("SPACE", GOLD, "stars",
     "GAIA MAPS THE MILKY WAY IN RECORD DETAIL",
     "THE GAIA TELESCOPE RELEASES THE MOST DETAILED MAP OF THE MILKY "
     "WAY YET, WITH THOUSANDS OF EXOPLANET CANDIDATES AND 23 DORMANT "
     "BLACK HOLES CHARTED ACROSS THE GALAXY."),
    ("MARKETS", GREEN, "coin",
     "BITCOIN'S STEEPEST DAILY DROP IN FOUR YEARS",
     "BITCOIN BREAKS THROUGH HISTORIC SUPPORT IN ITS SHARPEST DAILY "
     "FALL IN FOUR YEARS, WHILE LONG-TERM HOLDERS ACCUMULATE AT LEVELS "
     "NOT SEEN SINCE THE COLLAPSE OF FTX."),
    ("EUROPE", TEAL, "ballot",
     "EU CUTS ASYLUM RELOCATION PLEDGE",
     "EU STATES AGREE A SOLIDARITY POOL OF 30,000 RELOCATIONS OR 600 "
     "MILLION EUROS FOR 2027, BELOW THE COMMISSION'S PROPOSAL OF "
     "35,000 RELOCATIONS OR 700 MILLION EUROS."),
    ("EUROPE / TECH", BLUE, "shield",
     "SERBIA BOYCOTT AND A DOORDASH AI BREACH",
     "VUCIC'S PARTY WILL BOYCOTT SERBIA'S 27 DECEMBER PRESIDENTIAL "
     "VOTE. DOORDASH CONFIRMS ATTACKERS USED AUTOMATED AI TOOLS IN A "
     "NOVEMBER INTRUSION THAT EXPOSED CUSTOMER CONTACT AND DELIVERY "
     "DATA."),
]


def draw_story_card(c, x, y, w, h, story):
    kicker, colour, pict, headline, body = story
    c.rect(x, y, w, h, INK, 2)
    c.fill_rect(x + 2, y + 2, w - 4, 22, colour)
    draw_text(c, x + 10, y + 8, kicker, 1, WHITE)
    pict_fn = PICTOGRAMS[pict]
    pict_fn(c, x + w - 56, y + 30, 1, colour)
    hy = draw_block(c, x + 10, y + 32, headline, 2, INK, w - 100, 19)
    draw_block(c, x + 10, hy + 6, body, 1, INK, w - 20, 12)


def draw_grid(c):
    margin = 24
    gap = 12
    col_w = (WIDTH - 2 * margin - 2 * gap) // 3
    row_h = 168
    top = 388
    for i, story in enumerate(STORIES):
        col = i % 3
        row = i // 3
        x = margin + col * (col_w + gap)
        y = top + row * (row_h + gap)
        draw_story_card(c, x, y, col_w, row_h, story)


def draw_footer(c):
    y = 956
    c.hline(24, y, WIDTH - 48, INK, 2)
    draw_text_centred(
        c, WIDTH // 2, y + 10,
        "SOURCES: ALL VOICES NEWS - IQMIA - 8TO5.EU - STOCKBIZ - "
        "INTELLIGENCEORIGINAL - MUELLERSHEWROTE", 1, INK)
    draw_text_centred(
        c, WIDTH // 2, y + 26,
        "ALL EVENTS REPORTED ON FRIDAY 4 DECEMBER 2026 - DRAWN BY CODE, "
        "NO PHOTOGRAPHS", 1, INK)
    c.hline(24, y + 44, WIDTH - 48, INK, 4)


def build_page():
    c = Canvas(WIDTH, HEIGHT, PAPER)
    c.rect(8, 8, WIDTH - 16, HEIGHT - 16, INK, 3)
    draw_masthead(c)
    draw_lead(c)
    draw_grid(c)
    draw_footer(c)
    return c


# ------------------------------------------------------------- PNG encoding
def png_chunk(kind, data):
    chunk = struct.pack(">I", len(data)) + kind + data
    chunk += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return chunk


def encode_png(canvas):
    raw = bytearray()
    stride = canvas.width * 3
    for y in range(canvas.height):
        raw.append(0)  # filter: none
        start = y * stride
        raw += canvas.pixels[start:start + stride]
    ihdr = struct.pack(">IIBBBBB", canvas.width, canvas.height,
                       8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + png_chunk(b"IHDR", ihdr)
            + png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + png_chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    data = encode_png(build_page())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(data)
    print("wrote %s (%d bytes)" % (path, len(data)))


if __name__ == "__main__":
    main()
