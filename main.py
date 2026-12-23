#!/usr/bin/env python3
"""Corgi astronaut slurping ramen in zero gravity.

Original procedural illustration drawn with Pillow only.
No network, external assets, or fonts. Rendered at 2x and
downscaled to the required 1024x1024 PNG.
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw

S = 2
W = H = 1024 * S
OUTLINE = (38, 34, 64, 255)


def p(v):
    return v * S


def box(x0, y0, x1, y1):
    return [p(x0), p(y0), p(x1), p(y1)]


def pts(seq):
    return [(p(x), p(y)) for x, y in seq]


def bezier(a, b, c, d, n=48):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        x = u**3 * a[0] + 3 * u * u * t * b[0] + 3 * u * t * t * c[0] + t**3 * d[0]
        y = u**3 * a[1] + 3 * u * u * t * b[1] + 3 * u * t * t * c[1] + t**3 * d[1]
        out.append((x, y))
    return out


def curve(d, seq, fill, width):
    d.line(pts(seq), fill=fill, width=p(width), joint="curve")
    for x, y in (seq[0], seq[-1]):
        r = width / 2
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill)


def star(d, cx, cy, r, fill, rot=-math.pi / 2):
    seq = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.45
        a = rot + i * math.pi / 5
        seq.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts(seq), fill=fill)


def sparkle(d, cx, cy, r, fill):
    d.polygon(pts([(cx, cy - r), (cx + r * .22, cy - r * .22),
                   (cx + r, cy), (cx + r * .22, cy + r * .22),
                   (cx, cy + r), (cx - r * .22, cy + r * .22),
                   (cx - r, cy), (cx - r * .22, cy - r * .22)]), fill=fill)


def droplet(d, cx, cy, r, fill=(150, 220, 255, 220)):
    d.ellipse(box(cx - r, cy - r * .82, cx + r, cy + r * .82),
              fill=fill, outline=(235, 250, 255, 255), width=p(2))
    d.ellipse(box(cx - r * .45, cy - r * .45, cx - r * .05, cy - r * .05),
              fill=(255, 255, 255, 230))


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.environ.get("OUTPUT_DIR", "/output"), "entry.png")
    rng = random.Random(20261223)
    img = Image.new("RGBA", (W, H), (18, 24, 66, 255))
    d = ImageDraw.Draw(img, "RGBA")

    # Deep-space / cabin background, vertical gradient.
    for y in range(1024):
        t = y / 1023
        col = (int(16 + 22 * t), int(24 + 30 * t), int(68 + 42 * (1 - t)), 255)
        d.line([(0, p(y)), (W, p(y) + S)], fill=col, width=S)
    # Cabin wall panels (left and bottom).
    d.rounded_rectangle(box(-40, 690, 360, 1060), radius=p(36),
                        fill=(48, 74, 104, 255), outline=(92, 128, 160, 255), width=p(5))
    d.rounded_rectangle(box(24, 742, 300, 930), radius=p(24),
                        fill=(39, 62, 92, 255), outline=(82, 116, 150, 255), width=p(4))
    for x, y, c in [(70, 790, (255, 105, 105)), (125, 790, (255, 205, 80)),
                    (180, 790, (110, 235, 170)), (70, 850, (120, 200, 255))]:
        d.ellipse(box(x - 17, y - 17, x + 17, y + 17), fill=c + (255,), outline=OUTLINE, width=p(3))
        d.ellipse(box(x - 7, y - 9, x + 2, y), fill=(255, 255, 255, 200))
    for x in range(40, 330, 58):
        d.ellipse(box(x, 975, x + 12, 987), fill=(150, 185, 215, 255))

    # Stars everywhere (window will cover its own field with brighter ones).
    for _ in range(170):
        x, y = rng.uniform(0, 1024), rng.uniform(0, 1024)
        r = rng.uniform(1.2, 3.4)
        a = rng.randint(90, 255)
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=(255, 250, 220, a))
    for x, y, r in [(92, 118, 22), (205, 300, 15), (930, 92, 18), (70, 560, 14)]:
        sparkle(d, x, y, r, (255, 240, 170, 235))

    # --- Big round window with Earth, upper right ---
    wx, wy, wr = 690, 348, 322
    d.ellipse(box(wx - wr - 34, wy - wr - 34, wx + wr + 34, wy + wr + 34),
              fill=(112, 132, 158, 255), outline=OUTLINE, width=p(8))
    d.ellipse(box(wx - wr - 16, wy - wr - 16, wx + wr + 16, wy + wr + 16),
              fill=(178, 198, 220, 255), outline=(70, 92, 124, 255), width=p(4))
    # Clip Earth scene to the window glass.
    glass = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g = ImageDraw.Draw(glass, "RGBA")
    g.ellipse(box(wx - wr, wy - wr, wx + wr, wy + wr), fill=(10, 18, 58, 255))
    for _ in range(150):
        x, y = rng.uniform(wx - wr, wx + wr), rng.uniform(wy - wr, wy + wr)
        if (x - wx) ** 2 + (y - wy) ** 2 < (wr - 8) ** 2:
            r = rng.uniform(1, 3.2)
            g.ellipse(box(x - r, y - r, x + r, y + r), fill=(255, 255, 240, rng.randint(120, 255)))
    # Earth: huge sphere low in the window.
    ex, ey, er = 705, 760, 430
    g.ellipse(box(ex - er - 18, ey - er - 18, ex + er + 18, ey + er + 18),
              fill=(110, 205, 255, 90))
    g.ellipse(box(ex - er, ey - er, ex + er, ey + er),
              fill=(45, 130, 225, 255), outline=(170, 230, 255, 255), width=p(6))
    # Continents.
    for cx, cy, rw, rh in [(560, 505, 115, 72), (640, 465, 78, 52), (505, 555, 70, 48),
                           (825, 520, 105, 78), (760, 470, 66, 46), (885, 585, 62, 50),
                           (640, 650, 82, 52)]:
        g.ellipse(box(cx - rw, cy - rh, cx + rw, cy + rh), fill=(74, 190, 120, 255))
    # Clouds: soft white swirls.
    for cx, cy, rw in [(540, 470, 105), (800, 530, 125), (640, 630, 95), (905, 650, 80), (470, 620, 70)]:
        for dx, dy, rr in [(-rw * .45, 0, rw * .34), (0, -rw * .16, rw * .42), (rw * .45, 0, rw * .32)]:
            g.ellipse(box(cx + dx - rr, cy + dy - rr * .45, cx + dx + rr, cy + dy + rr * .45),
                      fill=(255, 255, 255, 225))
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).ellipse(box(wx - wr, wy - wr, wx + wr, wy + wr), fill=255)
    img.paste(glass, (0, 0), mask)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse(box(wx - wr, wy - wr, wx + wr, wy + wr), outline=OUTLINE, width=p(7))
    # Window bolts + glass shine.
    for i in range(12):
        a = i * math.pi / 6 + .13
        x, y = wx + (wr + 25) * math.cos(a), wy + (wr + 25) * math.sin(a)
        d.ellipse(box(x - 11, y - 11, x + 11, y + 11), fill=(225, 236, 248, 255), outline=OUTLINE, width=p(3))
        d.line(pts([(x - 6, y), (x + 6, y)]), fill=(90, 110, 140, 255), width=p(3))
    curve(d, bezier((520, 165), (625, 92), (750, 85), (855, 150)), (210, 232, 250, 255), 13)
    curve(d, bezier((480, 250), (530, 180), (610, 140), (690, 132)), (180, 212, 240, 255), 8)

    # Curly safety tether from wall to suit.
    tether = []
    for i in range(121):
        t = i / 120
        x = 70 + 300 * t
        y = 690 - 55 * t + 34 * math.sin(t * math.pi * 7)
        tether.append((x, y))
    curve(d, tether, (255, 150, 70, 255), 11)
    curve(d, tether, (255, 205, 130, 255), 4)
    d.ellipse(box(48, 662, 94, 708), fill=(255, 190, 70, 255), outline=OUTLINE, width=p(5))

    # --- Corgi astronaut, floating diagonally centre-left ---
    # Backpack.
    d.rounded_rectangle(box(205, 500, 355, 760), radius=p(52),
                        fill=(255, 132, 66, 255), outline=OUTLINE, width=p(7))
    d.rounded_rectangle(box(232, 540, 328, 650), radius=p(30),
                        fill=(255, 178, 96, 255), outline=(190, 90, 45, 255), width=p(4))
    d.ellipse(box(258, 668, 302, 712), fill=(120, 225, 255, 255), outline=OUTLINE, width=p(4))
    star(d, 280, 596, 27, (255, 240, 170, 255))

    # Short suit legs, kicked out in zero-g (drawn before body).
    for seq, boot in [
        ([(390, 790), (315, 880), (255, 930)], (235, 925)),
        ([(520, 805), (540, 905), (520, 965)], (515, 960)),
    ]:
        curve(d, bezier(seq[0], seq[1], seq[1], seq[2]), OUTLINE, 86)
        curve(d, bezier(seq[0], seq[1], seq[1], seq[2]), (244, 248, 255, 255), 74)
        bx, by = boot
        d.ellipse(box(bx - 52, by - 34, bx + 58, by + 38),
                  fill=(255, 132, 66, 255), outline=OUTLINE, width=p(6))
        d.line(pts([(bx - 45, by + 18), (bx + 50, by + 18)]), fill=(190, 90, 45, 255), width=p(6))
        # little paw toes on boot front
        for dx in (-28, 0, 28):
            d.ellipse(box(bx + dx - 9, by - 26, bx + dx + 9, by - 8),
                      fill=(255, 205, 150, 255), outline=(190, 90, 45, 255), width=p(3))

    # Body: chubby white suit, tilted.
    d.ellipse(box(285, 515, 620, 845), fill=(248, 250, 255, 255), outline=OUTLINE, width=p(8))
    d.ellipse(box(360, 610, 585, 820), fill=(255, 244, 224, 255))  # belly
    # Suit shading + orange stripes.
    d.arc(box(300, 530, 615, 845), start=35, end=150, fill=(190, 208, 232, 255), width=p(16))
    curve(d, bezier((330, 735), (440, 790), (545, 785), (605, 720)), (255, 132, 66, 255), 17)
    # Chest control panel.
    d.rounded_rectangle(box(405, 615, 545, 725), radius=p(26),
                        fill=(64, 92, 140, 255), outline=OUTLINE, width=p(6))
    d.rounded_rectangle(box(425, 632, 525, 668), radius=p(12), fill=(140, 240, 220, 255))
    curve(d, [(435, 650), (460, 638), (482, 658), (505, 642), (518, 650)], (20, 120, 110, 255), 5)
    for x, c in [(440, (255, 105, 105)), (480, (255, 205, 80)), (518, (110, 235, 170))]:
        d.ellipse(box(x - 13, 682, x + 13, 708), fill=c + (255,), outline=OUTLINE, width=p(3))
    # Mission patch: tiny ramen bowl.
    d.ellipse(box(315, 575, 385, 645), fill=(255, 220, 120, 255), outline=OUTLINE, width=p(5))
    d.pieslice(box(328, 588, 372, 632), start=0, end=180, fill=(220, 60, 60, 255))
    curve(d, [(336, 596), (346, 584), (356, 596), (366, 584)], (255, 190, 80, 255), 5)

    # Left arm waving / balancing.
    curve(d, bezier((345, 600), (255, 560), (205, 490), (215, 425)), OUTLINE, 74)
    curve(d, bezier((345, 600), (255, 560), (205, 490), (215, 425)), (248, 250, 255, 255), 62)
    d.ellipse(box(172, 372, 262, 462), fill=(255, 168, 92, 255), outline=OUTLINE, width=p(7))  # paw
    for dx, dy in [(-24, -18), (0, -28), (24, -18)]:
        d.ellipse(box(217 + dx - 13, 405 + dy - 13, 217 + dx + 13, 405 + dy + 13),
                  fill=(255, 205, 150, 255), outline=(190, 110, 55, 255), width=p(3))
    d.ellipse(box(200, 408, 236, 442), fill=(255, 140, 140, 255), outline=(190, 110, 55, 255), width=p(3))

    # Right arm reaching toward chopsticks (paw drawn later, over sticks).
    curve(d, bezier((565, 620), (650, 600), (700, 545), (725, 490)), OUTLINE, 74)
    curve(d, bezier((565, 620), (650, 600), (700, 545), (725, 490)), (248, 250, 255, 255), 62)
    curve(d, bezier((600, 598), (665, 572), (705, 528), (722, 492)), (255, 132, 66, 255), 10)

    # --- Head inside helmet ---
    hx, hy = 438, 385
    # Pointy corgi ears.
    for seq, inner in [
        ([(330, 330), (300, 165), (425, 245)], [(338, 300), (328, 205), (395, 255)]),
        ([(545, 330), (580, 165), (455, 245)], [(540, 300), (552, 205), (485, 255)]),
    ]:
        d.polygon(pts(seq), fill=(240, 140, 62, 255), outline=OUTLINE, width=p(7))
        d.polygon(pts(inner), fill=(255, 178, 150, 255))
    # Face.
    d.ellipse(box(hx - 158, hy - 145, hx + 158, hy + 155),
              fill=(245, 155, 72, 255), outline=OUTLINE, width=p(7))
    # Cream muzzle / forehead blaze.
    d.ellipse(box(hx - 108, hy + 8, hx + 112, hy + 150), fill=(255, 243, 222, 255))
    d.polygon(pts([(hx - 34, hy - 142), (hx + 36, hy - 142), (hx + 18, hy - 10), (hx - 16, hy - 10)]),
              fill=(255, 243, 222, 255))
    # Happy closed-ish sparkling eyes, glancing right toward noodles.
    for ex in (hx - 72, hx + 76):
        d.ellipse(box(ex - 27, hy - 48, ex + 27, hy + 22), fill=(42, 32, 48, 255))
        d.ellipse(box(ex + 2, hy - 40, ex + 20, hy - 20), fill=(255, 255, 255, 255))
        d.ellipse(box(ex - 14, hy - 6, ex - 2, hy + 6), fill=(255, 255, 255, 220))
    # Brows raised in delight.
    curve(d, bezier((hx - 105, hy - 78), (hx - 72, hy - 98), (hx - 42, hy - 92), (hx - 34, hy - 76)), OUTLINE, 8)
    curve(d, bezier((hx + 42, hy - 80), (hx + 76, hy - 100), (hx + 106, hy - 92), (hx + 112, hy - 74)), OUTLINE, 8)
    # Blush.
    for bx in (hx - 118, hx + 118):
        d.ellipse(box(bx - 34, hy + 28, bx + 34, hy + 66), fill=(255, 140, 140, 165))
    # Nose + open slurping mouth + tongue.
    d.ellipse(box(hx - 34, hy + 42, hx + 36, hy + 88), fill=(52, 38, 58, 255))
    d.ellipse(box(hx - 18, hy + 50, hx + 4, hy + 64), fill=(255, 255, 255, 210))
    d.pieslice(box(hx - 58, hy + 72, hx + 62, hy + 168), start=8, end=172,
               fill=(120, 45, 60, 255), outline=OUTLINE, width=p(6))
    d.ellipse(box(hx - 34, hy + 118, hx + 38, hy + 162), fill=(255, 130, 150, 255))
    curve(d, [(hx, hy + 126), (hx, hy + 152)], (220, 90, 110, 255), 5)
    # Collar ring.
    d.arc(box(hx - 150, hy + 92, hx + 150, hy + 205), start=15, end=165,
          fill=(255, 132, 66, 255), width=p(24))

    # Helmet bubble over head (overlay, so the glass stays transparent).
    helm = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(helm)
    hd.ellipse(box(hx - 205, hy - 218, hx + 205, hy + 192), fill=(165, 220, 255, 42))
    img.alpha_composite(helm)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse(box(hx - 205, hy - 218, hx + 205, hy + 192),
              outline=(235, 250, 255, 255), width=p(10))
    curve(d, bezier((hx - 165, hy - 105), (hx - 130, hy - 185), (hx - 40, hy - 205), (hx + 35, hy - 190)),
          (255, 255, 255, 255), 13)
    curve(d, bezier((hx - 180, hy - 30), (hx - 170, hy - 95), (hx - 140, hy - 145), (hx - 105, hy - 170)),
          (255, 255, 255, 120), 9)
    sparkle(d, hx + 158, hy - 150, 20, (255, 255, 255, 230))

    # --- Floating ramen bowl, lower right ---
    bx, by = 742, 782
    # Steam / aroma curls escaping sideways in zero-g.
    for sx, ph in [(640, 0), (850, 4)]:
        seq = [(sx + 16 * math.sin(i / 7 + ph), by - 95 - i * 6) for i in range(15)]
        curve(d, seq, (200, 228, 248, 255), 7)
    # Bowl shadow-glow.
    d.ellipse(box(bx - 235, by - 78, bx + 235, by + 205), fill=(255, 170, 80, 55))
    # Bowl body.
    d.pieslice(box(bx - 225, by - 150, bx + 225, by + 190), start=0, end=180,
               fill=(214, 48, 58, 255), outline=OUTLINE, width=p(8))
    d.arc(box(bx - 190, by - 118, bx + 190, by + 160), start=18, end=162,
          fill=(255, 150, 130, 255), width=p(13))
    # Bowl foot + pattern dots.
    d.rounded_rectangle(box(bx - 82, by + 158, bx + 82, by + 196), radius=p(16),
                        fill=(160, 32, 44, 255), outline=OUTLINE, width=p(6))
    for dx in (-150, -78, 0, 78, 150):
        star(d, bx + dx, by + 82 - abs(dx) // 6, 17, (255, 220, 130, 255))
    # Broth surface.
    d.ellipse(box(bx - 225, by - 88, bx + 225, by + 42),
              fill=(255, 176, 72, 255), outline=OUTLINE, width=p(8))
    d.ellipse(box(bx - 198, by - 72, bx + 198, by + 28), fill=(255, 198, 96, 255))
    # Noodle swirls in broth.
    rng2 = random.Random(7)
    for _ in range(26):
        cx = bx + rng2.uniform(-165, 165)
        cy = by - 24 + rng2.uniform(-34, 34)
        rw = rng2.uniform(26, 58)
        d.arc(box(cx - rw, cy - rw * .42, cx + rw, cy + rw * .42),
              start=rng2.randint(0, 180), end=rng2.randint(200, 360),
              fill=(255, 224, 130, 255), width=p(8))
    # Egg half, narutomaki, greens, carrot stars.
    d.ellipse(box(bx - 178, by - 78, bx - 78, by - 8), fill=(255, 252, 240, 255), outline=OUTLINE, width=p(5))
    d.ellipse(box(bx - 150, by - 62, bx - 106, by - 22), fill=(255, 170, 40, 255), outline=(220, 120, 30, 255), width=p(4))
    d.ellipse(box(bx + 92, by - 74, bx + 176, by - 2), fill=(255, 252, 248, 255), outline=OUTLINE, width=p(5))
    for rr in (30, 20, 11):
        d.arc(box(bx + 134 - rr, by - 38 - rr * .8, bx + 134 + rr, by - 38 + rr * .8),
              start=0, end=320, fill=(255, 120, 160, 255), width=p(7))
    for _ in range(22):
        x, y = bx + rng2.uniform(-180, 180), by - 24 + rng2.uniform(-38, 38)
        d.ellipse(box(x - 9, y - 6, x + 9, y + 6), fill=(70, 190, 95, 255), outline=(35, 130, 65, 255), width=p(2))
    for x, y in [(bx - 30, by - 58), (bx + 45, by + 2), (bx - 95, by + 8)]:
        star(d, x, y, 16, (255, 120, 60, 255))

    # --- Chopsticks lifting a noodle bundle; one long strand to the mouth ---
    tip = (700, 700)          # in the broth
    grip = (760, 452)         # paw position
    top = (815, 330)          # stick ends
    # Long slurp strand: mouth -> looping through air -> lifted bundle.
    mouth = (hx + 42, hy + 118)
    strand = (bezier(mouth, (610, 500), (640, 430), (700, 500)) +
              bezier((700, 500), (745, 555), (705, 620), tip))
    curve(d, strand, (210, 145, 55, 255), 13)
    curve(d, strand, (255, 222, 130, 255), 8)
    # Broth sheen sparkles riding the slurp strand.
    for x, y, r in [(585, 478, 11), (672, 452, 9), (722, 548, 10)]:
        sparkle(d, x, y, r, (255, 246, 200, 235))
    # Hanging lifted noodles from chopstick tips.
    for dx in (-34, -16, 0, 17, 34):
        seq = bezier((tip[0] + dx, tip[1] - 62), (tip[0] + dx - 22, tip[1] - 8),
                     (tip[0] + dx + 24, tip[1] + 18), (tip[0] + dx - 6, tip[1] + 52))
        curve(d, seq, (255, 222, 130, 255), 8)
    # Chopsticks (two, slightly apart).
    for off in (-13, 13):
        curve(d, [(tip[0] + off, tip[1] - 58), (grip[0] + off, grip[1]), (top[0] + off, top[1])],
              (120, 72, 38, 255), 15)
        curve(d, [(tip[0] + off, tip[1] - 58), (grip[0] + off, grip[1]), (top[0] + off, top[1])],
              (190, 125, 70, 255), 7)
    # Right paw gripping sticks.
    d.ellipse(box(grip[0] - 52, grip[1] - 46, grip[0] + 54, grip[1] + 50),
              fill=(255, 168, 92, 255), outline=OUTLINE, width=p(7))
    for dx in (-30, -4, 24):
        curve(d, bezier((grip[0] + dx, grip[1] - 38), (grip[0] + dx + 16, grip[1] - 8),
                        (grip[0] + dx + 12, grip[1] + 22), (grip[0] + dx - 6, grip[1] + 38)),
              (190, 110, 55, 255), 5)
    d.ellipse(box(grip[0] - 18, grip[1] + 8, grip[0] + 20, grip[1] + 42),
              fill=(255, 140, 140, 255), outline=(190, 110, 55, 255), width=p(3))

    # --- Zero-g debris: droplets, stray noodles, egg, hearts ---
    for x, y, r in [(655, 610, 17), (875, 610, 21), (925, 730, 15), (590, 700, 13),
                    (845, 905, 18), (610, 905, 14), (955, 520, 13), (150, 300, 14)]:
        droplet(d, x, y, r)
    # Stray noodle loops.
    for cx, cy, rw in [(905, 430, 42), (585, 330, 34), (180, 640, 36), (935, 865, 38)]:
        for k in range(3):
            d.ellipse(box(cx - rw + k * 9, cy - rw * .55 + k * 6, cx + rw - k * 9, cy + rw * .55 - k * 6),
                      outline=(255, 222, 130, 255), width=p(5))
    # Floating mini egg + green onion rings.
    d.ellipse(box(872, 238, 932, 292), fill=(255, 252, 240, 255), outline=OUTLINE, width=p(5))
    d.ellipse(box(890, 252, 916, 278), fill=(255, 170, 40, 255))
    for x, y in [(250, 120), (620, 150), (960, 330), (120, 470)]:
        d.ellipse(box(x - 14, y - 10, x + 14, y + 10), outline=(110, 230, 140, 255), width=p(6))
    # Hearts of pure joy.
    for cx, cy, r in [(655, 255, 24), (140, 205, 19), (905, 150, 17)]:
        d.polygon(pts([(cx, cy + r), (cx - r, cy - r * .25), (cx - r * .45, cy - r),
                       (cx, cy - r * .35), (cx + r * .45, cy - r), (cx + r, cy - r * .25)]),
                  fill=(255, 110, 150, 235), outline=(200, 70, 110, 255), width=p(3))
    for x, y, r in [(330, 105, 17), (760, 90, 14), (975, 640, 16), (95, 905, 15)]:
        sparkle(d, x, y, r, (255, 240, 170, 235))

    # Soft vignette corners.
    vig = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    for i in range(60):
        a = int(70 * (1 - i / 60))
        vd.rounded_rectangle([p(i * 2), p(i * 2), W - p(i * 2), H - p(i * 2)],
                             radius=p(60), outline=(5, 8, 30, a), width=p(3))
    img.alpha_composite(vig)

    final = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    if final.size != (1024, 1024):
        raise ValueError(f"expected 1024x1024 output, got {final.size}")
    parent = os.path.dirname(os.path.abspath(out))
    os.makedirs(parent, exist_ok=True)
    final.save(out, "PNG", optimize=True)
    print(f"wrote {out} {final.size[0]}x{final.size[1]} {os.path.getsize(out)} bytes")


if __name__ == "__main__":
    main()
