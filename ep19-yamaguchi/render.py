# Ep19 — Tsutomu Yamaguchi, sobrevivente de Hiroshima e Nagasaki (1945) — estilo STICKMAN SKETCH (traço de marcador, fundo branco, toques de cor chapada)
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
    HS = (hat or '').split('+')
    if 'burn' in HS:
        for hx_, hy_ in hands:
            ellipse(c, (x + hx_) / 2, (shy + 8 * s + hy_) / 2, 16 * s, 11 * s, 3, RED, RED, seed=7)
        ellipse(c, x - 24 * s, hy + 10 * s, 12 * s, 9 * s, 2, RED, RED, seed=8)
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
    if 'glasses' in HS:
        for sg in (-1, 1): ellipse(c, x + sg * ex, ey, 13 * s, 12 * s, 4, None, seed=9 + sg)
        stroke(c, [(x - ex + 13 * s, ey), (x + ex - 13 * s, ey)], 4)
    if 'bandage' in HS:
        rect(c, x - 47 * s, hy - 36 * s, x + 47 * s, hy - 16 * s, 5, WHITE, seed=19, amp=0.8)
        for k in range(4): stroke(c, [(x - 40 * s + k * 26 * s, hy - 34 * s), (x - 30 * s + k * 26 * s, hy - 18 * s)], 3, LGRAY, False, None, 0.5, k)
        if len(hands) > 1:
            hx_, hy_ = hands[1]; mx_, my_ = (x + hx_) / 2, (shy + 8 * s + hy_) / 2
            ellipse(c, mx_, my_, 20 * s, 14 * s, 4, WHITE, seed=20)
    if 'elder' in HS:
        arc(c, x, hy - 2 * s, 46 * s, 46 * s, 150, 210, 7, INK, 5, LGRAY); arc(c, x, hy - 2 * s, 46 * s, 46 * s, -30, 30, 7, INK, 6, LGRAY)
        for sg in (-1, 1): stroke(c, [(x + sg * 30 * s, ey - 16 * s), (x + sg * 6 * s, ey - 13 * s)], 5, LGRAY)
    if hat == 'laurel':
        for sg in (-1, 1):
            for k in range(5):
                a = math.radians(200 + k * 17) if sg < 0 else math.radians(340 - k * 17)
                lx, ly = x + 50 * s * math.cos(a), hy - 4 * s + 50 * s * math.sin(a)
                ellipse(c, lx, ly, 15 * s, 8 * s, 4, GREEN, rot=a + math.pi / 2, seed=k)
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

# ---------- objetos do episódio (Yamaguchi) ----------
PAPER = rgb('F6E7C8')
def counter(v0, v1, t, a, b):
    u = smoothstep((t - a) / max(0.01, b - a)); return v0 + (v1 - v0) * u
def fmt(v): return f'{int(v):,}'.replace(',', '.')

def waves(c, x0, x1, y, tp, n=3, col=BLUE):
    for j in range(n):
        yy = y + j * 40
        stroke(c, [(x0 + q * 60, yy + 9 * math.sin(q * 1.2 + tp * 5 + j * 2)) for q in range(int((x1 - x0) / 60) + 1)], 5, col, False, None, 0.6, j)

def scroll(c, cx, cy, w, h, label, sub=None, lines=True, ls=74):
    rect(c, cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 8, PAPER, seed=7)
    for sg in (-1, 1):
        ellipse(c, cx + sg * w / 2, cy, 24, h / 2 + 16, 8, LBROWN, seed=8 + sg)
    if lines:
        for k in range(5):
            yy = cy - h / 2 + 50 + k * (h - 100) / 4
            if label and abs(yy - cy) < 60: continue
            stroke(c, [(cx - w / 2 + 50, yy), (cx + w / 2 - 50 - 60 * (k % 2), yy + 2)], 5, DGRAY, False, None, 1.5, k)
    if label: txt(label, ls, cx, cy, INK)
    if sub: txt(sub, 46, cx, cy + h / 2 + 60, DGRAY, 0, 'Black')
def sparkle(c, x, y, r):
    stroke(c, [(x - r, y), (x + r, y)], 6, YEL); stroke(c, [(x, y - r), (x, y + r)], 6, YEL)

def walker(c, x, y, s, f, tp, k=0, expr='n', hat=None):
    w = math.sin(tp * 9 + k) * 24
    return man(c, x, y, s, f, (-30 + w, 30 - w), (w, -w), expr, hat=hat)

def briefcase(c, hx, hy, s=1.0):
    stroke(c, [(hx - 12 * s, hy + 12 * s), (hx - 12 * s, hy), (hx + 12 * s, hy), (hx + 12 * s, hy + 12 * s)], 5)
    rect(c, hx - 45 * s, hy + 12 * s, hx + 45 * s, hy + 72 * s, 6, BROWN, seed=12, amp=0.8)

def engineer(c, x, y, s=1.0, f=1, arm=(-15, 15), expr='n', leg=(8, -8), extra='', case=True):
    h = man(c, x, y, s, f, arm, leg, expr, hat='glasses' + extra, prop='tie')
    if case and abs(arm[1]) < 90: briefcase(c, h[1][0], h[1][1], s)
    return h

def mcloud(c, x, gy, s=1.0, g=1.0, tp=0.0):
    # nuvem em cogumelo estilizada (rabisco cinza)
    if g <= 0.02: return
    s = s * g
    top = gy - 430 * s
    stroke(c, [(x - 40 * s, gy), (x - 26 * s, top + 60 * s), (x + 26 * s, top + 60 * s), (x + 40 * s, gy)], 8, INK, True, LGRAY, 1.5, 51)
    ellipse(c, x, gy - 210 * s, 85 * s, 24 * s, 7, LGRAY, seed=52)
    for k, (dx, dy, r) in enumerate([(-110, 10, 70), (110, 10, 70), (-60, -50, 80), (60, -50, 80), (0, -80, 85), (0, 10, 80)]):
        ellipse(c, x + dx * s + 4 * math.sin(tp * 3 + k), top + dy * s, r * s, r * 0.8 * s, 7, LGRAY, seed=53 + k)
    for k in range(5):
        stroke(c, [(x - 90 * s + k * 40 * s, top + 40 * s), (x - 70 * s + k * 40 * s, top + 10 * s)], 4, DGRAY, False, None, 0.8, k)
    stroke(c, [(x - 160 * s, gy), (x + 160 * s, gy)], 6, DGRAY, False, None, 1.2, 59)

def flash(c, x, y, te, r=260):
    if te < 0: return
    rr = r * (0.6 + 0.4 * min(1, te / 0.15))
    burst(c, x, y, rr * 1.25, 14, rgb('FFE89A'))
    burst(c, x, y, rr * 0.8, 12, YEL)
    ellipse(c, x, y, rr * 0.35, rr * 0.35, 6, WHITE, seed=3)
    for k in range(16):
        a = k * math.pi / 8 + 0.1
        r0 = rr * 1.35 + 20 * math.sin(te * 20 + k); r1 = r0 + 70
        stroke(c, [(x + r0 * math.cos(a), y + r0 * math.sin(a)), (x + r1 * math.cos(a), y + r1 * math.sin(a))], 7, YEL)

HONSHU = [(300, 880), (420, 840), (540, 820), (640, 780), (720, 700), (800, 620), (870, 560), (930, 480)]
def japan(c, tp, cities=(), pulse=-1, route=None):
    waves(c, 30, 300, 640, tp, 3, LBLUE)
    up = [(x - 25, y - 55) for x, y in HONSHU]; dn = [(x + 30, y + 50) for x, y in HONSHU[::-1]]
    stroke(c, up + dn, 8, INK, True, rgb('CDE8B0'), 1.5, 61)
    stroke(c, ell_pts(200, 980, 85, 110, 0.3, 20), 8, INK, True, rgb('CDE8B0'), 1.5, 62)
    stroke(c, ell_pts(470, 945, 75, 32, -0.2, 16), 8, INK, True, rgb('CDE8B0'), 1.5, 63)
    txt('JAPÃO', 64, 760, 820, DGRAY, 0, 'Black')
    if route:
        (ax, ay), (bx, by), u = route
        u = max(0.02, min(1, u))
        pts = [(ax + (bx - ax) * q / 10 * u, ay + (by - ay) * q / 10 * u - 70 * math.sin(math.pi * q / 10 * u)) for q in range(11)]
        stroke(c, pts, 7, RED, False, None, 1, 64)
    for k, (nm, x, y, lx, ly) in enumerate(cities):
        r = 20 + (8 * abs(math.sin(tp * 5)) if k == pulse else 0)
        ellipse(c, x, y, r, r, 6, RED, seed=k)
        txt(nm, 54, lx, ly, INK, 0, 'Black')

def train(c, x, y, s=1.0, tp=0.0):
    rect(c, x - 360 * s, y - 170 * s, x - 20 * s, y - 40 * s, 8, rgb('B8E3FF'), seed=71)
    for k in range(3): rect(c, x - 330 * s + k * 100 * s, y - 145 * s, x - 270 * s + k * 100 * s, y - 95 * s, 6, WHITE, seed=72 + k)
    rect(c, x, y - 200 * s, x + 240 * s, y - 40 * s, 8, DGRAY, seed=75)
    rect(c, x + 30 * s, y - 180 * s, x + 110 * s, y - 120 * s, 6, YEL, seed=76)
    stroke(c, [(x + 240 * s, y - 40 * s), (x + 300 * s, y - 40 * s), (x + 240 * s, y - 120 * s)], 7, INK, True, RED, 1, 77)
    rect(c, x + 170 * s, y - 260 * s, x + 210 * s, y - 200 * s, 7, INK, INK, seed=78)
    for wx in (-300, -100, 60, 180):
        ellipse(c, x + wx * s, y - 22 * s, 26 * s, 26 * s, 7, WHITE, seed=79)
        a = tp * 12
        stroke(c, [(x + wx * s, y - 22 * s), (x + wx * s + 20 * s * math.cos(a), y - 22 * s + 20 * s * math.sin(a))], 5)
    for k in range(4):
        r = (22 + 10 * k) * s; yy = y - 290 * s - 40 * k * s
        ellipse(c, x + 190 * s - k * 40 * s - ((tp * 60) % 30) * s, yy, r, r, 5, LGRAY, LGRAY)

def rails(c, y):
    stroke(c, [(-900, y), (2000, y)], 7)
    for k in range(-8, 24): stroke(c, [(k * 90, y + 4), (k * 90 - 20, y + 26)], 5, BROWN, False, None, 1, k)

def shelter(c, cx, gy):
    stroke(c, ell_pts(cx, gy, 300, 230, 0, 22, math.pi, 2 * math.pi), 9, INK, True, LBROWN, 1.5, 81)
    stroke(c, ell_pts(cx, gy, 120, 140, 0, 16, math.pi, 2 * math.pi), 8, INK, True, DGRAY, 1.2, 82)
    for k in range(6): stroke(c, [(cx - 240 + k * 90, gy - 120 - 40 * math.sin(k)), (cx - 210 + k * 90, gy - 90 - 40 * math.sin(k))], 4, BROWN, False, None, 1, k)

def moon(c, x, y, r):
    ellipse(c, x, y, r, r, 7, YEL, seed=83)
    ellipse(c, x + r * 0.45, y - r * 0.2, r * 0.85, r * 0.85, 0.1, WHITE, WHITE, seed=84)

def desk(c, x0, x1, y):
    rect(c, x0, y - 230, x1, y - 200, 8, LBROWN, seed=85)
    for xx in (x0 + 30, x1 - 30): stroke(c, [(xx, y - 200), (xx, y)], 9)
    rect(c, x1 - 150, y - 270, x1 - 60, y - 230, 6, WHITE, seed=86)

def skyline(c, cx, gy, s=1.0, fill=LGRAY):
    for k, (dx, h, w) in enumerate([(-200, 260, 110), (-80, 380, 120), (50, 300, 110), (170, 440, 100), (280, 240, 110)]):
        x0 = cx + dx * s; rect(c, x0, gy - h * s, x0 + w * s, gy, 7, fill, seed=90 + k)
        for j in range(int(h / 80)):
            rect(c, x0 + 25 * s, gy - h * s + (30 + j * 75) * s, x0 + w * s - 25 * s, gy - h * s + (60 + j * 75) * s, 4, WHITE, seed=k + j, amp=0.6)

def bomb(c, x, y, s=1.0):
    ellipse(c, x, y, 70 * s, 110 * s, 8, DGRAY, rot=0.0, seed=95)
    stroke(c, [(x - 50 * s, y - 100 * s), (x + 50 * s, y - 100 * s), (x + 60 * s, y - 150 * s), (x - 60 * s, y - 150 * s)], 7, INK, True, DGRAY, 1, 96)

def arrow2(c, x0, x1, y, label, col=RED, size=96):
    stroke(c, [(x0, y), (x1, y)], 9, col)
    for xx, sg in ((x0, 1), (x1, -1)): stroke(c, [(xx + sg * 40, y - 30), (xx, y), (xx + sg * 40, y + 30)], 9, col)
    txt(label, size, (x0 + x1) / 2, y - 80, col)

def arrow(c, x0, y0, x1, y1, col=INK, w=9):
    stroke(c, [(x0, y0), (x1, y1)], w, col)
    a = math.atan2(y1 - y0, x1 - x0)
    for sg in (-1, 1): stroke(c, [(x1, y1), (x1 - 45 * math.cos(a + sg * 0.5), y1 - 45 * math.sin(a + sg * 0.5))], w, col)

def zig(c, x, y, tp, f=1):
    for k in range(3):
        r = 70 + k * 35 + 8 * math.sin(tp * 10)
        stroke(c, [(x + f * r, y - 40 + q * 20) if q % 2 == 0 else (x + f * (r + 18), y - 40 + q * 20) for q in range(5)], 5, RED, False, None, 0.6, k)

def cake(c, cx, gy, n):
    rect(c, cx - 170, gy - 180, cx + 170, gy, 8, rgb('F9D9E6'), seed=97)
    stroke(c, [(cx - 170, gy - 120), (cx - 120, gy - 100), (cx - 60, gy - 125), (cx, gy - 100), (cx + 60, gy - 125), (cx + 120, gy - 100), (cx + 170, gy - 120)], 6, RED, False, None, 1, 98)
    for k in range(5):
        x = cx - 120 + k * 60
        rect(c, x - 9, gy - 250, x + 9, gy - 180, 5, LBLUE, seed=k, amp=0.6)
        ellipse(c, x, gy - 268, 9, 15, 4, YEL, seed=k)
    txt(n, 110, cx, gy - 70, INK)

# ---------- cenas ----------
def s0(c, t, tp):
    ground(c)
    if t < 2.31:
        engineer(c, 300, GY, 1.0, 1, (-150, 150) if t > 1.37 else (-20, 30), 'shock' if t > 1.37 else 'n')
        mcloud(c, 800, GY, 0.9, smoothstep((t - 1.2) / 0.5), tp)
        txt('1 HOMEM', 120, 540, 290, INK, -3)
        if t > 1.37: txt('BOMBA ATÔMICA', 96, 540, 410, RED, -3)
    elif t < 3.81:
        d = int(round(counter(6, 9, t, 2.62, 3.3)))
        calendar(c, 540, 720, str(d), 'AGOSTO')
        engineer(c, 880, GY, 0.55, -1, (-20, 30), 'n', case=False)
        txt('3 DIAS DEPOIS...', 110, 540, 300, INK, -3)
    else:
        mcloud(c, 190, GY, 0.75, 1, tp)
        mcloud(c, 890, GY, 0.75, smoothstep((t - 3.85) / 0.25), tp)
        engineer(c, 540, GY, 1.0, 1, (-150, 150), 'shock')
        stamp('A OUTRA!', 540, 300, RED, -5, 150)
        splat_rays(c, 890, 700, t - 3.92, 12, INK); impact(t, 3.92)

def s1(c, t, tp):
    ground(c)
    if t < 3.39:
        calendar(c, 540, 720, '6', 'AGOSTO')
        if t > 1.5: txt('1945', 170, 540, 300, RED, -3)
        else: txt('DIA 1', 130, 540, 300, INK, -3)
    elif t < 5.28:
        engineer(c, 540, GY, 1.35, 1, (-20, 30), 'smile')
        txt('ENGENHEIRO', 120, 540, 280, INK, -3)
        txt('Tsutomu Yamaguchi, 29 anos', 50, 540, 390, DGRAY, 0, 'Black')
    else:
        japan(c, tp, (('HIROSHIMA', 390, 830, 390, 730),), 0)
        txt('HIROSHIMA', 120, 540, 290, INK, -3)
        txt('viagem de trabalho', 52, 540, 400, DGRAY, 0, 'Black')

def s2(c, t, tp):
    ground(c)
    if t < 1.57:
        clock(c, 540, 700, 230, 8, 15)
        engineer(c, 900, GY, 0.5, -1, (-20, 30), 'n')
        txt('8H15', 160, 540, 300, INK, -3)
    elif t < 2.75:
        flash(c, 780, 620, t - 1.57, 200)
        engineer(c, 330, GY, 1.1, 1, (-150, -130), 'shock', case=False)
        stamp('CLARÃO!', 540, 300, RED, -5, 150)
        impact(t, 1.57)
    else:
        engineer(c, 170, GY, 0.55, 1, (-20, 30), 'shock')
        mcloud(c, 860, GY, 0.75, 1, tp)
        arrow2(c, 260, 760, 960, '3 KM')
        if t > 3.5: txt('A 3 KM!', 140, 540, 300, RED, -3)
        else: txt('DISTÂNCIA', 120, 540, 300, INK, -3)

def s3(c, t, tp):
    ground(c)
    if t < 2.04:
        engineer(c, 540, GY, 1.3, 1, (-40, 40), 'sad', extra='+burn', case=False)
        txt('QUEIMADURAS', 120, 540, 300, RED, -3)
    elif t < 3.27:
        engineer(c, 540, GY, 1.3, 1, (-160, 160), 'x', extra='+burn', case=False)
        zig(c, 540, GY - 1.3 * 252, tp, 1); zig(c, 540, GY - 1.3 * 252, tp, -1)
        txt('TÍMPANOS', 130, 540, 300, INK, -3)
    else:
        engineer(c, 540, GY, 1.3, 1, (-150, 150), 'smile', extra='+burn+bandage', case=False)
        if t > 3.52:
            stamp('MAS VIVO!', 540, 300, GREEN, -5, 150)
            heart(c, 300, 640 + 10 * math.sin(tp * 8), 0.6); heart(c, 790, 600 + 10 * math.sin(tp * 8 + 1), 0.5)
        else: txt('MAS...', 140, 540, 300, INK, -3)

def s4(c, t, tp):
    if t < 1.83:
        ground(c)
        moon(c, 860, 600, 70)
        shelter(c, 520, GY)
        engineer(c, 520, GY, 0.45, 1, (-20, 30), 'sad', extra='+bandage', case=False)
        for k in range(3): txt('z', 50 + 10 * k, 640 + 30 * k, 780 - 50 * k - 10 * math.sin(tp * 4 + k), DGRAY, 0, 'Black')
        txt('NOITE NO ABRIGO', 104, 540, 300, INK, -3)
    elif t < 3.2:
        rails(c, GY)
        x = 200 + 260 * (t - 1.83)
        train(c, x, GY - 4, 1.0, tp)
        dust(c, x - 360, GY - 20, 1, tp)
        txt('DE VOLTA PRA CASA', 96, 540, 300, INK, -3)
    else:
        u = (t - 3.2) / 0.6
        japan(c, tp, (('HIROSHIMA', 390, 830, 390, 730), ('NAGASAKI', 150, 950, 170, 1110)), 1, ((390, 830), (150, 950), u))
        txt('NAGASAKI', 140, 540, 300, RED, -3)

def s5(c, t, tp):
    ground(c)
    if t < 1.82:
        calendar(c, 540, 720, '9', 'AGOSTO')
        txt('DIA 4', 130, 540, 300, INK, -3)
    elif t < 3.85:
        x = 300 + 140 * (t - 1.82)
        w = math.sin(tp * 9) * 22
        engineer(c, x, GY, 1.1, 1, (-25 + w, 25 - w), 'n', (w, -w), extra='+bandage+burn')
        skyline(c, 900, GY, 0.6)
        txt('ENFAIXADO', 120, 540, 300, INK, -3)
        txt('...e foi trabalhar', 52, 540, 410, DGRAY, 0, 'Black')
    else:
        man(c, 800, GY - 60, 0.85, -1, (-20, 40), (8, -8), 'n', prop='tie', hat='bowler')
        desk(c, 560, 960, GY)
        engineer(c, 300, GY, 0.95, 1, (-130 + 20 * math.sin(tp * 8), 140), 'shock', extra='+bandage', case=False)
        bubble(c, 120, 560, 520, 760, 330, 820)
        mcloud(c, 320, 740, 0.38, 1, tp)
        txt('CONTA AO CHEFE', 104, 540, 300, INK, -3)

def s6(c, t, tp):
    ground(c)
    if t < 2.13:
        man(c, 540, GY - 60, 1.15, 1, (-150, 150) if t > 1.43 else (-20, 40), (8, -8), 'angry' if t > 1.43 else 'smug', prop='tie', hat='bowler')
        desk(c, 300, 780, GY)
        if t > 1.43:
            qmark(c, 270, 660); qmark(c, 820, 620, 0.8)
            stamp('DUVIDOU', 540, 300, RED, -5, 140)
        else: txt('O CHEFE...', 130, 540, 300, INK, -3)
    else:
        bomb(c, 230, 880, 1.0)
        txt('1', 90, 230, 880, WHITE)
        arrow(c, 340, 860, 500, 860)
        skyline(c, 760, GY - 60, 0.85)
        if t > 3.33:
            stroke(c, [(560, 760), (980, 760)], 0.1)
            qmark(c, 640, 680, 1.1)
        txt('1 BOMBA = 1 CIDADE?', 92, 540, 300, INK, -3)

def s7(c, t, tp):
    ground(c)
    if t < 1.25:
        clock(c, 540, 700, 230, 11, 2)
        txt('11H02', 160, 540, 300, INK, -3)
    elif t < 2.69:
        rect(c, 380, 560, 700, 800, 9, LBLUE, seed=5)
        flash(c, 540, 680, t - 1.53 if t > 1.53 else -1, 90)
        stroke(c, [(540, 560), (540, 800)], 8); stroke(c, [(380, 680), (700, 680)], 8)
        man(c, 820, GY, 0.85, -1, (-150, 150), (8, -8), 'shock', prop='tie', hat='bowler')
        engineer(c, 250, GY, 0.85, 1, (-150, 150), 'shock', extra='+bandage', case=False)
        if t > 1.53: stamp('OUTRO CLARÃO!', 540, 300, RED, -5, 116); impact(t, 1.53)
        else: txt('DE REPENTE...', 120, 540, 300, INK, -3)
    else:
        engineer(c, 170, GY, 0.55, 1, (-150, 150), 'shock', extra='+bandage')
        mcloud(c, 860, GY, 0.75, 1, tp)
        arrow2(c, 260, 760, 960, '3 KM')
        txt('NAGASAKI', 60, 860, 1150, DGRAY, 0, 'Black')
        txt('DE NOVO!', 150, 540, 300, RED, -3)

def s8(c, t, tp):
    ground(c)
    if t < 1.49:
        engineer(c, 540, GY, 1.3, 1, (-160, 160), 'laugh', extra='+bandage', case=False)
        sparkle(c, 260, 620, 30); sparkle(c, 820, 580, 26)
        txt('SOBREVIVEU', 130, 540, 290, GREEN, -3)
        txt('de novo', 70, 540, 410, DGRAY, 0, 'Black')
    elif t < 3.19:
        v = counter(29, 93, t, 1.6, 2.6)
        cake(c, 330, GY, '93' if v > 92.5 else str(int(v)))
        man(c, 800, GY, 1.0, -1, (-20, 40), (8, -8), 'smile', hat='glasses+elder', beard='long')
        stroke(c, [(800 - 60, GY - 200), (800 - 80, GY)], 8, BROWN)
        txt(f'{int(v)} ANOS', 140, 540, 300, INK, -3)
    else:
        scroll(c, 540, 760, 640, 330, 'OFICIAL', ls=90)
        mcloud(c, 330, 880, 0.22, 1, tp); mcloud(c, 750, 880, 0.22, 1, tp)
        if t > 3.4: stamp('O ÚNICO NAS DUAS', 540, 300, RED, -4, 104)
        if t > 4.28: txt('reconhecido pelo Japão em 2009', 46, 540, 420, DGRAY, 0, 'Black')
        if t > 3.4: splat_rays(c, 540, 300, t - 3.4, 10, RED); impact(t, 3.4)

def s9(c, t, tp):
    ground(c)
    if t < 1.95:
        mcloud(c, 230, GY, 0.7, 1, tp); mcloud(c, 850, GY, 0.7, 1, tp)
        txt('2 BOMBAS', 140, 540, 290, INK, -3)
        if t > 1.1: txt('3 DIAS', 110, 540, 420, RED, -3)
    elif t < 4.01:
        stroke(c, [(620, GY - 260), (790, GY - 400), (960, GY - 260)], 9, INK, True, RED, 1.5, 3)
        rect(c, 640, GY - 260, 940, GY, 9, PAPER, seed=4)
        rect(c, 750, GY - 150, 830, GY, 7, BROWN, seed=5)
        engineer(c, 330, GY, 1.15, 1, (-20, 30), 'n')
        qmark(c, 330, 690, 1.1)
        txt('VOCÊ VOLTARIA?', 120, 540, 300, INK, -3)
    else:
        engineer(c, 300, GY, 0.9, 1, (-150, 30), 'smile', extra='+bandage')
        man(c, 780, GY, 0.9, -1, (-150, 20), (8, -8), 'smile', prop='tie', hat='bowler')
        txt('SIGA', 200, 540, 330, RED, -4)
        txt('pra mais curiosidades', 60, 540, 470, DGRAY, 0, 'Black')
        heart(c, 540 + 10 * math.sin(tp * 5), 660, 0.6)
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
        if cy > 480:  # rótulos presos a objetos acompanham a câmera; títulos (y<=480) ficam fixos na tela
            cx = (cx - fx) * Z + 540 + wx; cy = (cy - fy) * Z + 640; size = max(8, int(size * Z))
        f = font(size, wgt)
        if cy <= 480:
            tl = dr.textlength(s, font=f)
            if tl > 960: size = int(size * 960 / tl); f = font(size, wgt)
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
