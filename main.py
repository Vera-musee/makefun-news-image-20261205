#!/usr/bin/env python3
"""make.fun bounty: Sum up 5 December's world news in one image.

Deterministic, offline program: draws a 1024x1024 newspaper-style
infographic summarising Saturday 5 December 2026 and writes it to
/output/entry.png (or ./entry.png when run locally).

Standard library only: no third-party packages, no network, no
timestamps, no randomness — two runs produce identical bytes. The image
is drawn on a raw RGB framebuffer and encoded to PNG by hand (zlib +
struct + binascii). Text is rendered from an embedded 5x7 bitmap font
generated in-session from DejaVuSans-Bold, each glyph pixel drawn as a
filled square at integer scale.
"""

import binascii
import hashlib
import os
import struct
import sys
import zlib

W, H = 1024, 1024
BG = (247, 243, 234)      # newsprint
INK = (26, 26, 26)
NAVY = (18, 38, 66)
CARD = (255, 255, 255)
MUTED = (90, 90, 90)
FOOTER = (120, 110, 95)

# 5x7 bitmap font: 98 glyphs (printable ASCII 32..126, then '·', '—', 'ñ'),
# 7 bytes per glyph; low 5 bits of each byte are one row, bit 4 leftmost.
FONT = b'\x00\x00\x00\x00\x00\x00\x00\x00\x06\x06\x06\x06\x06\x00\x00\n\n\x00\x00\x00\x00\x00\x06\x0f\n\x1e\x0c\x00\x00\x04\x0e\x0e\x07\x0e\x04\x00\x1a\x1e\x1f\x0f\x0b\x00\x00\x0e\x0c\x1f\x1e\x0f\x00\x00\x06\x06\x00\x00\x00\x00\x00\x06\x0c\x0c\x0c\x06\x06\x00\x0c\x06\x06\x06\x0e\x0c\x00\x05\x0e\x15\x00\x00\x00\x00\x00\x04\x0f\x04\x04\x00\x00\x00\x00\x00\x0e\x0e\x0c\x00\x00\x00\x0e\x0e\x00\x00\x00\x00\x00\x00\x0e\x0e\x00\x00\x03\x02\x06\x0c\x08\x00\x00\x0e\x1b\x1b\x1b\x0e\x00\x00\x0e\x06\x06\x06\x0f\x00\x00\x0e\x02\x06\x0c\x0f\x00\x00\x0e\x02\x0e\x03\x0e\x00\x00\x06\x0e\x1a\x1f\x02\x00\x00\x0e\x0c\x0f\x03\x0e\x00\x00\x0e\x0e\x1f\x0b\x0e\x00\x00\x0f\x02\x06\x0c\x0c\x00\x00\x0e\x0b\x0e\x1b\x0e\x00\x00\x0e\x1b\x0f\x03\x0e\x00\x00\x00\x0e\x0e\x0e\x0e\x00\x00\x00\x0e\x0e\x0e\x0e\x0c\x00\x00\x07\x0c\x0f\x01\x00\x00\x00\x0f\x0f\x0f\x00\x00\x00\x00\x0c\x07\x0e\x00\x00\x00\x0e\x03\x06\x0c\x0c\x00\x00\x0e\x0f\x1b\x1b\x1e\x0e\x00\x0e\x0e\n\x1f\x1b\x00\x00\x0e\n\x0e\x0b\x0e\x00\x00\x0f\x19\x18\x1d\x0f\x00\x00\x1e\x1b\x1b\x1f\x1e\x00\x00\x0f\x08\x0e\x08\x0f\x00\x00\x0f\x08\x0e\x08\x08\x00\x00\x0f\x18\x1b\x1b\x0f\x00\x00\x1b\x1b\x1f\x1b\x1b\x00\x00\x0e\x0e\x0e\x0e\x0e\x00\x00\x0e\x0e\x0e\x0e\x0e\x1c\x00\x0b\x0e\x0c\x0e\x0b\x00\x00\x0c\x0c\x0c\x0c\x0f\x00\x00\x1b\x1f\x1f\x1f\x1b\x00\x00\x1b\x1f\x1f\x1f\x1b\x00\x00\x0e\x1b\x1b\x1b\x0e\x00\x00\x0e\x0b\x0f\x08\x08\x00\x00\x0e\x1b\x1b\x1b\x0e\x03\x00\x0e\n\x0e\x0b\x0b\x00\x00\x0e\x18\x0f\x13\x1e\x00\x00\x1f\x04\x04\x04\x04\x00\x00\x1b\x1b\x1b\x0b\x0e\x00\x00\x1b\x1b\n\x0e\x06\x00\x00\x15\x1d\x1f\x0b\n\x00\x00\x1b\x0e\x06\x0e\x1b\x00\x00\x1b\x0e\x0e\x04\x04\x00\x00\x1f\x06\x0c\x1c\x1f\x00\x00\x0e\x0c\x0c\x0c\x0e\x0e\x00\x18\x0c\x04\x06\x03\x00\x00\x0e\x06\x06\x06\x0e\x0e\x00\x06\n\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x1f\x00\x0c\x00\x00\x00\x00\x00\x00\x00\x0e\x0f\x1b\x0f\x00\x00\x08\x0e\x0b\x0b\x0e\x00\x00\x00\x0f\x18\x1d\x0f\x00\x00\x03\x0f\x1b\x1b\x0f\x00\x00\x00\x0e\x1f\x19\x0f\x00\x00\x0f\x1f\x0c\x0c\x0c\x00\x00\x00\x0f\x1b\x1b\x0f\x0e\x00\x08\x0e\x0b\x0b\x0b\x00\x00\x0e\x0e\x0e\x0e\x0e\x00\x00\x0e\x0e\x0e\x0e\x0e\x1c\x00\x08\x0b\x0e\x0e\x0b\x00\x00\x0e\x0e\x0e\x0e\x0e\x00\x00\x00\x1f\x1d\x1d\x1d\x00\x00\x00\x0e\x0b\x0b\x0b\x00\x00\x00\x0e\x1b\x1b\x0e\x00\x00\x00\x0e\x0b\x0b\x0e\x08\x00\x00\x0f\x1b\x1b\x0f\x03\x00\x00\x0f\x0c\x0c\x0c\x00\x00\x00\x0e\x0e\x07\x0e\x00\x00\x0c\x1f\x0c\x0c\x07\x00\x00\x00\x0b\x0b\x0b\x0f\x00\x00\x00\x1b\x0b\x0e\x06\x00\x00\x00\x15\x1f\x0f\n\x00\x00\x00\x1b\x0e\x0e\x1b\x00\x00\x00\x1b\x0b\x0e\x06\x0c\x00\x00\x0f\x06\x0c\x1f\x00\x00\x06\x04\x0c\x0c\x04\x06\x00\x06\x06\x06\x06\x06\x06\x00\x0c\x04\x06\x06\x04\x0c\x00\x00\x00\x0f\x02\x00\x00\x00\x00\x00\x0e\x00\x00\x00\x00\x00\x00\x1f\x1f\x00\x00\x00\x0e\x0e\x0b\x0b\x0b\x00'
GLYPHS = [chr(c) for c in range(32, 127)] + ["\u00b7", "\u2014", "\u00f1"]
INDEX = {ch: i for i, ch in enumerate(GLYPHS)}


def glyph_rows(ch):
    """7 row-bytes for one character; unknown characters become a blank."""
    i = INDEX.get(ch)
    if i is None:
        return (0,) * 7
    return FONT[i * 7:(i + 1) * 7]


class Frame:
    """Raw RGB framebuffer with small drawing primitives."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(bytes(bg) * (w * h))

    def px(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            o = (y * self.w + x) * 3
            self.buf[o:o + 3] = bytes(colour)

    def rect(self, x0, y0, x1, y1, colour):
        for y in range(max(0, y0), min(self.h, y1)):
            row = bytes(colour) * (min(self.w, x1) - max(0, x0))
            o = (y * self.w + max(0, x0)) * 3
            self.buf[o:o + len(row)] = row

    def hline(self, x0, x1, y, colour, width=1):
        for dy in range(width):
            self.rect(x0, y + dy, x1, y + dy + 1, colour)

    def vline(self, x, y0, y1, colour, width=1):
        for dx in range(width):
            self.rect(x + dx, y0, x + dx + 1, y1, colour)

    def line(self, x0, y0, x1, y1, colour, width=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            for a in range(width):
                for b in range(width):
                    self.px(x0 + a, y0 + b, colour)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, colour, fill=True):
        for y in range(cy - r, cy + r + 1):
            dx = int((r * r - (y - cy) * (y - cy)) ** 0.5)
            if fill:
                self.rect(cx - dx, y, cx + dx + 1, y + 1, colour)
            else:
                self.px(cx - dx, y, colour)
                self.px(cx + dx, y, colour)

    def ellipse(self, cx, cy, rx, ry, colour, width=2):
        for t in range(0, 360):
            import math
            x = int(cx + rx * math.cos(math.radians(t)))
            y = int(cy + ry * math.sin(math.radians(t)))
            for a in range(width):
                self.px(x + a, y, colour)
                self.px(x, y + a, colour)

    def polygon(self, points, colour):
        ys = [p[1] for p in points]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(points)
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) // (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(xs[i], y, xs[i + 1] + 1, y + 1, colour)

    def rounded_rect(self, x0, y0, x1, y1, radius, colour, outline=None):
        self.rect(x0 + radius, y0, x1 - radius, y1, colour)
        self.rect(x0, y0 + radius, x1, y1 - radius, colour)
        for cx, cy in ((x0 + radius, y0 + radius), (x1 - radius, y0 + radius),
                       (x0 + radius, y1 - radius), (x1 - radius, y1 - radius)):
            self.circle(cx, cy, radius, colour)
        if outline is not None:
            self.hline(x0 + radius, x1 - radius, y0, outline)
            self.hline(x0 + radius, x1 - radius, y1 - 1, outline)
            self.vline(x0, y0 + radius, y1 - radius, outline)
            self.vline(x1 - 1, y0 + radius, y1 - radius, outline)


def text_width(text, scale):
    return len(text) * 6 * scale


def draw_text(fb, x, y, text, scale, colour, bold=False):
    """Draw text with the embedded 5x7 font; bold adds a 1px second pass."""
    cx = x
    for ch in text:
        rows = glyph_rows(ch)
        for ry, bits in enumerate(rows):
            for bx in range(5):
                if bits & (1 << (4 - bx)):
                    fb.rect(cx + bx * scale, y + ry * scale,
                            cx + (bx + 1) * scale, y + (ry + 1) * scale, colour)
                    if bold:
                        fb.rect(cx + bx * scale + 1, y + ry * scale,
                                cx + (bx + 1) * scale + 1, y + (ry + 1) * scale, colour)
        cx += 6 * scale
    return cx


def wrap(text, scale, width):
    """Greedy word wrap to a pixel width; returns a list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if text_width(trial, scale) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def icon(fb, kind, cx, cy, colour):
    """Tiny geometric icon per story, drawn with framebuffer primitives."""
    if kind == 0:  # tanker / ship
        fb.polygon([(cx - 26, cy + 8), (cx + 26, cy + 8),
                    (cx + 16, cy + 22), (cx - 16, cy + 22)], colour)
        fb.rect(cx - 8, cy - 14, cx + 8, cy + 8, colour)
        fb.hline(cx - 30, cx + 30, cy + 26, colour, 3)
    elif kind == 1:  # atom
        fb.circle(cx, cy, 10, colour)
        fb.ellipse(cx, cy, 26, 12, colour, 3)
        fb.ellipse(cx, cy, 12, 26, colour, 3)
    elif kind == 2:  # flame
        fb.polygon([(cx, cy - 26), (cx + 16, cy - 2), (cx + 8, cy + 18),
                    (cx - 8, cy + 18), (cx - 16, cy - 2)], colour)
    elif kind == 3:  # chip
        fb.rect(cx - 18, cy - 18, cx + 18, cy + 18, colour)
        for dx in (-10, 0, 10):
            fb.vline(cx + dx, cy - 26, cy - 18, colour, 3)
            fb.vline(cx + dx, cy + 18, cy + 26, colour, 3)
    elif kind == 4:  # fleet
        for ox in (-22, 0, 22):
            fb.polygon([(cx + ox - 12, cy + 4), (cx + ox + 12, cy + 4),
                        (cx + ox + 7, cy + 16), (cx + ox - 7, cy + 16)], colour)
        fb.hline(cx - 34, cx + 34, cy + 22, colour, 3)
    else:  # globe
        fb.ellipse(cx, cy, 24, 24, colour, 3)
        fb.ellipse(cx, cy, 10, 24, colour, 2)
        fb.hline(cx - 24, cx + 24, cy, colour, 2)


# (region, colour, icon, headline, body) — verified against AP / Reuters /
# BBC reporting of 5 December 2026 (see README.md for sources).
STORIES = [
    ("HORMUZ", (178, 34, 34), 0,
     "F-16 down; drone boat saves pilot",
     "A U.S. F-16 goes down near Hormuz; the pilot ejects and a drone boat picks him up."),
    ("G20", (120, 60, 10), 5,
     "Putin to skip Florida G20",
     "Trump says Putin will skip the Florida G20; Lavrov will lead Russia's team instead."),
    ("KOREA", (150, 90, 0), 2,
     "Yoon's jail term cut to 23 years",
     "An appeals court cuts Yoon Suk Yeol's term from 30 years to 23 over 2024 drone flights."),
    ("MARKETS", (20, 90, 70), 3,
     "India lifts rates to 6%",
     "India's central bank lifts its repo rate by 50 points to 6% to fight inflation."),
    ("ROME", (40, 70, 140), 1,
     "Rome opens ancient cistern",
     "The 2nd-century Sette Sale cistern, which fed the Baths of Trajan, opens to visitors."),
    ("THE WORLD", (90, 60, 130), 4,
     "Kennedy Center can close for 2 years",
     "A judge lets Trump shut the Kennedy Center; the EU presses Meta over scam ads."),
]


def draw_card(fb, x, y, w, h, idx):
    region, colour, kind, headline, body = STORIES[idx]
    fb.rounded_rect(x, y, x + w, y + h, 10, CARD, outline=(210, 200, 180))
    fb.rounded_rect(x, y, x + w, y + 8, 4, colour)
    # region chip
    chip_w = text_width(region, 3) + 18
    fb.rounded_rect(x + 16, y + 20, x + 16 + chip_w, y + 48, 6, colour)
    draw_text(fb, x + 25, y + 24, region, 3, (255, 255, 255), bold=True)
    # icon top-right, clear of the headline and body text below it
    icon(fb, kind, x + w - 46, y + 34, colour)
    # headline (max 3 lines)
    lines = wrap(headline, 4, w - 32)[:3]
    ty = y + 60
    for ln in lines:
        draw_text(fb, x + 16, ty, ln, 4, INK, bold=True)
        ty += 30
    # body (max 5 lines)
    blines = wrap(body, 3, w - 32)[:5]
    ty += 6
    for ln in blines:
        draw_text(fb, x + 16, ty, ln, 3, MUTED)
        ty += 25


def png_bytes(fb):
    """Encode the framebuffer as a PNG (RGB8, filter 0 per row)."""
    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", fb.w, fb.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(fb.h):
        raw.append(0)
        raw += fb.buf[y * fb.w * 3:(y + 1) * fb.w * 3]
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    fb = Frame(W, H, BG)

    # Header
    fb.rect(0, 0, W, 118, NAVY)
    draw_text(fb, 32, 16, "THE WORLD IN ONE IMAGE", 6, (255, 255, 255), bold=True)
    draw_text(fb, 32, 74, "SATURDAY  \u00b7  5 DECEMBER 2026", 3, (200, 210, 225))

    # Subhead (two lines: the monospace font is wide)
    draw_text(fb, 32, 132, "Six stories that defined the day \u2014", 3, INK)
    draw_text(fb, 32, 158, "from Hormuz to Rome", 3, INK)
    fb.hline(32, W - 32, 190, (180, 170, 150), 2)

    # Grid: 2 columns x 3 rows
    gx, gy = 24, 202
    gw = (W - 2 * gx - 16) // 2
    gh = 247
    for i in range(6):
        cx = gx + (i % 2) * (gw + 16)
        cy = gy + (i // 2) * (gh + 16)
        draw_card(fb, cx, cy, gw, gh, i)

    # Footer
    draw_text(fb, 32, H - 34,
              "Sources: AP \u00b7 Reuters \u00b7 BBC \u00b7 Yonhap \u2014 5 Dec 2026",
              2, FOOTER)

    data = png_bytes(fb)
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not outdir:
        outdir = "/output" if os.path.isdir("/output") else "."
    out = os.path.join(outdir, "entry.png")
    with open(out, "wb") as f:
        f.write(data)
    digest = hashlib.sha256(data).hexdigest()
    print(f"wrote {out} sha256={digest} size={len(data)} bytes")


if __name__ == "__main__":
    sys.exit(main())
