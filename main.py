"""Wordless cartoon: a proud guard dog boosts a raccoon to the snack jar.

Pure Python standard library. Renders at twice size, downsamples for smooth
edges, and writes a 1024 by 1024 PNG with no text anywhere in the scene.
"""

import math
import os
import struct
import zlib

SIZE = 1024
SCALE = 2
W = SIZE * SCALE

INK = (74, 44, 26)
WALL = (250, 226, 178)
WALL_LINE = (238, 205, 150)
NIGHT = (36, 54, 94)
MOON = (255, 241, 190)
FLOOR_A = (244, 231, 205)
FLOOR_B = (94, 164, 158)
WOOD = (184, 115, 66)
TEAL = (47, 127, 122)
TEAL_DARK = (35, 99, 96)
DOG = (232, 169, 79)
DOG_DARK = (146, 90, 45)
CREAM = (255, 240, 214)
PINK = (244, 143, 160)
RED = (205, 62, 58)
NAVY = (43, 62, 105)
GOLD = (246, 190, 64)
GRAY = (141, 153, 166)
GRAY_DARK = (51, 58, 68)
WHITE = (255, 255, 255)
COOKIE = (205, 145, 82)
CHOC = (96, 54, 30)
GLASS = (207, 232, 239)
SACK = (196, 154, 92)


class Canvas:
    def __init__(self):
        self.pixels = bytearray(W * W * 3)

    def _set(self, x, y, color):
        if 0 <= x < W and 0 <= y < W:
            i = (y * W + x) * 3
            self.pixels[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        x0, y0, x1, y1 = (int(v * SCALE) for v in (x0, y0, x1, y1))
        row = bytes(color) * max(0, x1 - x0)
        for y in range(max(0, y0), min(W, y1)):
            i = (y * W + max(0, x0)) * 3
            self.pixels[i:i + len(row)] = row

    def ellipse(self, cx, cy, rx, ry, color):
        cx, cy, rx, ry = cx * SCALE, cy * SCALE, rx * SCALE, ry * SCALE
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            x0, x1 = int(cx - dx), int(cx + dx)
            if 0 <= y < W:
                lo, hi = max(0, x0), min(W, x1)
                if hi > lo:
                    i = (y * W + lo) * 3
                    self.pixels[i:i + (hi - lo) * 3] = bytes(color) * (hi - lo)

    def outlined_ellipse(self, cx, cy, rx, ry, color, width=7):
        self.ellipse(cx, cy, rx, ry, INK)
        self.ellipse(cx, cy, rx - width, ry - width, color)

    def polygon(self, points, color):
        pts = [(x * SCALE, y * SCALE) for x, y in points]
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                lo, hi = max(0, int(nodes[i])), min(W, int(nodes[i + 1]))
                if 0 <= y < W and hi > lo:
                    j = (y * W + lo) * 3
                    self.pixels[j:j + (hi - lo) * 3] = bytes(color) * (hi - lo)

    def outlined_polygon(self, points, color, width=7):
        self.polygon(points, color)
        for i in range(len(points)):
            self.line(points[i], points[(i + 1) % len(points)], width, INK)

    def line(self, a, b, width, color):
        ax, ay = a[0] * SCALE, a[1] * SCALE
        bx, by = b[0] * SCALE, b[1] * SCALE
        r = width * SCALE / 2
        length2 = (bx - ax) ** 2 + (by - ay) ** 2 or 1
        for y in range(int(min(ay, by) - r), int(max(ay, by) + r) + 1):
            for x in range(int(min(ax, bx) - r), int(max(ax, bx) + r) + 1):
                t = max(0.0, min(1.0, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / length2))
                if (x - (ax + t * (bx - ax))) ** 2 + (y - (ay + t * (by - ay))) ** 2 <= r * r:
                    self._set(x, y, color)

    def capsule(self, a, b, width, color, outline=True):
        if outline:
            self.line(a, b, width + 13, INK)
        self.line(a, b, width, color)

    def polyline(self, points, width, color):
        for i in range(len(points) - 1):
            self.line(points[i], points[i + 1], width, color)

    def arc(self, cx, cy, rx, ry, start, end, width, color):
        steps = 42
        pts = []
        for i in range(steps + 1):
            a = math.radians(start + (end - start) * i / steps)
            pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
        self.polyline(pts, width, color)


def heart(c, cx, cy, s, color=PINK):
    c.ellipse(cx - s * 0.42, cy - s * 0.25, s * 0.48, s * 0.48, INK)
    c.ellipse(cx + s * 0.42, cy - s * 0.25, s * 0.48, s * 0.48, INK)
    c.polygon([(cx - s * 0.86, cy), (cx + s * 0.86, cy), (cx, cy + s)], INK)
    c.ellipse(cx - s * 0.42, cy - s * 0.25, s * 0.38, s * 0.38, color)
    c.ellipse(cx + s * 0.42, cy - s * 0.25, s * 0.38, s * 0.38, color)
    c.polygon([(cx - s * 0.72, cy - s * 0.05), (cx + s * 0.72, cy - s * 0.05),
               (cx, cy + s * 0.82)], color)


def sparkle(c, cx, cy, s):
    pts = [(cx, cy - s), (cx + s * 0.22, cy - s * 0.22), (cx + s, cy),
           (cx + s * 0.22, cy + s * 0.22), (cx, cy + s),
           (cx - s * 0.22, cy + s * 0.22), (cx - s, cy),
           (cx - s * 0.22, cy - s * 0.22)]
    c.polygon(pts, GOLD)


def cookie(c, cx, cy, r):
    c.outlined_ellipse(cx, cy, r, r, COOKIE, 5)
    for dx, dy in ((-0.4, -0.25), (0.25, -0.45), (0.45, 0.3), (-0.15, 0.4), (0.05, 0.0)):
        c.ellipse(cx + dx * r, cy + dy * r, r * 0.16, r * 0.16, CHOC)


def draw():
    c = Canvas()

    # Kitchen wall, tiles, and a night window the thief slipped through.
    c.rect(0, 0, SIZE, 835, WALL)
    for x in range(0, SIZE, 128):
        c.rect(x, 0, x + 4, 835, WALL_LINE)
    for y in range(0, 835, 128):
        c.rect(0, y, SIZE, y + 4, WALL_LINE)
    c.rect(725, 45, 985, 325, INK)
    c.rect(742, 62, 968, 308, NIGHT)
    c.ellipse(900, 128, 40, 40, MOON)
    c.ellipse(922, 114, 36, 36, NIGHT)
    for x, y in ((780, 105), (830, 180), (790, 250), (935, 235), (865, 85)):
        sparkle(c, x, y, 13)
    c.line((855, 62), (855, 308), 12, WHITE)
    c.polygon([(742, 62), (800, 62), (775, 210), (742, 285)], RED)
    c.polygon([(968, 62), (922, 62), (945, 205), (968, 280)], RED)

    # Checker floor.
    for row in range(3):
        y0 = 835 + row * 63
        for col in range(9):
            color = FLOOR_A if (row + col) % 2 == 0 else FLOOR_B
            c.rect(col * 128 - row * 24, y0, col * 128 - row * 24 + 128, y0 + 63, color)
    c.line((0, 835), (SIZE, 835), 8, INK)

    # Counter and cabinets on the right.
    c.rect(535, 580, 1005, 870, INK)
    c.rect(548, 593, 992, 858, TEAL)
    for x in (690, 845):
        c.line((x, 610), (x, 845), 7, TEAL_DARK)
    for x, y in ((665, 700), (820, 700), (960, 700)):
        c.ellipse(x, y, 13, 13, GOLD)
    c.rect(512, 540, SIZE, 588, INK)
    c.rect(512, 540, SIZE, 578, WOOD)

    # Cookie jar, lid off, with a cupcake and cheese beside it.
    c.rect(848, 408, 982, 548, INK)
    c.rect(858, 418, 972, 540, GLASS)
    cookie(c, 895, 500, 34)
    cookie(c, 945, 465, 30)
    cookie(c, 900, 445, 27)
    c.outlined_ellipse(915, 408, 74, 25, GLASS, 6)
    c.outlined_ellipse(802, 532, 46, 17, RED, 6)
    c.ellipse(802, 520, 13, 13, GOLD)
    c.polygon([(930, 545), (1005, 545), (1005, 492)], (250, 199, 84))
    c.line((930, 545), (1005, 492), 7, INK)
    c.ellipse(975, 522, 10, 8, (226, 164, 54))
    c.polygon([(548, 545), (610, 545), (598, 500), (560, 500)], PINK)
    c.ellipse(579, 492, 34, 24, WHITE)
    c.ellipse(579, 464, 13, 13, RED)

    # Wagging tail with motion arcs, behind the dog.
    c.arc(105, 625, 92, 92, 115, 245, 9, DOG_DARK)
    c.arc(105, 625, 128, 128, 125, 235, 9, DOG_DARK)
    c.capsule((225, 770), (105, 655), 58, DOG)
    c.ellipse(100, 648, 40, 40, INK)
    c.ellipse(100, 648, 32, 32, CREAM)

    # Dog body, legs, and feet planted with pride.
    c.capsule((268, 805), (242, 920), 76, DOG)
    c.capsule((448, 805), (478, 920), 76, DOG)
    c.outlined_ellipse(240, 942, 82, 35, DOG, 7)
    c.outlined_ellipse(492, 942, 82, 35, DOG, 7)
    for x in (205, 245):
        c.line((x, 922), (x, 950), 6, INK)
    for x in (462, 505):
        c.line((x, 922), (x, 950), 6, INK)
    c.outlined_ellipse(352, 662, 178, 232, DOG, 8)
    c.ellipse(368, 718, 106, 156, CREAM)

    # Floppy ears, then the big beaming head.
    c.capsule((212, 252), (168, 438), 104, DOG_DARK)
    c.capsule((492, 248), (532, 420), 98, DOG_DARK)
    c.outlined_ellipse(348, 338, 188, 168, DOG, 8)
    c.ellipse(238, 398, 34, 24, PINK)
    c.ellipse(462, 398, 34, 24, PINK)
    # Guard cap, tipped back.
    c.polygon([(238, 238), (268, 150), (430, 138), (468, 228)], NAVY)
    c.polyline([(238, 238), (268, 150), (430, 138), (468, 228)], 8, INK)
    c.outlined_ellipse(352, 232, 158, 31, NAVY, 7)
    c.ellipse(352, 178, 27, 27, INK)
    c.ellipse(352, 178, 20, 20, GOLD)
    sparkle(c, 352, 178, 13)
    # Closed happy eyes and raised brows.
    c.arc(272, 330, 42, 34, 195, 345, 13, INK)
    c.arc(428, 330, 42, 34, 195, 345, 13, INK)
    c.arc(272, 282, 46, 30, 205, 335, 10, DOG_DARK)
    c.arc(428, 282, 46, 30, 205, 335, 10, DOG_DARK)
    # Muzzle, nose, huge grin, tongue out.
    c.outlined_ellipse(350, 428, 118, 82, CREAM, 7)
    c.outlined_ellipse(350, 470, 80, 54, (122, 45, 45), 6)
    c.rect(298, 438, 402, 466, WHITE)
    c.line((350, 440), (350, 464), 5, INK)
    c.outlined_ellipse(372, 502, 43, 50, PINK, 6)
    c.line((372, 472), (372, 532), 6, (205, 96, 120))
    c.outlined_ellipse(350, 390, 50, 35, GRAY_DARK, 6)
    c.ellipse(333, 378, 14, 9, WHITE)

    # Spiked guard collar with a paw tag: all authority, no sense.
    c.arc(350, 468, 138, 92, 18, 162, 44, INK)
    c.arc(350, 468, 138, 92, 18, 162, 32, RED)
    for angle in (35, 62, 90, 118, 145):
        a = math.radians(angle)
        x, y = 350 + 140 * math.cos(a), 468 + 94 * math.sin(a)
        c.polygon([(x - 13, y - 6), (x + 13, y - 6), (x, y + 30)], GOLD)
        c.line((x - 13, y - 6), (x, y + 30), 5, INK)
        c.line((x + 13, y - 6), (x, y + 30), 5, INK)
    c.outlined_ellipse(350, 580, 34, 34, GOLD, 6)
    c.ellipse(350, 588, 13, 11, DOG_DARK)
    for dx, dy in ((-17, -8), (0, -15), (17, -8)):
        c.ellipse(350 + dx, 580 + dy, 7, 9, DOG_DARK)

    # Front paws raised, boosting the thief onto the counter. Bent elbows
    # and cupped paws under the raccoon feet sell the helpful lift.
    c.capsule((528, 620), (552, 642), 68, DOG)
    c.capsule((552, 642), (612, 552), 62, DOG)
    c.capsule((518, 706), (566, 698), 62, DOG)
    c.capsule((566, 698), (674, 584), 58, DOG)
    c.outlined_ellipse(620, 544, 60, 40, DOG, 7)
    c.outlined_ellipse(684, 576, 58, 38, DOG, 7)
    for x in (600, 634):
        c.line((x, 520), (x, 546), 6, INK)
    for x in (664, 698):
        c.line((x, 554), (x, 580), 6, INK)

    # Raccoon: striped tail curled high, loot sack low, stuffed cheeks.
    c.capsule((626, 492), (548, 452), 68, GRAY)
    c.capsule((548, 452), (528, 338), 62, GRAY)
    c.line((560, 478), (592, 428), 20, GRAY_DARK)
    c.line((514, 390), (550, 386), 18, GRAY_DARK)
    c.ellipse(530, 318, 36, 36, INK)
    c.ellipse(530, 318, 28, 28, GRAY)
    c.outlined_ellipse(582, 458, 64, 78, SACK, 7)
    cookie(c, 560, 392, 27)
    cookie(c, 606, 384, 24)
    c.arc(582, 404, 46, 24, 0, 180, 15, (160, 116, 64))
    c.outlined_ellipse(688, 448, 94, 116, GRAY, 8)
    c.ellipse(704, 482, 58, 78, CREAM)
    c.capsule((652, 532), (626, 532), 40, GRAY)
    c.capsule((724, 538), (690, 562), 40, GRAY)
    c.outlined_ellipse(618, 530, 34, 22, GRAY_DARK, 5)
    c.outlined_ellipse(684, 564, 34, 22, GRAY_DARK, 5)
    # One paw stuffs a cookie toward its cheek.
    c.capsule((628, 452), (614, 392), 40, GRAY)
    cookie(c, 608, 368, 34)
    # Head, ears, mask, and delighted sideways glance at the jar.
    c.outlined_polygon([(632, 258), (646, 192), (700, 238)], GRAY, 7)
    c.outlined_polygon([(748, 238), (800, 192), (812, 260)], GRAY, 7)
    c.polygon([(650, 240), (656, 214), (680, 236)], PINK)
    c.polygon([(768, 236), (792, 214), (796, 242)], PINK)
    c.outlined_ellipse(718, 308, 100, 90, GRAY, 8)
    c.ellipse(718, 306, 94, 44, GRAY_DARK)
    c.ellipse(652, 358, 40, 36, INK)
    c.ellipse(652, 358, 33, 29, CREAM)
    c.ellipse(792, 358, 40, 36, INK)
    c.ellipse(792, 358, 33, 29, CREAM)
    c.outlined_ellipse(724, 354, 58, 43, CREAM, 6)
    for ex in (682, 756):
        c.ellipse(ex, 300, 21, 24, WHITE)
        c.ellipse(ex + 8, 302, 10, 13, INK)
        c.ellipse(ex + 11, 296, 4, 5, WHITE)
    c.outlined_ellipse(730, 338, 20, 15, INK, 4)
    c.arc(724, 352, 34, 24, 15, 165, 8, INK)
    c.ellipse(700, 382, 7, 6, CHOC)
    c.ellipse(760, 388, 7, 6, CHOC)
    # Other paw deep in the jar, hauling out the prize cookie.
    c.capsule((768, 432), (852, 398), 42, GRAY)
    cookie(c, 872, 386, 42)
    c.ellipse(848, 402, 22, 20, INK)
    c.ellipse(848, 402, 16, 14, GRAY_DARK)

    # Falling cookies, crumbs, hearts, and sparkle around the loot.
    cookie(c, 790, 492, 24)
    cookie(c, 742, 548, 20)
    for x, y in ((470, 560), (505, 610), (430, 640), (660, 640)):
        c.ellipse(x, y, 8, 7, CHOC)
    heart(c, 128, 250, 42)
    heart(c, 560, 205, 34)
    heart(c, 600, 650, 28)
    sparkle(c, 915, 330, 24)
    sparkle(c, 815, 300, 18)
    sparkle(c, 985, 430, 18)
    c.arc(618, 492, 58, 58, 100, 205, 8, DOG_DARK)
    c.arc(700, 520, 62, 62, 95, 200, 8, DOG_DARK)

    # Empty guard bowl in front, ignored completely.
    c.polygon([(96, 930), (286, 930), (248, 992), (134, 992)], RED)
    c.polyline([(96, 930), (286, 930), (248, 992), (134, 992), (96, 930)], 8, INK)
    c.outlined_ellipse(191, 930, 96, 24, (235, 110, 100), 6)
    c.ellipse(191, 962, 16, 13, CREAM)
    for dx, dy in ((-20, -10), (0, -17), (20, -10)):
        c.ellipse(191 + dx, 962 + dy, 8, 10, CREAM)
    return c


def downsample(canvas):
    src = canvas.pixels
    out = bytearray(SIZE * SIZE * 3)
    stride = W * 3
    for y in range(SIZE):
        for x in range(SIZE):
            i = (2 * y * W + 2 * x) * 3
            j = (y * SIZE + x) * 3
            for ch in range(3):
                out[j + ch] = (src[i + ch] + src[i + 3 + ch] +
                               src[i + stride + ch] + src[i + stride + 3 + ch]) // 4
    return out


def write_png(path, rgb):
    raw = b"".join(b"\x00" + bytes(rgb[y * SIZE * 3:(y + 1) * SIZE * 3])
                   for y in range(SIZE))

    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"), downsample(draw()))


if __name__ == "__main__":
    main()
