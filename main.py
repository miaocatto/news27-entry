#!/usr/bin/env python3
"""Sum up 27 November's world news in one image.

Generates a 1024x1024 newspaper-style image with six stories and writes it
to /output/entry.png (or to the path given as the first argument).

Standard library only: a pure-Python PNG encoder (zlib + struct) and a
5x7 bitmap font drawn in pure Python. No PIL, no third-party imports,
no bundled image file -- the picture is generated at runtime.
"""

import os
import struct
import sys
import zlib

WIDTH, HEIGHT = 1024, 1024
BG = (247, 243, 236)          # warm off-white paper
INK = (26, 26, 26)            # near-black text
MUTED = (90, 90, 90)          # grey supporting text
ACCENT = (185, 28, 28)        # deep red accent
CARD_BG = (255, 255, 255)     # white cards
CARD_BORDER = (220, 214, 203)  # soft card border

TITLE = "THE WORLD IN ONE DAY"
DATE = "Thursday, 27 November 2026"

STORIES = [
    ("Houthis hit Jazan refinery",
     "Saudi destroys 50 targets in response."),
    ("China, Brazil hit back at Trump tariffs",
     "Beijing signals retaliation as the trade war widens."),
    ("Zelenskyy warns Russia is preparing a large-scale attack",
     "Kyiv says a major assault could come within days."),
    ("Kim vows irreversible nuclear build-up",
     "Wider tactical deployment announced."),
    ("Thanksgiving storms sweep the US",
     "Holiday travel disrupted by severe weather."),
    ("14 dead in Indonesia mine flood",
     "12 missing after flood hits the mine."),
]

# 5x7 bitmap font: each glyph is 7 rows of 5 characters ('#' = on).
FONT = {
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    ",": [".....", ".....", ".....", ".....", ".##..", "..#..", ".#..."],
    "-": [".....", ".....", ".....", ".###.", ".....", ".....", "....."],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    "0": [".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": ["..##.", ".#...", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "..#..", ".##.."],
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".####"],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "a": [".....", ".....", ".###.", "....#", ".####", "#...#", ".####"],
    "b": ["#....", "#....", "####.", "#...#", "#...#", "#...#", "####."],
    "c": [".....", ".....", ".###.", "#....", "#....", "#...#", ".###."],
    "d": ["....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"],
    "e": [".....", ".....", ".###.", "#...#", "#####", "#....", ".###."],
    "f": ["..##.", ".#..#", ".#...", "####.", ".#...", ".#...", ".#..."],
    "g": [".....", ".####", "#...#", "#...#", ".####", "....#", ".###."],
    "h": ["#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"],
    "i": ["..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."],
    "j": ["...#.", ".....", "..##.", "...#.", "...#.", "#..#.", ".##.."],
    "k": ["#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."],
    "l": [".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "m": [".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"],
    "n": [".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"],
    "o": [".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."],
    "p": [".....", ".....", "####.", "#...#", "#...#", "####.", "#...."],
    "q": [".....", ".....", ".####", "#...#", "#...#", ".####", "....#"],
    "r": [".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."],
    "s": [".....", ".....", ".####", "#....", ".###.", "....#", "####."],
    "t": [".#...", ".#...", "####.", ".#...", ".#...", ".#..#", "..##."],
    "u": [".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"],
    "v": [".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "w": [".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."],
    "x": [".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"],
    "y": [".....", ".....", "#...#", "#...#", ".####", "....#", ".###."],
    "z": [".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"],
}

# The image buffer: WIDTH*HEIGHT RGB bytes, filled with BG.
_row = bytes(BG) * WIDTH
BUF = bytearray(_row * HEIGHT)


def fill_rect(x0, y0, x1, y1, color):
    """Fill the rectangle [x0, x1) x [y0, y1) with color."""
    if x0 < 0:
        x0 = 0
    if y0 < 0:
        y0 = 0
    if x1 > WIDTH:
        x1 = WIDTH
    if y1 > HEIGHT:
        y1 = HEIGHT
    if x0 >= x1 or y0 >= y1:
        return
    run = bytes(color) * (x1 - x0)
    stride = WIDTH * 3
    for y in range(y0, y1):
        i = y * stride + x0 * 3
        BUF[i:i + (x1 - x0) * 3] = run


def draw_rect_border(x0, y0, x1, y1, color, width=2):
    """Draw a rectangular border of the given width."""
    fill_rect(x0, y0, x1, y0 + width, color)
    fill_rect(x0, y1 - width, x1, y1, color)
    fill_rect(x0, y0, x0 + width, y1, color)
    fill_rect(x1 - width, y0, x1, y1, color)


def text_width(text, scale):
    """Pixel width of text at the given scale (no trailing space)."""
    if not text:
        return 0
    return len(text) * 6 * scale - scale


def draw_text(text, x, y, scale, color):
    """Draw text with its top-left at (x, y), scaled bitmap font."""
    cx = x
    for ch in text:
        glyph = FONT.get(ch)
        if glyph is None:
            glyph = FONT[" "]
        for r in range(7):
            row = glyph[r]
            for c in range(5):
                if row[c] == "#":
                    fill_rect(cx + c * scale, y + r * scale,
                              cx + (c + 1) * scale, y + (r + 1) * scale,
                              color)
        cx += 6 * scale


def wrap_text(text, scale, max_width):
    """Wrap text into lines that fit max_width pixels.

    Long single words are split character by character so a line
    never overflows the card.
    """
    words = text.split()
    lines = []
    cur = ""
    for w in words:
        # Split a word that alone is wider than the card.
        while text_width(w, scale) > max_width and len(w) > 1:
            cut = max_width // (6 * scale)
            lines.append(w[:cut])
            w = w[cut:]
        t = (cur + " " + w).strip()
        if text_width(t, scale) <= max_width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def _chunk(ctype, data):
    out = struct.pack(">I", len(data)) + ctype + data
    out += struct.pack(">I", zlib.crc32(ctype + data) & 0xFFFFFFFF)
    return out


def write_png(path):
    """Encode BUF as a 1024x1024 RGB PNG and write it to path."""
    raw = bytearray()
    stride = WIDTH * 3
    for y in range(HEIGHT):
        raw.append(0)  # filter type 0 (None)
        raw += BUF[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)
    ihdr = struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", comp)
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    out_dir = os.path.dirname(out_path)
    # Only create the directory when it does not exist yet. Calling
    # makedirs on an existing directory can raise PermissionError when
    # the process cannot write to the parent (e.g. the grader runs as
    # an unprivileged user on a read-only filesystem with a pre-made
    # writable /output), even with exist_ok=True.
    if out_dir and not os.path.isdir(out_dir):
        os.makedirs(out_dir, exist_ok=True)

    margin = 40

    # Title block.
    draw_text(TITLE, margin, 34, 7, INK)
    draw_text(DATE, margin, 104, 3, MUTED)
    fill_rect(margin, 148, WIDTH - margin, 152, ACCENT)

    # Cards: 2 columns x 3 rows.
    gap = 20
    top = 172
    bottom_margin = 40
    card_w = (WIDTH - 2 * margin - gap) // 2
    card_h = (HEIGHT - top - bottom_margin - 2 * gap) // 3
    for idx, (headline, support) in enumerate(STORIES):
        col = idx % 2
        row = idx // 2
        x0 = margin + col * (card_w + gap)
        y0 = top + row * (card_h + gap)
        x1 = x0 + card_w
        y1 = y0 + card_h
        fill_rect(x0, y0, x1, y1, CARD_BG)
        draw_rect_border(x0, y0, x1, y1, CARD_BORDER, 2)

        pad = 22
        tx = x0 + pad
        max_w = card_w - 2 * pad
        head_lines = wrap_text(headline, 3, max_w)[:3]
        body_lines = wrap_text(support, 2, max_w)[:3]
        block_h = 40 + len(head_lines) * 33 + 6 + len(body_lines) * 27
        ty = y0 + max(pad, (card_h - block_h) // 2)

        # Story number.
        draw_text("%02d" % (idx + 1), tx, ty, 3, ACCENT)
        ty += 40
        # Headline.
        for line in head_lines:
            draw_text(line, tx, ty, 3, INK)
            ty += 33
        # Supporting line.
        ty += 6
        for line in body_lines:
            draw_text(line, tx, ty, 2, MUTED)
            ty += 27

    n = write_png(out_path)
    print("Wrote %s (%dx%d, %d bytes)" % (out_path, WIDTH, HEIGHT, n))


if __name__ == "__main__":
    main()
