#!/usr/bin/env python3
"""Vidéo verticale ProfMathia : 5 pièges à éviter au CEB (maths)."""
import sys, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from render import *  # helpers, couleurs, BG, OWL...

R.HEADER = pill('profmathia.be', 84, INK, YEL, padx=52, pady=20)  # plus grand et plus visible

def head(c, t): header(c, t, 'Spécial CEB')

def make_check(d=120):
    im = Image.new('RGBA', (d, d), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
    g.ellipse((0, 0, d - 1, d - 1), fill=GREEN)
    g.line((d * .27, d * .52, d * .44, d * .70), fill=WHITE, width=14)
    g.line((d * .44, d * .70, d * .75, d * .32), fill=WHITE, width=14)
    return im
CHECK = make_check()

PIEGES = [
    # (titre, question (lignes), mauvaise réponse, bonne réponse, explication étape par étape)
    ('Le × avant le +', ['6 + 4 × 2 = ?'], '20', '14', ['6 + (4 × 2)', '= 6 + 8', '= 14']),
    ('Les nombres à virgule', ['Le plus grand :', '0,8 ou 0,75 ?'], '0,75', '0,8', ['0,8 = 0,80', '0,80 > 0,75', 'donc 0,8 est plus grand']),
    ('Les heures', ['1,5 h = ?'], '1 h 50 min', '1 h 30 min', ['1 h = 60 min (pas 100)', '0,5 h = 30 min', '1,5 h = 1 h 30 min']),
    ('Périmètre ou aire ?', ['Rectangle de 5 m sur 3 m.', 'Son périmètre ?'], '15 m', '16 m', ['Le tour : 5 + 3 + 5 + 3', '= 8 + 8', '= 16 m']),
    ('Les fractions', ['1/2 + 1/3 = ?'], '2/5', '5/6', ['1/2 = 3/6 et 1/3 = 2/6', '3/6 + 2/6', '= 5/6']),
]

def s_hook(c, t):
    head(c, t)
    pop(c, text_img('5 pièges', 150, YEL, 'Display'), W / 2, 520, t, 0.1)
    pop(c, text_img('à éviter au CEB', 96, WHITE, 'Display'), W / 2, 660, t, 0.35)
    pop(c, pill('MATHS', 60, WHITE, RED, padx=40, pady=16), W / 2, 800, t, 0.6)
    bubble(c, 'Tu tombes dedans ?', 400, 1120, t, 1.4, size=54)
    bubble(c, 'Teste-toi !', 330, 1270, t, 2.0, size=54, color=YEL)
    owl(c, t, x=W - 230, y=1450, t0=0.3)

def piege_scene(k):
    titre, q, faux, bon, regle = PIEGES[k]
    def s(c, t):
        head(c, t)
        pop(c, pill(f'Piège n°{k + 1}', 52, WHITE, RED, padx=36, pady=14), W / 2, 450, t, 0.0)
        pop(c, text_img(titre, 72, YEL, 'Display'), W / 2, 570, t, 0.15)
        # la question
        p = prog(t, 0.45, 0.5)
        if p > 0:
            h = 80 + len(q) * 100
            paste(c, card(960, h, CREAM, r=44), W / 2, 680 + h / 2, 0.85 + 0.15 * ease_back(p), ease_out(p))
            for i, ln in enumerate(q):
                paste(c, text_img(ln, 76 if len(q) == 1 else 64, INK, 'Bold'), W / 2, 680 + 40 + 50 + i * 100, 1, ease_out(p))
        y = 880 + len(q) * 100
        # la réponse piège
        pf = prog(t, 1.6, 0.4)
        if pf > 0:
            paste(c, card(900, 150, (255, 255, 255, 30), RED, 6, r=36), W / 2, y, 1, ease_out(pf))
            paste(c, text_img(faux, 80, CREAM, 'Bold'), W / 2 - 60, y, 1, ease_out(pf))
        px = prog(t, 2.2, 0.35)
        if px > 0:
            tw = text_img(faux, 80, CREAM).width
            d = ImageDraw.Draw(c)
            x0 = W / 2 - 60 - tw / 2 - 20
            d.line((x0, y, x0 + (tw + 40) * ease_out(px), y), fill=RED, width=10)
            paste(c, XBADGE, W / 2 + 330, y, 0.5 + 0.5 * ease_back(px), ease_out(px))
        # la bonne réponse
        pb = prog(t, 3.0, 0.5)
        if pb > 0:
            yb = y + 190
            paste(c, card(900, 170, GREEN, r=40), W / 2, yb, 0.6 + 0.4 * ease_back(pb), ease_out(pb))
            paste(c, text_img(bon, 96, WHITE, 'Display'), W / 2 - 60, yb, 0.6 + 0.4 * ease_back(pb), ease_out(pb))
            paste(c, CHECK, W / 2 + 330, yb, 0.6 + 0.4 * ease_back(pb), ease_out(pb))
        # explication, une étape après l'autre
        pe = prog(t, 3.7, 0.4)
        if pe > 0:
            paste(c, card(900, 330, (255, 255, 255, 28), CYAN, 4, r=40), W / 2, y + 535, 1, ease_out(pe))
            paste(c, pill('Pourquoi ?', 40, INK, CYAN, padx=26, pady=8), W / 2, y + 370, 1, ease_out(pe))
        for i, ln in enumerate(regle):
            last = i == len(regle) - 1
            sz = 66 if last else 60
            while text_img(ln, sz, WHITE, 'Bold').width > 840: sz -= 2
            pop(c, text_img(ln, sz, YEL if last else WHITE, 'Bold'), W / 2, y + 462 + i * 88, t, 4.0 + 0.9 * i)
        paste(c, text_img(f'{k + 1} / 5', 44, CYAN, 'Bold'), W / 2, 1835)
    return s

def s_cta(c, t):
    p = prog(t, 0.0, 0.6)
    paste(c, OWL_BIG, W / 2, 600 + (1 - ease_out(p)) * 200 + math.sin(t * 2.4) * 10, 1, ease_out(p))
    pop(c, pill('Astuce : lis la question 2 fois !', 50, INK, CYAN, padx=34, pady=18), W / 2, 960, t, 0.4)
    pop(c, text_img('Exercices CEB et corrigés', 66, WHITE, 'Bold'), W / 2, 1110, t, 0.8)
    pop(c, text_img('gratuits sur', 66, WHITE, 'Bold'), W / 2, 1195, t, 0.95)
    pop(c, pill('profmathia.be', 100, INK, YEL, padx=56, pady=26), W / 2, 1350, t, 1.3)
    pop(c, text_img('Quel piège t’a eu ? Dis-le en commentaire', 42, CYAN, 'SemiBold'), W / 2, 1510, t, 2.0)

SCENES = [('p01_hook', s_hook, 3.8)] + [(f'p0{k + 2}_piege{k + 1}', piege_scene(k), 7.8) for k in range(5)] + [('p07_cta', s_cta, 5.0)]
CUES = {'p01_hook': [(0.1, 'pop'), (0.35, 'pop'), (0.6, 'pop'), (1.4, 'pop'), (2.0, 'pop')],
        'p07_cta': [(0.4, 'pop'), (0.8, 'pop'), (1.3, 'win'), (2.0, 'pop')]}
for k in range(5):
    CUES[f'p0{k + 2}_piege{k + 1}'] = [(0.0, 'pop'), (0.45, 'whoosh'), (1.6, 'pop'), (2.2, 'buzz'), (3.0, 'win'), (4.0, 'tick'), (4.9, 'tick'), (5.8, 'tick')]
R.SCENES, R.CUES = SCENES, CUES

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'stills':
        for name, fn, dur in SCENES:
            frame(fn, dur - 0.3).save(f'{OUT}/still_{name}.png')
        sys.exit()
    for name, fn, dur in SCENES:
        render_scene(name, fn, dur)
        print('ok', name, flush=True)
