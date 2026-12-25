#!/usr/bin/env python3
"""The Cat Clearly Did Not Knock Over That Mug.

A deterministic, pure-stdlib procedural illustration: a prim orange tabby
sitting beside a freshly tipped coffee mug, wearing its most convincing
innocent face -- while a trail of coffee pawprints leads straight to it.

Rendered with 2x supersampling and a hand-rolled PNG encoder.
Writes entry.png (1024x1024) into $MAKEFUN_OUTPUT_DIR (default /output).
"""
import math
import os
import struct
import zlib

S = 2                      # supersampling factor
W = H = 1024 * S           # internal canvas
OUT = 1024


def hx(c):
    return (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))


# palette
WALL_TOP = hx("#f6e7c8")
WALL_BOT = hx("#eccfa3")
TILE = hx("#dfe4cf")
TILE_LINE = hx("#b9c2a4")
TABLE_TOP = hx("#b57a45")
TABLE_BOT = hx("#8a5527")
TABLE_LINE = hx("#74431d")
SHADOW = hx("#5d3410")
ORANGE = hx("#e8893a")
ORANGE_D = hx("#c96a24")
ORANGE_DD = hx("#a85418")
CREAM = hx("#fff1dc")
PINK = hx("#f2a0a8")
PINK_D = hx("#d97b88")
INK = hx("#33231a")
GREEN = hx("#5d9c59")
GREEN_D = hx("#3c7040")
MUG = hx("#2e7f86")
MUG_D = hx("#1f5c63")
MUG_L = hx("#57a8ae")
COFFEE = hx("#4a2a14")
COFFEE_L = hx("#7a4a24")
COFFEE_D = hx("#2f1809")
WHITE = hx("#ffffff")


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def span(self, y, x0, x1, col, alpha=1.0):
        if y < 0 or y >= H:
            return
        x0 = max(0, x0)
        x1 = min(W - 1, x1)
        if x1 < x0:
            return
        base = (y * W + x0) * 3
        n = x1 - x0 + 1
        if alpha >= 1.0:
            self.px[base:base + n * 3] = bytes(col) * n
        else:
            ia = 1.0 - alpha
            r, g, b = col
            px = self.px
            for i in range(base, base + n * 3, 3):
                px[i] = int(px[i] * ia + r * alpha)
                px[i + 1] = int(px[i + 1] * ia + g * alpha)
                px[i + 2] = int(px[i + 2] * ia + b * alpha)

    def vgrad(self, y0, y1, c0, c1):
        y0, y1 = int(y0 * S), int(y1 * S)
        for y in range(max(0, y0), min(H, y1)):
            t = (y - y0) / max(1, y1 - y0)
            col = tuple(int(c0[i] + (c1[i] - c0[i]) * t) for i in range(3))
            self.span(y, 0, W - 1, col)

    def ellipse(self, cx, cy, rx, ry, col, alpha=1.0):
        cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.span(y, int(cx - dx), int(cx + dx), col, alpha)

    def circle(self, cx, cy, r, col, alpha=1.0):
        self.ellipse(cx, cy, r, r, col, alpha)

    def polygon(self, pts, col, alpha=1.0):
        pts = [(x * S, y * S) for x, y in pts]
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            for i in range(len(pts)):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % len(pts)]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.span(y, int(xs[i]), int(xs[i + 1]), col, alpha)

    def capsule(self, x1, y1, x2, y2, r, col, alpha=1.0):
        dist = math.hypot(x2 - x1, y2 - y1)
        steps = max(1, int(dist / max(1.0, r * 0.45)))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, col, alpha)

    def arc(self, cx, cy, rx, ry, a0, a1, width, col, alpha=1.0):
        steps = max(8, int(abs(a1 - a0) * max(rx, ry) / max(1.0, width * 0.16)))
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            self.circle(cx + rx * math.cos(a), cy + ry * math.sin(a),
                        width / 2, col, alpha)

    def rrect(self, x0, y0, x1, y1, r, col, alpha=1.0):
        self.polygon([(x0 + r, y0), (x1 - r, y0), (x1, y0 + r), (x1, y1 - r),
                      (x1 - r, y1), (x0 + r, y1), (x0, y1 - r), (x0, y0 + r)],
                     col, alpha)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x1 - r, y1 - r), (x0 + r, y1 - r)):
            self.circle(cx, cy, r, col, alpha)


def pawprint(c, cx, cy, scale, angle, col, alpha):
    """A little coffee pawprint: main pad plus four toes."""
    ca, sa = math.cos(angle), math.sin(angle)

    def rot(dx, dy):
        return cx + (dx * ca - dy * sa) * scale, cy + (dx * sa + dy * ca) * scale

    x, y = rot(0, 4)
    c.ellipse(x, y, 13 * scale, 10 * scale, col, alpha)
    for dx, dy in ((-15, -6), (-5, -12), (5, -12), (15, -6)):
        x, y = rot(dx, dy)
        c.ellipse(x, y, 5.5 * scale, 7 * scale, col, alpha)


def draw():
    c = Canvas()

    # ---------- kitchen backdrop ----------
    c.vgrad(0, 690, WALL_TOP, WALL_BOT)
    # tile backsplash band
    c.polygon([(0, 470), (1024, 470), (1024, 690), (0, 690)], TILE)
    for x in range(0, 1025, 128):
        c.capsule(x, 470, x, 690, 2.5, TILE_LINE)
    for y in (470, 580, 690):
        c.capsule(0, y, 1024, y, 2.5, TILE_LINE)
    # a small framed picture, safely out of reach (this time)
    c.rrect(748, 92, 928, 272, 10, hx("#8a5a33"))
    c.rrect(766, 110, 910, 254, 6, hx("#fdf6e3"))
    c.circle(838, 158, 26, hx("#f2c14e"))                    # sun
    c.polygon([(766, 254), (830, 180), (884, 254)], hx("#8fbf7f"))
    c.polygon([(828, 254), (880, 196), (910, 254)], hx("#6da35e"))
    # hanging plant, top-left corner
    c.capsule(120, 0, 120, 70, 3, hx("#8a5a33"))
    c.polygon([(72, 70), (168, 70), (148, 138), (92, 138)], hx("#c46b4a"))
    c.polygon([(66, 62), (174, 62), (174, 84), (66, 84)], hx("#a85438"))
    for ang, ln in ((-2.6, 62), (-2.0, 84), (-1.45, 96), (-0.9, 84), (-0.35, 62)):
        x2 = 120 + ln * math.cos(ang)
        y2 = 66 + ln * 0.95
        c.capsule(120, 66, x2, y2, 6, hx("#5d9c59"))
        c.ellipse(x2, y2 + 8, 11, 17, hx("#6fae63"))
        c.ellipse((120 + x2) / 2, (66 + y2) / 2 + 6, 9, 14, hx("#5d9c59"))

    # ---------- table ----------
    c.vgrad(690, 1024, TABLE_TOP, TABLE_BOT)
    c.capsule(0, 690, 1024, 690, 5, hx("#6e3f1a"))
    for y, a in ((770, 0.35), (858, 0.3), (950, 0.35)):
        c.capsule(0, y, 1024, y + 8, 3, TABLE_LINE, a)
    for x, y, ln in ((90, 735, 150), (560, 730, 180), (180, 905, 130),
                     (40, 985, 200), (700, 985, 220)):
        c.capsule(x, y, x + ln, y + 4, 2.5, TABLE_LINE, 0.22)

    # soft shadows under cat and mug
    c.ellipse(385, 938, 265, 46, SHADOW, 0.35)
    c.ellipse(790, 920, 215, 40, SHADOW, 0.35)

    # ---------- coffee spill (under the mug, spreading toward us) ----------
    for cx, cy, rx, ry in ((800, 905, 205, 52), (680, 928, 140, 40),
                           (905, 940, 130, 38), (760, 958, 190, 34),
                           (610, 905, 70, 24), (955, 888, 60, 20)):
        c.ellipse(cx, cy, rx, ry, COFFEE)
    c.ellipse(790, 900, 170, 38, COFFEE_L, 0.55)
    c.ellipse(700, 928, 95, 24, COFFEE_L, 0.45)
    # glossy highlights on the puddle
    c.arc(760, 918, 130, 30, math.radians(195), math.radians(300), 7, WHITE, 0.28)
    c.arc(880, 940, 80, 22, math.radians(200), math.radians(295), 6, WHITE, 0.24)
    c.arc(690, 952, 70, 18, math.radians(205), math.radians(290), 5, WHITE, 0.2)
    # splash droplets
    for x, y, r in ((575, 880, 9), (545, 915, 7), (600, 960, 8), (980, 845, 8),
                    (1000, 905, 6), (930, 985, 7), (520, 955, 5), (655, 855, 6)):
        c.circle(x, y, r, COFFEE)
        c.circle(x - r * 0.3, y - r * 0.3, r * 0.35, COFFEE_L)
    # ---------- the cat: prim, upright, blameless ----------
    # haunches + body
    c.ellipse(215, 790, 105, 150, ORANGE)
    c.ellipse(555, 790, 105, 150, ORANGE)
    c.ellipse(385, 715, 215, 255, ORANGE)
    c.ellipse(385, 760, 150, 195, hx("#f09a4e"))
    # cream chest bib
    c.ellipse(385, 745, 105, 170, CREAM)
    # body stripes on the flanks
    for side in (-1, 1):
        for i, yy in enumerate((640, 700, 760)):
            x = 385 + side * (185 - i * 12)
            c.capsule(x, yy, x - side * 55, yy + 22, 10, ORANGE_D, 0.85)
    # tail curled neatly around the front, over the haunches
    c.arc(385, 820, 248, 118, math.radians(16), math.radians(164), 54, ORANGE_D)
    c.arc(385, 812, 248, 118, math.radians(24), math.radians(156), 16, hx("#f09a4e"), 0.8)
    for a_deg in (40, 68, 96, 124, 150):
        a = math.radians(a_deg)
        x, y = 385 + 248 * math.cos(a), 820 + 118 * math.sin(a)
        c.capsule(x, y - 20, x, y + 20, 9, ORANGE_DD, 0.8)
    # cream tail tip, tucked in on the left
    c.arc(385, 820, 248, 118, math.radians(148), math.radians(164), 54, CREAM)
    # front legs, pressed primly together
    c.rrect(318, 745, 378, 918, 28, ORANGE)
    c.rrect(392, 745, 452, 918, 28, ORANGE)
    c.capsule(385, 770, 385, 900, 4, ORANGE_D, 0.7)
    for yy in (800, 845):
        c.capsule(326, yy, 370, yy + 6, 7, ORANGE_D, 0.8)
        c.capsule(400, yy, 444, yy + 6, 7, ORANGE_D, 0.8)
    # front paws
    c.ellipse(348, 922, 46, 26, CREAM)
    c.ellipse(424, 922, 46, 26, CREAM)
    for px in (330, 348, 366, 406, 424, 442):
        c.capsule(px, 908, px, 926, 3, hx("#d8b98f"))
    # ...one paw is suspiciously coffee-wet
    c.ellipse(440, 930, 30, 16, COFFEE, 0.8)
    c.ellipse(452, 920, 14, 9, COFFEE_D, 0.85)

    # ears (up, alert, definitely not guilty)
    c.polygon([(232, 300), (252, 108), (372, 212)], ORANGE)
    c.polygon([(538, 300), (518, 108), (398, 212)], ORANGE)
    c.polygon([(258, 272), (270, 152), (340, 216)], PINK)
    c.polygon([(512, 272), (500, 152), (430, 216)], PINK)
    c.capsule(252, 112, 236, 292, 7, ORANGE_D)
    c.capsule(518, 112, 534, 292, 7, ORANGE_D)

    # head, tilted ever so slightly toward innocence
    c.ellipse(385, 385, 205, 185, ORANGE)
    c.ellipse(385, 405, 190, 165, hx("#f09a4e"))
    # forehead stripes
    for dx, ln in ((-70, 34), (-25, 44), (25, 44), (70, 34)):
        c.capsule(385 + dx, 212, 385 + dx * 0.88, 212 + ln, 9, ORANGE_D, 0.9)
    # cheek stripes
    for side in (-1, 1):
        for i, yy in enumerate((420, 462)):
            x = 385 + side * 185
            c.capsule(x, yy, x - side * 58, yy + 14, 8, ORANGE_D, 0.8)
    # cream muzzle
    c.ellipse(385, 478, 118, 82, CREAM)
    c.ellipse(330, 462, 62, 52, CREAM)
    c.ellipse(440, 462, 62, 52, CREAM)

    # HUGE innocent eyes, gazing up and away from the mug
    for ex in (300, 470):
        c.ellipse(ex, 368, 62, 72, WHITE)
        c.ellipse(ex, 368, 62, 72, INK, 0.0)
        c.arc(ex, 368, 62, 72, math.radians(180), math.radians(360), 7, INK, 0.85)
        # iris + pupil pushed up-left: "I was looking at the ceiling"
        c.circle(ex - 22, 338, 34, GREEN)
        c.circle(ex - 22, 338, 34, GREEN_D, 0.0)
        c.ellipse(ex - 24, 336, 13, 24, INK)
        c.circle(ex - 34, 322, 10, WHITE)
        c.circle(ex - 12, 352, 5, WHITE, 0.9)
    # raised brows: the universal sign of a cat who did nothing
    c.arc(300, 318, 66, 44, math.radians(195), math.radians(330), 11, ORANGE_DD)
    c.arc(470, 318, 66, 44, math.radians(210), math.radians(345), 11, ORANGE_DD)

    # nose + tiny flat "who, me?" mouth
    c.polygon([(366, 448), (404, 448), (385, 472)], PINK_D)
    c.capsule(385, 472, 385, 488, 4, INK, 0.8)
    c.arc(368, 484, 18, 13, math.radians(15), math.radians(150), 5, INK, 0.85)
    c.arc(402, 484, 18, 13, math.radians(30), math.radians(165), 5, INK, 0.85)
    # whiskers, fanned with dignity
    for side in (-1, 1):
        for i, dy in enumerate((-16, 4, 24)):
            x1 = 385 + side * 78
            c.capsule(x1, 462 + dy, x1 + side * 150, 442 + dy * 2.1, 3.5,
                      WHITE, 0.9)
    # blush of pure conscience
    c.ellipse(248, 452, 34, 20, PINK, 0.45)
    c.ellipse(522, 452, 34, 20, PINK, 0.45)

    # ---------- the mug, freshly knocked over ----------
    # handle, sticking up behind the body
    c.arc(742, 742, 78, 72, math.radians(180), math.radians(360), 34, MUG_D)
    c.arc(742, 742, 78, 72, math.radians(180), math.radians(360), 20, MUG)
    # body lying on its side, mouth toward the viewer-right
    c.polygon([(648, 726), (828, 700), (852, 872), (672, 898)], MUG)
    c.polygon([(648, 726), (828, 700), (838, 772), (658, 798)], MUG_L, 0.8)
    c.polygon([(666, 856), (846, 830), (852, 872), (672, 898)], MUG_D, 0.85)
    # a cheerful stripe around the mug
    c.polygon([(700, 719), (736, 714), (752, 884), (716, 889)], CREAM, 0.9)
    # base of the mug (left end)
    c.ellipse(660, 812, 30, 88, MUG_D)
    c.ellipse(660, 812, 18, 66, MUG)
    # open mouth (right end) with coffee still clinging inside
    c.ellipse(842, 786, 44, 90, CREAM)
    c.ellipse(842, 786, 34, 78, COFFEE_D)
    c.ellipse(836, 820, 26, 48, COFFEE)
    c.arc(842, 786, 40, 85, math.radians(-70), math.radians(70), 7, WHITE, 0.8)
    # coffee dribbling from the lip into the puddle
    c.capsule(868, 848, 884, 900, 9, COFFEE)
    c.circle(886, 908, 12, COFFEE)
    # steam curling off the spill: it *just* happened
    for sx, ph in ((760, 0.0), (845, 1.6)):
        pts = [(sx + 30 * math.sin(ph + t * 3.1), 668 - t * 105)
               for t in [i / 24 for i in range(25)]]
        for i in range(len(pts) - 1):
            c.capsule(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1],
                      5, WHITE, 0.4)
    # a few escaped coffee beans
    for x, y, a in ((612, 838, 0.6), (958, 812, -0.4), (905, 858, 1.1)):
        c.ellipse(x, y, 16, 11, COFFEE)
        c.capsule(x - 11 * math.cos(a), y - 11 * math.sin(a),
                  x + 11 * math.cos(a), y + 11 * math.sin(a), 3, COFFEE_D)
    # the damning evidence: coffee pawprints in the foreground, walking
    # from the spill straight back to the cat's wet paw
    pawprint(c, 592, 952, 1.55, -0.9, COFFEE_D, 0.85)
    pawprint(c, 512, 976, 1.55, -0.95, COFFEE_D, 0.7)
    pawprint(c, 438, 972, 1.45, -1.0, COFFEE_D, 0.55)

    return c


def downsample(c):
    """Box-downsample the supersampled canvas to 1024x1024 RGB bytes."""
    src = c.px
    out = bytearray(OUT * OUT * 3)
    row = W * 3
    for y in range(OUT):
        s0 = (2 * y) * row
        s1 = s0 + row
        d = y * OUT * 3
        for x in range(OUT):
            i = s0 + x * 6
            j = s1 + x * 6
            o = d + x * 3
            out[o] = (src[i] + src[i + 3] + src[j] + src[j + 3]) >> 2
            out[o + 1] = (src[i + 1] + src[i + 4] + src[j + 1] + src[j + 4]) >> 2
            out[o + 2] = (src[i + 2] + src[i + 5] + src[j + 2] + src[j + 5]) >> 2
    return bytes(out)


def write_png(path, rgb):
    raw = bytearray()
    stride = OUT * 3
    for y in range(OUT):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", OUT, OUT, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"), downsample(draw()))


if __name__ == "__main__":
    main()
