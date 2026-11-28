#!/usr/bin/env python3
"""Sum up 27 November's world news in one image.

Generates a 1024x1024 newspaper-style image with six stories and writes it
to /output/entry.png (or to the path given as the first argument).
"""

import os
import sys
from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1024, 1024
BG = (247, 243, 236)          # warm off-white paper
INK = (26, 26, 26)            # near-black text
MUTED = (90, 90, 90)          # grey supporting text
ACCENT = (185, 28, 28)        # deep red accent
CARD_BG = (255, 255, 255)     # white cards
CARD_BORDER = (220, 214, 203) # soft card border

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def load_font(name, size):
    path = os.path.join(FONT_DIR, name)
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


TITLE_FONT = load_font("DejaVuSans-Bold.ttf", 56)
DATE_FONT = load_font("DejaVuSans.ttf", 28)
NUM_FONT = load_font("DejaVuSans-Bold.ttf", 26)
HEAD_FONT = load_font("DejaVuSans-Bold.ttf", 27)
BODY_FONT = load_font("DejaVuSans.ttf", 21)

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


def wrap_text(draw, text, font, max_width):
    """Wrap text into lines that fit max_width pixels."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    img = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(img)

    # --- Title block ---
    margin = 40
    title = "THE WORLD IN ONE DAY"
    date = "Thursday, 27 November 2026"
    draw.text((margin, 34), title, font=TITLE_FONT, fill=INK)
    draw.text((margin, 104), date, font=DATE_FONT, fill=MUTED)
    draw.line([(margin, 148), (WIDTH - margin, 148)], fill=ACCENT, width=4)

    # --- Cards: 2 columns x 3 rows ---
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

        draw.rounded_rectangle([x0, y0, x1, y1], radius=14,
                               fill=CARD_BG, outline=CARD_BORDER, width=2)

        pad = 22
        tx = x0 + pad
        max_w = card_w - 2 * pad

        # Compute the text block first so it can be vertically centred.
        head_lines = wrap_text(draw, headline, HEAD_FONT, max_w)
        body_lines = wrap_text(draw, support, BODY_FONT, max_w)
        block_h = 40 + len(head_lines) * 33 + 6 + len(body_lines) * 27
        ty = y0 + max(pad, (card_h - block_h) // 2)

        # story number
        num = f"{idx + 1:02d}"
        draw.text((tx, ty), num, font=NUM_FONT, fill=ACCENT)
        ty += 40

        # headline, wrapped
        for line in head_lines:
            draw.text((tx, ty), line, font=HEAD_FONT, fill=INK)
            ty += 33

        # supporting line, wrapped
        ty += 6
        for line in body_lines:
            draw.text((tx, ty), line, font=BODY_FONT, fill=MUTED)
            ty += 27

    img.save(out_path, "PNG")
    print(f"Wrote {out_path} ({WIDTH}x{HEIGHT})")


if __name__ == "__main__":
    main()
