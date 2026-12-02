# Ep20 — Quanto tempo você aguenta sem água? (desidratação 2%→10%, Andreas Mihavecz 1979) — estilo STICKMAN SKETCH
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

# ---------- objetos do episódio (quanto tempo sem água) ----------
PAPER = rgb('F6E7C8'); PINK = rgb('F4A7B9'); KID = rgb('C0584E')
def counter(v0, v1, t, a, b):
    u = smoothstep((t - a) / max(0.01, b - a)); return v0 + (v1 - v0) * u

def waves(c, x0, x1, y, tp, n=3, col=BLUE):
    for j in range(n):
        yy = y + j * 40
        stroke(c, [(x0 + q * 60, yy + 9 * math.sin(q * 1.2 + tp * 5 + j * 2)) for q in range(int((x1 - x0) / 60) + 1)], 5, col, False, None, 0.6, j)

def drop(c, x, y, s=1.0, fill=None, seed=0):
    fill = fill or BLUE
    pts = [(x, y - 70 * s)] + [(x + 36 * s * math.cos(math.radians(a)), y + 36 * s * math.sin(math.radians(a))) for a in range(-30, 211, 15)]
    stroke(c, pts, 6, INK, True, fill, 1.0, 500 + seed)
    stroke(c, [(x - 16 * s, y - 2 * s), (x - 18 * s, y + 14 * s)], 4, WHITE, False, None, 0.4, 501)

def glass(c, x, gy, s=1.0, level=0.0, tilt=0.0):
    c.save(); c.translate(x, gy); c.rotate(tilt)
    if level > 0.02:
        hh = 170 * s * level
        stroke(c, [(-52 * s + 8 * s * (1 - level), -hh), (52 * s - 8 * s * (1 - level), -hh), (44 * s, 0), (-44 * s, 0)], 0.1, LBLUE, True, LBLUE, 0.5, 510)
    stroke(c, [(-60 * s, -190 * s), (-44 * s, 0), (44 * s, 0), (60 * s, -190 * s)], 8, INK, False, None, 1.5, 511)
    c.restore()

def sun(c, x, y, r, tp):
    for k in range(12):
        a = k * math.pi / 6 + tp * 0.6
        r0 = r * 1.25; r1 = r * (1.6 + 0.12 * math.sin(tp * 8 + k))
        stroke(c, [(x + r0 * math.cos(a), y + r0 * math.sin(a)), (x + r1 * math.cos(a), y + r1 * math.sin(a))], 8, YEL, False, None, 0.8, k)
    ellipse(c, x, y, r, r, 8, YEL, seed=520)

BODY = [(-35, -470), (35, -470), (120, -440), (165, -230), (125, -222), (90, -380), (85, -200), (70, 0), (15, 0), (0, -180),
        (-15, 0), (-70, 0), (-85, -200), (-90, -380), (-125, -222), (-165, -230), (-120, -440)]
def body_tank(c, cx, fy, s, level, tp):
    P = [(cx + x * s, fy + y * s) for x, y in BODY]
    def path():
        c.new_path(); c.move_to(*P[0])
        for p in P[1:]: c.line_to(*p)
        c.close_path()
        c.new_sub_path(); c.arc(cx, fy - 530 * s, 62 * s, 0, 2 * math.pi)
    c.save(); path(); c.clip()
    top = fy - 592 * s * level
    c.set_source_rgb(*LBLUE)
    c.move_to(cx - 200 * s, fy + 10)
    for q in range(21):
        xx = cx - 200 * s + q * 20 * s
        c.line_to(xx, top + 8 * math.sin(q * 0.8 + tp * 6))
    c.line_to(cx + 200 * s, fy + 10); c.close_path(); c.fill()
    c.restore(); c.new_path()
    stroke(c, P, 9, INK, True, None, 1.6, 530)
    ellipse(c, cx, fy - 530 * s, 62 * s, 62 * s, 9, None, seed=531)

def pct_bar(c, val, y=420):
    # linha do tempo da perda de água: 0% → 10% (fixa na tela, fora da câmera)
    global ZL
    zl = ZL; ZL = 1.0
    c.save(); c.identity_matrix()
    _pct_bar(c, val, y)
    c.restore(); ZL = zl

def _pct_bar(c, val, y=420):
    rect(c, 140, y - 26, 940, y + 26, 7, WHITE, seed=540)
    u = min(1, val / 10)
    if u > 0.01:
        col = YEL if val < 4 else (rgb('F98E3C') if val < 9 else RED)
        c.set_source_rgb(*col); c.rectangle(146, y - 20, 788 * u, 40); c.fill()
    rect(c, 140, y - 26, 940, y + 26, 7, None, seed=540)
    for k in (2, 4, 7, 10):
        xx = 140 + 800 * k / 10
        stroke(c, [(xx, y + 26), (xx, y + 46)], 5)

def urine(c, cx, cy, sel):
    cols = [rgb('FBF4C2'), rgb('F9DE6A'), rgb('EBAA3C'), rgb('B5651D')]
    for k in range(4):
        x = cx - 330 + k * 220
        stroke(c, [(x - 70, cy - 120), (x - 56, cy + 110), (x + 56, cy + 110), (x + 70, cy - 120)], 8, INK, False, None, 1.2, 550 + k)
        stroke(c, [(x - 64, cy - 60), (x - 56, cy + 104), (x + 56, cy + 104), (x + 64, cy - 60)], 0.1, cols[k], True, cols[k], 0.5, 560 + k)
        stroke(c, [(x - 70, cy - 120), (x - 56, cy + 110), (x + 56, cy + 110), (x + 70, cy - 120)], 8, INK, False, None, 1.2, 550 + k)
    px = cx - 330 + sel * 220
    stroke(c, [(px, cy - 250), (px, cy - 150)], 10, RED); stroke(c, [(px - 30, cy - 185), (px, cy - 145), (px + 30, cy - 185)], 10, RED)

def vessel(c, y, tp, speed=1.0, n=9, thick=False):
    stroke(c, [(-300, y - 120), (1380, y - 120)], 10); stroke(c, [(-300, y + 120), (1380, y + 120)], 10)
    c.set_source_rgb(*(rgb('FBE1DC') if not thick else rgb('F2B8B0'))); c.rectangle(-300, y - 114, 1680, 228); c.fill()
    for k in range(n):
        x = (k * 1680 / n + tp * 220 * speed) % 1680 - 300
        yy = y + 50 * nz(k, 3.3)
        ellipse(c, x, yy, 52, 36, 6, RED, rot=0.3 * nz(k, 1.1), seed=k)
        ellipse(c, x, yy, 20, 12, 3, rgb('B8443C'), rgb('B8443C'), seed=k)

def kidney(c, x, y, s=1.0, f=1, cracked=False):
    pts = []
    for k in range(32):
        a = 2 * math.pi * k / 32
        px, py = 80 * math.cos(a), 120 * math.sin(a)
        inner = max(0.0, f * math.cos(a)) ** 6 * 55
        pts.append((x + (px - f * inner) * s, y + py * s))
    stroke(c, pts, 9, INK, True, KID, 1.4, 570 + f)
    if cracked: zigzag(c, x - 10 * s, y - 70 * s, 140 * s, 580 + f)

def zigzag(c, x, y, L, seed=0):
    stroke(c, [(x, y), (x + 20, y + L * 0.25), (x - 10, y + L * 0.45), (x + 18, y + L * 0.7), (x - 4, y + L)], 6, INK, False, None, 1, seed)

def gut(c, cx, cy, tp, cracked=False):
    pts = []
    for k in range(60):
        u = k / 59
        row = int(u * 4.999); v = u * 5 - row
        xx = cx - 200 + (400 * v if row % 2 == 0 else 400 * (1 - v))
        yy = cy - 150 + row * 75 + 20 * math.sin(v * math.pi)
        pts.append((xx, yy))
    stroke(c, pts, 52, INK, False, None, 1.2, 590)
    stroke(c, pts, 36, PINK, False, None, 1.2, 590)
    if cracked:
        for k in range(3): zigzag(c, cx - 150 + 150 * k, cy - 120 + 30 * k, 180, 595 + k)

def fainted(c, x, gy, s, te, tp):
    # cai de lado: gira 0 → 85° em 0,3 s
    ang = math.radians(85) * smoothstep(te / 0.3)
    c.save(); c.translate(x, gy); c.rotate(ang)
    man(c, 0, 0, s, 1, (-30, 30), (8, -8), 'x' if te > 0.3 else 'shock')
    c.restore()
    if te > 0.3:
        hx = x + 252 * s * math.sin(ang); hy = gy - 252 * s * math.cos(ang)
        for k in range(3):
            a = tp * 5 + k * 2.1
            star(c, hx + 80 * math.cos(a), hy - 90 + 30 * math.sin(a), 22)

def cell(c, cx, gy, tp, drops=False):
    rect(c, cx - 420, gy - 520, cx + 420, gy, 9, LGRAY, seed=600)
    for k in range(5):  # tijolos
        yy = gy - 460 + k * 90
        stroke(c, [(cx - 400, yy), (cx + 400, yy)], 4, DGRAY, False, None, 1, 601 + k)
    if drops:
        for k in range(7):
            x = cx - 360 + k * 120
            y = gy - 470 + ((tp * 50 + k * 70) % 260)
            drop(c, x, y, 0.35, LBLUE, k)

def bars(c, cx, gy):
    for k in range(9):
        x = cx - 400 + k * 100
        stroke(c, [(x, gy - 540), (x, gy)], 12, INK, False, None, 1.2, 610 + k)
    stroke(c, [(cx - 420, gy - 540), (cx + 420, gy - 540)], 14)
    stroke(c, [(cx - 420, gy - 280), (cx + 420, gy - 280)], 10)

def lock(c, x, y):
    arc(c, x, y - 30, 30, 34, 180, 360, 9)
    rect(c, x - 44, y - 30, x + 44, y + 40, 8, YEL, seed=620)
    ellipse(c, x, y + 4, 8, 8, 3, INK, INK)

def flag_at(c, x, y):
    stroke(c, [(x, y), (x, y - 420)], 9, INK)
    for k, col in enumerate([RED, WHITE, RED]):
        stroke(c, [(x, y - 420 + k * 70), (x + 260, y - 410 + k * 70 + 10 * math.sin(TPG * 4 + k)), (x + 260, y - 340 + k * 70 + 10 * math.sin(TPG * 4 + k)), (x, y - 350 + k * 70)], 6, INK, True, col, 1, 630 + k)

def police(c, x, gy, s, f, tp, k=0, walk=True, arm=None):
    if walk:
        w = math.sin(tp * 9 + k) * 24
        return man(c, x, gy, s, f, arm or (-30 + w, 30 - w), (w, -w), 'n', hat='cap')
    return man(c, x, gy, s, f, arm or (-150, 150), (8, -8), 'n', hat='cap')

def tongue(c, x, gy, s, f=1):
    hy = gy - 252 * s
    ellipse(c, x + f * 22 * s, hy + 34 * s, 12 * s, 16 * s, 4, RED, seed=640)

def sweat(c, x, gy, s, tp):
    hy = gy - 252 * s
    for k in range(4):
        u = (tp * 1.6 + k * 0.25) % 1
        a = -0.9 + k * 0.6
        drop(c, x + math.sin(a) * (60 + 160 * u) * s, hy - 20 * s + (-40 + 220 * u * u) * s, 0.32 * s, BLUE, k)

def breath(c, x, y, tp, f=1):
    for k in range(3):
        off = (tp * 70 + k * 30) % 90
        pts = [(x + f * (20 + j * 22), y - 30 * k + 10 * math.sin(j * 0.9 + tp * 7 + k) - off * 0.2) for j in range(8)]
        stroke(c, pts, 6, LBLUE if k % 2 else BLUE, False, None, 0.6, k)

def scale(c, cx, gy, val):
    rect(c, cx - 220, gy - 70, cx + 220, gy, 9, LGRAY, seed=650)
    rect(c, cx - 120, gy - 60, cx + 120, gy - 14, 6, WHITE, seed=651)
    txt(val, 46, cx, gy - 37, RED, 0, 'Black')


def warn(c, x, y, r):
    stroke(c, [(x, y - r), (x + r * 1.05, y + r * 0.75), (x - r * 1.05, y + r * 0.75)], 10, INK, True, YEL, 1.5, 270)
    txt('!', int(r * 1.1), x, y + r * 0.2, INK)


def ekg(c, x0, x1, y, tp, flat=False, col=BLUE):
    pts = []
    n = 40
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n
        ph = (k / 6 + tp * 3) % 1
        v = 0 if flat else 50 * math.sin(k * 1.3 + tp * 12) * (0.6 + 0.4 * math.sin(k * 0.4))
        pts.append((x, y - v))
    stroke(c, pts, 6, col, False, None, 0.5, 340)


# ---------- cenas ----------
def s0(c, t, tp):
    if t < 1.98:
        ground(c); sun(c, 900, 700, 65, tp)
        heatwaves(c, 540, 1060, tp, rgb('F98E3C'), 5, 420, 140)
        man(c, 470, GY, 1.2, 1, (-20, 150), expr='shock' if t > 1.0 else 'sad')
        glass(c, 690, 860, 0.9, 0.0, 2.6)
        if t > 1.05:
            dy = (t - 1.05) * 500
            if dy < 220: drop(c, 690, 880 + dy, 0.5, BLUE)
            else: splat_rays(c, 690, 1080, t - 1.05 - 0.44, 8, BLUE)
        txt('NENHUMA GOTA', 120, 540, 280, INK, -3)
    else:
        stopwatch(c, 540, 800, 220, '?', (tp * 0.9) % 1)
        ground(c)
        man(c, 900, GY, 0.55, -1, (-130, 130), expr='shock')
        txt('QUANTO TEMPO?', 120, 540, 280, RED, -3)

def s1(c, t, tp):
    if t < 2.46:
        lv = counter(0, 0.6, t, 0.3, 1.9)
        body_tank(c, 540, 1080, 0.9, lv, tp)
        txt(f'{int(round(lv * 100))}% ÁGUA', 130, 540, 290, BLUE, -3)
    elif t < 3.55:
        ground(c)
        man(c, 540, GY, 1.25, 1, (-20, 20), expr='sad')
        for k in range(3):
            stroke(c, [(700, 700 + 60 * k), (860 + 30 * math.sin(tp * 6 + k), 700 + 60 * k)], 8, RED)
            stroke(c, [(830 + 30 * math.sin(tp * 6 + k), 680 + 60 * k), (860 + 30 * math.sin(tp * 6 + k), 700 + 60 * k), (830 + 30 * math.sin(tp * 6 + k), 720 + 60 * k)], 8, RED)
        txt('PERDE ÁGUA', 120, 540, 290, INK, -3)
    elif t < 4.37:
        ground(c); sun(c, 900, 560, 70, tp)
        man(c, 520, GY, 1.25, 1, (-40, 40), expr='sad')
        sweat(c, 520, GY, 1.25, tp)
        txt('SUOR', 150, 540, 290, BLUE, -4)
    else:
        ground(c)
        man(c, 420, GY, 1.25, 1, (-20, 20), expr='n')
        breath(c, 470, GY - 252 * 1.25 + 30, tp)
        txt('RESPIRAÇÃO', 120, 540, 290, BLUE, -3)

def s2(c, t, tp):
    if t < 2.45:
        pct_bar(c, counter(0, 2, t, 0.4, 1.2))
        stamp('2%', 540, 270, rgb('F98E3C'), -4, 150)
        ground(c)
        scale(c, 540, GY, f'-{counter(0, 2, t, 0.4, 1.2):.0f}%')
        man(c, 540, GY - 70, 1.0, 1, (-20, 20), expr='n')
    elif t < 3.49:
        ground(c); sun(c, 880, 560, 70, tp)
        man(c, 500, GY, 1.3, 1, (40, -40), expr='sad')
        tongue(c, 500, GY, 1.3)
        stamp('SEDE!', 540, 290, RED, -5, 150)
        splat_rays(c, 540, 290, t - 2.56, 12, RED)
    elif t < 4.45:
        urine(c, 540, 720, counter(0, 3, t, 3.6, 4.2))
        txt('XIXI ESCURO', 120, 540, 300, rgb('B5651D'), -3)
    else:
        vessel(c, 700, tp, 0.25, 13, True)
        txt('SANGUE GROSSO', 110, 540, 290, RED, -3)

def s3(c, t, tp):
    beat_ = 1 + 0.12 * max(0, math.sin(tp * 2 * math.pi * 2.2)) ** 4
    if t < 1.32:
        heart(c, 540, 720, 1.4 * beat_)
        ekg(c, 100, 980, 1000, tp * 2, False, RED)
        bpm = int(counter(70, 125, t, 0.2, 1.2))
        txt(f'{bpm} BPM', 120, 540, 300, RED, -3)
        heatwaves(c, 540, 600, tp, RED, 3, 300, 120)
    else:
        vessel(c, 720, tp, 0.5, 13, True)
        ground(c)
        heart(c, 260, 900 - 10, 0.55 * beat_)
        man(c, 760, GY, 0.6, -1, (100, 120), expr='angry', leg=(20, -20))
        txt('EMPURRANDO...', 110, 540, 290, INK, -3)

def s4(c, t, tp):
    if t < 1.2:
        pct_bar(c, counter(2, 4, t, 0.1, 0.8))
        stamp('4%', 540, 270, rgb('F98E3C'), -4, 150)
        ground(c)
        man(c, 540, GY, 1.1, 1, (-20, 20), expr='sad')
        sweat(c, 540, GY, 1.1, tp)
    elif t < 2.19:
        speedo(c, 540, 820, 300, counter(70, 18, t, 1.3, 2.0))
        txt('PRESSÃO', 130, 540, 300, INK, -3)
        stroke(c, [(900, 380), (900, 540)], 14, RED); stroke(c, [(860, 500), (900, 550), (940, 500)], 14, RED)
    else:
        ground(c)
        fainted(c, 540, GY, 1.15, t - 2.83, tp)
        if t >= 2.83:
            stamp('DESMAIO!', 540, 300, RED, -5, 150); impact(t, 2.83)
        else: txt('TONTURA...', 120, 540, 300, INK, -3)

def s5(c, t, tp):
    if t < 1.27:
        pct_bar(c, counter(4, 7, t, 0.1, 0.8))
        stamp('7%', 540, 270, rgb('F98E3C'), -4, 150)
        ground(c)
        man(c, 540, GY, 1.1, 1, (40, -40), expr='sad')
        tongue(c, 540, GY, 1.1)
    elif t < 2.1:
        kidney(c, 380, 720, 1.4, 1, False); kidney(c, 700, 720, 1.4, -1, False)
        txt('RINS', 150, 540, 290, KID, -3)
    else:
        cr = t >= 3.03
        gut(c, 540, 720, tp, cr)
        kidney(c, 160, 600, 0.7, 1, cr); kidney(c, 920, 600, 0.7, -1, cr)
        if cr:
            stamp('DANOS!', 540, 290, RED, -5, 160); splat_rays(c, 540, 700, t - 3.03, 12, RED); impact(t, 3.03)
        else: txt('INTESTINO', 120, 540, 290, INK, -3)

def s6(c, t, tp):
    if t < 1.16:
        pct_bar(c, counter(7, 10, t, 0.1, 0.8))
        stamp('10%', 540, 270, RED, -4, 160)
        ground(c)
        man(c, 540, GY, 1.1, 1, (60, -60), expr='x')
    elif t < 3.0:
        warn(c, 540, 700, 230)
        ground(c)
        stamp('GRAVE', 540, 300, RED, -5, 170); splat_rays(c, 540, 700, t - 1.85, 12, RED); impact(t, 1.85)
    elif t < 3.8:
        ground(c); sun(c, 540, 620, 150, tp)
        heatwaves(c, 540, 1060, tp, rgb('F98E3C'), 6, 420, 200)
        txt('NO CALOR', 130, 540, 280, rgb('F98E3C'), -3)
    else:
        d = 1 + int((t - 3.8) * 3.2) % 3
        calendar(c, 540, 740, str(d), 'DIA')
        ground(c)
        man(c, 900, GY, 0.55, -1, (40, -40), expr='sad')
        txt('POUCOS DIAS', 120, 540, 300, RED, -3)

def s7(c, t, tp):
    if t < 2.02:
        calendar(c, 540, 700, '1979', 'ABRIL')
        ground(c)
        txt('ÁUSTRIA', 110, 540, 300, INK, -3) if t > 1.9 else None
    elif t < 2.81:
        ground(c)
        flag_at(c, 400, GY)
        txt('ÁUSTRIA', 130, 540, 290, RED, -3)
    elif t < 4.14:
        ground(c)
        for k in range(3):
            police(c, 380 + k * 170 + (t - 2.81) * 260, GY, 0.85, 1, tp, k)
        qmark(c, 200, 700)
        stamp('ESQUECERAM', 540, 290, RED, -5, 120) if t >= 3.29 else txt('A POLÍCIA', 120, 540, 290, INK, -3)
    elif t < 5.04:
        ground(c)
        man(c, 540, GY, 1.25, 1, (-20, 20), expr='n')
        stamp('18 ANOS', 540, 290, BLUE, -4, 150)
    else:
        cell(c, 540, GY, tp)
        man(c, 540, GY, 0.95, 1, (-160, 160), expr='shock')
        bars(c, 540, GY)
        lock(c, 840, GY - 280)
        txt('NUMA CELA', 120, 540, 290, INK, -3)

def s8(c, t, tp):
    if t < 1.16:
        rect(c, 260, 520, 820, 940, 8, PAPER, seed=7)
        for k in range(5): stroke(c, [(320, 600 + k * 70), (760 - 60 * (k % 2), 602 + k * 70)], 5, DGRAY, False, None, 1.5, k)
        ground(c)
        txt('RELATOS DIZEM...', 110, 540, 300, INK, -3)
    elif t < 2.79:
        cell(c, 540, GY, tp, True)
        man(c, 480, GY, 1.0, 1, (-60, -110), expr='n')
        tongue(c, 480, GY, 1.0, 1)
        stroke(c, [(800, GY - 520), (800, GY)], 12)
        txt('ÁGUA DAS PAREDES', 92, 540, 300, BLUE, -3)
    else:
        d = int(counter(1, 18, t, 2.85, 3.9))
        calendar(c, 540, 700, str(d), 'DIAS')
        ground(c)
        man(c, 900, GY, 0.55, -1, (-150, 150) if d >= 18 else (-20, 20), expr='shock' if d >= 18 else 'sad')
        if d >= 18:
            stamp('VIVO!', 540, 290, GREEN, -5, 170); splat_rays(c, 540, 700, t - 3.9, 12, GREEN); impact(t, 3.9)
        else: txt('SOBREVIVEU', 120, 540, 290, INK, -3)

def s9(c, t, tp):
    if t < 2.4:
        ground(c)
        man(c, 440, GY, 1.2, 1, (-130, 20), expr='smug')
        glass(c, 700, GY, 1.0, 0.8 * (1 - smoothstep((t - 1.4) / 0.8)))
        txt('E VOCÊ?', 150, 540, 290, INK, -3)
    elif t < 3.51:
        drop(c, 540, 700, 3.2, BLUE)
        ground(c)
        txt('UMA GOTA', 140, 540, 300, BLUE, -3)
    else:
        ground(c)
        man(c, 540, GY, 1.0, 1, (-150, 150), expr='smile')
        txt('SIGA', 200, 540, 330, RED, -4)
        heart(c, 540 + 10 * math.sin(tp * 5), 640, 0.7)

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
