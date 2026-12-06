#!/usr/bin/env python3
"""Draw the 5 December 2026 world-news image (1024x1024 PNG).

Broadsheet layout: a navy masthead naming the day, then six story panels
in a 2x3 grid, one per verified story of the day, each with a simple
geometric icon, a region/field tag, a short self-contained headline and one
factual line. Flat colours only, so the file stays small and every word
stays legible when shrunk to about 300 pixels wide. All six stories
happened or were first reported on Saturday 5 December 2026, each verified
against at least two independent sources (AP, Reuters, CCTV/Xinhua via
major outlets, CNSA, Africa CDC reporting via wire services). Written fresh
for this bounty; no starter image reused.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
CREAM = (246, 241, 231)
NAVY = (20, 38, 62)
NAVY_LIGHT = (168, 192, 220)
INK = (20, 38, 62)
GREY = (74, 85, 104)
CARD = (255, 255, 255)
BORDER = (216, 210, 196)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
REG = os.path.join(FONT_DIR, "DejaVuSans.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def fit(draw, text, path, size, max_w):
    """Largest font size at or below `size` that fits `max_w`."""
    while size > 12:
        f = font(path, size)
        if draw.textlength(text, font=f) <= max_w:
            return f
        size -= 2
    return font(path, 12)


def wrap(draw, text, f, max_w, max_lines=3):
    """Split text into lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=f) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines[:max_lines]


# --- icons: simple geometric drawings, one per story -----------------------

def icon_scales(d, x, y, s, color):
    # scales of justice: post, crossbar, two hanging pans
    cx, cy = x + s // 2, y + s // 2
    d.line([(cx, cy - 42), (cx, cy + 42)], fill=color, width=6)
    d.line([(cx - 40, cy - 30), (cx + 40, cy - 30)], fill=color, width=6)
    d.ellipse([cx - 6, cy - 48, cx + 6, cy - 36], fill=color)
    for dx in (-40, 40):
        d.line([(cx + dx, cy - 30), (cx + dx - 16, cy + 6)], fill=color, width=4)
        d.line([(cx + dx, cy - 30), (cx + dx + 16, cy + 6)], fill=color, width=4)
        d.arc([cx + dx - 18, cy - 2, cx + dx + 18, cy + 22], 0, 180, fill=color, width=5)
    d.line([(cx - 30, cy + 42), (cx + 30, cy + 42)], fill=color, width=6)


def icon_flame(d, x, y, s, color):
    # flame: filled teardrop outline with a cream inner flame
    cx, cy = x + s // 2, y + s // 2
    outer = [(cx - 32, cy + 38), (cx - 34, cy + 4), (cx - 22, cy - 22),
             (cx - 6, cy - 40), (cx + 4, cy - 46), (cx + 12, cy - 26),
             (cx + 28, cy - 6), (cx + 32, cy + 14), (cx + 30, cy + 38)]
    d.polygon(outer, fill=color)
    inner = [(cx - 14, cy + 34), (cx - 15, cy + 12), (cx - 6, cy - 4),
             (cx + 2, cy - 14), (cx + 8, cy - 2), (cx + 14, cy + 14),
             (cx + 13, cy + 34)]
    d.polygon(inner, fill=(255, 255, 255))
    d.line([(x + 8, cy + 40), (x + s - 8, cy + 40)], fill=color, width=5)


def icon_bars(d, x, y, s, color):
    # hostage bars: a barred gate, three vertical bars and two rails
    cx, cy = x + s // 2, y + s // 2
    d.line([(x + 10, cy - 40), (x + s - 10, cy - 40)], fill=color, width=6)
    d.line([(x + 10, cy + 40), (x + s - 10, cy + 40)], fill=color, width=6)
    for dx in (-32, 0, 32):
        d.line([(cx + dx, cy - 40), (cx + dx, cy + 40)], fill=color, width=7)
    d.ellipse([cx - 6, cy - 48, cx + 6, cy - 36], fill=color)


def icon_asteroid(d, x, y, s, color):
    # asteroid: cratered rock on an orbit ring
    cx, cy = x + s // 2, y + s // 2
    d.ellipse([x + 6, y + 14, x + s - 6, y + s - 14], outline=color, width=4)
    d.ellipse([cx - 30, cy - 26, cx + 30, cy + 34], fill=color)
    d.ellipse([cx - 18, cy - 14, cx - 4, cy + 0], fill=(255, 255, 255))
    d.ellipse([cx + 8, cy + 8, cx + 20, cy + 20], fill=(255, 255, 255))
    d.ellipse([cx - 44, cy - 40, cx - 30, cy - 26], fill=color)


def icon_marble(d, x, y, s, color):
    # marble dropping into a drum: circle above a wide drum with a bell
    cx, cy = x + s // 2, y + s // 2
    d.ellipse([cx - 16, cy - 48, cx + 16, cy - 16], fill=color)
    d.line([(cx, cy - 16), (cx, cy - 2)], fill=color, width=4)
    d.polygon([(x + 12, cy - 2), (x + s - 12, cy - 2),
               (x + s - 22, cy + 42), (x + 22, cy + 42)], fill=color)
    d.ellipse([cx - 12, cy + 12, cx + 12, cy + 30], fill=(255, 255, 255))


def icon_warning(d, x, y, s, color):
    # warning triangle with an exclamation mark
    cx, cy = x + s // 2, y + s // 2
    d.polygon([(cx, cy - 44), (cx + 44, cy + 36), (cx - 44, cy + 36)],
              outline=color, width=7)
    d.line([(cx, cy - 22), (cx, cy + 10)], fill=color, width=8)
    d.ellipse([cx - 5, cy + 20, cx + 5, cy + 30], fill=color)


# --- stories: (tag, tag colour, icon, headline, factual line) --------------
# Every figure below was verified in at least two independent sources.

STORIES = [
    ("USA \u00b7 JUSTICE", (30, 90, 140), icon_scales,
     "HASAN EXECUTED BY\nFIRING SQUAD",
     "Fort Hood shooter executed; first military execution in 65 years."),
    ("CHINA \u00b7 DISASTER", (178, 58, 44), icon_flame,
     "TUNNEL FIRE KILLS\n26 IN CHINA",
     "Truck tyre fire traps a bus in Fujian's Jikeng Tunnel; 26 dead."),
    ("PAKISTAN \u00b7 CONFLICT", (140, 40, 40), icon_bars,
     "GUNMEN SEIZE 30\nHOSTAGES AT MINE",
     "Five killed in raid on Reko Diq copper-gold camp; 950 rescued."),
    ("SPACE \u00b7 SCIENCE", (90, 60, 150), icon_asteroid,
     "TIANWEN-2 SAMPLES\nASTEROID",
     "China's first asteroid samples; Kamo'oalewa, smallest body sampled."),
    ("AFRICA \u00b7 POLITICS", (30, 110, 70), icon_marble,
     "GAMBIA VOTES\nWITH MARBLES",
     "1.14m voters drop marbles in drums; Barrow seeks a third term."),
    ("UK \u00b7 SECURITY", (14, 120, 120), icon_warning,
     "MI6 CHIEF WARNS\nOF AI RISKS",
     "Metreweli warns in Doha: AI could speed weapons and cyber attacks."),
]


def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    # --- masthead ----------------------------------------------------------
    d.rectangle([0, 0, W, 148], fill=NAVY)
    f_date = fit(d, "5 DECEMBER 2026", BOLD, 88, W - 80)
    d.text((W // 2, 62), "5 DECEMBER 2026", font=f_date, fill=(255, 255, 255),
           anchor="mm")
    f_sub = font(REG, 30)
    d.text((W // 2, 116), "S A T U R D A Y   \u00b7   T H E   W O R L D   I N   O N E   I M A G E",
           font=f_sub, fill=NAVY_LIGHT, anchor="mm")

    # --- grid --------------------------------------------------------------
    margin, gap = 16, 16
    top = 164
    cell_w = (W - 2 * margin - gap) // 2
    cell_h = 258
    for i, (tag, tag_color, icon, headline, sub) in enumerate(STORIES):
        col, row = i % 2, i // 2
        x0 = margin + col * (cell_w + gap)
        y0 = top + row * (cell_h + gap)
        x1, y1 = x0 + cell_w, y0 + cell_h
        d.rectangle([x0, y0, x1, y1], fill=CARD, outline=BORDER, width=2)
        d.rectangle([x0, y0, x1, y0 + 8], fill=tag_color)
        # icon, left column of the card
        icon(d, x0 + 18, y0 + 46, 104, tag_color)
        tx = x0 + 140
        tw = x1 - tx - 18
        f_tag = font(BOLD, 25)
        d.text((tx, y0 + 30), tag, font=f_tag, fill=tag_color)
        # headline, up to two lines
        f_head = fit(d, max(headline.split("\n"), key=len), BOLD, 40, tw)
        hy = y0 + 64
        for line in headline.split("\n"):
            d.text((tx, hy), line, font=f_head, fill=INK)
            hy += 44
        # factual line, wrapped, grey
        f_sub2 = font(REG, 25)
        lines = wrap(d, sub, f_sub2, tw, max_lines=3)
        sy = y0 + 158
        for line in lines:
            d.text((tx, sy), line, font=f_sub2, fill=GREY)
            sy += 29

    # --- footer ------------------------------------------------------------
    f_foot = font(REG, 26)
    d.text((W // 2, 988),
           "Every story above happened or was first reported on 5 December 2026.",
           font=f_foot, fill=GREY, anchor="mm")

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=True)
    print(out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
