# Night shift at the tiny lighthouse: one penguin keeper, one lamp kept
# lit, two sleepy boats waved safely home. Cap, scarf, mug: shift kit.
# Pure-stdlib rasterizer writing a 1024x1024 PNG to /output/entry.png.
import math, os, struct, zlib

W = H = 1024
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
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            put(x, y, c)

def ellipse(cx, cy, rx, ry, c, a=1.0):
    for y in range(int(cy-ry), int(cy+ry)+1):
        for x in range(int(cx-rx), int(cx+rx)+1):
            if ((x-cx)/rx)**2 + ((y-cy)/ry)**2 <= 1:
                blend(x, y, c, a) if a < 1 else put(x, y, c)

def tri(p, q, r, c, a=1.0):
    (x0, y0), (x1, y1), (x2, y2) = [(round(u), round(v)) for u, v in (p, q, r)]
    den = (y1-y2)*(x0-x2) + (x2-x1)*(y0-y2)
    for y in range(min(y0, y1, y2), max(y0, y1, y2)+1):
        for x in range(min(x0, x1, x2), max(x0, x1, x2)+1):
            w0 = ((y1-y2)*(x-x2) + (x2-x1)*(y-y2)) / den
            w1 = ((y2-y0)*(x-x2) + (x0-x2)*(y-y2)) / den
            if w0 >= 0 and w1 >= 0 and w0 + w1 <= 1:
                blend(x, y, c, a) if a < 1 else put(x, y, c)

def line(p, q, w, c):
    n = max(round(abs(q[0]-p[0])), round(abs(q[1]-p[1])), 1)
    for i in range(n+1):
        ellipse(p[0]+(q[0]-p[0])*i/n, p[1]+(q[1]-p[1])*i/n, w, w, c)

# sky gradient + stars + moon
for y in range(H):
    t = y / H
    rect(0, y, W, y+1, (int(10+30*t), int(16+40*t), int(48+70*t)))
for i in range(160):
    x, y = (i*373) % W, (i*197) % 560
    ellipse(x, y, 2 if i % 5 else 3, 2 if i % 5 else 3, (255, 244, 200))
ellipse(150, 140, 58, 58, (250, 238, 190))
ellipse(178, 122, 50, 50, (16, 24, 66))

# sea
rect(0, 760, W, H, (14, 62, 96))
for i in range(46):
    x, y = (i*211) % W, 790 + (i*53) % 210
    line((x, y), (x+44, y), 3, (52, 120, 160))

# sleepy boats (left, under the beam)
def boat(cx, cy, s, hull, sail):
    tri((cx, cy-120*s), (cx, cy-10*s), (cx+78*s, cy-10*s), sail)
    tri((cx-8*s, cy-100*s), (cx-8*s, cy-10*s), (cx-62*s, cy-10*s), (240, 240, 235))
    line((cx, cy-128*s), (cx, cy), 4*s, (90, 60, 35))
    tri((cx-86*s, cy), (cx+92*s, cy), (cx+58*s, cy+42*s), hull)
    tri((cx-86*s, cy), (cx-58*s, cy+42*s), (cx+58*s, cy+42*s), hull)
    # closed sleepy eye on the sail + a drooping flag
    line((cx+22*s, cy-58*s), (cx+48*s, cy-58*s), 4*s, (60, 60, 80))
    tri((cx, cy-128*s), (cx+34*s, cy-118*s), (cx, cy-106*s), (230, 90, 90))
boat(190, 800, 1.0, (170, 70, 60), (252, 226, 170))
boat(105, 918, 0.55, (70, 110, 160), (220, 238, 250))

# rocky island
ellipse(760, 940, 330, 150, (52, 56, 72))
ellipse(700, 880, 220, 110, (66, 70, 88))

# lighthouse (tiny, striped, slightly leaning with effort)
for i, y in enumerate(range(300, 820, 74)):
    c = (238, 238, 232) if i % 2 == 0 else (216, 64, 64)
    w = 78 - (820-y)//14
    rect(760-w, y, 760+w, y+74, c)
rect(660, 272, 860, 300, (40, 44, 62))            # gallery
rect(700, 176, 820, 272, (255, 214, 110))          # lamp room glow
rect(700, 176, 716, 272, (40, 44, 62)); rect(804, 176, 820, 272, (40, 44, 62))
rect(752, 176, 768, 272, (40, 44, 62))
tri((676, 176), (844, 176), (760, 96), (216, 64, 64))   # roof
ellipse(760, 224, 34, 34, (255, 246, 190))         # the lamp itself
rect(728, 700, 792, 820, (90, 58, 36))             # door
ellipse(760, 700, 32, 32, (90, 58, 36))
ellipse(760, 470, 26, 34, (255, 226, 150))         # lit window

# lamp beams sweeping over the boats
tri((740, 224), (40, 600), (150, 880), (255, 224, 130), 0.42)
tri((780, 224), (980, 560), (1024, 760), (255, 230, 150), 0.20)
ellipse(760, 224, 120, 120, (255, 236, 170), 0.25)

# the penguin keeper, big in the foreground, waving the boats in
ellipse(430, 640, 150, 215, (28, 32, 48))          # body
ellipse(430, 690, 102, 160, (248, 248, 244))       # belly
ellipse(430, 428, 108, 100, (28, 32, 48))          # head
ellipse(388, 420, 34, 44, (248, 248, 244))         # face patches
ellipse(472, 420, 34, 44, (248, 248, 244))
ellipse(392, 414, 11, 15, (20, 20, 28))            # eyes (half-mast, night shift)
ellipse(468, 414, 11, 15, (20, 20, 28))
rect(374, 398, 410, 412, (28, 32, 48)); rect(450, 398, 486, 412, (28, 32, 48))
tri((404, 452), (456, 452), (430, 492), (245, 150, 40))   # beak
ellipse(352, 470, 26, 16, (250, 170, 160), 0.7)    # blush
ellipse(508, 470, 26, 16, (250, 170, 160), 0.7)
# keeper's cap + scarf
ellipse(430, 356, 104, 42, (216, 64, 64))
rect(330, 348, 530, 372, (216, 64, 64))
ellipse(430, 316, 26, 26, (252, 226, 170))
ellipse(430, 528, 96, 30, (240, 180, 60))
tri((492, 540), (548, 540), (520, 640), (240, 180, 60))
# flippers: one waving high, one holding a steaming mug
line((300, 600), (168, 430), 34, (28, 32, 48))
ellipse(158, 412, 34, 44, (28, 32, 48))
line((556, 640), (612, 742), 32, (28, 32, 48))
rect(584, 716, 654, 782, (216, 64, 64))            # mug
ellipse(662, 748, 20, 26, (216, 64, 64)); ellipse(664, 748, 11, 16, (40, 60, 90))
for dx in (-18, 14):
    line((619+dx, 698), (607+dx, 666), 5, (220, 230, 245))
    line((607+dx, 666), (622+dx, 638), 5, (220, 230, 245))
# feet
ellipse(362, 862, 58, 24, (245, 150, 40))
ellipse(498, 862, 58, 24, (245, 150, 40))

raw = b''.join(b'\x00' + bytes(px[y*W*3:(y+1)*W*3]) for y in range(H))
def chunk(tag, data):
    return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag+data))
png = (b'\x89PNG\r\n\x1a\n'
       + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
       + chunk(b'IDAT', zlib.compress(raw, 9))
       + chunk(b'IEND', b''))
os.makedirs('/output', exist_ok=True)
open('/output/entry.png', 'wb').write(png)
print('wrote', len(png), 'bytes')
