# Ep17 — 11 dias sem dormir (Randy Gardner, 1963–64) — estilo STICKMAN SKETCH
# Legendas: uma palavra por vez, Montserrat Bold branca em caixa preta arredondada, corte seco.
import cairo, math, json, sys, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
D = json.load(open('aud/durs.json'))
STARTS = np.concatenate([[0], np.cumsum(D)[:-1]])
sys.path.insert(0, '.')
from script import LINES
from shots import SHOTS

# ---------- palavras ----------
def load_words(i):
    out = []
    for a, b, x in json.load(open(f'aud/n{i}.json')):
        ps = x.split()
        wts = [len(p) * (4 if p.isdigit() else 1) for p in ps]; tot = sum(wts); acc = 0
        for k, p in enumerate(ps):
            out.append([a + (b - a) * acc / tot, a + (b - a) * (acc + wts[k]) / tot, p]); acc += wts[k]
    return out
WR = [load_words(i) for i in range(len(D))]
DISP = []
for i in range(len(D)):
    sw = LINES[i].split()
    DISP.append(sw if len(sw) == len(WR[i]) else [w[2] for w in WR[i]])
    if len(sw) != len(WR[i]): print('ALINHAMENTO diferente na cena', i, len(sw), len(WR[i]), file=sys.stderr)

def norm(x): return x.lower().strip('.,!?…:;')
def wt(i, w, n=0):
    k = 0
    for a, b, x in WR[i]:
        if norm(x) == w:
            if k == n: return a
            k += 1
    print('MISSING', i, w, file=sys.stderr); return 0.0

# ---------- cores ----------
def rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
INK = (0.067, 0.067, 0.067); WHITE = (1, 1, 1)
BLUE = rgb('3A9BF5'); LBLUE = rgb('B8E3FF'); BROWN = rgb('9C6B3E'); LBROWN = rgb('C99763')
SKIN = rgb('F7C4A5'); RED = rgb('E85D54'); YEL = rgb('F9B316'); GREEN = rgb('69A332')
DGRAY = (0.33, 0.34, 0.37); LGRAY = (0.82, 0.83, 0.85)
def c255(c): return tuple(int(v * 255) for v in c)

JS = 0
TPG = 0.0
ZL = 1.0
def nz(a, b=0.0):
    v = math.sin(a * 12.9898 + b * 78.233 + JS * 37.719) * 43758.5453
    return (v - math.floor(v)) * 2 - 1

# ---------- primitivas (traço de marcador com tremida) ----------
def stroke(c, pts, w=8, col=INK, closed=False, fill=None, amp=2.0, seed=0):
    P = [(x + nz(i + seed, 1.3) * amp, y + nz(i + seed, 2.7) * amp) for i, (x, y) in enumerate(pts)]
    c.move_to(*P[0])
    for p in P[1:]: c.line_to(*p)
    if closed: c.close_path()
    if fill is not None:
        c.set_source_rgb(*fill); c.fill_preserve()
    c.set_source_rgb(*col); c.set_line_width(w / ZL); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.stroke()

def ell_pts(cx, cy, rx, ry, rot=0.0, n=28, a0=0.0, a1=2 * math.pi):
    pts = []
    for k in range(n + 1 if a1 - a0 < 2 * math.pi - 1e-6 else n):
        a = a0 + (a1 - a0) * k / n
        x, y = rx * math.cos(a), ry * math.sin(a)
        pts.append((cx + x * math.cos(rot) - y * math.sin(rot), cy + x * math.sin(rot) + y * math.cos(rot)))
    return pts

def ellipse(c, cx, cy, rx, ry, w=8, fill=WHITE, col=INK, rot=0.0, seed=0, amp=1.6):
    stroke(c, ell_pts(cx, cy, rx, ry, rot), w, col, True, fill, amp, seed)

def arc(c, cx, cy, rx, ry, a0, a1, w=8, col=INK, seed=0, fill=None):
    stroke(c, ell_pts(cx, cy, rx, ry, 0, 18, math.radians(a0), math.radians(a1)), w, col, fill is not None, fill, 1.2, seed)

def rect(c, x0, y0, x1, y1, w=8, fill=WHITE, col=INK, seed=0, amp=2.0):
    stroke(c, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], w, col, True, fill, amp, seed)

TXT = []
def txt(s, size, cx, cy, col=INK, rot=0, weight='Black'): TXT.append((s, size, cx, cy, c255(col), rot, weight))

# ---------- personagens ----------
def man(c, x, y, s=1.0, f=1, arm=(-15, 15), leg=(8, -8), expr='n', hat=None, prop=None, w=8, robe=None, beard=None, alpha=1.0):
    d = lambda a, L, ox, oy: (ox + f * L * math.sin(math.radians(a)) * s, oy + L * math.cos(math.radians(a)) * s)
    ph = TPG * 6 + x * 0.013
    y = y - (abs(math.sin(ph * 1.5)) * 18 * s if expr == 'shock' else 0)
    bob = (0.5 + 0.5 * math.sin(ph)) * 7 * s
    sway = 15 if expr == 'shock' else 8
    hip0 = y - 115 * s
    hipy, shy, hy = hip0 - bob * 0.5, y - 190 * s - bob, y - 252 * s - bob * 1.4 + 3 * math.sin(ph * 0.5) * s
    for a in leg: stroke(c, [(x, hipy), d(a, 115, x, hip0)], w)
    stroke(c, [(x, shy), (x, hipy)], w)
    if robe is not None:
        stroke(c, [(x - 26 * s, shy), (x + 26 * s, shy), (x + 58 * s, hip0 + 45 * s), (x - 58 * s, hip0 + 45 * s)], w, INK, True, robe, 1.4, 21)
        stroke(c, [(x - 40 * s, hipy - 4 * s), (x + 40 * s, hipy - 4 * s)], 5, INK, False, None, 1, 22)
    hands = []
    for k, a in enumerate(arm):
        a = a + sway * math.sin(ph * 1.7 + k * 2.3)
        e = d(a, 95, x, shy + 8 * s); stroke(c, [(x, shy + 8 * s), e], w); hands.append(e)
    if prop == 'tie': stroke(c, [(x, shy + 4 * s), (x - 16 * s, shy + 56 * s), (x + 16 * s, shy + 56 * s)], 5, INK, True, RED, 1)
    if prop == 'medal':
        ellipse(c, x, shy + 40 * s, 13 * s, 13 * s, 5, YEL); stroke(c, [(x, shy + 6 * s), (x, shy + 28 * s)], 4, RED)
    ellipse(c, x, hy, 46 * s, 46 * s, w, WHITE, seed=3)
    if beard:
        L = 150 if beard == 'long' else 75
        bc = LGRAY if beard == 'long' else (BROWN if beard == 'brown' else DGRAY)
        stroke(c, [(x - 44 * s, hy + 4 * s), (x - 34 * s, hy + (L * 0.55) * s), (x, hy + L * s), (x + 34 * s, hy + (L * 0.55) * s), (x + 44 * s, hy + 4 * s), (x + 22 * s, hy + 34 * s), (x - 22 * s, hy + 34 * s)], 6, INK, True, bc, 1.2, 23)
        for k in range(3): stroke(c, [(x + (k - 1) * 16 * s, hy + 50 * s), (x + (k - 1) * 12 * s, hy + (L * 0.75) * s)], 3, INK, False, None, 0.8, k)
    ex = 15 * s; ey = hy - 6 * s; my = hy + 20 * s
    if expr in ('n', 'sad', 'smile', 'angry'):
        blink = (int(TPG * 15) + int(x)) % 40 == 0
        for sg in (-1, 1):
            if blink: stroke(c, [(x + sg * ex - 7 * s, ey), (x + sg * ex + 7 * s, ey)], 4)
            else: ellipse(c, x + sg * ex, ey, 4.5 * s, 4.5 * s, 3, INK)
    if expr == 'n': stroke(c, [(x - 12 * s, my), (x + 12 * s, my)], 6)
    elif expr == 'sad': arc(c, x, my + 14 * s, 15 * s, 12 * s, 200, 340, 6)
    elif expr == 'smile': arc(c, x, my - 8 * s, 18 * s, 14 * s, 20, 160, 6)
    elif expr == 'angry':
        stroke(c, [(x - ex - 10 * s, ey - 14 * s), (x - ex + 8 * s, ey - 6 * s)], 6)
        stroke(c, [(x + ex + 10 * s, ey - 14 * s), (x + ex - 8 * s, ey - 6 * s)], 6)
        stroke(c, [(x - 14 * s, my + 2 * s), (x + 14 * s, my - 2 * s)], 6)
    elif expr == 'shock':
        for sg in (-1, 1):
            ellipse(c, x + sg * ex, ey, 11 * s, 11 * s, 4, WHITE); ellipse(c, x + sg * ex, ey, 3.5 * s, 3.5 * s, 2, INK)
        ellipse(c, x, my + 4 * s, 9 * s, 13 * s, 5, INK)
    elif expr == 'x':
        for sg in (-1, 1):
            stroke(c, [(x + sg * ex - 9 * s, ey - 9 * s), (x + sg * ex + 9 * s, ey + 9 * s)], 5)
            stroke(c, [(x + sg * ex - 9 * s, ey + 9 * s), (x + sg * ex + 9 * s, ey - 9 * s)], 5)
        arc(c, x, my + 14 * s, 15 * s, 10 * s, 200, 340, 6)
    elif expr == 'laugh':
        for sg in (-1, 1): arc(c, x + sg * ex, ey + 4 * s, 9 * s, 8 * s, 200, 340, 5)
        ellipse(c, x, my, 17 * s, 14 * s, 5, INK); ellipse(c, x, my + 8 * s, 9 * s, 6 * s, 0.1, RED, RED)
    elif expr == 'smug':
        for sg in (-1, 1):
            ellipse(c, x + sg * ex, ey, 9 * s, 9 * s, 3, WHITE); rect(c, x + sg * ex - 11 * s, ey - 12 * s, x + sg * ex + 11 * s, ey - 1 * s, 0.1, WHITE, WHITE, 0, 0)
            ellipse(c, x + sg * ex + f * 3 * s, ey + 2 * s, 3 * s, 3 * s, 2, INK)
            stroke(c, [(x + sg * ex - 10 * s, ey - 2 * s), (x + sg * ex + 10 * s, ey - 2 * s)], 4)
        stroke(c, [(x - 12 * s, my), (x + 6 * s, my + 2 * s), (x + 16 * s, my - 6 * s)], 5)
    if hat == 'elder':
        arc(c, x, hy - 2 * s, 46 * s, 46 * s, 150, 210, 7, INK, 5, LGRAY); arc(c, x, hy - 2 * s, 46 * s, 46 * s, -30, 30, 7, INK, 6, LGRAY)
        for sg in (-1, 1): stroke(c, [(x + sg * 30 * s, ey - 16 * s), (x + sg * 6 * s, ey - 13 * s)], 5, LGRAY)
    if hat == 'band':
        stroke(c, [(x - 47 * s, hy - 20 * s), (x + 47 * s, hy - 20 * s)], 10, INK); stroke(c, [(x - 44 * s, hy - 20 * s), (x + 44 * s, hy - 20 * s)], 5, RED)
    if hat == 'nemes':
        stroke(c, [(x - 50 * s, hy - 10 * s), (x - 66 * s, hy + 70 * s), (x - 40 * s, hy + 70 * s), (x - 36 * s, hy + 20 * s)], 6, INK, True, YEL, 1.2, 11)
        stroke(c, [(x + 50 * s, hy - 10 * s), (x + 66 * s, hy + 70 * s), (x + 40 * s, hy + 70 * s), (x + 36 * s, hy + 20 * s)], 6, INK, True, YEL, 1.2, 12)
        for sg in (-1, 1):
            for k in range(3): stroke(c, [(x + sg * (44 + k * 2) * s, hy + (10 + k * 20) * s), (x + sg * (60 + k * 2) * s, hy + (14 + k * 20) * s)], 4, BLUE)
        stroke(c, ell_pts(x, hy - 10 * s, 54 * s, 50 * s, 0, 16, math.pi, 2 * math.pi), 7, INK, True, YEL, 1.2, 13)
        for k in range(4): arc(c, x, hy - 10 * s, (18 + k * 10) * s, (16 + k * 9) * s, 200, 340, 4, BLUE, k)
        ellipse(c, x, hy - 56 * s, 9 * s, 12 * s, 4, GREEN, seed=14)
    elif hat == 'astro':
        ellipse(c, x, hy, 66 * s, 66 * s, 7, None, seed=15)
        arc(c, x + 22 * s, hy - 22 * s, 30 * s, 30 * s, 220, 300, 5, LBLUE, 2)
        rect(c, x - 38 * s, shy + 20 * s, x + 38 * s, shy + 70 * s, 6, LGRAY, seed=16)
    elif hat == 'grad':
        stroke(c, [(x - 70 * s, hy - 46 * s), (x, hy - 72 * s), (x + 70 * s, hy - 46 * s), (x, hy - 22 * s)], 7, INK, True, INK, 1.0, 17)
        stroke(c, [(x, hy - 47 * s), (x + 50 * s, hy - 38 * s), (x + 54 * s, hy + 6 * s)], 4, YEL)
    elif hat == 'helmet':
        stroke(c, ell_pts(x, hy - 6 * s, 54 * s, 50 * s, 0, 16, math.pi, 2 * math.pi), 7, INK, True, LBROWN, 1.5)
        stroke(c, [(x - 62 * s, hy - 6 * s), (x + 62 * s, hy - 6 * s)], 8)
    elif hat == 'cap':
        stroke(c, [(x - 52 * s, hy - 18 * s), (x - 40 * s, hy - 58 * s), (x + 40 * s, hy - 58 * s), (x + 52 * s, hy - 18 * s)], 7, INK, True, LBROWN, 1.5)
        stroke(c, [(x - 56 * s, hy - 16 * s), (x + 56 * s, hy - 16 * s)], 8)
        ellipse(c, x, hy - 38 * s, 7 * s, 7 * s, 3, YEL)
    elif hat == 'bowler':
        stroke(c, ell_pts(x, hy - 22 * s, 38 * s, 34 * s, 0, 14, math.pi, 2 * math.pi), 7, INK, True, DGRAY, 1.5)
        stroke(c, [(x - 56 * s, hy - 22 * s), (x + 56 * s, hy - 22 * s)], 9)
    return hands

def rifle(c, x, y, s=1.0, f=1):
    stroke(c, [(x - f * 40 * s, y - 120 * s), (x + f * 120 * s, y - 175 * s)], 9, INK)
    stroke(c, [(x - f * 40 * s, y - 120 * s), (x - f * 70 * s, y - 100 * s), (x - f * 56 * s, y - 128 * s)], 6, INK, True, BROWN, 1)

def soldier(c, x, y, s=1.0, f=1, expr='n', aim=True, leg=(8, -8)):
    man(c, x, y, s, f, arm=(f * 78 * f, f * 85 * f) if aim else (-15, 15), leg=leg, expr=expr, hat='helmet')
    if aim: rifle(c, x, y, s, f)

def emu(c, x, y, s=1.0, f=1, run=None, expr='n', medal=False, w=7):
    ph = run if run is not None else 0.0
    amp = 30 if run is not None else 5
    hipy = y - 150 * s
    for k in (0, 1):
        a = math.sin(ph + k * math.pi) * amp
        hx0 = x + f * (k * 26 - 8) * s
        foot = (hx0 + f * math.sin(math.radians(a)) * 150 * s, hipy + math.cos(math.radians(a)) * 150 * s)
        stroke(c, [(hx0, hipy), foot], w, INK); stroke(c, [foot, (foot[0] + f * 30 * s, foot[1])], 6, INK)
    # penas da cauda
    stroke(c, [(x - f * 70 * s, y - 215 * s), (x - f * 130 * s, y - 250 * s), (x - f * 108 * s, y - 205 * s), (x - f * 138 * s, y - 185 * s), (x - f * 80 * s, y - 170 * s)], 6, INK, True, LBROWN, 1.5, 5)
    ellipse(c, x, y - 190 * s, 92 * s, 62 * s, w, BROWN, seed=2)
    for k in range(4):
        yy = y - (205 - k * 14) * s
        stroke(c, [(x - f * 40 * s, yy), (x + f * 4 * s, yy + 7 * s), (x + f * 44 * s, yy)], 4, LGRAY, False, None, 1, k)
    # pescoço + cabeça
    nx0, ny0 = x + f * 58 * s, y - 220 * s; nx1, ny1 = x + f * 92 * s, y - 345 * s
    stroke(c, [(nx0 - 16 * s, ny0 + 24 * s), (nx1 - 14 * s, ny1), (nx1 + 14 * s, ny1), (nx0 + 18 * s, ny0 + 28 * s)], 7, INK, True, LBROWN, 1.6, 9)
    ellipse(c, nx1 + f * 6 * s, ny1 - 8 * s, 32 * s, 23 * s, 7, LBROWN, seed=4)
    bx = nx1 + f * 38 * s
    stroke(c, [(bx, ny1 - 22 * s), (bx + f * 46 * s, ny1 - 6 * s), (bx, ny1 + 6 * s)], 6, INK, True, YEL, 1)
    ex, ey = nx1 + f * 10 * s, ny1 - 14 * s
    if expr == 'smug':
        ellipse(c, ex, ey, 8 * s, 8 * s, 3, WHITE); rect(c, ex - 10 * s, ey - 11 * s, ex + 10 * s, ey - 1 * s, 0.1, LBROWN, LBROWN, 0, 0)
        stroke(c, [(ex - 9 * s, ey - 1 * s), (ex + 9 * s, ey - 1 * s)], 4)
    elif expr == 'shock':
        ellipse(c, ex, ey, 10 * s, 10 * s, 4, WHITE); ellipse(c, ex, ey, 3 * s, 3 * s, 2, INK)
    else:
        ellipse(c, ex, ey, 5 * s, 5 * s, 3, INK)
    if medal:
        stroke(c, [(nx0 - 4 * s, ny0 + 10 * s), (nx0 + f * 14 * s, ny0 + 60 * s)], 5, BLUE)
        ellipse(c, nx0 + f * 14 * s, ny0 + 72 * s, 15 * s, 15 * s, 5, YEL)

def lewis(c, x, y, s=1.0, f=1, jam=False):
    for a in (-1, 1): stroke(c, [(x + f * 30 * s, y - 70 * s), (x + f * (30 + a * 45) * s, y)], 7)
    stroke(c, [(x - f * 70 * s, y - 80 * s), (x - f * 70 * s, y - 112 * s), (x - f * 20 * s, y - 112 * s), (x - f * 20 * s, y - 80 * s)], 7, INK, True, BROWN, 1.5)
    rect(c, x - f * 24 * s if f > 0 else x - 10 * s, y - 118 * s, x + f * 120 * s if f > 0 else x + 24 * s, y - 78 * s, 8, DGRAY)
    stroke(c, [(x + f * 120 * s, y - 106 * s), (x + f * 210 * s, y - 100 * s)], 9)
    ellipse(c, x + f * 20 * s, y - 150 * s, 40 * s, 40 * s, 7, LGRAY); ellipse(c, x + f * 20 * s, y - 150 * s, 10 * s, 10 * s, 5, INK)
    if jam:
        stroke(c, [(x + f * 20 * s, y - 80 * s), (x + f * 20 * s, y - 40 * s)], 0.1)

def bullet(c, x, y, s=1.0, rot=0.0):
    ca, sa = math.cos(rot), math.sin(rot)
    q = lambda px, py: (x + (px * ca - py * sa) * s, y + (px * sa + py * ca) * s)
    stroke(c, [q(-22, -9), q(10, -9), q(10, 9), q(-22, 9)], 5, INK, True, YEL, 0.8)
    stroke(c, [q(10, -9), q(30, 0), q(10, 9)], 5, INK, True, LBROWN, 0.8)

def building(c, x, y, s=1.0):
    stroke(c, [(x - 230 * s, y - 250 * s), (x, y - 360 * s), (x + 230 * s, y - 250 * s)], 8, INK, True, LBROWN, 1.5)
    rect(c, x - 220 * s, y - 250 * s, x + 220 * s, y - 225 * s, 8, WHITE)
    for k in range(5): rect(c, x - 190 * s + k * 95 * s, y - 225 * s, x - 160 * s + k * 95 * s, y - 40 * s, 7, WHITE, seed=k)
    rect(c, x - 235 * s, y - 40 * s, x + 235 * s, y, 8, WHITE)

def calendar(c, cx, cy, day, month, tp=0.0):
    rect(c, cx - 190, cy - 150, cx + 190, cy + 150, 9, WHITE, seed=1)
    rect(c, cx - 190, cy - 150, cx + 190, cy - 80, 9, RED, seed=2)
    for sg in (-1, 1): rect(c, cx + sg * 110 - 8, cy - 175, cx + sg * 110 + 8, cy - 125, 6, LGRAY, seed=3)
    txt(month, 62, cx, cy - 113, WHITE, 0, 'ExtraBold')
    txt(day, 170 if len(day) < 3 else 120, cx, cy + 36, INK)

def wheat(c, x0, x1, gy, n, tp=0.0, eaten=0.0, seed=1):
    for k in range(n):
        x = x0 + (x1 - x0) * k / max(1, n - 1)
        h = 120 + 30 * nz(k + seed, 5)
        if nz(k + seed, 9) > 1 - 2 * eaten: h *= 0.35
        lean = 10 * math.sin(tp * 2 + k)
        stroke(c, [(x, gy), (x + lean, gy - h)], 5, INK, False, None, 1.2, k)
        ellipse(c, x + lean, gy - h - 14, 8, 20, 4, YEL, rot=0.15 * math.sin(k), seed=k)

def ground(c, x0=-800, x1=1880, y=1090):
    stroke(c, [(x0, y), ((x0 + x1) / 2, y + 3), (x1, y - 2)], 7, INK, False, None, 2.5, 40)
    for k in range(-6, 20):
        gx = 130 + k * 135 + nz(k, 3) * 25
        stroke(c, [(gx - 12, y + 26), (gx, y + 14), (gx + 12, y + 26)], 4, INK, False, None, 1, k)

def dust(c, x, y, f, tp):
    for k in range(3):
        L = 50 + 25 * ((tp * 6 + k) % 3)
        stroke(c, [(x - f * 20, y - 20 - k * 22), (x - f * (20 + L), y - 20 - k * 22)], 5, LGRAY, False, None, 1, k)

def smoke(c, x, y, tp, n=4):
    for k in range(n):
        r = 22 + 10 * k; yy = y - 40 * k - ((tp * 60) % 30)
        ellipse(c, x + 12 * k * math.sin(tp * 4 + k), yy, r, r, 5, LGRAY, LGRAY)

def star(c, x, y, r, fill=YEL):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5; rr = r if k % 2 == 0 else r * 0.45
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    stroke(c, pts, 6, INK, True, fill, 1.2, int(x) % 7)

def heart(c, x, y, s=1.0, fill=RED):
    pts = []
    for k in range(41):
        a = 2 * math.pi * k / 40
        px = 16 * math.sin(a) ** 3
        py = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
        pts.append((x + px * 5 * s, y + py * 5 * s))
    stroke(c, pts, 7, INK, True, fill, 1.2, 3)

def qmark(c, x, y, s=1.0): txt('?', int(120 * s), x, y, RED)
def smoothstep(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)

GY = 1090
SHAKE = [0, 0]


def clock(c, cx, cy, r, hh, mm):
    ellipse(c, cx, cy, r, r, 10, WHITE, seed=2)
    for k in range(12):
        a = k * math.pi / 6
        stroke(c, [(cx + 0.82 * r * math.sin(a), cy - 0.82 * r * math.cos(a)), (cx + 0.92 * r * math.sin(a), cy - 0.92 * r * math.cos(a))], 6)
    ah = (hh % 12 + mm / 60) * math.pi / 6; am = mm * math.pi / 30
    stroke(c, [(cx, cy), (cx + 0.5 * r * math.sin(ah), cy - 0.5 * r * math.cos(ah))], 12)
    stroke(c, [(cx, cy), (cx + 0.78 * r * math.sin(am), cy - 0.78 * r * math.cos(am))], 8, RED)
    ellipse(c, cx, cy, 10, 10, 4, INK, INK)

def stopwatch(c, cx, cy, r, label, frac):
    rect(c, cx - 22, cy - r - 50, cx + 22, cy - r - 10, 7, LGRAY)
    ellipse(c, cx, cy, r, r, 10, WHITE, seed=6)
    pts = [(cx, cy)] + ell_pts(cx, cy, r * 0.8, r * 0.8, -math.pi / 2, 24, 0, 2 * math.pi * max(0.01, frac))
    if frac > 0.02: stroke(c, pts, 5, INK, True, YEL, 0.8)
    txt(label, int(r * 0.75), cx, cy + 8, INK)

def speedo(c, cx, cy, r, val, vmax=80):
    stroke(c, ell_pts(cx, cy, r, r, 0, 24, math.pi, 2 * math.pi), 10, INK, False, None, 1.2, 2)
    stroke(c, [(cx - r, cy), (cx + r, cy)], 10)
    for k in range(9):
        a = math.pi + k * math.pi / 8
        stroke(c, [(cx + 0.8 * r * math.cos(a), cy + 0.8 * r * math.sin(a)), (cx + 0.93 * r * math.cos(a), cy + 0.93 * r * math.sin(a))], 6)
    a = math.pi + math.pi * min(1, val / vmax)
    stroke(c, [(cx, cy), (cx + 0.75 * r * math.cos(a), cy + 0.75 * r * math.sin(a))], 10, RED)
    ellipse(c, cx, cy, 14, 14, 5, INK, INK)

def thermo(c, cx, cy, lvl):
    rect(c, cx - 30, cy - 260, cx + 30, cy + 40, 9, WHITE, seed=1)
    c.set_source_rgb(*BLUE); c.rectangle(cx - 16, cy + 30 - 290 * lvl, 32, 290 * lvl); c.fill()
    ellipse(c, cx, cy + 70, 55, 55, 9, BLUE, seed=2)
    for k in range(6): stroke(c, [(cx + 30, cy - 230 + k * 50), (cx + 58, cy - 230 + k * 50)], 5)

def flake(c, x, y, r):
    for k in range(3):
        a = k * math.pi / 3
        stroke(c, [(x - r * math.cos(a), y - r * math.sin(a)), (x + r * math.cos(a), y + r * math.sin(a))], 7, BLUE, False, None, 1, k)

def fly(c, x, y, s=1.0, stuck=True):
    for sg in (-1, 1): ellipse(c, x + sg * 34 * s, y - 34 * s, 30 * s, 18 * s, 5, LBLUE, rot=sg * 0.6, seed=sg + 2)
    ellipse(c, x, y, 26 * s, 34 * s, 6, DGRAY, seed=1)
    ellipse(c, x, y - 40 * s, 16 * s, 16 * s, 5, DGRAY, seed=2)
    for sg in (-1, 1): ellipse(c, x + sg * 9 * s, y - 44 * s, 6 * s, 6 * s, 3, WHITE)

def ruler(c, x, y0, y1, label):
    rect(c, x - 26, y1, x + 26, y0, 8, YEL, seed=3)
    n = 9
    for k in range(n + 1):
        yy = y0 + (y1 - y0) * k / n
        stroke(c, [(x - 26, yy), (x - 4 if k % 3 else x + 10, yy)], 5)
    txt(label, 90, x, y1 - 70, INK)

def gavel(c, cx, cy, ang=0.0):
    c.save(); c.translate(cx, cy); c.rotate(ang)
    stroke(c, [(0, 0), (0, 230)], 16, INK); stroke(c, [(0, 0), (0, 230)], 8, LBROWN)
    rect(c, -95, -45, 95, 45, 9, BROWN, seed=2)
    for sg in (-1, 1): rect(c, sg * 95 - 12, -55, sg * 95 + 12, 55, 7, LBROWN, seed=3)
    c.restore()

def bubble(c, x0, y0, x1, y1, tailx, taily):
    stroke(c, [(x0, y0), (x1, y0), (x1, y1), ((x0 + x1) / 2 + 40, y1), (tailx, taily), ((x0 + x1) / 2 - 20, y1), (x0, y1)], 8, INK, True, WHITE, 1.5, 4)

def burst(c, x, y, r, n=12, fill=YEL):
    pts = []
    for k in range(2 * n):
        a = k * math.pi / n; rr = r if k % 2 == 0 else r * 0.62
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    stroke(c, pts, 8, INK, True, fill, 1.5, 7)

def splat_rays(c, x, y, te, n=10, col=INK):
    # traços radiais que expandem e somem em ~5 frames
    if te < 0 or te > 0.18: return
    u = te / 0.18
    for k in range(n):
        a = k * 2 * math.pi / n + 0.2
        r0 = 60 + 160 * u; r1 = r0 + 60 * (1 - u)
        stroke(c, [(x + r0 * math.cos(a), y + r0 * math.sin(a)), (x + r1 * math.cos(a), y + r1 * math.sin(a))], 8, col)

def impact(t, t0):
    if 0 <= t - t0 < 0.25: SHAKE[0] = 9 * math.sin((t - t0) * 90)
def bar(c, x0, y0, x1, y1, frac, col):
    rect(c, x0, y0, x1, y1, 8, WHITE, seed=3)
    if frac > 0.01:
        c.set_source_rgb(*col); c.rectangle(x0 + 6, y0 + 6, (x1 - x0 - 12) * frac, y1 - y0 - 12); c.fill()
    rect(c, x0, y0, x1, y1, 8, None, seed=3)

def heatwaves(c, x, y, tp, col=RED, n=4, spread=150, hgt=220):
    for k in range(n):
        xx = x - spread + 2 * spread * k / max(1, n - 1)
        off = (tp * 90 + k * 40) % 60
        pts = [(xx + 16 * math.sin(j * 0.9 + tp * 6 + k), y - off - j * hgt / 8) for j in range(9)]
        stroke(c, pts, 6, col, False, None, 0.8, k)

def stamp(s, cx, cy, col=RED, rot=-6, size=130): txt(s, size, cx, cy, col, rot)


# ---------- objetos do episódio (11 dias sem dormir) ----------
PAPER = rgb('F6E7C8'); PINK = rgb('F4A7B9'); NAUSEA = rgb('B5D98A')
def counter(v0, v1, t, a, b):
    u = smoothstep((t - a) / max(0.01, b - a)); return v0 + (v1 - v0) * u

def boy(c, x, y, s=1.0, f=1, arm=(-15, 15), expr='n', tired=0, leg=(8, -8), sick=False):
    h = man(c, x, y, s, f, arm, leg, expr, prop='tie' if False else None)
    hy = y - 252 * s
    # cabelo (topete)
    for k, (a, b2) in enumerate([(-16, -24), (0, 2), (16, 26)]):
        stroke(c, [(x + a * s, hy - 44 * s), (x + b2 * s, hy - 70 * s)], 6, INK, False, None, 0.8, 201 + k)
    if tired:
        # olheiras
        for sg in (-1, 1):
            arc(c, x + sg * 15 * s, hy + 4 * s, 13 * s, 8 * s, 20, 160, 4, rgb('7A5AA0'), seed=sg + 5)
            if tired > 1: stroke(c, [(x + sg * 15 * s - 8 * s, hy - 7 * s), (x + sg * 15 * s - 2 * s, hy - 3 * s)], 2, RED)
    if sick:
        for k in range(3):
            stroke(c, [(x - 30 * s + k * 30 * s, hy + 40 * s + 6 * math.sin(TPG * 8 + k)), (x - 18 * s + k * 30 * s, hy + 36 * s)], 4, GREEN)
    return h

def scientist(c, x, y, s=1.0, f=1, arm=(-15, 15), expr='n'):
    h = man(c, x, y, s, f, arm, (8, -8), expr, robe=WHITE, beard='gray')
    hy = y - 252 * s
    for sg in (-1, 1): ellipse(c, x + sg * 17 * s, hy - 6 * s, 14 * s, 12 * s, 4, None, seed=sg + 9)
    stroke(c, [(x - 3 * s, hy - 6 * s), (x + 3 * s, hy - 6 * s)], 4)
    # prancheta
    px = h[1][0]; py = h[1][1]
    rect(c, px - 30 * s, py - 70 * s, px + 30 * s, py + 10 * s, 6, LBROWN, seed=210)
    for k in range(3): stroke(c, [(px - 18 * s, py - 50 * s + k * 18 * s), (px + 18 * s, py - 50 * s + k * 18 * s)], 3, DGRAY)
    return h

def brain(c, cx, cy, r=1.0, state='ok', tp=0.0):
    fill = PINK
    # contorno de "nuvem" com lobos
    pts = []
    for k in range(40):
        a = k * 2 * math.pi / 40
        bump = 1 + 0.07 * math.sin(a * 9)
        pts.append((cx + 230 * r * bump * math.cos(a), cy + 165 * r * bump * math.sin(a)))
    stroke(c, pts, 9, INK, True, fill if state != 'off' else LGRAY, 1.5, 220)
    stroke(c, [(cx - 10 * r, cy - 160 * r), (cx + 6 * r, cy - 60 * r), (cx - 8 * r, cy + 20 * r), (cx + 4 * r, cy + 150 * r)], 7, INK, False, None, 1.5, 221)
    for k, (dx, dy) in enumerate([(-130, -60), (-110, 50), (110, -70), (120, 40), (-170, -5), (170, -10)]):
        stroke(c, [(cx + (dx - 40) * r, cy + dy * r), (cx + (dx - 10) * r, cy + (dy - 22) * r), (cx + (dx + 20) * r, cy + (dy + 6) * r), (cx + (dx + 45) * r, cy + (dy - 14) * r)], 6, INK, False, None, 1.2, 222 + k)
    # tronco
    stroke(c, [(cx + 40 * r, cy + 150 * r), (cx + 60 * r, cy + 240 * r), (cx + 100 * r, cy + 240 * r), (cx + 100 * r, cy + 150 * r)], 7, INK, True, PINK, 1.2, 229)
    if state == 'spark':
        for k in range(5):
            a = k * 1.3 + tp * 4
            x0, y0 = cx + 250 * r * math.cos(a), cy + 190 * r * math.sin(a)
            stroke(c, [(x0, y0), (x0 + 30, y0 - 25), (x0 + 10, y0 - 25), (x0 + 40, y0 - 55)], 6, YEL)
    if state == 'smoke': smoke(c, cx + 60 * r, cy - 190 * r, tp, 4)
    if state == 'holes':
        for k, (dx, dy) in enumerate([(-80, -20), (60, 60), (100, -60)]):
            ellipse(c, cx + dx * r, cy + dy * r, 34 * r, 28 * r, 6, WHITE, seed=240 + k)
            txt('?', int(50 * r), cx + dx * r, cy + dy * r, RED)
    if state == 'off':
        for k in range(3):
            txt('Z', int((60 + 25 * k) * r), cx + (150 + 55 * k) * r, cy - (170 + 70 * k) * r - 10 * math.sin(tp * 4 + k), BLUE, -10)

def zzz(c, x, y, tp, s=1.0, col=BLUE):
    for k in range(3):
        txt('Z', int((50 + 22 * k) * s), x + 45 * k * s, y - 60 * k * s - 12 * ((tp * 2 + k * 0.3) % 1) * 20 * s / 20, col, -10)

def bed(c, x, y, s=1.0):
    rect(c, x - 260 * s, y - 120 * s, x + 260 * s, y - 50 * s, 8, LBROWN, seed=250)
    rect(c, x - 270 * s, y - 230 * s, x - 230 * s, y, 8, BROWN, seed=251)
    rect(c, x + 230 * s, y - 160 * s, x + 270 * s, y, 8, BROWN, seed=252)
    ellipse(c, x - 170 * s, y - 145 * s, 55 * s, 28 * s, 7, WHITE, seed=253)

def sleeper(c, x, y, s=1.0, tp=0.0):
    bed(c, x, y, s)
    hx, hy = x - 165 * s, y - 185 * s
    ellipse(c, hx, hy, 44 * s, 44 * s, 8, WHITE, seed=254)
    for sg in (-1, 1): arc(c, hx + sg * 14 * s, hy - 2 * s, 9 * s, 6 * s, 20, 160, 5)
    breath = 6 * math.sin(tp * 3) * s
    stroke(c, [(x - 120 * s, y - 120 * s), (x - 100 * s, y - 175 * s - breath), (x + 220 * s, y - 165 * s - breath), (x + 230 * s, y - 120 * s)], 8, INK, True, BLUE, 1.5, 255)
    zzz(c, hx + 60 * s, hy - 70 * s, tp, s)

def moon(c, x, y, r):
    pts = ell_pts(x, y, r, r, 0, 24, math.radians(60), math.radians(300))
    pts += list(reversed(ell_pts(x + r * 0.45, y, r * 0.8, r * 0.8, 0, 18, math.radians(80), math.radians(280))))
    stroke(c, pts, 7, INK, True, YEL, 1.2, 260)

def warn(c, x, y, r):
    stroke(c, [(x, y - r), (x + r * 1.05, y + r * 0.75), (x - r * 1.05, y + r * 0.75)], 10, INK, True, YEL, 1.5, 270)
    txt('!', int(r * 1.1), x, y + r * 0.2, INK)

def book(c, cx, cy, crossed=False):
    stroke(c, [(cx - 380, cy - 230), (cx, cy - 200), (cx, cy + 230), (cx - 380, cy + 200)], 9, INK, True, WHITE, 1.5, 280)
    stroke(c, [(cx + 380, cy - 230), (cx, cy - 200), (cx, cy + 230), (cx + 380, cy + 200)], 9, INK, True, WHITE, 1.5, 281)
    for k in range(5):
        yy = cy - 120 + k * 60
        stroke(c, [(cx - 320, yy - 10), (cx - 60, yy)], 5, DGRAY, False, None, 1, k)
    txt('RECORDES', 56, cx - 190, cy - 160, RED)
    txt('MAIS TEMPO', 46, cx + 190, cy - 90, INK)
    txt('SEM DORMIR', 46, cx + 190, cy - 30, INK)
    txt('264 h', 70, cx + 190, cy + 70, BLUE)
    if crossed:
        stroke(c, [(cx + 50, cy - 140), (cx + 340, cy + 150)], 16, RED); stroke(c, [(cx + 340, cy - 140), (cx + 50, cy + 150)], 16, RED)

def fair_board(c, cx, cy):
    rect(c, cx - 260, cy - 200, cx + 260, cy + 160, 9, LBLUE, seed=290)
    for sg in (-1, 1): stroke(c, [(cx + sg * 260, cy - 200), (cx + sg * 360, cy - 160), (cx + sg * 360, cy + 140), (cx + sg * 260, cy + 160)], 8, INK, True, WHITE, 1.2, 291 + sg)
    txt('FEIRA DE', 54, cx, cy - 130, INK); txt('CIÊNCIAS', 64, cx, cy - 60, RED)
    stroke(c, [(cx - 200, cy + 80), (cx - 100, cy + 10), (cx, cy + 60), (cx + 100, cy - 20), (cx + 200, cy + 40)], 7, BLUE, False, None, 1.5, 295)

def trophy(c, x, y, s=1.0):
    stroke(c, ell_pts(x, y - 120 * s, 70 * s, 80 * s, 0, 16, 0, math.pi), 8, INK, True, YEL, 1.2, 300)
    stroke(c, [(x - 70 * s, y - 120 * s), (x + 70 * s, y - 120 * s)], 8)
    for sg in (-1, 1): arc(c, x + sg * 78 * s, y - 95 * s, 26 * s, 30 * s, -90 if sg > 0 else 90, 90 if sg > 0 else 270, 7)
    stroke(c, [(x, y - 40 * s), (x, y - 10 * s)], 9)
    rect(c, x - 45 * s, y - 14 * s, x + 45 * s, y, 7, BROWN, seed=301)

def cal(c, cx, cy, big, top, col=RED):
    rect(c, cx - 210, cy - 170, cx + 210, cy + 170, 9, WHITE, seed=1)
    rect(c, cx - 210, cy - 170, cx + 210, cy - 85, 9, col, seed=2)
    for sg in (-1, 1): rect(c, cx + sg * 120 - 8, cy - 195, cx + sg * 120 + 8, cy - 140, 6, LGRAY, seed=3)
    txt(top, 62, cx, cy - 127, WHITE, 0, 'ExtraBold')
    txt(big, 170 if len(big) < 4 else 130, cx, cy + 45, INK)

def waves(c, x0, x1, y, tp, n=3, col=BLUE):
    for j in range(n):
        yy = y + j * 40
        stroke(c, [(x0 + q * 60, yy + 9 * math.sin(q * 1.2 + tp * 5 + j * 2)) for q in range(int((x1 - x0) / 60) + 1)], 5, col, False, None, 0.6, j)

def sparkle(c, x, y, r):
    stroke(c, [(x - r, y), (x + r, y)], 6, YEL); stroke(c, [(x, y - r), (x, y + r)], 6, YEL)

def ca_map(c, cx, cy, tp):
    rect(c, cx - 400, cy - 300, cx + 400, cy + 300, 9, LBLUE, seed=310)
    pts = [(cx - 60, cy - 300), (cx - 20, cy - 180), (cx - 90, cy - 60), (cx - 30, cy + 60), (cx + 40, cy + 180), (cx + 60, cy + 300), (cx + 400, cy + 300), (cx + 400, cy - 300)]
    stroke(c, pts, 8, INK, True, LBROWN, 1.5, 311)
    waves(c, cx - 380, cx - 160, cy + 100, tp, 2, BLUE)
    py = cy + 140 + 8 * math.sin(tp * 4)
    stroke(c, [(cx + 50, py - 90), (cx + 90, py - 90), (cx + 70, py)], 6, INK, True, RED, 0.8, 85)
    ellipse(c, cx + 70, py - 100, 34, 34, 6, RED, seed=86); ellipse(c, cx + 70, py - 100, 12, 12, 4, WHITE)
    txt('EUA', 60, cx + 230, cy - 160, DGRAY, 0, 'Black')

def fish(c, x, y, s=1.0, f=1, col=None):
    col = col or rgb('F98E3C')
    ellipse(c, x, y, 60 * s, 34 * s, 7, col, seed=int(x) % 9)
    stroke(c, [(x - f * 55 * s, y), (x - f * 100 * s, y - 34 * s), (x - f * 100 * s, y + 34 * s)], 7, INK, True, col, 1, 320)
    ellipse(c, x + f * 30 * s, y - 8 * s, 8 * s, 8 * s, 3, WHITE); ellipse(c, x + f * 31 * s, y - 8 * s, 3 * s, 3 * s, 2, INK, INK)

def spiral(c, x, y, r, tp, col=GREEN):
    pts = [(x + r * (k / 40) * math.cos(k * 0.45 + tp * 6), y + r * (k / 40) * math.sin(k * 0.45 + tp * 6)) for k in range(41)]
    stroke(c, pts, 6, col, False, None, 0.6, 330)

def ekg(c, x0, x1, y, tp, flat=False, col=BLUE):
    pts = []
    n = 40
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n
        ph = (k / 6 + tp * 3) % 1
        v = 0 if flat else 50 * math.sin(k * 1.3 + tp * 12) * (0.6 + 0.4 * math.sin(k * 0.4))
        pts.append((x, y - v))
    stroke(c, pts, 6, col, False, None, 0.5, 340)

def confetti(c, tp, n=18):
    cols = [RED, YEL, BLUE, GREEN]
    for k in range(n):
        x = 60 + 960 * ((k * 0.618 + 0.3) % 1) + 20 * math.sin(tp * 3 + k)
        y = 150 + ((tp * 300 + k * 83) % 800)
        a = tp * 5 + k
        rect(c, x - 12, y - 6, x + 12 + 6 * math.cos(a), y + 6, 3, cols[k % 4], seed=k, amp=0.5)

def eye_big(c, cx, cy, r, open_=1.0, red=True):
    ellipse(c, cx, cy, r, r * max(0.08, open_), 9, WHITE, seed=350)
    if open_ > 0.3:
        if red:
            for k in range(5):
                a = k * 1.25 + 0.3
                stroke(c, [(cx + r * 0.95 * math.cos(a), cy + r * 0.9 * open_ * math.sin(a)), (cx + r * 0.55 * math.cos(a + 0.2), cy + r * 0.5 * open_ * math.sin(a + 0.2))], 3, RED)
        ellipse(c, cx, cy, r * 0.38, r * 0.38 * open_, 6, BLUE, seed=351)
        ellipse(c, cx, cy, r * 0.16, r * 0.16 * open_, 3, INK, INK)

# ---------- cenas ----------
def s0(c, t, tp):
    if t < 1.45:
        ground(c)
        boy(c, 540, GY, 1.25, 1, (-30, 30), 'shock', tired=2)
        stamp('11 DIAS', 540, 270, RED, -4, 170)
        if t >= 0.72: txt('SEM DORMIR', 100, 540, 430, INK, -3)
        splat_rays(c, 540, 270, t - 0.05, 12, RED); impact(t, 0.05)
    elif t < 2.49:
        ground(c)
        eye_big(c, 380, 700, 140, 1.0); eye_big(c, 700, 700, 140, 1.0)
        for sg in (-1, 1): arc(c, 540 + sg * 160, 840, 120, 40, 20, 160, 8, rgb('7A5AA0'))
        txt('O QUE ACONTECE?', 92, 540, 330, INK, -3)
    else:
        brain(c, 540, 640, 1.0, 'smoke', tp)
        ground(c)
        boy(c, 880, GY, 0.6, -1, (-150, 150), 'shock', tired=2)
        txt('COM O CÉREBRO', 96, 540, 250, RED, -3)

def s1(c, t, tp):
    if t < 2.47:
        cal(c, 540, 680, '1963', 'DEZEMBRO')
        ground(c)
    elif t < 3.84:
        ca_map(c, 540, 680, tp)
        txt('SAN DIEGO', 110, 540, 300, INK, -3)
        txt('CALIFÓRNIA', 54, 540, 1040, BLUE, 0, 'Black')
    elif t < 6.03:
        ground(c)
        boy(c, 540, GY, 1.25, 1, (-20, 160), 'smile')
        txt('RANDY GARDNER', 100, 540, 290, INK, -3)
        if t >= 4.93:
            stamp('17 ANOS', 830, 560, RED, 8, 90)
    else:
        fair_board(c, 540, 600)
        ground(c)
        boy(c, 300, GY, 0.75, 1, (-150, 20), 'smile')
        trophy(c, 800, GY, 1.0)

def s2(c, t, tp):
    if t < 0.98:
        ground(c)
        boy(c, 540, GY, 1.2, 1, (-130, 130), 'smug')
        stamp('O DESAFIO', 540, 290, RED, -4, 130)
    elif t < 3.02:
        clock(c, 540, 600, 230, int(tp * 8) % 12, (tp * 480) % 60)
        ground(c)
        boy(c, 930, GY, 0.55, -1, (-30, 30), 'n', tired=1)
        txt('ACORDADO', 120, 540, 260, INK, -3)
        txt('O MÁXIMO POSSÍVEL', 60, 470, 930, RED, 0, 'Black')
    elif t < 4.31:
        ground(c)
        boy(c, 540, GY, 1.0, 1, (-20, 20), 'n', tired=1)
        man(c, 260, GY, 0.95, 1, (75, 20), (8, -8), 'smile', hat='bowler' if False else None)
        man(c, 820, GY, 0.95, -1, (75, -20), (8, -8), 'laugh')
        txt('AMIGOS VIGIANDO', 86, 540, 290, INK, -3)
        for k in range(2): splat_rays(c, 410 + 260 * k, 760, ((tp * 2 + k * 0.5) % 1) * 0.18, 6, INK)
    else:
        rect(c, 120, 480, 960, 760, 9, WHITE, seed=400)
        ekg(c, 160, 920, 620, tp)
        ground(c)
        scientist(c, 300, GY, 0.85, 1, (-20, 60), 'n')
        boy(c, 780, GY, 0.85, -1, (-20, 20), 'n', tired=1)
        txt('CIENTISTA DO SONO', 76, 540, 300, INK, -3)

def s3(c, t, tp):
    if t < 0.95:
        cal(c, 540, 680, '3', 'DIA', BLUE)
        ground(c)
    elif t < 1.67:
        ground(c)
        boy(c, 540, GY, 1.3, 1, (40, -40), 'sad', tired=1, sick=True)
        heatwaves(c, 540, 820, tp, GREEN, 3, 90, 150)
        txt('ENJOO', 150, 540, 290, GREEN, -4)
    elif t < 2.27:
        ground(c)
        boy(c, 540, GY, 1.3, 1, (-150, 150), 'angry', tired=2)
        burst(c, 760, 520, 70, 10, RED)
        txt('MAU HUMOR', 120, 540, 290, RED, -4)
    else:
        brain(c, 540, 600, 0.95, 'holes', tp)
        bar(c, 200, 880, 880, 950, max(0.05, 1 - 1.4 * (t - 2.27)), GREEN)
        txt('MEMÓRIA', 100, 540, 290, INK, -3)

def s4(c, t, tp):
    if t < 1.0:
        cal(c, 540, 680, '4', 'DIA', BLUE)
        ground(c)
    else:
        ground(c)
        boy(c, 540, GY, 1.1, 1, (-150, 150), 'shock', tired=2)
        for k in range(3):
            fx = (200 + 300 * k + tp * 160 * (1 if k % 2 == 0 else -1)) % 1200 - 60
            fish(c, fx, 560 + 100 * k + 20 * math.sin(tp * 5 + k), 0.9, 1 if k % 2 == 0 else -1, [rgb('F98E3C'), YEL, PINK][k])
        spiral(c, 200, 760, 70, tp, GREEN); spiral(c, 880, 780, 60, -tp, BLUE)
        if t >= 2.24:
            stamp('NÃO EXISTEM!', 540, 290, RED, -5, 120)
            splat_rays(c, 540, 290, t - 2.24, 12, RED); impact(t, 2.24)
        else: txt('ALUCINAÇÕES', 110, 540, 290, INK, -3)

def s5(c, t, tp):
    if t < 0.93:
        ground(c)
        boy(c, 540, GY, 1.2, 1, (-40, 40), 'shock', tired=2)
        txt('E O PIOR...', 130, 540, 290, INK, -3)
    elif t < 2.84:
        off = t >= 1.72 and int(tp * 3) % 2 == 0
        brain(c, 540, 640, 1.0, 'off' if off else 'ok', tp)
        txt('COCHILA SOZINHO' if t >= 1.72 else 'O CÉREBRO', 96, 540, 290, INK, -3)
    elif t < 4.08:
        stopwatch(c, 540, 660, 240, '3s', counter(0, 0.6, t, 2.84, 3.8))
        txt('POUCOS SEGUNDOS', 90, 540, 300, INK, -3)
    else:
        ground(c)
        boy(c, 540, GY, 1.2, 1, (-20, 20), 'n', tired=2)
        bubble(c, 640, 380, 1000, 600, 640, 720)
        zzz(c, 760, 560, tp, 0.9)
        txt('SEM PERCEBER', 110, 540, 290, RED, -4)

def s6(c, t, tp):
    if t < 0.94:
        cal(c, 540, 680, '11', 'DIA', RED)
        ground(c)
    elif t < 3.81:
        h = counter(0, 264, t, 1.0, 2.6)
        txt(f'{int(h)} HORAS', 130, 540, 420, RED, -3)
        bar(c, 140, 620, 940, 720, h / 264, YEL)
        ground(c)
        boy(c, 540, GY, 0.6, 1, (-20, 20), 'n', tired=2)
        txt('ACORDADO', 80, 540, 820, INK, 0, 'Black')
    else:
        ground(c)
        confetti(c, tp)
        boy(c, 540, GY, 1.15, 1, (-160, 160), 'laugh', tired=2)
        trophy(c, 540 + 120, GY - 380, 0.8)
        stamp('RECORDE!', 540, 280, RED, -5, 160)
        splat_rays(c, 540, 280, t - 3.81, 12, RED); impact(t, 3.81)

def s7(c, t, tp):
    if t < 2.37:
        ground(c)
        bed(c, 700, GY, 1.0)
        boy(c, 300, GY, 1.0, 1, (-20, 20), 'n', tired=2)
        qmark(c, 340, 640)
        txt('QUANTO ELE DORMIU?', 80, 540, 290, INK, -3)
    elif t < 4.1:
        ground(c)
        sleeper(c, 540, GY, 1.3, tp)
        h = counter(0, 14, t, 2.45, 3.6)
        txt(f'{int(h)} HORAS', 160, 540, 330, BLUE, -3)
        clock(c, 880, 600, 90, int(tp * 10) % 12, (tp * 600) % 60)
    else:
        ground(c)
        boy(c, 540, GY, 1.2, 1, (-160, 160), 'smile')
        for k in range(3): sparkle(c, 760 + k * 60, 600 + 20 * math.sin(tp * 6 + k), 22)
        stamp('SÓ ISSO!', 540, 290, RED, -5, 150)

def s8(c, t, tp):
    if t < 1.17:
        cal(c, 540, 680, '+30', 'ANOS', DGRAY)
        ground(c)
        txt('ANOS DEPOIS', 90, 540, 320, INK, -3)
    elif t < 3.19:
        book(c, 540, 660, crossed=t >= 1.9)
        txt('PAROU DE REGISTRAR', 76, 540, 300, INK, -3)
    else:
        warn(c, 540, 650, 210)
        ground(c)
        stamp('PERIGOSO DEMAIS', 540, 300, RED, -5, 88)
        splat_rays(c, 540, 650, t - 3.19, 12, RED); impact(t, 3.19)

def s9(c, t, tp):
    if t < 1.5:
        d = int(counter(1, 11, t, 0.05, 1.2))
        for k in range(11):
            x = 110 + k * 86
            ellipse(c, x, 700, 30, 30, 7, RED if k < d else WHITE, seed=k)
        txt(f'DIA {d}', 170, 540, 380, RED, -3)
        ground(c)
        boy(c, 540, GY, 0.55, 1, (-20, 20), 'x' if d >= 11 else 'n', tired=2)
    elif t < 3.56:
        moon(c, 820, 360, 90)
        for k in range(4): star(c, 150 + k * 140, 330 + 60 * (k % 2), 22)
        ground(c)
        boy(c, 440, GY, 1.15, 1, (-130, 20), 'smug')
        txt('UMA NOITE?', 120, 540, 480, INK, -3)
    else:
        ground(c)
        boy(c, 540, GY, 1.0, 1, (-150, 150), 'smile')
        txt('SIGA', 200, 540, 330, RED, -4)
        heart(c, 540 + 10 * math.sin(tp * 5), 620, 0.7)
SCENES = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9]

# ---------- legendas: uma palavra por vez ----------
FP = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
_fc = {}
def font(size, weight='Bold'):
    k = (size, weight)
    if k not in _fc:
        f = ImageFont.truetype(FP, size)
        try: f.set_variation_by_name(weight)
        except Exception as e: print('var', e, file=sys.stderr)
        _fc[k] = f
    return _fc[k]

def caption(draw, i, t):
    ws = WR[i]; cur = None
    for k, (a, b, w) in enumerate(ws):
        nxt = ws[k + 1][0] if k + 1 < len(ws) else D[i]
        end = nxt if nxt - b < 0.28 else b + 0.06
        if a - 0.02 <= t < end: cur = k; break
    if cur is None: return
    s = DISP[i][cur]
    f = font(66, 'Bold')
    tw = draw.textlength(s, font=f)
    bh = 118; pad = int(bh * 0.19) + 12
    cx, cy = 540, 1290
    x0, x1 = cx - tw / 2 - pad, cx + tw / 2 + pad
    draw.rounded_rectangle((x0, cy - bh / 2, x1, cy + bh / 2), radius=6, fill=(0, 0, 0))
    draw.text((cx, cy + 2), s, font=f, fill=(255, 255, 255), anchor='mm')

def camera(i, t):
    sh = SHOTS.get(i) or [(0, 1, 1, (540, 640), (540, 640), False, 0)]
    cur = 0
    for k, s_ in enumerate(sh):
        if t >= s_[0]: cur = k
    t0, z0, z1, f0, f1, fix, wh = sh[cur]
    t1 = sh[cur + 1][0] if cur + 1 < len(sh) else D[i]
    lin = min(1, max(0, (t - t0) / max(0.01, t1 - t0)))
    u = 0.5 * lin + 0.5 * smoothstep(lin)
    Z = z0 + (z1 - z0) * u
    fx = f0[0] + (f1[0] - f0[0]) * u; fy = f0[1] + (f1[1] - f0[1]) * u
    wx = 0.0; whip = 0.0
    if wh and t - t0 < 0.2:
        v = (t - t0) / 0.2; wx = wh * 700 * (1 - v) ** 2; whip = 1 - v
    return Z, fx, fy, wx, fix, whip

def render_frame(i, k):
    global JS, TPG, ZL
    t = k / FPS
    P = int(t * 15)
    tp = P / 15.0
    TPG = tp
    JS = P % 3
    SHAKE[0] = 0; SHAKE[1] = 0
    TXT.clear()
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    c.set_source_rgb(1, 1, 1); c.paint()
    # a tremida de impacto é aplicada depois de desenhar (translação do contexto precisa vir antes)
    Z, fx, fy, wx, fixtxt, whip = camera(i, t)
    ZL = Z
    c.save()
    c.translate(540 + wx, 640); c.scale(Z, Z); c.translate(-fx, -fy)
    SCENES[i](c, t, tp)
    c.restore()
    buf = np.frombuffer(surf.get_data(), np.uint8).reshape(H, W, 4)
    img = Image.fromarray(buf[..., [2, 1, 0]].copy(), 'RGB')
    if SHAKE[0]:
        dx = int(SHAKE[0]); img = Image.fromarray(np.roll(np.array(img), dx, 1))
    dr = ImageDraw.Draw(img)
    for s, size, cx, cy, col, rot, wgt in TXT:
        if not s: continue
        if not fixtxt:
            cx = (cx - fx) * Z + 540 + wx; cy = (cy - fy) * Z + 640; size = max(8, int(size * Z))
        f = font(size, wgt)
        if rot:
            tw = int(dr.textlength(s, font=f)) + 40; th = int(size * 1.5)
            lay = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); ImageDraw.Draw(lay).text((tw / 2, th / 2), s, font=f, fill=col + (255,), anchor='mm')
            lay = lay.rotate(rot, resample=Image.BICUBIC, expand=True)
            img.paste(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)), lay)
        else:
            dr.text((cx, cy), s, font=f, fill=col, anchor='mm')
    if whip > 0.05:  # riscos de velocidade no deslize de câmera
        for q in range(7):
            yy = int(200 + (nz(q, 4.1) * 0.5 + 0.5) * 1100); ln = int(300 + 600 * whip)
            x0 = int((nz(q, 8.3) * 0.5 + 0.5) * 700)
            dr.line((x0, yy, x0 + ln, yy), fill=(17, 17, 17), width=5)
    caption(dr, i, t)
    return img

def to_bgra(img):
    a = np.array(img)
    out = np.empty((H, W, 4), np.uint8)
    out[..., 0] = a[..., 2]; out[..., 1] = a[..., 1]; out[..., 2] = a[..., 0]; out[..., 3] = 255
    return out.tobytes()

if __name__ == '__main__':
    if sys.argv[1] == '--still':
        os.makedirs('stills', exist_ok=True)
        for arg in sys.argv[2:]:
            T = float(arg); i = int(np.searchsorted(STARTS, T, side='right') - 1)
            render_frame(i, int(round((T - STARTS[i]) * FPS))).save(f'stills/s_{T:05.2f}.png')
    else:
        i = int(sys.argv[1]); n = int(round(D[i] * FPS))
        os.makedirs('out', exist_ok=True)
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', f'out/s{i}.tmp.mp4'], stdin=subprocess.PIPE)
        last = None; lastkey = None
        for k in range(n):
            p.stdin.write(to_bgra(render_frame(i, k)))
        p.stdin.close(); rc = p.wait()
        if rc == 0: os.replace(f'out/s{i}.tmp.mp4', f'out/s{i}.mp4')
        print('scene', i, 'rc', rc)
