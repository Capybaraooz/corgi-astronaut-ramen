#!/usr/bin/env python3
"""Corgi Astronaut Slurping Ramen in Zero Gravity.

A cheerful corgi in a tiny white spacesuit floats beside a round station
window over Earth, slurping a spiral of ramen noodles that has escaped
its cup in zero gravity, chopsticks in paw, broth droplets drifting.
Python standard library only; writes /output/entry.png (1024x1024).
"""
import math
import os
import random
import struct
import zlib

W = H = 1024
img = bytearray(W * H * 3)

INK = (46, 36, 40)
WALL = (214, 222, 235)
WALL_D = (178, 190, 212)
PANEL = (196, 206, 226)
SPACE = (18, 26, 58)
SPACE_D = (10, 16, 40)
EARTH = (64, 140, 220)
EARTH_L = (110, 190, 245)
LAND = (92, 196, 130)
CLOUD = (245, 250, 255)
SUIT = (250, 250, 252)
SUIT_SH = (206, 214, 230)
SUIT_LINE = (150, 162, 190)
ORANGE = (232, 144, 62)
ORANGE_D = (198, 108, 42)
CREAM = (255, 244, 224)
PINK = (248, 158, 168)
RED = (222, 64, 58)
TEAL = (44, 178, 178)
GOLD = (250, 198, 72)
NOODLE = (252, 214, 120)
NOODLE_D = (232, 178, 78)
BROTH = (196, 110, 44)
CUP = (240, 84, 70)
CUP_D = (196, 52, 48)
GREEN = (96, 190, 96)


def span(y, x1, x2, color):
    if y < 0 or y >= H:
        return
    x1 = max(0, int(round(x1)))
    x2 = min(W - 1, int(round(x2)))
    if x2 < x1:
        return
    row = y * W * 3
    img[row + x1 * 3: row + (x2 + 1) * 3] = bytes(color) * (x2 - x1 + 1)


def rect(x1, y1, x2, y2, color):
    for y in range(int(y1), int(y2) + 1):
        span(y, x1, x2, color)


def ellipse(cx, cy, rx, ry, color):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(y, cx - dx, cx + dx, color)


def disc(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def ring(cx, cy, rx, ry, thick, color):
    for y in range(int(cy - ry - thick), int(cy + ry + thick) + 1):
        for x in range(int(cx - rx - thick), int(cx + rx + thick) + 1):
            v = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if 1.0 <= v <= (1 + thick / min(rx, ry)) ** 2 and 0 <= x < W and 0 <= y < H:
                i = (y * W + x) * 3
                img[i:i + 3] = bytes(color)


def line(x1, y1, x2, y2, thick, color):
    steps = int(max(abs(x2 - x1), abs(y2 - y1))) + 1
    for s in range(steps + 1):
        t = s / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, thick, thick, color)


def curve(points, thick, color):
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        line(x1, y1, x2, y2, thick, color)


def triangle(p1, p2, p3, color):
    ys = [p1[1], p2[1], p3[1]]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for (ax, ay), (bx, by) in ((p1, p2), (p2, p3), (p3, p1)):
            if ay == by:
                continue
            if min(ay, by) <= y <= max(ay, by):
                xs.append(ax + (bx - ax) * (y - ay) / (by - ay))
        if len(xs) >= 2:
            span(y, min(xs), max(xs), color)


def star(cx, cy, r, color):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    for i in range(1, 9):
        triangle(pts[0], pts[i], pts[i + 1], color)


def draw():
    random.seed(42)
    # station wall with panels and rivets
    rect(0, 0, W - 1, H - 1, WALL)
    for x in (0, 256, 768):
        rect(x, 0, x + 6, H - 1, WALL_D)
    rect(0, 884, W - 1, 890, WALL_D)
    for x in range(40, W, 128):
        for y in (40, 944):
            disc(x, y, 7, SUIT_LINE)
            disc(x - 2, y - 2, 3, CLOUD)
    # warning stripe at bottom
    for i in range(-2, 14):
        triangle((i * 96, 1024), (i * 96 + 48, 960), (i * 96 + 96, 960), GOLD)
        triangle((i * 96, 1024), (i * 96 + 96, 960), (i * 96 + 96, 1024), GOLD)
    rect(0, 952, W - 1, 960, SUIT_LINE)

    # ---- big round window over Earth (left) ----
    wx, wy, wr = 330, 400, 272
    disc(wx, wy, wr + 34, SUIT_LINE)
    disc(wx, wy, wr + 20, PANEL)
    disc(wx, wy, wr, SPACE)
    # stars inside window only
    for _ in range(130):
        a = random.uniform(0, 2 * math.pi)
        r = wr * math.sqrt(random.uniform(0, 1)) * 0.97
        x, y = wx + r * math.cos(a), wy + r * math.sin(a)
        if y > wy + 60 and r > wr * 0.45:
            continue
        s = random.choice((2, 2, 3, 4))
        disc(x, y, s, CLOUD)
    star(wx - 170, wy - 150, 16, GOLD)
    star(wx + 150, wy - 190, 12, CLOUD)
    # Earth filling lower window, curved horizon, clipped to the glass
    def in_window(x, y):
        return (x - wx) ** 2 + (y - wy) ** 2 <= wr * wr
    def clip_ellipse(cx, cy, rx, ry, color):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            for x in range(int(cx - dx), int(cx + dx) + 1):
                if in_window(x, y):
                    i = (y * W + x) * 3
                    img[i:i + 3] = bytes(color)
    for x in range(wx - wr, wx + wr + 1):
        dy = int(math.sqrt(max(0, wr * wr - (x - wx) ** 2)))
        horizon = int(wy + 74 + (x - wx) ** 2 / 1400)
        rect(x, horizon, x, wy + dy, EARTH)
        rect(x, horizon, x, horizon + 7, EARTH_L)
    clip_ellipse(wx - 90, wy + 196, 140, 56, LAND)
    clip_ellipse(wx + 130, wy + 238, 110, 46, LAND)
    clip_ellipse(wx + 16, wy + 156, 74, 30, LAND)
    for cx, cy, rx in ((wx - 150, wy + 152, 82), (wx + 60, wy + 208, 110),
                       (wx + 182, wy + 164, 62), (wx - 40, wy + 256, 120)):
        clip_ellipse(cx, cy, rx, 19, CLOUD)
        clip_ellipse(cx + 28, cy - 13, rx * 0.55, 15, CLOUD)
    # atmosphere rim + window shine
    for dy in range(0, 10, 3):
        ring(wx, wy, wr - 6 - dy, wr - 6 - dy, 2, EARTH_L)
    curve([(wx - 190, wy - 130), (wx - 120, wy - 205), (wx - 30, wy - 238)], 10, (90, 120, 180))
    # window bolts
    for i in range(12):
        a = i * math.pi / 6
        disc(wx + (wr + 27) * math.cos(a), wy + (wr + 27) * math.sin(a), 8, WALL_D)

    # control panel right top with blinking lights
    rect(812, 84, 972, 252, PANEL)
    rect(812, 84, 972, 252, PANEL)
    for i, c in enumerate((RED, GOLD, GREEN, TEAL)):
        disc(848 + i * 36, 122, 12, c)
        disc(844 + i * 36, 118, 4, CLOUD)
    for i in range(4):
        rect(836, 156 + i * 22, 836 + random.randint(60, 112), 166 + i * 22, TEAL if i % 2 else SUIT_LINE)

    # floating sticky notes / photo
    rect(84, 756, 208, 880, (255, 240, 170))
    triangle((84, 880), (208, 880), (208, 812), (240, 220, 140))
    star(146, 812, 26, GOLD)

    # ---- corgi astronaut (centre-right, tilted, floating) ----
    # backpack
    rect(648, 470, 760, 700, TEAL)
    rect(664, 492, 744, 540, (30, 140, 150))
    disc(704, 610, 30, GOLD)
    star(704, 610, 18, CREAM)
    line(760, 500, 812, 420, 7, SUIT_LINE)
    disc(816, 414, 13, RED)

    # stubby legs kicking in suit trousers + boots
    line(560, 740, 500, 830, 44, SUIT)
    line(660, 756, 700, 856, 44, SUIT)
    ellipse(486, 848, 54, 38, RED)       # left boot
    ellipse(712, 874, 54, 38, RED)       # right boot
    ellipse(486, 868, 54, 17, CREAM)     # soles
    ellipse(712, 894, 54, 17, CREAM)
    rect(452, 806, 520, 832, SUIT_SH)    # boot cuffs
    rect(678, 832, 746, 858, SUIT_SH)
    # tail puff poking from suit
    disc(724, 716, 42, ORANGE)
    disc(738, 700, 30, CREAM)

    # body suit
    ellipse(600, 620, 168, 178, SUIT)
    ellipse(600, 620, 168, 178, SUIT)
    ellipse(548, 560, 110, 130, CLOUD)
    ring(600, 620, 168, 178, 5, SUIT_SH)
    # belly patch + chest control box
    ellipse(586, 676, 104, 104, CREAM)
    rect(520, 540, 640, 626, PANEL)
    rect(520, 540, 640, 560, SUIT_LINE)
    for i, c in enumerate((RED, GOLD, GREEN)):
        disc(548 + i * 36, 592, 13, c)
        disc(544 + i * 36, 588, 4, CLOUD)
    rect(536, 612, 624, 620, TEAL)
    # mission patch
    disc(682, 556, 34, SPACE)
    star(682, 556, 20, GOLD)
    ring(682, 556, 34, 34, 4, RED)
    # belt
    curve([(452, 724), (600, 762), (748, 724)], 13, RED)

    # left arm waving / balancing
    line(468, 580, 386, 500, 42, SUIT)
    disc(378, 492, 38, ORANGE)           # paw
    for dx, dy in ((-18, -22), (0, -28), (18, -22)):
        disc(378 + dx, 492 + dy, 13, ORANGE)
    ellipse(378, 500, 20, 15, PINK)

    # right arm reaching to chopsticks (drawn later over noodles)
    line(716, 600, 824, 540, 42, SUIT)

    # ---- head inside helmet bubble ----
    hx, hy = 580, 392
    # ears up, poking into helmet top
    triangle((hx - 118, hy - 40), (hx - 96, hy - 196), (hx - 18, hy - 104), ORANGE)
    triangle((hx + 118, hy - 40), (hx + 96, hy - 196), (hx + 18, hy - 104), ORANGE)
    triangle((hx - 96, hy - 66), (hx - 88, hy - 160), (hx - 40, hy - 100), PINK)
    triangle((hx + 96, hy - 66), (hx + 88, hy - 160), (hx + 40, hy - 100), PINK)
    ellipse(hx, hy, 138, 122, ORANGE)
    ellipse(hx, hy + 52, 92, 72, CREAM)             # muzzle / blaze
    triangle((hx - 34, hy - 118), (hx + 34, hy - 118), (hx, hy - 6), CREAM)
    # happy closed-ish eyes looking right at noodles
    for cx in (hx - 58, hx + 58):
        ellipse(cx, hy - 18, 21, 26, INK)
        disc(cx + 7, hy - 28, 7, CLOUD)
        disc(cx - 5, hy - 8, 4, CLOUD)
    # brows up in delight
    curve([(hx - 86, hy - 62), (hx - 58, hy - 74), (hx - 30, hy - 62)], 6, ORANGE_D)
    curve([(hx + 30, hy - 62), (hx + 58, hy - 74), (hx + 86, hy - 62)], 6, ORANGE_D)
    # nose + open slurping mouth (O shape, noodles enter here)
    ellipse(hx + 18, hy + 34, 26, 19, INK)
    disc(hx + 10, hy + 28, 7, (120, 110, 120))
    ellipse(hx + 52, hy + 82, 30, 34, (140, 44, 48))   # open mouth
    ellipse(hx + 52, hy + 98, 20, 16, PINK)            # tongue
    # cheek blush
    ellipse(hx - 96, hy + 42, 28, 17, PINK)
    ellipse(hx + 104, hy + 30, 24, 15, PINK)
    # helmet bubble over head
    ring(hx, hy - 18, 176, 176, 13, SUIT)
    ring(hx, hy - 18, 190, 190, 5, SUIT_LINE)
    curve([(hx - 138, hy - 108), (hx - 92, hy - 162), (hx - 28, hy - 186)], 11, CLOUD)
    disc(hx - 150, hy + 96, 12, CLOUD)
    # collar ring: a slim band under the helmet, chest stays visible
    ellipse(hx, hy + 164, 118, 24, SUIT_LINE)
    ellipse(hx, hy + 158, 118, 22, PANEL)
    ellipse(hx, hy + 150, 96, 16, SUIT)

    # ---- ramen cup floating right, tilted ----
    cx, cy = 856, 668
    # cup body (trapezoid)
    triangle((cx - 92, cy - 60), (cx + 92, cy - 84), (cx + 64, cy + 96), CUP)
    triangle((cx - 92, cy - 60), (cx + 64, cy + 96), (cx - 62, cy + 96), CUP)
    ellipse(cx, cy - 72, 96, 30, CUP_D)
    ellipse(cx, cy - 74, 84, 24, BROTH)
    ellipse(cx - 20, cy - 78, 46, 13, NOODLE)
    # cup label: star + stripes
    star(cx, cy + 22, 34, CREAM)
    curve([(cx - 76, cy + 58), (cx, cy + 72), (cx + 68, cy + 52)], 8, CREAM)
    # egg half + narutomaki escaping upward
    ellipse(cx - 118, cy - 150, 38, 48, CREAM)
    disc(cx - 118, cy - 150, 20, GOLD)
    disc(cx + 96, cy - 178, 34, CLOUD)
    ring(cx + 96, cy - 178, 20, 20, 7, PINK)
    ring(cx + 96, cy - 178, 8, 8, 5, PINK)
    # green onion bits + carrot stars drifting
    for x, y in ((742, 420), (920, 470), (790, 300), (950, 600), (700, 250)):
        ring(x, y, 13, 13, 6, GREEN)
    star(908, 356, 20, ORANGE)
    star(756, 180, 16, ORANGE)

    # ---- noodle spiral: cup -> chopsticks -> mouth ----
    pts = []
    for i in range(81):
        t = i / 80
        # path from cup rim up-left to mouth, with sine wiggle (zero-g spiral)
        x = (cx - 30) + (hx + 74 - (cx - 30)) * t
        y = (cy - 84) + (hy + 78 - (cy - 84)) * t - 96 * math.sin(t * math.pi)
        wig = 15 * math.sin(t * math.pi * 5)
        pts.append((x + wig * 0.4, y + wig))
    curve(pts, 9, NOODLE_D)
    curve(pts, 5, NOODLE)
    # second strand hanging in a loop below chopsticks
    pts2 = []
    for i in range(61):
        t = i / 60
        x = 838 - 150 * t
        y = 470 + 150 * math.sin(t * math.pi) + 30 * t
        pts2.append((x + 14 * math.sin(t * 18), y))
    curve(pts2, 7, NOODLE_D)
    curve(pts2, 4, NOODLE)
    # broth droplets floating everywhere
    for x, y, r in ((720, 350, 13), (880, 250, 10), (790, 560, 11), (950, 520, 14),
                    (660, 210, 9), (910, 760, 12), (760, 800, 10), (430, 250, 10)):
        disc(x, y, r, BROTH)
        disc(x - r // 3, y - r // 3, max(3, r // 3), NOODLE)

    # chopsticks in right paw, gripping noodles
    line(824, 540, 918, 392, 8, (150, 96, 52))
    line(842, 556, 946, 428, 8, (176, 116, 64))
    disc(836, 548, 40, ORANGE)           # right paw over sticks
    for dx, dy in ((-20, -18), (0, -26), (20, -16)):
        disc(836 + dx, 548 + dy, 13, ORANGE)
    ellipse(836, 556, 20, 15, PINK)

    # steam curls (they drift sideways in zero g!)
    for sx, sy in ((820, 540), (880, 520)):
        pts3 = [(sx + 22 * math.sin(i / 6), sy - i * 9) for i in range(12)]
        curve(pts3, 5, (190, 205, 228))

    # motion / float sparkles around corgi
    for x, y, r in ((420, 360, 15), (780, 120, 13), (360, 700, 12), (960, 860, 14)):
        star(x, y, r, GOLD)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += img[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    draw()
    os.makedirs("/output", exist_ok=True)
    write_png("/output/entry.png")
    os.chmod("/output/entry.png", 0o644)
    print("wrote /output/entry.png")


if __name__ == "__main__":
    main()
