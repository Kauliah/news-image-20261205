#!/usr/bin/env python3
"""Render the front page for Saturday 5 December 2026 as one 1024x1024 PNG.

Composition: a navy masthead naming the day, six story cards in a
two-column by three-row grid, and a footer line. Every card shows a
region/field tag, a small geometric mark, a two-line headline and one
factual line, so a reader who missed the day can tell what happened from
the picture alone. Flat colours throughout, keeping the file small and the
words readable when the picture is shrunk to about 300 pixels wide.

The six stories all happened or were first reported on 5 December 2026,
each checked against at least two independent sources before drawing.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

PAGE = 1024
PALETTE = {
    "paper": (246, 241, 231),
    "navy": (20, 38, 62),
    "navy_soft": (168, 192, 220),
    "ink": (20, 38, 62),
    "grey": (74, 85, 104),
    "card": (255, 255, 255),
    "edge": (216, 210, 196),
}
DEJAVU_DIR = "/usr/share/fonts/truetype/dejavu"
BOLD_TTF = os.path.join(DEJAVU_DIR, "DejaVuSans-Bold.ttf")
PLAIN_TTF = os.path.join(DEJAVU_DIR, "DejaVuSans.ttf")

MASTHEAD_H = 148
GRID_TOP = 164
CARD_H = 258
MARGIN = 16
GAP = 16
FOOTER_Y = 988


def load_font(path, size):
    return ImageFont.truetype(path, size)


def shrink_to_fit(draw, text, path, start_size, width):
    """Step the size down until the text fits inside `width`."""
    for size in range(start_size, 11, -2):
        candidate = load_font(path, size)
        if draw.textlength(text, font=candidate) <= width:
            return candidate
    return load_font(path, 12)


def split_text(draw, text, face, width, limit=3):
    """Greedy word wrap, keeping at most `limit` lines."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=face) <= width:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines[:limit]


# --- geometric marks, one per story ----------------------------------------

def paint_scales(draw, x, y, size, colour):
    """Balanced scales: upright, crossbar, two hanging pans."""
    cx = x + size // 2
    cy = y + size // 2
    draw.line((cx, cy - 40, cx, cy + 40), fill=colour, width=7)
    draw.line((cx - 38, cy - 28, cx + 38, cy - 28), fill=colour, width=7)
    draw.ellipse((cx - 7, cy - 47, cx + 7, cy - 33), fill=colour)
    for side in (-38, 38):
        draw.line((cx + side, cy - 28, cx + side - 15, cy + 4), fill=colour, width=4)
        draw.line((cx + side, cy - 28, cx + side + 15, cy + 4), fill=colour, width=4)
        draw.arc((cx + side - 17, cy - 4, cx + side + 17, cy + 20), 0, 180,
                 fill=colour, width=5)
    draw.line((cx - 28, cy + 40, cx + 28, cy + 40), fill=colour, width=7)


def paint_flame(draw, x, y, size, colour):
    """A flame: outer teardrop with a pale inner tongue, over a base line."""
    cx = x + size // 2
    cy = y + size // 2
    outer = [
        (cx - 30, cy + 36), (cx - 33, cy + 2), (cx - 21, cy - 24),
        (cx - 5, cy - 41), (cx + 5, cy - 44), (cx + 13, cy - 25),
        (cx + 27, cy - 5), (cx + 31, cy + 13), (cx + 29, cy + 36),
    ]
    draw.polygon(outer, fill=colour)
    inner = [
        (cx - 13, cy + 32), (cx - 14, cy + 11), (cx - 5, cy - 5),
        (cx + 3, cy - 13), (cx + 9, cy - 1), (cx + 13, cy + 13),
        (cx + 12, cy + 32),
    ]
    draw.polygon(inner, fill=(255, 255, 255))
    draw.line((x + 9, cy + 39, x + size - 9, cy + 39), fill=colour, width=5)


def paint_gate(draw, x, y, size, colour):
    """A barred gate: two rails and three uprights, a knob on top."""
    cx = x + size // 2
    cy = y + size // 2
    draw.line((x + 11, cy - 38, x + size - 11, cy - 38), fill=colour, width=6)
    draw.line((x + 11, cy + 38, x + size - 11, cy + 38), fill=colour, width=6)
    for offset in (-30, 0, 30):
        draw.line((cx + offset, cy - 38, cx + offset, cy + 38), fill=colour, width=7)
    draw.ellipse((cx - 6, cy - 46, cx + 6, cy - 34), fill=colour)


def paint_rock(draw, x, y, size, colour):
    """A cratered rock on its orbit ring, with a small moon beside it."""
    cx = x + size // 2
    cy = y + size // 2
    draw.ellipse((x + 7, y + 15, x + size - 7, y + size - 15), outline=colour, width=4)
    draw.ellipse((cx - 29, cy - 25, cx + 29, cy + 33), fill=colour)
    draw.ellipse((cx - 17, cy - 13, cx - 3, cy + 1), fill=(255, 255, 255))
    draw.ellipse((cx + 9, cy + 9, cx + 21, cy + 21), fill=(255, 255, 255))
    draw.ellipse((cx - 43, cy - 39, cx - 29, cy - 25), fill=colour)


def paint_drum(draw, x, y, size, colour):
    """A marble dropping into its drum: ball, thread, tapered drum, bell."""
    cx = x + size // 2
    cy = y + size // 2
    draw.ellipse((cx - 15, cy - 46, cx + 15, cy - 16), fill=colour)
    draw.line((cx, cy - 16, cx, cy - 2), fill=colour, width=4)
    draw.polygon([
        (x + 13, cy - 2), (x + size - 13, cy - 2),
        (x + size - 21, cy + 40), (x + 21, cy + 40),
    ], fill=colour)
    draw.ellipse((cx - 11, cy + 11, cx + 11, cy + 29), fill=(255, 255, 255))


def paint_alert(draw, x, y, size, colour):
    """A warning triangle holding an exclamation mark."""
    cx = x + size // 2
    cy = y + size // 2
    draw.polygon(
        [(cx, cy - 42), (cx + 42, cy + 34), (cx - 42, cy + 34)],
        outline=colour, width=7)
    draw.line((cx, cy - 20, cx, cy + 9), fill=colour, width=8)
    draw.ellipse((cx - 5, cy + 19, cx + 5, cy + 29), fill=colour)


# --- the day's stories ------------------------------------------------------
# Tag, accent colour, mark painter, headline lines, one factual line.
# Figures checked in at least two independent sources each.

STORIES = [
    {
        "tag": "USA \u00b7 JUSTICE",
        "accent": (30, 90, 140),
        "mark": paint_scales,
        "head": ["HASAN EXECUTED BY", "FIRING SQUAD"],
        "body": "Fort Hood shooter executed; first military execution in 65 years.",
    },
    {
        "tag": "CHINA \u00b7 DISASTER",
        "accent": (178, 58, 44),
        "mark": paint_flame,
        "head": ["TUNNEL FIRE KILLS", "26 IN CHINA"],
        "body": "Truck tyre fire traps a bus in Fujian's Jikeng Tunnel; 26 dead.",
    },
    {
        "tag": "PAKISTAN \u00b7 CONFLICT",
        "accent": (140, 40, 40),
        "mark": paint_gate,
        "head": ["GUNMEN SEIZE 30", "HOSTAGES AT MINE"],
        "body": "Five killed in raid on Reko Diq copper-gold camp; 950 rescued.",
    },
    {
        "tag": "SPACE \u00b7 SCIENCE",
        "accent": (90, 60, 150),
        "mark": paint_rock,
        "head": ["TIANWEN-2 SAMPLES", "ASTEROID"],
        "body": "China's first asteroid samples; Kamo'oalewa, smallest body sampled.",
    },
    {
        "tag": "AFRICA \u00b7 POLITICS",
        "accent": (30, 110, 70),
        "mark": paint_drum,
        "head": ["GAMBIA VOTES", "WITH MARBLES"],
        "body": "1.14m voters drop marbles in drums; Barrow seeks a third term.",
    },
    {
        "tag": "UK \u00b7 SECURITY",
        "accent": (14, 120, 120),
        "mark": paint_alert,
        "head": ["MI6 CHIEF WARNS", "OF AI RISKS"],
        "body": "Metreweli warns in Doha: AI could speed weapons and cyber attacks.",
    },
]


def card_origin(column, row):
    """Top-left corner of the card at grid position (column, row)."""
    cell_w = (PAGE - 2 * MARGIN - GAP) // 2
    x0 = MARGIN + column * (cell_w + GAP)
    y0 = GRID_TOP + row * (CARD_H + GAP)
    return x0, y0, x0 + cell_w, y0 + CARD_H


def paint_masthead(draw):
    draw.rectangle((0, 0, PAGE, MASTHEAD_H), fill=PALETTE["navy"])
    date_face = shrink_to_fit(draw, "5 DECEMBER 2026", BOLD_TTF, 88, PAGE - 80)
    draw.text((PAGE // 2, 62), "5 DECEMBER 2026", font=date_face,
              fill=(255, 255, 255), anchor="mm")
    sub_face = load_font(PLAIN_TTF, 30)
    draw.text(
        (PAGE // 2, 116),
        "S A T U R D A Y   \u00b7   T H E   W O R L D   I N   O N E   I M A G E",
        font=sub_face, fill=PALETTE["navy_soft"], anchor="mm")


def paint_card(draw, story, column, row):
    x0, y0, x1, y1 = card_origin(column, row)
    accent = story["accent"]
    draw.rectangle((x0, y0, x1, y1), fill=PALETTE["card"],
                   outline=PALETTE["edge"], width=2)
    draw.rectangle((x0, y0, x1, y0 + 8), fill=accent)
    story["mark"](draw, x0 + 18, y0 + 46, 104, accent)
    text_x = x0 + 140
    text_w = x1 - text_x - 18
    tag_face = load_font(BOLD_TTF, 25)
    draw.text((text_x, y0 + 30), story["tag"], font=tag_face, fill=accent)
    longest = max(story["head"], key=len)
    head_face = shrink_to_fit(draw, longest, BOLD_TTF, 40, text_w)
    line_y = y0 + 64
    for line in story["head"]:
        draw.text((text_x, line_y), line, font=head_face, fill=PALETTE["ink"])
        line_y += 44
    body_face = load_font(PLAIN_TTF, 25)
    wrapped = split_text(draw, story["body"], body_face, text_w)
    body_y = y0 + 158
    for line in wrapped:
        draw.text((text_x, body_y), line, font=body_face, fill=PALETTE["grey"])
        body_y += 29


def paint_footer(draw):
    foot_face = load_font(PLAIN_TTF, 26)
    draw.text(
        (PAGE // 2, FOOTER_Y),
        "Every story above happened or was first reported on 5 December 2026.",
        font=foot_face, fill=PALETTE["grey"], anchor="mm")


def main():
    image = Image.new("RGB", (PAGE, PAGE), PALETTE["paper"])
    draw = ImageDraw.Draw(image)
    paint_masthead(draw)
    for index, story in enumerate(STORIES):
        paint_card(draw, story, index % 2, index // 2)
    paint_footer(draw)
    here = os.path.dirname(os.path.abspath(__file__))
    target = os.path.join(here, "entry.png")
    image.save(target, "PNG", optimize=True)
    print(target, os.path.getsize(target), "bytes")


if __name__ == "__main__":
    main()
