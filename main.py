"""Loaf Achieved: a flour-dusted robot's first sourdough.

One deterministic, standard-library-only program that draws a single
1024x1024 PNG: a tiny earnest kitchen robot, apron and face dusted
white with flour, one glowing eye squinting with pride, both arms
hoisting a hilariously lopsided sourdough loaf that sags and leans
like it might slide off its board. Charm first, comedy second,
clarity always: one focal point, clean silhouettes, warm kitchen.

The scene is rasterised by hand at double resolution (filled
polygons, ellipses and thick strokes with alpha blending), box
downsampled for anti-aliased edges, and encoded as a PNG with
zlib/struct, so it runs anywhere Python does.
"""

import math
import os
import struct
import zlib

W = H = 1024
SS = 2
CW, CH = W * SS, H * SS
buf = bytearray(CW * CH * 3)


def blend(x, y, color, alpha=1.0):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        if alpha >= 1.0:
            buf[i], buf[i + 1], buf[i + 2] = color
        elif alpha > 0.0:
            buf[i] = int(buf[i] * (1 - alpha) + color[0] * alpha)
            buf[i + 1] = int(buf[i + 1] * (1 - alpha) + color[1] * alpha)
            buf[i + 2] = int(buf[i + 2] * (1 - alpha) + color[2] * alpha)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(top, bottom):
    for y in range(CH):
        c = mix(top, bottom, y / CH)
        row = bytes(c) * CW
        buf[y * CW * 3:(y + 1) * CW * 3] = row


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        for x in range(int(cx - dx), int(cx + dx) + 1):
            blend(x, y, color, alpha)


def polygon(points, color, alpha=1.0):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                blend(x, y, color, alpha)


def smooth(points, closed=True):
    """Catmull-Rom through points, for blobby organic outlines."""
    out = []
    n = len(points)
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        p0 = points[(i - 1) % n] if closed else points[max(i - 1, 0)]
        p1, p2 = points[i % n], points[(i + 1) % n]
        p3 = points[(i + 2) % n] if closed else points[min(i + 2, n - 1)]
        for s in range(14):
            t = s / 14
            out.append(tuple(
                0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t
                       + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t
                       + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t ** 3)
                for k in range(2)))
    return out


def blob(points, color, alpha=1.0):
    polygon(smooth(points), color, alpha)


def stroke(points, width, color, alpha=1.0):
    pts = smooth(points, closed=False) if len(points) > 2 else points
    r = width / 2
    steps = []
    for i in range(len(pts) - 1):
        (x1, y1), (x2, y2) = pts[i], pts[i + 1]
        d = max(1, int(math.hypot(x2 - x1, y2 - y1) / 3))
        steps += [(x1 + (x2 - x1) * s / d, y1 + (y2 - y1) * s / d)
                  for s in range(d)]
    steps.append(pts[-1])
    for x, y in steps:
        ellipse(x, y, r, r, color, alpha)


def rrect(x, y, w, h, r, color, alpha=1.0):
    polygon([(x + r, y), (x + w - r, y), (x + w, y + r), (x + w, y + h - r),
             (x + w - r, y + h), (x + r, y + h), (x, y + h - r),
             (x, y + r)], color, alpha)
    for cx, cy in [(x + r, y + r), (x + w - r, y + r),
                   (x + r, y + h - r), (x + w - r, y + h - r)]:
        ellipse(cx, cy, r, r, color, alpha)


# Palette: warm bakery light, teal robot, golden crust.
CREAM = (253, 240, 214)
PEACH = (247, 203, 154)
WALL_DARK = (222, 158, 104)
WOOD = (168, 104, 60)
WOOD_DARK = (128, 74, 42)
TEAL = (46, 140, 138)
TEAL_DARK = (28, 96, 100)
TEAL_LIGHT = (110, 196, 188)
SHELL = (240, 244, 238)
SHELL_SHADE = (196, 214, 208)
FACE = (24, 48, 56)
GLOW = (255, 196, 84)
PINK = (250, 150, 140)
CRUST = (216, 138, 62)
CRUST_DARK = (166, 92, 38)
CRUST_LIGHT = (244, 184, 96)
CRUMB = (252, 230, 184)
FLOUR = (255, 252, 246)
APRON = (232, 96, 76)
APRON_DARK = (196, 70, 56)


def kitchen():
    vgrad((255, 236, 196), (240, 178, 118))
    # Soft round window glow behind the hero, a halo of morning light.
    for r, a in [(430, 0.35), (360, 0.4), (300, 0.45)]:
        ellipse(512, 430, r, r * 0.92, (255, 248, 220), a)
    # Arch window, left; shelf with jars, right. Kept quiet and blurred
    # by low alpha so the robot stays the one focal point.
    rrect(56, 120, 190, 330, 90, (255, 250, 226), 0.75)
    rrect(76, 140, 150, 290, 70, (196, 226, 214), 0.8)
    stroke([(151, 140), (151, 430)], 10, (255, 250, 226), 0.9)
    stroke([(76, 285), (226, 285)], 10, (255, 250, 226), 0.9)
    ellipse(112, 205, 34, 34, (255, 214, 110), 0.9)
    for i, (jx, jh, jc) in enumerate([(806, 96, (206, 120, 80)),
                                      (872, 128, (120, 168, 150)),
                                      (940, 84, (226, 178, 92))]):
        rrect(jx, 300 - jh, 52, jh, 12, jc, 0.75)
        rrect(jx - 3, 292 - jh, 58, 16, 7, WOOD_DARK, 0.8)
    rrect(788, 300, 196, 16, 8, WOOD, 0.85)
    # Hanging lamps in the top corners.
    for lx in (120, 904):
        stroke([(lx, 0), (lx, 64)], 6, WOOD_DARK, 0.8)
        polygon([(lx - 46, 108), (lx + 46, 108), (lx + 20, 62),
                 (lx - 20, 62)], TEAL_DARK, 0.9)
        ellipse(lx, 112, 30, 12, GLOW, 0.95)
        ellipse(lx, 150, 70, 46, GLOW, 0.18)
    # Counter and floorboards.
    polygon([(0, 884), (1024, 884), (1024, 1024), (0, 1024)], WOOD)
    polygon([(0, 884), (1024, 884), (1024, 906), (0, 906)], WOOD_DARK)
    for fx in range(60, 1024, 150):
        stroke([(fx, 912), (fx - 40, 1024)], 5, WOOD_DARK, 0.45)
    # A spilled flour sack at the robot's feet: the lost fight.
    blob([(120, 962), (150, 884), (196, 862), (238, 884), (252, 962)],
         (238, 220, 188))
    blob([(150, 884), (196, 862), (238, 884), (224, 902), (166, 902)],
         FLOUR)
    rrect(168, 852, 56, 20, 9, (206, 164, 112))
    ellipse(196, 928, 30, 30, (250, 240, 214))
    for i in range(3):
        ellipse(188 + i * 9, 940 - i * 11, 6, 12, (222, 168, 80))
        ellipse(204 - i * 9, 940 - i * 11, 6, 12, (236, 188, 96))
    ellipse(310, 972, 120, 20, FLOUR, 0.85)
    ellipse(742, 982, 96, 16, FLOUR, 0.7)


def loaf_and_board():
    # Board first, tilted: the high left end, the low right end the
    # loaf is sliding toward.
    polygon([(176, 330), (862, 418), (848, 458), (166, 372)], WOOD_DARK)
    polygon([(176, 330), (862, 418), (856, 436), (170, 350)], WOOD)
    ellipse(512, 412, 300, 24, (120, 70, 40), 0.25)
    # The loaf: a proud dome on the left that sags, droops and leans
    # hard to the right, one lobe melting over the board's edge.
    outline = [(238, 344), (246, 238), (332, 148), (468, 112),
               (604, 132), (708, 198), (800, 300), (830, 398),
               (788, 472), (724, 440), (696, 392), (560, 384),
               (392, 368), (282, 368)]
    blob([(x, y + 14) for x, y in outline], CRUST_DARK)
    blob(outline, CRUST)
    blob([(288, 300), (320, 198), (428, 150), (562, 160), (656, 218),
          (562, 276), (420, 298), (324, 326)], CRUST_LIGHT, 0.85)
    blob([(322, 240), (398, 178), (502, 170), (544, 208), (452, 248),
          (362, 272)], (252, 206, 128), 0.8)
    # The sagging right lobe, shaded underneath where it droops.
    blob([(696, 392), (724, 440), (788, 472), (830, 398), (800, 300),
          (732, 344)], CRUST_DARK, 0.55)
    # Scoring slashes: pale crumb bursting through the crust, each one
    # following the lean so the whole loaf reads as tipping over.
    for sx, sy in [(344, 238), (472, 206), (596, 232), (702, 300)]:
        ln = 118
        stroke([(sx, sy), (sx + ln * 0.55, sy + 34), (sx + ln, sy + 78)],
               26, CRUST_DARK, 0.5)
        stroke([(sx, sy - 6), (sx + ln * 0.55, sy + 26),
                (sx + ln, sy + 68)], 20, CRUMB)
    # Flour dusting on the crust and a small cloud still settling.
    for fx, fy, fr in [(322, 176, 44), (468, 144, 56), (614, 180, 40),
                       (262, 274, 30), (748, 268, 28)]:
        ellipse(fx, fy, fr, fr * 0.42, FLOUR, 0.55)
    for fx, fy, fr in [(196, 282, 32), (162, 336, 24), (872, 356, 30),
                       (898, 416, 22), (288, 108, 22), (706, 108, 20)]:
        ellipse(fx, fy, fr, fr * 0.8, FLOUR, 0.5)
    # Crumbs escaping off the low edge.
    for cx, cy, cr in [(856, 512, 10), (824, 574, 8), (868, 622, 7),
                       (796, 652, 6)]:
        ellipse(cx, cy, cr, cr * 0.8, CRUST_LIGHT)


def robot():
    # Legs on tiptoe, one foot kicked back with effort and joy.
    stroke([(452, 856), (438, 936)], 44, TEAL_DARK)
    stroke([(572, 856), (618, 918), (668, 902)], 44, TEAL_DARK)
    ellipse(430, 952, 58, 24, TEAL_DARK)
    ellipse(430, 942, 58, 20, TEAL)
    ellipse(682, 896, 54, 22, TEAL)
    ellipse(512, 972, 240, 26, (120, 70, 40), 0.3)
    # Round little body in a flour-dusted apron.
    blob([(392, 660), (632, 660), (676, 800), (640, 892), (384, 892),
          (348, 800)], TEAL)
    blob([(392, 660), (500, 640), (560, 800), (520, 892), (384, 892),
          (348, 800)], TEAL_LIGHT, 0.5)
    blob([(424, 690), (600, 690), (632, 806), (606, 880), (418, 880),
          (392, 806)], APRON)
    blob([(424, 690), (512, 678), (548, 800), (520, 880), (418, 880),
          (392, 806)], (244, 124, 100), 0.7)
    stroke([(424, 700), (452, 640)], 16, APRON_DARK)
    stroke([(600, 700), (572, 640)], 16, APRON_DARK)
    rrect(452, 788, 120, 84, 16, APRON_DARK, 0.55)
    # A white flour handprint pressed into the apron.
    ellipse(512, 838, 24, 27, FLOUR, 0.92)
    for hx, hy in [(484, 808), (501, 799), (520, 799), (539, 810)]:
        ellipse(hx, hy, 9, 16, FLOUR, 0.9)
    for fx, fy, fr in [(440, 850, 34), (596, 736, 26), (470, 712, 20)]:
        ellipse(fx, fy, fr, fr * 0.6, FLOUR, 0.55)
    # Arms stretched high, hands gripping the board's underside. The
    # right arm strains longer and lower: it carries the heavy end.
    stroke([(386, 730), (268, 580), (216, 386)], 46, TEAL_DARK)
    stroke([(386, 730), (268, 580), (216, 386)], 34, TEAL)
    stroke([(638, 730), (756, 600), (816, 462)], 46, TEAL_DARK)
    stroke([(638, 730), (756, 600), (816, 462)], 34, TEAL)
    for hx, hy in [(214, 378), (818, 454)]:
        ellipse(hx, hy, 34, 30, TEAL_DARK)
        ellipse(hx - 8, hy - 10, 20, 14, FLOUR, 0.9)
        for f in (-20, 0, 20):
            stroke([(hx + f, hy - 14), (hx + f, hy - 34)], 13, TEAL_DARK)
    # Head: a big cream dome, tilted up toward its masterpiece.
    ellipse(512, 600, 208, 166, SHELL_SHADE)
    ellipse(512, 588, 208, 166, SHELL)
    ellipse(448, 506, 112, 58, FLOUR, 0.65)
    # Ear caps and a bent antenna with a glowing tip.
    ellipse(308, 606, 32, 50, TEAL)
    ellipse(716, 606, 32, 50, TEAL)
    ellipse(308, 606, 15, 27, GLOW)
    ellipse(716, 606, 15, 27, GLOW)
    stroke([(640, 470), (692, 424)], 11, TEAL_DARK)
    ellipse(700, 416, 17, 17, GLOW)
    ellipse(694, 410, 6, 6, FLOUR)
    # Face screen: one round glowing eye wide with hope, the other
    # squinting shut with pride, a small open smile under them.
    ellipse(512, 606, 162, 120, FACE)
    ellipse(512, 592, 162, 120, (34, 66, 74), 0.55)
    ellipse(448, 584, 30, 40, GLOW)
    ellipse(458, 568, 11, 15, FLOUR)
    stroke([(548, 592), (584, 570), (620, 592)], 17, GLOW)
    ellipse(418, 654, 34, 20, PINK, 0.85)
    ellipse(606, 654, 34, 20, PINK, 0.85)
    blob([(478, 648), (546, 648), (536, 694), (512, 704), (488, 694)],
         (255, 240, 214))
    blob([(492, 674), (532, 674), (524, 696), (512, 700), (500, 696)],
         PINK)
    # Flour smears across the face: it lost the fight, and won anyway.
    ellipse(394, 544, 38, 22, FLOUR, 0.5)
    ellipse(638, 688, 48, 28, FLOUR, 0.6)
    ellipse(596, 504, 30, 18, FLOUR, 0.7)
    for fx, fy, fr in [(354, 660, 16), (672, 570, 14), (512, 738, 20)]:
        ellipse(fx, fy, fr, fr * 0.7, FLOUR, 0.8)


def sparkles():
    # Pride sparkles around the loaf, the film-poster finishing touch.
    for sx, sy, sr in [(168, 236, 26), (884, 150, 26), (806, 128, 20),
                       (238, 120, 18)]:
        polygon([(sx, sy - sr), (sx + sr * 0.28, sy - sr * 0.28),
                 (sx + sr, sy), (sx + sr * 0.28, sy + sr * 0.28),
                 (sx, sy + sr), (sx - sr * 0.28, sy + sr * 0.28),
                 (sx - sr, sy), (sx - sr * 0.28, sy - sr * 0.28)],
                (255, 214, 110), 0.95)


def main():
    kitchen()
    loaf_and_board()
    robot()
    sparkles()
    # Box-downsample SSxSS to 1024x1024, then PNG-encode.
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * CW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += buf[i]
                    g += buf[i + 1]
                    b += buf[i + 2]
            n = SS * SS
            raw += bytes((r // n, g // n, b // n))

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    assert len(png) <= 1048576, "entry.png over the 1 MiB gate"
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.png", "wb") as fh:
        fh.write(png)


if __name__ == "__main__":
    main()
