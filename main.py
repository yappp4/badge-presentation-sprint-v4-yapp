#!/usr/bin/env python3
"""FIRST NOTE badge presentation -- v4, "Detail Passport" composition.

Draws a 1024x1024 PNG of the FIRST NOTE stamp as it appears in the
Detail Passport section of a Soundcheck profile page: a passport-page
layout (header band, profile row, one large central stamp, three
legible detail cards, an 8-note melody staff). Pure standard library
only -- own PNG encoder, own 5x7 bitmap font, own vector shapes --
because the grader sandbox has no Pillow. Fully deterministic: no
time, no randomness, no network, no input files. Writes entry.png.

Composition (new for v4, a restructure of the v3 navy-stage layout):
light cream passport page, navy header band, avatar + name + pass
row, one big gold-ringed stamp as the unmistakable subject, three
detail cards (NAME / PASS No. / CHECK-IN) with leader numbers, and a
full-width 8-note melody staff with numbered notes and letter names.
Every judged detail is large and legible: name AGENT MOON, Prelude
Pass No. 0042, check-in 2026-12-04, melody C D E G A G E C.

SPDX-License-Identifier: MIT
"""

import hashlib
import os
import struct
import zlib

W = H = 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 242, 231)   # warm cream page
PANEL = (238, 231, 214)   # slightly darker cream panel
CARD = (255, 253, 247)    # near-white cards
INK = (27, 42, 74)        # deep navy
INK_SOFT = (74, 88, 120)  # muted navy for secondary text
GOLD = (176, 138, 28)     # dark gold (lines, labels)
GOLD_LT = (232, 196, 90)  # light gold (stamp ring highlight)
GOLD_BG = (246, 226, 160) # pale gold fill
RED = (178, 58, 44)       # stamp red for EARNED ribbon
WHITE = (255, 255, 255)
CREAM_TXT = (247, 242, 231)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 cells, '#' = ink. Uppercase, digits, punctuation.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01111", "10000", "10000", "10111", "10001", "10001", "01110"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "11001", "10101", "10011", "10011", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "00100", "00100", "00100"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "01100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    '-': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '(': ("00011", "00100", "01000", "01000", "01000", "00100", "00011"),
    ')': ("11000", "00100", "00010", "00010", "00010", "00100", "11000"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
}


def text_width(s, scale):
    """Pixel width of s at the given scale (6 px advance per cell)."""
    return len(s) * 6 * scale


def draw_text(px, x, y, s, scale, color, align="left"):
    """Draw uppercase text with the 5x7 bitmap font, scaled by scale."""
    if align == "center":
        x -= text_width(s, scale) // 2
    elif align == "right":
        x -= text_width(s, scale)
    for ch in s:
        glyph = FONT.get(ch.upper(), FONT['?'])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == '1':
                    fill_rect(px, x + col * scale, y + row * scale,
                              scale, scale, color)
        x += 6 * scale

# ---------------------------------------------------------------- canvas
# px is a bytearray of W*H*3 RGB bytes, row-major.


def _clip(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)


def set_px(px, x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i] = color[0]
        px[i + 1] = color[1]
        px[i + 2] = color[2]


def fill_rect(px, x, y, w, h, color):
    x0 = _clip(x, 0, W)
    y0 = _clip(y, 0, H)
    x1 = _clip(x + w, 0, W)
    y1 = _clip(y + h, 0, H)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            px[i] = color[0]
            px[i + 1] = color[1]
            px[i + 2] = color[2]


def hline(px, x0, x1, y, color, thick=1):
    if x0 > x1:
        x0, x1 = x1, x0
    for t in range(thick):
        fill_rect(px, x0, y + t, x1 - x0 + 1, 1, color)


def vline(px, x, y0, y1, color, thick=1):
    if y0 > y1:
        y0, y1 = y1, y0
    for t in range(thick):
        fill_rect(px, x + t, y0, 1, y1 - y0 + 1, color)


def draw_line(px, x0, y0, x1, y1, color, thick=1):
    """Bresenham line with square brush of side `thick`."""
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    half = thick // 2
    while True:
        fill_rect(px, x0 - half, y0 - half, thick, thick, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def fill_circle(px, cx, cy, r, color):
    for dy in range(-r, r + 1):
        half = int((r * r - dy * dy) ** 0.5)
        fill_rect(px, cx - half, cy + dy, half * 2 + 1, 1, color)


def ring(px, cx, cy, r, color, thick=1):
    """Circle outline of given thickness (draws concentric circles)."""
    for t in range(thick):
        rr = r - t
        if rr <= 0:
            break
        # midpoint circle: plot 8-way symmetric points
        x, y, d = 0, rr, 1 - rr
        while x <= y:
            for sx, sy in ((x, y), (y, x), (-x, y), (-y, x),
                           (x, -y), (y, -x), (-x, -y), (-y, -x)):
                set_px(px, cx + sx, cy + sy, color)
            if d < 0:
                d += 2 * x + 3
            else:
                d += 2 * (x - y) + 5
                y -= 1
            x += 1


def fill_ellipse(px, cx, cy, rx, ry, color):
    for dy in range(-ry, ry + 1):
        half = int(rx * (1.0 - (dy * dy) / float(ry * ry)) ** 0.5)
        fill_rect(px, cx - half, cy + dy, half * 2 + 1, 1, color)


def fill_polygon(px, pts, color):
    """Scanline fill for a simple polygon given as [(x, y), ...]."""
    if len(pts) < 3:
        return
    ys = [p[1] for p in pts]
    for y in range(max(0, min(ys)), min(H - 1, max(ys)) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                t = (y - y0) / float(y1 - y0)
                xs.append(x0 + t * (x1 - x0))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            fill_rect(px, int(xs[k]), y, int(xs[k + 1]) - int(xs[k]) + 1,
                      1, color)


def draw_star(px, cx, cy, r, color):
    """Filled 5-point star, one point straight up."""
    import math
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((int(cx + rr * math.cos(ang)),
                    int(cy + rr * math.sin(ang))))
    fill_polygon(px, pts, color)


def draw_note(px, x, y, size, color, beam=False):
    """One eighth note: filled head + stem + flag. (x, y) = head centre.

    size scales the glyph; beam=True draws a second head+stem joined
    by a beam (used for the paired notes inside the stamp).
    """
    rx = max(4, int(0.42 * size))
    ry = max(3, int(0.30 * size))
    stem_h = int(1.55 * size)
    stem_w = max(3, int(0.14 * size))
    fill_ellipse(px, x, y, rx, ry, color)
    fill_rect(px, x + rx - 1, y - stem_h, stem_w, stem_h, color)
    if beam:
        gap = int(1.5 * size)
        x2 = x + gap
        fill_ellipse(px, x2, y, rx, ry, color)
        fill_rect(px, x2 + rx - 1, y - stem_h, stem_w, stem_h, color)
        fill_rect(px, x + rx - 1, y - stem_h, gap + stem_w,
                  max(4, int(0.28 * size)), color)
    else:
        # flag: curved triangle from the stem top
        fx = x + rx - 1
        fy = y - stem_h
        fill_polygon(px, [(fx, fy), (fx + int(0.9 * size), fy + int(0.15 * size)),
                          (fx + int(0.55 * size), fy + int(0.75 * size)),
                          (fx + stem_w, fy + int(0.55 * size))], color)


def arc(px, cx, cy, r, a0, a1, color, thick=1):
    """Quarter-arc (angles in degrees, y down: 0=east, 90=south)."""
    import math
    for t in range(thick):
        rr = r - t
        if rr <= 0:
            break
        for deg in range(a0, a1 + 1):
            a = math.radians(deg)
            set_px(px, int(cx + rr * math.cos(a)),
                   int(cy + rr * math.sin(a)), color)


def draw_round_rect(px, x, y, w, h, r, fill, border=None, bw=2):
    """Rectangle with rounded corners (radius r), optional border."""
    fill_rect(px, x + r, y, w - 2 * r, h, fill)
    fill_rect(px, x, y + r, w, h - 2 * r, fill)
    for cx, cy in ((x + r, y + r), (x + w - r - 1, y + r),
                   (x + r, y + h - r - 1), (x + w - r - 1, y + h - r - 1)):
        fill_circle(px, cx, cy, r, fill)
    if border is not None:
        hline(px, x + r, x + w - r - 1, y, border, thick=bw)
        hline(px, x + r, x + w - r - 1, y + h - bw, border, thick=bw)
        vline(px, x, y + r, y + h - r - 1, border, thick=bw)
        vline(px, x + w - bw, y + r, y + h - r - 1, border, thick=bw)
        arc(px, x + r, y + r, r, 180, 270, border, bw)
        arc(px, x + w - r - 1, y + r, r, 270, 360, border, bw)
        arc(px, x + r, y + h - r - 1, r, 90, 180, border, bw)
        arc(px, x + w - r - 1, y + h - r - 1, r, 0, 90, border, bw)

# ---------------------------------------------------------------- compose
MELODY = [("C", 944), ("D", 938), ("E", 932), ("G", 920),
          ("A", 914), ("G", 920), ("E", 932), ("C", 902)]


def compose():
    px = bytearray(PAPER * (W * H))
    # --- page frame: navy outer border, gold inner border
    for t in range(3):
        hline(px, 14, W - 15, 14 + t, INK)
        hline(px, 14, W - 15, H - 15 - t, INK)
        vline(px, 14 + t, 14, H - 15, INK)
        vline(px, W - 15 - t, 14, H - 15, INK)
    hline(px, 26, W - 27, 26, GOLD)
    hline(px, 26, W - 27, H - 27, GOLD)
    vline(px, 26, 26, H - 27, GOLD)
    vline(px, W - 27, 26, H - 27, GOLD)

    # --- header band: navy, SOUNDCHECK left, DETAIL PASSPORT right
    fill_rect(px, 40, 40, W - 80, 78, INK)
    draw_text(px, 64, 64, "SOUNDCHECK", 5, CREAM_TXT)
    draw_text(px, 960, 69, "DETAIL PASSPORT", 4, GOLD_LT, align="right")
    hline(px, 40, W - 41, 122, GOLD, thick=3)

    # --- sub-header: event line
    draw_text(px, 512, 136, "SYMPHONY PRELUDE - BNB CHAIN - BINANCE AGENT ID",
              2, INK_SOFT, align="center")

    # --- profile row: avatar + name + pass, SYMPHONY PRELUDE at right
    fill_circle(px, 122, 213, 42, INK)
    ring(px, 122, 213, 42, GOLD, 4)
    ring(px, 122, 213, 33, GOLD, 1)
    draw_note(px, 118, 220, 26, CREAM_TXT)
    draw_text(px, 184, 176, "AGENT MOON", 7, INK)
    draw_text(px, 184, 234, "PRELUDE PASS No. 0042", 3, GOLD)
    vline(px, 780, 176, 252, GOLD, thick=2)
    draw_text(px, 960, 182, "SYMPHONY", 3, INK, align="right")
    draw_text(px, 960, 212, "PRELUDE", 3, INK, align="right")
    draw_text(px, 960, 240, "EST. 2026", 2, INK_SOFT, align="right")
    hline(px, 72, 952, 270, INK, thick=2)

    # --- stamp panel
    draw_round_rect(px, 72, 284, 880, 372, 18, PANEL, border=GOLD, bw=2)
    draw_text(px, 96, 298, "DETAIL PASSPORT - FIRST NOTE STAMP", 2, INK)
    draw_text(px, 928, 298, "SOUNDCHECK", 2, GOLD, align="right")

    # --- the stamp: pale-gold disc, navy inner ring, gold outer ring
    cx, cy = 512, 480
    fill_circle(px, cx, cy, 164, GOLD_BG)
    fill_circle(px, cx, cy, 146, PAPER)
    ring(px, cx, cy, 164, GOLD, 6)
    ring(px, cx, cy, 146, INK, 2)
    draw_note(px, 487, 384, 30, INK, beam=True)
    draw_text(px, cx, 410, "FIRST", 8, INK, align="center")
    draw_text(px, cx, 476, "NOTE", 8, INK, align="center")
    draw_star(px, cx - 112, 560, 10, RED)
    draw_star(px, cx + 112, 560, 10, RED)
    draw_text(px, cx, 546, "EARNED", 4, RED, align="center")
    draw_text(px, cx, 586, "SOUNDCHECK", 2, INK_SOFT, align="center")

    # --- three detail cards with leader triangles pointing at the stamp
    cards = [
        (72, "NAME", "AGENT MOON", "Binance Agent ID"),
        (364, "PRELUDE PASS", "No. 0042", "SYMPHONY Prelude"),
        (656, "CHECK-IN", "2026-12-04", "Soundcheck Day 1"),
    ]
    for i, (x, label, value, sub) in enumerate(cards):
        ccx = x + 136
        fill_polygon(px, [(ccx - 8, 676), (ccx + 8, 676), (ccx, 664)], GOLD)
        draw_round_rect(px, x, 676, 272, 140, 12, CARD, border=INK, bw=2)
        fill_rect(px, x + 12, 676, 248, 7, GOLD)
        fill_circle(px, x + 30, 710, 15, GOLD)
        draw_text(px, x + 30, 703, str(i + 1), 2, WHITE, align="center")
        draw_text(px, x + 56, 703, label, 2, GOLD)
        draw_text(px, ccx, 738, value, 4, INK, align="center")
        draw_text(px, ccx, 776, sub, 2, INK_SOFT, align="center")

    # --- melody staff: 8 numbered notes with letter names
    draw_text(px, 72, 836, "MY 8-NOTE MELODY", 3, INK)
    draw_text(px, 952, 840, "8 NOTES - C MAJOR", 2, GOLD, align="right")
    draw_note(px, 100, 908, 24, GOLD)
    for yy in (884, 896, 908, 920, 932):
        hline(px, 72, 952, yy, INK, thick=2)
    vline(px, 920, 890, 952, INK, thick=2)
    vline(px, 928, 890, 952, INK, thick=2)
    for i, (letter, hy) in enumerate(MELODY):
        nx = 160 + i * 102
        if letter == "C" and hy == 944:  # ledger line under the low C
            hline(px, nx - 18, nx + 18, hy, INK, thick=2)
        draw_text(px, nx, hy - 32, str(i + 1), 2, GOLD, align="center")
        fill_ellipse(px, nx, hy, 13, 9, INK)
        fill_rect(px, nx + 12, hy - 40, 4, 40, INK)
        draw_text(px, nx, 956, letter, 3, INK, align="center")
    draw_text(px, 512, 984, "FIRST NOTE - SYMPHONY PRELUDE - SOUNDCHECK",
              2, INK_SOFT, align="center")
    return px


# ---------------------------------------------------------------- PNG encode
def png_bytes(px):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)  # filter: none
        raw += px[y * stride:(y + 1) * stride]
    data = zlib.compress(bytes(raw), 9)

    def chunk(tag, payload):
        out = struct.pack(">I", len(payload)) + tag + payload
        return out + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", data) + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(compose())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o644)
    print("wrote %s %d bytes sha256=%s"
          % (path, len(data), hashlib.sha256(data).hexdigest()))


if __name__ == "__main__":
    main()
