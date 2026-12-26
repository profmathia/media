#!/usr/bin/env python3
"""Vidéo verticale ProfMathia : les priorités des opérations (6e primaire)."""
import math, os, subprocess, sys, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
REPO = '/home/claude/media'
OUT = os.path.dirname(os.path.abspath(__file__))
FONT = REPO + '/modele/polices/'
NAVY = (1, 26, 72)
GRID = (8, 44, 108)
YEL = (255, 214, 10)
WHITE = (255, 255, 255)
CREAM = (255, 248, 230)
INK = (12, 24, 64)
CYAN = (64, 214, 236)
GREEN = (46, 204, 113)
RED = (240, 72, 72)
ORANGE = (255, 150, 40)
BLUE = (60, 140, 255)

@functools.lru_cache(None)
def F(size, w='Bold'):
    name = 'InterDisplay-Bold.otf' if w == 'Display' else f'Inter-{w}.otf'
    return ImageFont.truetype(FONT + name, size)

# ---------- helpers ----------
def ease_out(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def ease_back(x):
    x = min(max(x, 0), 1); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def prog(t, t0, d): return min(max((t - t0) / d, 0), 1)

@functools.lru_cache(None)
def text_img(txt, size, color, w='Bold'):
    f = F(size, w)
    l, t, r, b = f.getbbox(txt)
    im = Image.new('RGBA', (r - l + 8, b - t + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - l, 4 - t), txt, font=f, fill=color)
    return im

def paste(canvas, im, cx, cy, scale=1.0, alpha=1.0):
    if alpha <= 0 or scale <= 0.01: return
    if abs(scale - 1) > 1e-3:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if alpha < 1:
        a = im.getchannel('A').point(lambda v: int(v * alpha))
        im = im.copy(); im.putalpha(a)
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def pop(canvas, im, cx, cy, t, t0, d=0.45, dy=0):
    p = prog(t, t0, d)
    if p <= 0: return
    paste(canvas, im, cx, cy + dy * (1 - ease_out(p)), 0.6 + 0.4 * ease_back(p), ease_out(p * 1.6))

def slide(canvas, im, cx, cy, t, t0, d=0.5, dx=-120):
    p = prog(t, t0, d)
    if p <= 0: return
    paste(canvas, im, cx + dx * (1 - ease_out(p)), cy, 1, ease_out(p))

def rrect(size, radius, fill, outline=None, width=0):
    im = Image.new('RGBA', size, (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius, fill=fill, outline=outline, width=width)
    return im

@functools.lru_cache(None)
def card(w, h, fill=CREAM, outline=None, width=0, r=40):
    return rrect((w, h), r, fill, outline, width)

@functools.lru_cache(None)
def pill(txt, size, fg, bg, padx=34, pady=16, w='Bold'):
    t = text_img(txt, size, fg, w)
    im = rrect((t.width + 2 * padx, t.height + 2 * pady), (t.height + 2 * pady) // 2, bg)
    im.alpha_composite(t, (padx, pady))
    return im

@functools.lru_cache(None)
def num_badge(n, color, d=96):
    im = Image.new('RGBA', (d, d), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((0, 0, d - 1, d - 1), fill=color)
    t = text_img(str(n), int(d * 0.58), WHITE)
    im.alpha_composite(t, ((d - t.width) // 2, (d - t.height) // 2))
    return im

@functools.lru_cache(None)
def text_base(txt, size, color, w='Bold'):
    """Text on a shared baseline box, so tokens of one line align."""
    f = F(size, w)
    asc, desc = f.getmetrics()
    l, t, r, b = f.getbbox(txt)
    im = Image.new('RGBA', (r - l + 8, asc + desc + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - l, 4), txt, font=f, fill=color)
    return im

# expression made of tokens, so parts can be highlighted
class Expr:
    def __init__(self, tokens, size=118, color=WHITE):
        self.tokens, self.size, self.color = tokens, size, color
        self.imgs = [text_base(tk, size, color) for tk in tokens]
        sp = int(size * 0.16)
        self.x = []; x = 0
        for im in self.imgs:
            self.x.append(x); x += im.width + sp
        self.w = x - sp
        self.h = max(im.height for im in self.imgs)
    def span(self, i, j):  # x-range of tokens i..j relative to left
        return self.x[i], self.x[j] + self.imgs[j].width
    def draw(self, canvas, cx, cy, alpha=1.0, scale=1.0, colors=None):
        left = cx - self.w * scale / 2
        for k, im in enumerate(self.imgs):
            if colors and k in colors:
                im = text_base(self.tokens[k], self.size, colors[k])
            paste(canvas, im, left + (self.x[k] + im.width / 2) * scale, cy, scale, alpha)
    def highlight(self, canvas, cx, cy, i, j, p, color=YEL):
        if p <= 0: return
        a, b = self.span(i, j); left = cx - self.w / 2
        pad = 18
        f = F(self.size); asc, desc = f.getmetrics()
        _, gt, _, gb = f.getbbox('8(')
        cy = cy - (asc + desc + 8) / 2 + 4 + (gt + gb) / 2
        hh = (gb - gt) / 2 + 4
        x0, x1 = left + a - pad, left + b + pad
        xm = x0 + (x1 - x0) * ease_out(p)
        d = ImageDraw.Draw(canvas)
        d.rounded_rectangle((x0, cy - hh - pad, xm, cy + hh + pad), 26,
                            outline=color + (255,), width=10)

# ---------- static layers ----------
def make_bg():
    im = Image.new('RGBA', (W, H), NAVY + (255,))
    d = ImageDraw.Draw(im)
    for x in range(0, W, 60): d.line((x, 0, x, H), fill=GRID, width=2)
    for y in range(0, H, 60): d.line((0, y, W, y), fill=GRID, width=2)
    # vignette
    v = Image.new('L', (W, H), 0)
    ImageDraw.Draw(v).ellipse((-300, -200, W + 300, H + 200), fill=255)
    v = v.filter(ImageFilter.GaussianBlur(220))
    dark = Image.new('RGBA', (W, H), (0, 10, 36, 255))
    im = Image.composite(im, dark, v)
    # frame
    ImageDraw.Draw(im).rounded_rectangle((28, 28, W - 29, H - 29), 50, outline=CYAN, width=6)
    return im

def make_owl(width):
    src = Image.open(REPO + '/medias-utilisateur/images/defi-5e-mesures.png').convert('RGBA')
    o = src.crop((440, 1000, 925, 1428))
    h = int(o.height * width / o.width)
    o = o.resize((width, h), Image.LANCZOS)
    m = Image.new('L', o.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, width - 1, h - 1), 48, fill=255)
    o.putalpha(m)
    out = Image.new('RGBA', (width + 16, h + 16), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle((0, 0, width + 15, h + 15), 56, fill=CYAN)
    out.alpha_composite(o, (8, 8))
    return out

def make_x(d=120):
    im = Image.new('RGBA', (d, d), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    g.ellipse((0, 0, d - 1, d - 1), fill=RED)
    m = d * 0.3
    g.line((m, m, d - m, d - m), fill=WHITE, width=14); g.line((m, d - m, d - m, m), fill=WHITE, width=14)
    return im
XBADGE = make_x()
BG = make_bg()
OWL = make_owl(380)
OWL_BIG = make_owl(520)
HEADER = pill('profmathia.be', 64, INK, YEL, padx=44, pady=18)
EVENTS = []  # (time, kind) for sound

def header(c, t, chip='6e primaire'):
    paste(c, HEADER, W / 2, 205)
    if chip:
        paste(c, pill(chip, 40, WHITE, BLUE, padx=28, pady=10), W / 2, 315)

def owl(c, t, x=W - 250, y=1430, t0=0.0, bob=True):
    p = prog(t, t0, 0.5)
    yy = y + (1 - ease_out(p)) * 300 + (math.sin(t * 2.4) * 10 if bob else 0)
    paste(c, OWL, x, yy, 1, ease_out(p))

def bubble(c, txt, x, y, t, t0, color=WHITE, size=46, fg=INK):
    pop(c, pill(txt, size, fg, color, padx=30, pady=18, w='SemiBold'), x, y, t, t0)

# ---------- scenes ----------
E1 = Expr(['6', '+', '4', '×', '(8', '−', '3)'])
E2 = Expr(['6', '+', '4', '×', '5'])
E3 = Expr(['6', '+', '20'])

def s_hook(c, t):
    header(c, t)
    pop(c, text_img('Les priorités', 100, YEL, 'Display'), W / 2, 500, t, 0.1)
    pop(c, text_img('des opérations', 100, YEL, 'Display'), W / 2, 615, t, 0.25)
    p = prog(t, 0.7, 0.5)
    if p > 0:
        c.alpha_composite(card(960, 300, (255, 255, 255, 30), CYAN, 4), (60, 750))
        E1.draw(c, W / 2, 860, ease_out(p), 0.7 + 0.3 * ease_back(p))
        pop(c, text_img('= ?', 110, YEL), W / 2, 985, t, 1.1)
    bubble(c, 'C’est 50 ?', 290, 1230, t, 1.9, size=54)
    bubble(c, 'Ou 26 ?', 300, 1380, t, 2.5, size=54)
    owl(c, t, t0=0.3)

def s_regle(c, t):
    header(c, t)
    pop(c, text_img('La règle d’or', 96, YEL, 'Display'), W / 2, 470, t, 0.0)
    rows = [(1, '( )  Les parenthèses', ORANGE), (2, '×  ÷  Multiplier, diviser', BLUE), (3, '+  −  Additionner, soustraire', GREEN)]
    for k, (n, txt, col) in enumerate(rows):
        t0 = 0.6 + k * 0.9
        p = prog(t, t0, 0.5)
        if p <= 0: continue
        y = 640 + k * 190
        x = 70 - 140 * (1 - ease_out(p))
        cd = card(940, 160, (255, 255, 255, 235), r=36)
        paste(c, cd, x + 470, y + 80, 1, ease_out(p))
        paste(c, num_badge(n, col), x + 95, y + 80, 1, ease_out(p))
        paste(c, text_img(txt, 52, INK, 'Bold'), x + 170 + text_img(txt, 52, INK).width / 2, y + 80, 1, ease_out(p))
    pop(c, text_img('Même niveau ? De gauche à droite.', 46, WHITE, 'SemiBold'), W / 2, 1270, t, 3.6)
    owl(c, t, x=W - 230, y=1500, bob=True)

def step_scene(c, t, top, hi, sub, nxt, label, col, n):
    header(c, t)
    paste(c, pill(f'Étape {n}', 44, WHITE, col, padx=30, pady=12), W / 2, 450)
    pop(c, text_img(label, 64, YEL, 'Display'), W / 2, 560, t, 0.05)
    top.draw(c, W / 2, 760)
    top.highlight(c, W / 2, 760, hi[0], hi[1], prog(t, 0.5, 0.5), col)
    pop(c, text_img(sub, 84, col, 'Bold'), W / 2, 940, t, 1.4, dy=-40)
    p = prog(t, 2.5, 0.5)
    if p > 0:
        paste(c, text_img('↓', 90, WHITE), W / 2, 1060, 1, ease_out(p))
    pi = prog(t, 2.8, 0.5)
    if pi > 0:
        c.alpha_composite(card(900, 220, (255, 255, 255, 235), r=40), (90, 1110))
        nxt.draw(c, W / 2, 1220, ease_out(pi), 0.7 + 0.3 * ease_back(pi))

E2D = Expr(['6', '+', '4', '×', '5'], color=INK)
E3D = Expr(['6', '+', '20'], color=INK)
def s_step1(c, t): step_scene(c, t, E1, (4, 6), '8 − 3 = 5', E2D, 'D’abord les parenthèses', ORANGE, 1)
def s_step2(c, t): step_scene(c, t, E2, (2, 4), '4 × 5 = 20', E3D, 'Puis le × avant le +', BLUE, 2)

def s_step3(c, t):
    header(c, t)
    paste(c, pill('Étape 3', 44, WHITE, GREEN, padx=30, pady=12), W / 2, 450)
    pop(c, text_img('Enfin le +', 64, YEL, 'Display'), W / 2, 560, t, 0.05)
    E3.draw(c, W / 2, 760)
    E3.highlight(c, W / 2, 760, 0, 2, prog(t, 0.4, 0.5), GREEN)
    p = prog(t, 1.2, 0.6)
    if p > 0:
        s = 0.5 + 0.5 * ease_back(p)
        paste(c, card(700, 330, GREEN, r=60), W / 2, 1040, s, ease_out(p))
        paste(c, text_img('= 26', 200, WHITE, 'Display'), W / 2, 1040, s, ease_out(p))
    # confetti
    if t > 1.4:
        rng = np.random.default_rng(3)
        d = ImageDraw.Draw(c)
        for k in range(46):
            ang = rng.uniform(0, 2 * math.pi); sp = rng.uniform(300, 750)
            tt = t - 1.4
            x = W / 2 + math.cos(ang) * sp * tt
            y = 1040 + math.sin(ang) * sp * tt + 500 * tt * tt
            if tt > 2.2 or not (40 < x < W - 40 and 40 < y < H - 40): continue
            col = [YEL, CYAN, WHITE, ORANGE, RED][k % 5]
            r = 9 + k % 3 * 3
            d.rounded_rectangle((x - r, y - r / 2, x + r, y + r / 2), 3, fill=col)
    pop(c, text_img('6 + 4 × (8 − 3) = 26', 60, WHITE, 'Bold'), W / 2, 1320, t, 2.4)
    owl(c, t, x=W - 230, y=1560)

def s_piege(c, t):
    header(c, t)
    pop(c, pill('Attention au piège !', 62, WHITE, RED, padx=40, pady=20), W / 2, 480, t, 0.0)
    slide(c, text_img('Calculer dans l’ordre de lecture :', 50, WHITE, 'SemiBold'), W / 2, 650, t, 0.5)
    slide(c, text_img('6 + 4 = 10', 90, CREAM), W / 2, 790, t, 1.0)
    slide(c, text_img('10 × 5 = 50', 90, CREAM), W / 2, 920, t, 1.6)
    p = prog(t, 2.3, 0.35)
    if p > 0:
        d = ImageDraw.Draw(c)
        x0 = 230 + 620 * ease_out(p)
        d.line((230, 922, x0, 922), fill=RED, width=10)   # strike the wrong 50
    pb = prog(t, 2.4, 0.4)
    if pb > 0:
        paste(c, XBADGE, 950, 920, 0.5 + 0.5 * ease_back(pb), ease_out(pb))
    pop(c, text_img('FAUX !', 110, RED, 'Display'), W / 2, 1100, t, 2.6)
    pop(c, text_img('Le × passe toujours avant le +', 52, YEL, 'Bold'), W / 2, 1270, t, 3.4)

E4 = Expr(['20', '−', '3', '×', '(2', '+', '4)'], size=104, color=INK)
def s_atoi(c, t):
    header(c, t)
    pop(c, text_img('À toi !', 140, YEL, 'Display'), W / 2, 520, t, 0.0)
    p = prog(t, 0.6, 0.5)
    if p > 0:
        c.alpha_composite(card(980, 330, CREAM, r=44), (50, 680))
        E4.draw(c, W / 2, 790, ease_out(p), 0.7 + 0.3 * ease_back(p))
        pop(c, text_img('= ?', 104, INK), W / 2, 920, t, 1.0)
    pop(c, pill('Ta réponse en commentaire', 52, INK, YEL, padx=36, pady=22), W / 2, 1140, t, 1.8)
    pa = prog(t, 2.2, 0.4)
    if pa > 0:
        yy = 1260 + math.sin(t * 6) * 14
        paste(c, text_img('↓', 120, YEL), W / 2, yy, 1, ease_out(pa))
    owl(c, t, x=W - 230, y=1520)

def s_cta(c, t):
    p = prog(t, 0.0, 0.6)
    paste(c, OWL_BIG, W / 2, 620 + (1 - ease_out(p)) * 200 + math.sin(t * 2.4) * 10, 1, ease_out(p))
    pop(c, text_img('Exercices et corrigés', 72, WHITE, 'Bold'), W / 2, 1000, t, 0.5)
    pop(c, text_img('gratuits sur', 72, WHITE, 'Bold'), W / 2, 1090, t, 0.65)
    pop(c, pill('profmathia.be', 96, INK, YEL, padx=56, pady=26), W / 2, 1250, t, 1.0)
    pop(c, text_img('Maths de la 1re à la 6e primaire', 46, CYAN, 'SemiBold'), W / 2, 1400, t, 1.5)

SCENES = [('01_hook', s_hook, 4.0), ('02_regle', s_regle, 5.6), ('03_step1', s_step1, 5.0),
          ('04_step2', s_step2, 5.0), ('05_step3', s_step3, 4.6), ('06_piege', s_piege, 5.2),
          ('07_atoi', s_atoi, 5.0), ('08_cta', s_cta, 4.2)]
# sound cues (relative to scene start)
CUES = {'01_hook': [(0.1, 'pop'), (0.7, 'pop'), (1.9, 'pop'), (2.5, 'pop')],
        '02_regle': [(0.0, 'pop'), (0.6, 'whoosh'), (1.5, 'whoosh'), (2.4, 'whoosh'), (3.6, 'pop')],
        '03_step1': [(0.5, 'tick'), (1.4, 'pop'), (2.8, 'pop')],
        '04_step2': [(0.5, 'tick'), (1.4, 'pop'), (2.8, 'pop')],
        '05_step3': [(0.4, 'tick'), (1.2, 'win')],
        '06_piege': [(0.0, 'pop'), (1.0, 'whoosh'), (1.6, 'whoosh'), (2.3, 'buzz')],
        '07_atoi': [(0.0, 'pop'), (0.6, 'pop'), (1.8, 'pop')],
        '08_cta': [(0.5, 'pop'), (1.0, 'win')]}

def frame(fn, t):
    c = BG.copy()
    fn(c, t)
    return c.convert('RGB')

def fade(img, a):
    if a >= 1: return img
    return Image.blend(Image.new('RGB', img.size, (0, 10, 36)), img, a)

def render_scene(name, fn, dur):
    tmp = f'{OUT}/{name}.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                          '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast',
                          '-crf', '18', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    n = int(round(dur * FPS))
    for i in range(n):
        t = i / FPS
        im = frame(fn, t)
        a = min(1, t / 0.2, (dur - t) / 0.2)  # short dip between scenes
        p.stdin.write(fade(im, max(a, 0)).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, f'{OUT}/{name}.mp4')
    else: sys.exit('ffmpeg failed ' + name)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'stills':
        for name, fn, dur, t in [(n, f, d, d - 0.3) for n, f, d in SCENES]:
            frame(fn, t).save(f'{OUT}/still_{name}.png')
        sys.exit()
    for name, fn, dur in SCENES:
        render_scene(name, fn, dur)
        print('ok', name, flush=True)
