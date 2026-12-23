"""The Cat Clearly Did Not Knock Over That Mug.

Entry for The Cat Clearly Did Not Knock Over That Mug. An orange tabby sits bolt upright with paws together and huge innocent eyes beside a toppled blue mug and a spreading coffee spill.
Drawn with a tiny pure-Python rasterizer (standard library only)
and written as entry.png, 800x800, deterministic.
"""

import os, struct, zlib, math

W = H = 800
px = bytearray(W * H * 3)

def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i+3] = bytes(c)

def blend(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for k in range(3):
            px[i+k] = int(px[i+k] * (1 - a) + c[k] * a)

def rect(x0, y0, x1, y1, c):
    for y in range(int(y0), int(y1)):
        for x in range(int(x0), int(x1)):
            put(x, y, c)

def ellipse(cx, cy, rx, ry, c, a=1.0):
    for y in range(int(cy-ry), int(cy+ry+1)):
        for x in range(int(cx-rx), int(cx+rx+1)):
            if ((x-cx)/rx)**2 + ((y-cy)/ry)**2 <= 1:
                if a >= 1: put(x, y, c)
                else: blend(x, y, c, a)

def ring(cx, cy, rx, ry, thick, c):
    for y in range(int(cy-ry-thick), int(cy+ry+thick+1)):
        for x in range(int(cx-rx-thick), int(cx+rx+thick+1)):
            d = ((x-cx)/rx)**2 + ((y-cy)/ry)**2
            if 1 - thick/max(rx,ry) <= d <= 1 + thick/max(rx,ry):
                put(x, y, c)

def tri(p1, p2, p3, c):
    minx = int(min(p1[0], p2[0], p3[0])); maxx = int(max(p1[0], p2[0], p3[0]))
    miny = int(min(p1[1], p2[1], p3[1])); maxy = int(max(p1[1], p2[1], p3[1]))
    def sign(a, b, p): return (p[0]-b[0])*(a[1]-b[1]) - (a[0]-b[0])*(p[1]-b[1])
    for y in range(miny, maxy+1):
        for x in range(minx, maxx+1):
            d1 = sign(p1, p2, (x, y)); d2 = sign(p2, p3, (x, y)); d3 = sign(p3, p1, (x, y))
            if not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0)):
                put(x, y, c)

def line(x0, y0, x1, y1, thick, c):
    steps = int(max(abs(x1-x0), abs(y1-y0))) + 1
    for s in range(steps+1):
        t = s / steps
        ellipse(x0 + (x1-x0)*t, y0 + (y1-y0)*t, thick, thick, c)

def save_png(path):
    raw = b"".join(b"\x00" + bytes(px[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 6))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)

def out_dir():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    return out

def draw():
    # warm kitchen wall and table
    for y in range(H):
        t = y / H
        rect(0, y, W, y+1, (int(250-26*t), int(232-30*t), int(196-34*t)))
    rect(0, 560, W, H, (168, 112, 70))                  # tabletop
    rect(0, 560, W, 578, (190, 134, 88))
    for x in range(0, W, 130):
        rect(x, 578, x+4, H, (150, 98, 60))
    # window light, upper left
    rect(64, 64, 300, 300, (255, 250, 228))
    rect(64, 64, 300, 82, (196, 150, 104)); rect(64, 282, 300, 300, (196, 150, 104))
    rect(64, 64, 82, 300, (196, 150, 104)); rect(282, 64, 300, 300, (196, 150, 104))
    rect(173, 64, 191, 300, (196, 150, 104)); rect(64, 173, 300, 191, (196, 150, 104))
    ellipse(130, 128, 34, 34, (255, 214, 110))
    # coffee spill first, so cat and mug sit on top of its edge
    ellipse(560, 648, 196, 52, (96, 54, 32))
    ellipse(452, 676, 96, 34, (110, 64, 38))
    ellipse(668, 612, 70, 26, (110, 64, 38))
    ellipse(560, 640, 150, 36, (124, 74, 44))
    for (x, y, r) in [(392, 622, 13), (724, 668, 16), (640, 700, 11), (470, 712, 9)]:
        ellipse(x, y, r, r*0.62, (96, 54, 32))
    # the knocked-over mug on its side, handle up, coffee pouring from its mouth
    ellipse(596, 560, 96, 74, (64, 138, 196))           # mug body lying sideways
    ellipse(516, 560, 34, 72, (48, 112, 168))           # open mouth rim
    ellipse(516, 560, 24, 58, (70, 40, 26))             # coffee inside the mouth
    ring(648, 492, 44, 34, 13, (64, 138, 196))          # handle sticking up
    ellipse(606, 540, 30, 20, (140, 196, 238), 0.8)     # glaze shine
    tri((500, 596), (540, 596), (548, 660), (96, 54, 32))  # pour stream into the spill
    # cat sitting bolt upright beside the crime scene, facing the viewer
    ellipse(268, 636, 118, 30, (140, 92, 56), 0.55)     # soft shadow
    # tail curled neatly around the paws - the picture of innocence
    for i in range(26):
        ang = math.radians(150 - i * 6.2)
        ellipse(268 + 150*math.cos(ang), 618 + 52*math.sin(ang), 21, 17, (238, 148, 70))
    for i in range(0, 26, 5):
        ang = math.radians(150 - i * 6.2)
        ellipse(268 + 150*math.cos(ang), 618 + 52*math.sin(ang), 9, 8, (196, 104, 44))
    ellipse(268, 500, 122, 142, (242, 156, 76))         # body
    ellipse(268, 548, 76, 96, (255, 240, 222))          # cream chest
    for dx in (-88, -44, 44, 88):                       # tabby stripes on the flanks
        line(268+dx, 452, 268+dx*1.06, 512, 8, (206, 112, 48))
    # front legs straight down, paws together, nowhere near the mug
    rect(222, 540, 258, 648, (242, 156, 76))
    rect(278, 540, 314, 648, (242, 156, 76))
    ellipse(240, 654, 30, 17, (255, 240, 222))
    ellipse(296, 654, 30, 17, (255, 240, 222))
    line(240, 646, 240, 660, 3, (206, 160, 120))
    line(296, 646, 296, 660, 3, (206, 160, 120))
    # head: wide innocent eyes, ears up, tiny mouth
    tri((176, 330), (162, 196), (256, 272), (232, 138, 62))
    tri((360, 330), (374, 196), (280, 272), (232, 138, 62))
    tri((190, 300), (182, 226), (238, 274), (250, 182, 156))
    tri((346, 300), (354, 226), (298, 274), (250, 182, 156))
    ellipse(268, 360, 126, 108, (242, 156, 76))
    ellipse(268, 414, 72, 52, (255, 240, 222))          # muzzle
    for dx in (-36, 0, 36):                             # forehead stripes
        line(268+dx, 268, 268+dx, 306, 7, (206, 112, 48))
    ellipse(216, 356, 27, 34, (255, 255, 255))          # huge guileless eyes
    ellipse(320, 356, 27, 34, (255, 255, 255))
    ellipse(216, 360, 16, 24, (44, 96, 64))
    ellipse(320, 360, 16, 24, (44, 96, 64))
    ellipse(216, 362, 8, 13, (24, 24, 24))
    ellipse(320, 362, 8, 13, (24, 24, 24))
    ellipse(210, 348, 6, 8, (255, 255, 255))
    ellipse(314, 348, 6, 8, (255, 255, 255))
    line(186, 306, 232, 296, 6, (206, 112, 48))         # raised brows
    line(350, 306, 304, 296, 6, (206, 112, 48))
    tri((254, 402), (282, 402), (268, 418), (226, 120, 128))  # nose
    ring(252, 424, 15, 11, 4, (160, 96, 72))             # tiny w mouth
    ring(284, 424, 15, 11, 4, (160, 96, 72))
    ellipse(186, 410, 24, 14, (250, 170, 150), 0.75)    # blush
    ellipse(350, 410, 24, 14, (250, 170, 150), 0.75)
    for s in (-1, 1):                                   # whiskers, perfectly tidy
        for dy in (-12, 2, 16):
            line(268 + s*52, 408+dy, 268 + s*138, 398+dy*2, 3, (255, 252, 246))
    # a single coffee paw-print trail leading away - not from this cat, surely
    for (x, y) in [(430, 716), (486, 738), (548, 752)]:
        ellipse(x, y, 13, 10, (96, 54, 32))
        for dx in (-14, 0, 14):
            ellipse(x+dx, y-15, 6, 7, (96, 54, 32))

def main():
    draw()
    save_png(os.path.join(out_dir(), "entry.png"))

if __name__ == "__main__":
    main()
