#!/usr/bin/env python3
"""Front page for Friday 27 November 2026, drawn entirely in code.

Run from the entry directory:
    python3 draw.py        # writes entry.png next to this file

Grammar (what the Nov 25/26 winners share): masthead + big date +
three-story red subline + region chips + a "day in numbers" strip +
UTC timeline + 13 numbered feature cards, each with a drawn vector
scene + headline + detail + source + status tag, then a world map
with numbered pins, 22 one-line briefs, and a DATE CHECK footer
naming the earlier-day stories deliberately left out.

Every story on the page happened or was first reported on Friday
27 November 2026, verified against 2+ outlets (see ../research.md).
Disputed figures are never printed as single values; claims are
labelled CLAIM/REPORTED. No photos, no fonts fetched, no network.
Output is 1024x1024 and must stay under 1 MiB.
"""

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

PAGE_W, PAGE_H = 1024, 1024
PAD = 24

PAPER = (247, 243, 234)
INK = (22, 22, 22)
GREY = (96, 90, 80)
RED = (178, 26, 26)
NAVY = (16, 32, 60)
GOLD = (198, 148, 52)
RULE = (190, 182, 166)
HAIR = (226, 220, 206)
CARD = (255, 255, 255)
STRIP = (236, 230, 216)

REGION_COLORS = {
    "EUROPE": (32, 90, 140),
    "MIDDLE EAST": (192, 57, 43),
    "AFRICA": (30, 122, 52),
    "AMERICAS": (18, 38, 63),
    "ASIA-PACIFIC": (14, 124, 123),
    "ECONOMY": (122, 90, 0),
    "TECH": (106, 27, 154),
    "SPORT": (211, 84, 0),
    "SCIENCE & CULTURE": (194, 24, 123),
    "GLOBAL": (90, 90, 90),
}

DEJAVU = Path("/usr/share/fonts/truetype/dejavu")


def load_fonts():
    def f(name, size):
        return ImageFont.truetype(str(DEJAVU / name), size)

    return {
        "mast_kick": f("DejaVuSans-Bold.ttf", 13),
        "mast_meta": f("DejaVuSans.ttf", 11),
        "date": f("DejaVuSerif-Bold.ttf", 50),
        "subline": f("DejaVuSans-Bold.ttf", 13),
        "chip": f("DejaVuSans-Bold.ttf", 11),
        "num_big": f("DejaVuSans-Bold.ttf", 22),
        "num_lab": f("DejaVuSans.ttf", 9),
        "tl_label": f("DejaVuSans-Bold.ttf", 11),
        "tl": f("DejaVuSans.ttf", 11),
        "badge": f("DejaVuSans-Bold.ttf", 12),
        "kicker": f("DejaVuSans-Bold.ttf", 10),
        "kicker_sm": f("DejaVuSans-Bold.ttf", 9),
        "tag": f("DejaVuSans-Bold.ttf", 9),
        "head_lg": f("DejaVuSerif-Bold.ttf", 17),
        "detail_lg": f("DejaVuSans.ttf", 11),
        "head_sm": f("DejaVuSerif-Bold.ttf", 13),
        "detail_sm": f("DejaVuSans.ttf", 10),
        "source": f("DejaVuSans.ttf", 9),
        "why": f("DejaVuSans-Bold.ttf", 10),
        "why_t": f("DejaVuSans.ttf", 10),
        "map_head": f("DejaVuSans-Bold.ttf", 11),
        "map_lab": f("DejaVuSans.ttf", 9),
        "brief_head": f("DejaVuSans-Bold.ttf", 12),
        "brief": f("DejaVuSans-Bold.ttf", 11),
        "brief_src": f("DejaVuSans.ttf", 9),
        "foot": f("DejaVuSans.ttf", 10),
        "foot_b": f("DejaVuSans-Bold.ttf", 10),
        "scene_big": f("DejaVuSans-Bold.ttf", 15),
    }


# ---------------------------------------------------------------- text utils

def wrap(canvas, text, font, max_w):
    out = []
    for chunk in text.split("\n"):
        words = chunk.split()
        cur = ""
        for word in words:
            cand = f"{cur} {word}".strip()
            if canvas.textlength(cand, font=font) <= max_w:
                cur = cand
            else:
                if cur:
                    out.append(cur)
                cur = word
        if cur:
            out.append(cur)
    return out


def fit_text(canvas, text, font, max_w, max_lines, where):
    lines = wrap(canvas, text, font, max_w)
    if len(lines) > max_lines:
        raise SystemExit(f"{where}: {len(lines)} lines (max {max_lines}): {text!r}")
    for line in lines:
        if canvas.textlength(line, font=font) > max_w:
            raise SystemExit(f"{where}: line too wide: {line!r}")
    return lines


# ---------------------------------------------------------------- scenes
# Every scene draws flat vector art into the box (x, y, w, h). Scenes are
# deliberately simple shapes: at card size they must read in one glance.

def _sky(c, x, y, w, h, colour):
    c.rectangle([x, y, x + w, y + h], fill=colour)


def scene_storm(c, x, y, w, h):
    _sky(c, x, y, w, h, (28, 44, 66))
    # rain streaks
    for i in range(9):
        rx = x + 8 + i * (w - 16) // 9
        c.line([rx, y + 8, rx - 6, y + 26], fill=(150, 180, 220), width=2)
    # cloud + lightning
    c.ellipse([x + w // 2 - 34, y + 6, x + w // 2 + 34, y + 34], fill=(90, 100, 120))
    c.ellipse([x + w // 2 - 20, y + 2, x + w // 2 + 22, y + 26], fill=(120, 130, 150))
    c.polygon([(x + w // 2 + 6, y + 30), (x + w // 2 - 4, y + 52),
               (x + w // 2 + 4, y + 52), (x + w // 2 - 6, y + h - 8),
               (x + w // 2 + 10, y + 48), (x + w // 2 + 2, y + 48)],
              fill=(255, 220, 60))
    # dark houses
    for i, bh in enumerate((16, 24, 18)):
        hx = x + 10 + i * 26
        c.rectangle([hx, y + h - 8 - bh, hx + 20, y + h - 8], fill=(10, 14, 22))
        c.rectangle([hx + 6, y + h - 8 - bh + 6, hx + 10, y + h - 8 - bh + 10],
                    fill=(255, 210, 90))


def scene_gavel(c, x, y, w, h):
    _sky(c, x, y, w, h, NAVY)
    c.rectangle([x, y, x + 5, y + h], fill=GOLD)
    px = x + 46
    c.rectangle([px - 2, y + 12, px + 2, y + h - 14], fill=(214, 222, 235))
    c.line([px - 30, y + 16, px + 30, y + 16], fill=(214, 222, 235), width=3)
    for s in (-1, 1):
        sx = px + s * 26
        c.line([sx, y + 16, sx, y + 28], fill=(214, 222, 235), width=2)
        c.polygon([(sx - 11, y + 28), (sx + 11, y + 28), (sx, y + 40)],
                  fill=GOLD)
    c.rectangle([px - 14, y + h - 14, px + 14, y + h - 10], fill=(214, 222, 235))
    # gavel, right
    c.polygon([(x + w - 118, y + 10), (x + w - 62, y + 24),
               (x + w - 70, y + 40), (x + w - 126, y + 26)], fill=GOLD)
    c.polygon([(x + w - 96, y + 28), (x + w - 52, y + h - 4),
               (x + w - 60, y + h), (x + w - 104, y + 34)], fill=(150, 108, 32))


def scene_tanker(c, x, y, w, h):
    _sky(c, x, y, w, h, (38, 84, 110))
    wt = y + h - 18  # water top
    c.rectangle([x, wt, x + w, y + h], fill=(20, 52, 78))
    c.polygon([(x + 12, wt - 12), (x + w - 12, wt - 12),
               (x + w - 22, wt), (x + 22, wt)], fill=(120, 30, 30))
    for i in range(4):
        c.rectangle([x + 22 + i * 22, wt - 26, x + 40 + i * 22, wt - 12],
                    fill=((200, 120, 40), (40, 120, 90), (200, 190, 60),
                          (90, 110, 160))[i])
    # fire
    c.polygon([(x + w - 52, wt - 12), (x + w - 40, wt - 34),
               (x + w - 28, wt - 12)], fill=(255, 140, 30))
    c.polygon([(x + w - 46, wt - 12), (x + w - 38, wt - 26),
               (x + w - 32, wt - 12)], fill=(255, 210, 60))
    # spiked mine
    mx, my = x + 26, y + 18
    c.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=(30, 30, 30))
    for ang in range(0, 360, 45):
        dx = int(10 * math.cos(math.radians(ang)))
        dy = int(10 * math.sin(math.radians(ang)))
        c.line([mx, my, mx + dx, my + dy], fill=(30, 30, 30), width=2)


def scene_tower(c, x, y, w, h):
    _sky(c, x, y, w, h, (24, 28, 44))
    cx = x + w // 2
    c.polygon([(cx - 26, y + h), (cx - 26, y + 16), (cx, y + 4),
               (cx + 26, y + 16), (cx + 26, y + h)], fill=(90, 110, 150))
    for r in range(4):
        if y + 26 + r * 12 > y + h - 10:
            break
        for col in range(3):
            c.rectangle([cx - 18 + col * 13, y + 26 + r * 12,
                         cx - 10 + col * 13, y + 34 + r * 12],
                        fill=(255, 210, 90))
    # drone
    dx, dy = x + w - 52, y + 16
    c.ellipse([dx - 13, dy - 5, dx + 13, dy + 7], fill=(220, 220, 220))
    for sx, sy in ((-16, -8), (16, -8), (-16, 12), (16, 12)):
        c.ellipse([dx + sx - 6, dy + sy - 4, dx + sx + 6, dy + sy + 4],
                  fill=(180, 180, 180))
    c.polygon([(cx - 10, y + 24), (cx + 2, y + 6), (cx + 12, y + 24)],
              fill=(255, 120, 40))


def scene_jets(c, x, y, w, h):
    _sky(c, x, y, w, h, (90, 130, 170))
    for r in (18, 30, 42):
        c.arc([x + w - 60 - r, y + h - 10 - r, x + w - 60 + r, y + h - 10 + r],
              270, 360, fill=(255, 255, 255), width=2)
    c.polygon([(x + 16, y + 20), (x + 44, y + 28), (x + 16, y + 36)], fill=(40, 40, 40))
    c.polygon([(x + 30, y + 44), (x + 58, y + 52), (x + 30, y + 60)], fill=(60, 60, 60))
    c.ellipse([x + w // 2 - 14, y + h - 18, x + w // 2 + 14, y + h - 8],
              fill=(60, 120, 70))


def scene_chart(c, x, y, w, h):
    _sky(c, x, y, w, h, (18, 60, 38))
    # Rising line + bars; no fixed figure — the card text carries it.
    c.line([x + 10, y + h - 14, x + w // 2, y + 40, x + w - 16, y + 18],
           fill=(120, 220, 140), width=4)
    c.polygon([(x + w - 16, y + 18), (x + w - 30, y + 16), (x + w - 20, y + 30)],
              fill=(120, 220, 140))
    for i, bh in enumerate((14, 22, 18, 30)):
        c.rectangle([x + 14 + i * 16, y + h - 8 - bh, x + 26 + i * 16, y + h - 8],
                    fill=(90, 160, 110))


def scene_parliament(c, x, y, w, h):
    _sky(c, x, y, w, h, (20, 70, 50))
    c.rectangle([x + 14, y + 26, x + w - 14, y + h - 8], fill=(230, 225, 210))
    c.polygon([(x + 10, y + 26), (x + w // 2, y + 8), (x + w - 10, y + 26)],
              fill=(180, 170, 150))
    for i in range(4):
        c.rectangle([x + 22 + i * 20, y + 34, x + 30 + i * 20, y + h - 8],
                    fill=(90, 100, 80))


def scene_ships(c, x, y, w, h):
    _sky(c, x, y, w, h, (30, 70, 110))
    c.rectangle([x, y + h - 22, x + w, y + h], fill=(18, 44, 74))
    # floating bridge segments
    for i in range(5):
        c.rectangle([x + 12 + i * 26, y + h - 44, x + 34 + i * 26, y + h - 36],
                    fill=(200, 190, 160))
    # landing craft + barges
    c.polygon([(x + 16, y + h - 34), (x + 60, y + h - 34),
               (x + 52, y + h - 22), (x + 24, y + h - 22)], fill=(120, 120, 120))
    c.rectangle([x + w - 60, y + 14, x + w - 14, y + 34], fill=(70, 70, 70))
    c.rectangle([x + w - 52, y + 6, x + w - 22, y + 14], fill=(90, 90, 90))
    for i in range(3):
        c.line([x + 10, y + h - 16 + i * 5, x + w - 10, y + h - 16 + i * 5],
               fill=(140, 180, 220), width=2)


def scene_drone(c, x, y, w, h):
    _sky(c, x, y, w, h, (70, 50, 60))
    # dashed flight path
    for i in range(5):
        c.ellipse([x + 12 + i * 14, y + 14, x + 20 + i * 14, y + 18],
                  fill=(200, 200, 200))
    dx, dy = x + w - 46, y + 20
    c.ellipse([dx - 14, dy - 6, dx + 14, dy + 8], fill=(230, 230, 230))
    for sx, sy in ((-18, -10), (18, -10), (-18, 12), (18, 12)):
        c.ellipse([dx + sx - 7, dy + sy - 5, dx + sx + 7, dy + sy + 5],
                  fill=(170, 170, 170))
    # station below
    c.rectangle([x + 14, y + h - 26, x + w - 14, y + h - 8], fill=(40, 40, 46))
    c.rectangle([x + 20, y + h - 40, x + 44, y + h - 26], fill=(60, 60, 66))
    c.polygon([(x + w // 2 - 8, y + h - 26), (x + w // 2 + 8, y + h - 26),
               (x + w // 2, y + h - 44)], fill=(255, 120, 40))


def scene_fire(c, x, y, w, h):
    _sky(c, x, y, w, h, (60, 24, 20))
    # refinery towers (heights scale with the scene box)
    for i, b in enumerate((34, 48, 40)):
        bh = max(10, int(b * h / 72))
        tx = x + 14 + i * 24
        c.rectangle([tx, y + h - 12 - bh, tx + 14, y + h - 12], fill=(80, 80, 80))
        c.rectangle([tx + 4, y + h - 12 - bh - 8, tx + 10, y + h - 12 - bh],
                    fill=(110, 110, 110))
    # flames
    fx = x + w - 56
    c.polygon([(fx, y + h - 12), (fx + 12, y + h - 52), (fx + 24, y + h - 12)],
              fill=(255, 140, 30))
    c.polygon([(fx + 6, y + h - 12), (fx + 12, y + h - 36), (fx + 18, y + h - 12)],
              fill=(255, 210, 60))
    # smoke
    c.ellipse([x + w - 48, y + 4, x + w - 26, y + 24], fill=(150, 150, 150))
    c.ellipse([x + w - 38, y + 12, x + w - 16, y + 32], fill=(130, 130, 130))


def scene_trophy(c, x, y, w, h):
    _sky(c, x, y, w, h, (20, 90, 50))
    cx = x + w // 2
    top, mid = y + 8, y + h - 22
    c.polygon([(cx - 22, top), (cx + 22, top), (cx + 14, mid),
               (cx - 14, mid)], fill=(255, 210, 60))
    c.arc([cx - 34, top - 2, cx - 12, top + 24], 90, 270, fill=(255, 210, 60), width=4)
    c.arc([cx + 12, top - 2, cx + 34, top + 24], 270, 90, fill=(255, 210, 60), width=4)
    c.rectangle([cx - 4, mid, cx + 4, y + h - 10], fill=(255, 210, 60))
    c.rectangle([cx - 14, y + h - 10, cx + 14, y + h - 4], fill=(255, 210, 60))
    for i, col in enumerate(((0, 120, 60), (255, 210, 60), (200, 30, 30))):
        c.rectangle([x + 8 + i * 10, y + h - 12, x + 16 + i * 10, y + h - 4], fill=col)


def scene_scoreboard(c, x, y, w, h):
    _sky(c, x, y, w, h, NAVY)
    c.rectangle([x + 10, y + 10, x + w - 10, y + h - 10], fill=(10, 20, 40))
    c.text((x + w // 2, y + 12), "8-0", font=load_fonts()["scene_big"],
           fill=(255, 255, 255), anchor="ma")
    bx, by = x + w // 2, y + h - 14
    c.ellipse([bx - 9, by - 9, bx + 9, by + 9], fill=(255, 255, 255))
    c.polygon([(bx, by - 5), (bx + 5, by - 1), (bx + 3, by + 5),
               (bx - 3, by + 5), (bx - 5, by - 1)], fill=(20, 20, 20))


def scene_crown(c, x, y, w, h):
    _sky(c, x, y, w, h, (150, 40, 110))
    cx, cy = x + w // 2, y + h // 2 + 4
    c.polygon([(cx - 30, cy + 12), (cx - 30, cy - 12), (cx - 15, cy + 2),
               (cx, cy - 18), (cx + 15, cy + 2), (cx + 30, cy - 12),
               (cx + 30, cy + 12)], fill=(255, 210, 60))
    for px in (-30, 0, 30):
        c.ellipse([cx + px - 4, cy - 22, cx + px + 4, cy - 14], fill=(255, 240, 160))
    c.rectangle([cx - 30, cy + 12, cx + 30, cy + 18], fill=(200, 160, 30))


def scene_laptop(c, x, y, w, h):
    _sky(c, x, y, w, h, (60, 20, 20))
    c.rectangle([x + 18, y + 10, x + w - 18, y + h - 12], fill=(30, 30, 30))
    c.rectangle([x + 22, y + 14, x + w - 22, y + h - 16], fill=(180, 30, 30))
    c.polygon([(x + 12, y + h - 12), (x + w - 12, y + h - 12),
               (x + w - 6, y + h - 6), (x + 6, y + h - 6)], fill=(60, 60, 60))
    cx, cy = x + w // 2, y + (h // 2)
    half = 9
    c.polygon([(cx, cy - half), (cx + half, cy + half), (cx - half, cy + half)],
              fill=(255, 210, 60))
    c.text((cx, cy + 2), "!", font=load_fonts()["head_sm"], fill=(60, 20, 20),
           anchor="mm")


def scene_dusk(c, x, y, w, h):
    _sky(c, x, y, w, h, (70, 50, 60))
    for i, b in enumerate((26, 40, 30, 46, 34)):
        bh = max(8, int(b * h / 72))
        c.rectangle([x + 8 + i * 18, y + h - 14 - bh, x + 22 + i * 18, y + h - 14],
                    fill=(30, 26, 34))
    c.ellipse([x + w - 44, y + 6, x + w - 24, y + 26], fill=(160, 150, 150))
    c.ellipse([x + w - 36, y + 14, x + w - 16, y + 34], fill=(140, 130, 130))


def scene_mine(c, x, y, w, h):
    _sky(c, x, y, w, h, (52, 44, 30))
    # shaft mouth + headframe beam + water line; the card text carries figures
    c.rectangle([x + 12, y + 8, x + w - 12, y + 18], fill=(90, 76, 56))
    for i in range(3):
        c.rectangle([x + 20 + i * 30, y + 18, x + 28 + i * 30, y + h - 26],
                    fill=(70, 58, 40))
    c.ellipse([x + w // 2 - 30, y + h - 26, x + w // 2 + 30, y + h - 8],
              fill=(12, 10, 8))
    c.line([x + 8, y + h - 30, x + w - 8, y + h - 30], fill=(90, 140, 190), width=3)


def scene_quake(c, x, y, w, h):
    _sky(c, x, y, w, h, (24, 48, 66))
    # seismograph trace
    pts = []
    for i in range(0, w - 8, 6):
        amp = 4 if i < w // 3 or i > 2 * w // 3 else 22
        pts.append((x + 8 + i, y + h // 2 + (amp if (i // 6) % 2 else -amp)))
    c.line(pts, fill=(255, 210, 90), width=2)
    c.line([x + 8, y + h // 2, x + w - 8, y + h // 2], fill=(120, 150, 180), width=1)
    c.ellipse([x + w - 40, y + 8, x + w - 12, y + 36], fill=(200, 60, 40))
    c.text((x + w - 26, y + 22), "!", font=load_fonts()["scene_big"],
           fill=(255, 255, 255), anchor="mm")


def scene_satellite(c, x, y, w, h):
    _sky(c, x, y, w, h, (10, 14, 30))
    for i in range(24):
        sx = x + (i * 53) % (w - 6) + 3
        sy = y + (i * 29) % (h - 6) + 3
        c.ellipse([sx, sy, sx + 2, sy + 2], fill=(255, 255, 255))
    # planet arc, clipped to the scene box
    c.ellipse([x + 8, y + h - 22, x + 60, y + h - 2], fill=(60, 110, 160))
    # satellite
    cx, cy = x + w // 2 + 10, y + h // 2 - 6
    c.rectangle([cx - 26, cy - 6, cx - 8, cy + 6], fill=(40, 90, 160))
    c.rectangle([cx + 8, cy - 6, cx + 26, cy + 6], fill=(40, 90, 160))
    c.rectangle([cx - 8, cy - 8, cx + 8, cy + 8], fill=(220, 220, 220))
    c.line([cx, cy - 8, cx, cy - 18], fill=(220, 220, 220), width=2)
    c.ellipse([cx - 3, cy - 22, cx + 3, cy - 16], fill=(255, 210, 90))


def scene_factory(c, x, y, w, h):
    _sky(c, x, y, w, h, (28, 56, 44))
    # factory + chimney (roof peak and bars scale with the scene box)
    peak = y + max(10, h - 52)
    c.rectangle([x + 12, y + h - 34, x + w - 40, y + h - 8], fill=(70, 70, 70))
    c.polygon([(x + 12, y + h - 34), (x + w // 2 - 10, peak),
               (x + w - 40, y + h - 34)], fill=(90, 90, 90))
    c.rectangle([x + w - 34, y + 12, x + w - 22, y + h - 8], fill=(90, 90, 90))
    c.ellipse([x + w - 36, y + 4, x + w - 18, y + 18], fill=(200, 200, 200))
    # rising bars
    for i, b in enumerate((10, 18, 26, 36)):
        bh = max(6, int(b * h / 72))
        c.rectangle([x + 20 + i * 14, y + h - 12 - bh, x + 30 + i * 14, y + h - 12],
                    fill=(120, 220, 140))
    c.line([x + 16, y + max(6, h - 44), x + w - 44, y + max(6, h - 44)],
           fill=(255, 210, 90), width=2)


def scene_mic(c, x, y, w, h):
    _sky(c, x, y, w, h, (24, 40, 66))
    # podium + microphone (heights relative to h so it survives h=52)
    pt = y + h - 22  # podium top
    c.polygon([(x + w // 2 - 34, y + h - 4), (x + w // 2 - 26, pt),
               (x + w // 2 + 26, pt), (x + w // 2 + 34, y + h - 4)],
              fill=(90, 70, 50))
    c.rectangle([x + w // 2 - 26, pt - 4, x + w // 2 + 26, pt],
                fill=(120, 95, 65))
    c.rectangle([x + w // 2 - 2, y + 12, x + w // 2 + 2, pt - 4],
                fill=(200, 200, 200))
    c.ellipse([x + w // 2 - 9, y + 4, x + w // 2 + 9, y + 20], fill=(60, 60, 60))
    c.ellipse([x + w // 2 - 5, y + 8, x + w // 2 + 5, y + 16], fill=(220, 220, 220))
    # live dot
    c.ellipse([x + w - 20, y + 8, x + w - 12, y + 16], fill=(255, 60, 60))


def scene_flags(c, x, y, w, h):
    _sky(c, x, y, w, h, NAVY)
    # circle of EU stars
    cx, cy = x + w // 2 - 18, y + h // 2
    for i in range(12):
        ang = 2 * math.pi * i / 12 - math.pi / 2
        sx = cx + int(26 * math.cos(ang))
        sy = cy + int(26 * math.sin(ang))
        c.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(255, 210, 90))
    # flag bars, right
    for i, col in enumerate(((0, 90, 160), (255, 210, 90), (200, 30, 30))):
        c.rectangle([x + w - 44, y + 12 + i * 14, x + w - 12, y + 22 + i * 14],
                    fill=col)


def scene_cross(c, x, y, w, h):
    _sky(c, x, y, w, h, (120, 130, 140))
    # clinic building + red cross
    c.rectangle([x + 16, y + 22, x + w - 16, y + h - 8], fill=(235, 235, 230))
    c.rectangle([x + 16, y + 22, x + w - 16, y + 30], fill=(200, 60, 60))
    ccx, ccy = x + w // 2, y + h // 2 + 4
    c.rectangle([ccx - 5, ccy - 14, ccx + 5, ccy + 14], fill=(200, 30, 30))
    c.rectangle([ccx - 14, ccy - 5, ccx + 14, ccy + 5], fill=(200, 30, 30))
    for i in range(3):
        c.rectangle([x + 24 + i * 24, y + h - 20, x + 32 + i * 24, y + h - 12],
                    fill=(90, 110, 130))


def scene_bars(c, x, y, w, h):
    _sky(c, x, y, w, h, (30, 30, 36))
    # cell bars + small figure
    for i in range(6):
        bx = x + 12 + i * (w - 24) // 6
        c.rectangle([bx, y + 6, bx + 5, y + h - 6], fill=(120, 120, 130))
    fx = x + w // 2
    c.ellipse([fx - 8, y + h - 34, fx + 8, y + h - 18], fill=(200, 200, 200))
    c.polygon([(fx - 10, y + h - 18), (fx + 10, y + h - 18),
               (fx + 14, y + h - 6), (fx - 14, y + h - 6)], fill=(160, 160, 170))


def scene_plane(c, x, y, w, h):
    _sky(c, x, y, w, h, (70, 110, 160))
    # clouds
    for cx, cy in ((x + 18, y + 10), (x + w - 40, y + 14), (x + w // 2, y + 6)):
        c.ellipse([cx, cy, cx + 26, cy + 10], fill=(220, 230, 240))
    # plane silhouette, nose right, grounded low
    px, py = x + w // 2 - 10, y + h // 2 + 6
    c.polygon([(px - 46, py), (px + 40, py - 8), (px + 52, py - 2),
               (px + 40, py + 4), (px - 40, py + 8)], fill=(245, 245, 245))
    c.polygon([(px - 6, py - 2), (px + 6, py - 22), (px + 14, py - 2)],
              fill=(220, 220, 220))
    c.polygon([(px - 34, py + 2), (px - 26, py + 14), (px - 16, py + 2)],
              fill=(220, 220, 220))
    # red grounded stripe
    c.line([x + 8, y + h - 10, x + w - 8, y + h - 10], fill=(200, 30, 30), width=3)


SCENES = {
    "storm": scene_storm, "gavel": scene_gavel, "tanker": scene_tanker,
    "tower": scene_tower, "jets": scene_jets, "chart": scene_chart,
    "parliament": scene_parliament, "ships": scene_ships,
    "drone": scene_drone, "fire": scene_fire, "trophy": scene_trophy,
    "scoreboard": scene_scoreboard, "crown": scene_crown,
    "laptop": scene_laptop, "dusk": scene_dusk, "mine": scene_mine,
    "quake": scene_quake, "satellite": scene_satellite,
    "factory": scene_factory, "mic": scene_mic, "flags": scene_flags,
    "cross": scene_cross, "bars": scene_bars, "plane": scene_plane,
}

# ---------------------------------------------------------------- world map
# Coarse land mask, 64 cols x 32 rows (lon -180..180, lat ~75..-60).
# Dots only; pins sit on top. Approximate on purpose — it is a locator,
# and every pin number matches a feature card.

MAP_ROWS = [
    "................................................................",
    "....######......................................................",
    "...#########....................................................",
    "..############......####..####################..................",
    "..#############....#######..#######################.............",
    "...############....######...########################.............",
    "....##########......####.....######################.............",
    ".....########........##.......###################..............",
    "......######...................#################...............",
    ".......####.....................##############.................",
    ".......###.......##.............#############..................",
    "........##......####............###########....................",
    "...............######..........##########......................",
    "..............########.........#########.......................",
    ".............##########.........#######.........................",
    ".............#########...........#####..........................",
    "..............#######.............###...........................",
    "..............######..............##............................",
    "...............####............................................",
    "...............###.............................................",
    "................##.............................####............",
    "................#.............................######...........",
    "..............................................#######..........",
    "...............................................#####...........",
    "................................................###............",
    "................................................................",
    "................................................................",
    "................................................................",
    "................................................................",
    "................................................................",
    "................................................................",
    "................................................................",
]


def lonlat_to_xy(lon, lat, mx, my, mw, mh):
    fx = (lon + 180.0) / 360.0
    fy = (75.0 - lat) / 135.0
    return mx + fx * mw, my + fy * mh


# ---------------------------------------------------------------- data
# (number, region, place, tag, scene, headline, detail, source, lon, lat)
# Filled in after research consolidation; placeholder keeps the engine
# runnable for layout checks.
# Editorial "why it matters" line on the three large cards (the Nov 26 winner's
# most distinctive feature; keeps the hero cards from being headline-only).
WHY = {
    1: "The oil chokepoint is now a war zone.",
    2: "Kyiv pushes back as US tone shifts.",
    3: "Secularism law survives its big test.",
}

FEATURES = [
    (1, "MIDDLE EAST", "STRAIT OF HORMUZ", "REPORTED", "tanker",
     "US disables ship running Iran blockade",
     "CENTCOM says a jet hit the Pacific Archer; IRGC claims tankers struck mines.",
     "Al Jazeera \u00b7 AP", 57.0, 25.5),
    (2, "EUROPE", "KYIV", "CONFIRMED", "mic",
     "Zelenskyy: calling Putin \u2018friend\u2019 is strange",
     "In a BBC interview he calls Putin \u2018an aggressor, and a killer\u2019; Patriot delays cost lives.",
     "BBC \u00b7 Reuters", 30.5, 50.4),
    (3, "AMERICAS", "OTTAWA, CANADA", "OFFICIAL", "gavel",
     "Top court upholds Quebec secularism law",
     "Bill 21 largely valid under the notwithstanding clause; only the MNAs\u2019 face-cover rule falls.",
     "Reuters \u00b7 Al Jazeera", -75.7, 45.4),
    (4, "ASIA-PACIFIC", "WELLINGTON", "OFFICIAL", "parliament",
     "NZ hung parliament: coalition one short",
     "65 of 130 seats; Luxon needs Opportunity\u2019s seven.",
     "RNZ \u00b7 CNA", 174.8, -41.3),
    (5, "ECONOMY", "NEW YORK", "CONFIRMED", "chart",
     "Dow jumps on Black Friday",
     "Dow +1.2% to 50,775; Nasdaq +2.3%; best week since 2008.",
     "Barron\u2019s \u00b7 Reuters", -74.0, 40.7),
    (6, "ASIA-PACIFIC", "DACHENG BAY", "REPORTED", "ships",
     "China rehearses island landings off Taiwan",
     "Eight civilian vessels form an 800 m floating bridge.",
     "Reuters", 119.0, 25.0),
    (7, "EUROPE", "BRUSSELS", "CONFIRMED", "flags",
     "EU summit ends with no budget deal",
     "No budget deal; 24 of 27 back a \u20ac45bn Ukraine loan.",
     "AP \u00b7 DW", 4.35, 50.85),
    (8, "MIDDLE EAST", "GAZA CITY", "CONFIRMED", "cross",
     "Israeli strike kills two MSF watchmen",
     "Drone hits a marked MSF clinic; 17 staff dead since Oct 2023.",
     "MSF \u00b7 Al Jazeera", 34.45, 31.5),
    (9, "AFRICA", "MOMBASA, KENYA", "CONFIRMED", "bars",
     "Mackenzie guilty over 123 cult deaths",
     "Court: pastor ordered followers to fast to death.",
     "BBC \u00b7 Reuters", 39.65, -4.05),
    (10, "SPORT", "MANSFIELD, USA", "CONFIRMED", "scoreboard",
     "US women rout El Salvador 8-0",
     "Sanchez hat-trick in seven minutes seals the berth.",
     "AP \u00b7 Concacaf", -97.1, 32.6),
    (11, "ASIA-PACIFIC", "BOGOR, INDONESIA", "CONFIRMED", "mine",
     "Search called off at flooded gold mine",
     "Rescuers end the search; 13 confirmed dead, 14 still missing.",
     "AFP", 106.8, -6.6),
    (12, "AMERICAS", "ARENAL, COLOMBIA", "REPORTED", "drone",
     "Drone kills police officer in Arenal",
     "Second drone killing in two days; ELN suspected.",
     "La FM", -74.0, 8.7),
    (13, "ECONOMY", "BEIJING, CHINA", "OFFICIAL", "factory",
     "China industrial profits jump 20.1%",
     "Fastest pace since May; Jan-Oct profits up 16%.",
     "Xinhua \u00b7 Reuters", 116.4, 39.9),
]

# (number, region, headline, source)
BRIEFS = [
    (14, "EUROPE", "Germany passes record \u20ac556bn budget", "Reuters"),
    (15, "EUROPE", "Norse Atlantic files for bankruptcy", "AP"),
    (16, "EUROPE", "Poland signs $300m Palantir AI deal", "Reuters"),
    (17, "MIDDLE EAST", "Italy: Kuwait drone was Iranian-made", "Al Jazeera"),
    (18, "MIDDLE EAST", "Houthis claim 104 Saudi strikes", "Al Jazeera"),
    (19, "AFRICA", "Migrant boat found off El Hierro, 8-10 dead", "Reuters"),
    (20, "AFRICA", "Uganda to quit Lubero town in DR Congo", "BBC"),
    (21, "AMERICAS", "Mexico complains over DEA tip line", "Reuters"),
    (22, "AMERICAS", "Storm outages linger into Friday", "AP"),
    (23, "AMERICAS", "Peru swell peaks; ~96 ports closed", "Navy"),
    (24, "ASIA-PACIFIC", "Tokyo core inflation hits 2.9%", "Reuters"),
    (25, "ASIA-PACIFIC", "Bangkok refinery shut until January", "Xinhua"),
    (26, "ASIA-PACIFIC", "Duterte ICC trial opens Monday", "Reuters"),
    (27, "ECONOMY", "China stocks rally most in two years", "Reuters"),
    (28, "ECONOMY", "Brent holds near $96, up for the week", "Reuters"),
    (29, "TECH", "SAP confirms security incident", "Reuters"),
    (30, "TECH", "SpaceX up 4.8% after Musk share pledge", "Motley Fool"),
    (31, "TECH", "Unitree surges 19.9% after Goldman Sell", "SCMP"),
    (32, "SPORT", "Columbus knock Messi out of MLS playoffs", "AP"),
    (33, "SPORT", "NBA Cup field set; Spurs edge Lakers", "Reuters"),
    (34, "SCIENCE & CULTURE", "UNESCO marks first science day", "UNESCO"),
    (35, "GLOBAL", "OPEC+ meets Sunday as war clouds oil", "Reuters"),
]

CHIPS = [("EUROPE", 5), ("MIDDLE EAST", 4), ("AFRICA", 3), ("AMERICAS", 5),
         ("ASIA-PACIFIC", 6), ("ECONOMY", 4), ("TECH", 3), ("SPORT", 3),
         ("SCIENCE & CULTURE", 1), ("GLOBAL", 1)]

NUMBERS = [
    ("$149.5bn", "US goods trade gap, Oct"),
    ("65/130", "NZ coalition seats, 1 short"),
    ("20.1%", "China industrial profits, Oct"),
    ("\u20ac45bn", "Ukraine loan, 24 of 27 back it"),
    ("50,775", "Dow close, Black Friday"),
    ("8-0", "USWNT reach World Cup"),
]

TIMELINE = [
    ("00:30", "EU: no budget deal"),
    ("01:00", "NZ count"),
    ("13:30", "US trade gap"),
    ("17:15", "Arenal attack"),
    ("18:00", "Dow closes"),
]

SUBLINE = ("US jet disables blockade-runner  \u00b7  "
           "Canada upholds Bill 21  \u00b7  Dow +1.2% on Black Friday")

DATE_CHECK = ("Left out \u2014 earlier day: Kuwait drone attack itself (Thu 26 Nov) \u00b7 "
              "Thanksgiving storm landfall (Thu 26 Nov) \u00b7 Macy\u2019s parade move "
              "(Wed 25 Nov) \u00b7 Bangkok refinery fire (Thu 26 Nov) \u00b7 Niger attack "
              "(Thu 26 Nov) \u00b7 Jazan refinery strike (Thu 26 Nov) \u00b7 US tariff "
              "package (Tue 25 Nov) \u00b7 Duterte charges (trial Mon 30 Nov).")

HOW_SURE = ("HOW SURE: CONFIRMED = 2+ outlets \u00b7 OFFICIAL = on record \u00b7 REPORTED = wires "
            "\u00b7 CLAIM = one side\u2019s account.")

SOURCES_LINE = "Sources: Reuters, AP, Al Jazeera, BBC, AFP, Xinhua, RNZ, MSF, Barron\u2019s, Concacaf"


# ---------------------------------------------------------------- painters

def paint_masthead(c, fonts):
    c.text((PAD, 6), "THE WORLD IN ONE DAY", font=fonts["mast_kick"], fill=RED)
    c.text((PAGE_W - PAD, 7), "35 DATED STORIES  \u00b7  10 REGIONS  \u00b7  ALL FROM FRI 27 NOV 2026",
           font=fonts["mast_meta"], fill=GREY, anchor="ra")
    c.text((PAD, 18), "Friday 27 November 2026", font=fonts["date"], fill=INK)
    c.text((PAD, 74), SUBLINE, font=fonts["subline"], fill=RED)
    x = PAD
    y = 92
    for name, count in CHIPS:
        label = f"{name} {count}"
        w = int(c.textlength(label, font=fonts["chip"])) + 16
        c.rectangle([x, y, x + w, y + 18], fill=REGION_COLORS[name])
        c.text((x + 8, y + 3), label, font=fonts["chip"], fill="white")
        x += w + 5
    c.line([PAD, 116, PAGE_W - PAD, 116], fill=INK, width=2)


def paint_numbers(c, fonts, y):
    # Six big stats in one strip, separated by hairlines; labels one line.
    slot = (PAGE_W - 2 * PAD) // 6
    for i, (num, label) in enumerate(NUMBERS):
        x = PAD + i * slot
        c.text((x + 6, y), num, font=fonts["num_big"], fill=RED)
        fit_text(c, label, fonts["num_lab"], slot - 12, 1, f"number {i}")
        c.text((x + 6, y + 25), label, font=fonts["num_lab"], fill=GREY)
        if i:
            c.line([x, y + 2, x, y + 36], fill=HAIR, width=1)
    c.line([PAD, y + 40, PAGE_W - PAD, y + 40], fill=RULE, width=1)


def paint_timeline(c, fonts, y):
    c.text((PAD, y), "FRIDAY UTC", font=fonts["tl_label"], fill=RED)
    x = PAD + 96
    for time, label in TIMELINE:
        c.text((x, y), time, font=fonts["tl_label"], fill=INK)
        x += int(c.textlength(time, font=fonts["tl_label"])) + 5
        c.text((x, y), label, font=fonts["tl"], fill=GREY)
        x += int(c.textlength(label, font=fonts["tl"])) + 20
    c.line([PAD, y + 18, PAGE_W - PAD, y + 18], fill=RULE, width=1)


def paint_feature(c, fonts, x, y, w, h, num, region, place, tag, scene,
                  headline, detail, source, large):
    c.rectangle([x, y, x + w, y + h], fill=CARD, outline=RULE, width=1)
    rc = REGION_COLORS[region]
    c.rectangle([x, y, x + w, y + 4], fill=rc)
    c.ellipse([x + 8, y + 10, x + 28, y + 30], fill=rc)
    c.text((x + 18, y + 19), str(num), font=fonts["badge"], fill="white",
           anchor="mm")
    if large:
        kicker = f"{region} \u00b7 {place}"
        c.text((x + 33, y + 14), kicker, font=fonts["kicker"], fill=rc)
    else:
        short = {"SCIENCE & CULTURE": "SCI & CULTURE"}.get(region, region)
        c.text((x + 33, y + 15), short, font=fonts["kicker_sm"], fill=rc)
    tag_w = int(c.textlength(tag, font=fonts["tag"])) + 10
    c.rectangle([x + w - tag_w - 6, y + 10, x + w - 6, y + 26], fill=rc)
    c.text((x + w - tag_w // 2 - 6, y + 18), tag, font=fonts["tag"],
           fill="white", anchor="mm")
    scene_h = 52 if large else 50
    SCENES[scene](c, x + 1, y + 34, w - 2, scene_h)
    ty = y + 34 + scene_h + 6
    head_f = fonts["head_lg"] if large else fonts["head_sm"]
    det_f = fonts["detail_lg"] if large else fonts["detail_sm"]
    head_lines = fit_text(c, headline, head_f, w - 16, 2, f"card {num} headline")
    for line in head_lines:
        c.text((x + 8, ty), line, font=head_f, fill=INK)
        ty += 19 if large else 15
    det_lines = fit_text(c, detail, det_f, w - 16, 2, f"card {num} detail")
    for line in det_lines:
        c.text((x + 8, ty), line, font=det_f, fill=GREY)
        ty += 12 if large else 12
    if large and num in WHY:
        wy = y + h - 28
        c.text((x + 8, wy), "WHY IT MATTERS", font=fonts["why"], fill=RED)
        wx = x + 8 + int(c.textlength("WHY IT MATTERS  ", font=fonts["why"]))
        fit_text(c, WHY[num], fonts["why_t"], w - 16 - (wx - x - 8), 1,
                 f"card {num} why")
        c.text((wx, wy), WHY[num], font=fonts["why_t"], fill=INK)
    c.text((x + 8, y + h - 13), source, font=fonts["source"], fill=GREY)


def paint_map(c, fonts, x, y, w, h):
    c.text((x, y), "WHERE IT HAPPENED \u2014 PINS 1-13",
           font=fonts["map_head"], fill=INK)
    my = y + 18
    mh = h - 18 - 28
    # dotted land
    cols, rows = len(MAP_ROWS[0]), len(MAP_ROWS)
    dx = w / cols
    dy = mh / rows
    for r, row in enumerate(MAP_ROWS):
        for col, ch in enumerate(row):
            if ch == "#":
                px = x + col * dx + dx / 2
                py = my + r * dy + dy / 2
                c.ellipse([px - 1.6, py - 1.6, px + 1.6, py + 1.6],
                          fill=(150, 140, 120))
    # pins
    for (num, region, _place, _tag, _scene, _head, _det, _src, lon, lat) in FEATURES:
        px, py = lonlat_to_xy(lon, lat, x, my, w, mh)
        rc = REGION_COLORS[region]
        c.ellipse([px - 9, py - 9, px + 9, py + 9], fill=rc, outline="white",
                  width=1)
        c.text((px, py), str(num), font=fonts["tag"], fill="white", anchor="mm")
    # region legend, two short rows
    for li, row in enumerate([
            [("EUROPE", 5), ("MIDDLE EAST", 4), ("AFRICA", 3)],
            [("AMERICAS", 5), ("ASIA-PACIFIC", 6)]]):
        ly = y + h - 26 + li * 12
        lx = x
        for name, count in row:
            rc = REGION_COLORS[name]
            c.ellipse([lx, ly, lx + 8, ly + 8], fill=rc)
            lab = f"{name} ({count})"
            c.text((lx + 11, ly - 1), lab, font=fonts["map_lab"], fill=GREY)
            lx += int(c.textlength(lab, font=fonts["map_lab"])) + 18


def paint_briefs(c, fonts, x, y, w, h):
    c.text((x, y), "ALSO ON FRIDAY 27 NOVEMBER \u2014 22 MORE DATED BRIEFS",
           font=fonts["brief_head"], fill=INK)
    c.text((x + w, y), "10 REGIONS, MATCHED BY COLOUR", font=fonts["brief_src"],
           fill=GREY, anchor="ra")
    c.line([x, y + 18, x + w, y + 18], fill=INK, width=1)
    col_w = (w - 12) // 2
    row_h = 19
    for i, (num, region, headline, source) in enumerate(BRIEFS):
        col = i // 11
        row = i % 11
        bx = x + col * (col_w + 12)
        by = y + 24 + row * row_h
        rc = REGION_COLORS[region]
        c.rectangle([bx, by, bx + 20, by + 15], fill=rc)
        c.text((bx + 10, by + 7), str(num), font=fonts["tag"], fill="white",
               anchor="mm")
        max_w = col_w - 26 - int(c.textlength(source, font=fonts["brief_src"])) - 8
        fit_text(c, headline, fonts["brief"], max_w, 1, f"brief {num}")
        c.text((bx + 26, by + 2), headline, font=fonts["brief"], fill=INK)
        c.text((bx + col_w, by + 3), source, font=fonts["brief_src"],
               fill=GREY, anchor="ra")


def paint_footer(c, fonts, y):
    c.rectangle([PAD, y, PAD + 152, y + 16], fill=RED)
    c.text((PAD + 76, y + 8), "DATE CHECK \u2014 EXCLUDED", font=fonts["foot_b"],
           fill="white", anchor="mm")
    lines = fit_text(c, DATE_CHECK, fonts["foot"], PAGE_W - 2 * PAD - 162, 2,
                     "date-check")
    ty = y + 1
    for line in lines:
        c.text((PAD + 160, ty), line, font=fonts["foot"], fill=GREY)
        ty += 12
    c.text((PAD, PAGE_H - 14), HOW_SURE, font=fonts["foot"], fill=GREY)
    c.text((PAGE_W - PAD, PAGE_H - 14), SOURCES_LINE, font=fonts["foot"],
           fill=GREY, anchor="ra")


def build():
    fonts = load_fonts()
    page = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    c = ImageDraw.Draw(page)

    paint_masthead(c, fonts)
    paint_numbers(c, fonts, 122)
    paint_timeline(c, fonts, 168)

    gap = 8
    large_w = (PAGE_W - 2 * PAD - 2 * gap) // 3
    small_w = (PAGE_W - 2 * PAD - 4 * gap) // 5
    y = 192
    for i in range(3):
        paint_feature(c, fonts, PAD + i * (large_w + gap), y, large_w, 186,
                      *FEATURES[i][:8], large=True)
    y = 384
    for i in range(5):
        paint_feature(c, fonts, PAD + i * (small_w + gap), y, small_w, 162,
                      *FEATURES[i + 3][:8], large=False)
    y = 552
    for i in range(5):
        paint_feature(c, fonts, PAD + i * (small_w + gap), y, small_w, 162,
                      *FEATURES[i + 8][:8], large=False)

    by = 720
    bh = 236
    paint_map(c, fonts, PAD, by, 272, bh)
    paint_briefs(c, fonts, PAD + 272 + 12, by, PAGE_W - 2 * PAD - 272 - 12, bh)

    paint_footer(c, fonts, 962)

    out = Path(__file__).resolve().parent / "entry.png"
    page.save(out, optimize=True)
    print(f"wrote {out} ({out.stat().st_size} bytes, {PAGE_W}x{PAGE_H})")
    print(f"stories: 13 features + {len(BRIEFS)} briefs = "
          f"{13 + len(BRIEFS)}; chips sum {sum(n for _, n in CHIPS)}")


if __name__ == "__main__":
    build()
