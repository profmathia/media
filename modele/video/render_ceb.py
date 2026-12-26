#!/usr/bin/env python3
"""Vidéo verticale ProfMathia : un problème type CEB, étape par étape."""
import sys, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from render import *  # helpers, colors, BG, OWL...

CHIP = 'Spécial CEB'

def head(c, t): header(c, t, CHIP)

def problem_card(c, t, t0, lines, y0=700, size=54, hl=None):
    p = prog(t, t0, 0.5)
    if p <= 0: return
    h = 90 + len(lines) * (size + 34)
    paste(c, card(980, h, CREAM, r=44), W / 2, y0 + h / 2, 0.85 + 0.15 * ease_back(p), ease_out(p))
    for k, ln in enumerate(lines):
        col = INK
        if hl and k in hl: col = hl[k]
        pk = prog(t, t0 + 0.25 + 0.25 * k, 0.4)
        paste(c, text_img(ln, size, col, 'SemiBold'), W / 2, y0 + 70 + k * (size + 34) + 10, 1, ease_out(pk))

PROB = ['Léa achète 3 cahiers à 2,40 €', 'et un stylo à 1,85 €.', 'Elle paie avec un billet de 20 €.', 'Combien lui rend-on ?']

def s_hook(c, t):
    head(c, t)
    pop(c, text_img('Un problème', 104, YEL, 'Display'), W / 2, 480, t, 0.1)
    pop(c, text_img('type CEB', 104, YEL, 'Display'), W / 2, 600, t, 0.25)
    problem_card(c, t, 0.7, PROB, y0=720)
    bubble(c, 'Tu trouves en 30 s ?', 330, 1260, t, 2.6, size=50)
    owl(c, t, x=W - 220, y=1480, t0=0.3)

def s_methode(c, t):
    head(c, t)
    pop(c, text_img('La méthode', 96, YEL, 'Display'), W / 2, 470, t, 0.0)
    rows = [(1, 'Je repère les données', ORANGE), (2, 'Je calcule étape par étape', BLUE), (3, 'Je vérifie ma réponse', GREEN)]
    for k, (n, txt, col) in enumerate(rows):
        t0 = 0.6 + k * 0.9
        p = prog(t, t0, 0.5)
        if p <= 0: continue
        y = 640 + k * 190
        x = 70 - 140 * (1 - ease_out(p))
        paste(c, card(940, 160, (255, 255, 255, 235), r=36), x + 470, y + 80, 1, ease_out(p))
        paste(c, num_badge(n, col), x + 95, y + 80, 1, ease_out(p))
        im = text_img(txt, 52, INK, 'Bold')
        paste(c, im, x + 170 + im.width / 2, y + 80, 1, ease_out(p))
    pop(c, text_img('Et toujours l’unité : € !', 50, WHITE, 'SemiBold'), W / 2, 1270, t, 3.6)
    owl(c, t, x=W - 230, y=1500)

def step(c, t, n, col, label, recall, line1, line2, result=None):
    head(c, t)
    paste(c, pill(f'Étape {n}', 44, WHITE, col, padx=30, pady=12), W / 2, 450)
    pop(c, text_img(label, 66, YEL, 'Display'), W / 2, 560, t, 0.05)
    pop(c, text_img(recall, 46, CYAN, 'SemiBold'), W / 2, 670, t, 0.3)
    p = prog(t, 0.8, 0.5)
    if p > 0:
        paste(c, card(980, 360, (255, 255, 255, 235), col, 8, r=44), W / 2, 930, 0.85 + 0.15 * ease_back(p), ease_out(p))
        paste(c, text_img(line1, 84, INK, 'Bold'), W / 2, 860, 1, ease_out(p))
    pop(c, text_img(line2, 104, col, 'Display'), W / 2, 1010, t, 1.8)
    if result:
        pop(c, pill(result, 56, WHITE, col, padx=36, pady=20), W / 2, 1230, t, 2.8)
    if n < 3: owl(c, t, x=W - 230, y=1450)

def s_step1(c, t): step(c, t, 1, ORANGE, 'Les 3 cahiers', '3 cahiers à 2,40 € chacun', '3 × 2,40 €', '= 7,20 €')
def s_step2(c, t): step(c, t, 2, BLUE, 'Tout l’achat', 'cahiers + stylo', '7,20 € + 1,85 €', '= 9,05 €')

def s_step3(c, t):
    step(c, t, 3, GREEN, 'La monnaie', 'billet de 20 € − achat', '20,00 € − 9,05 €', '= 10,95 €')
    p = prog(t, 3.4, 0.6)
    if p > 0:
        paste(c, pill('On lui rend 10,95 €', 64, INK, YEL, padx=40, pady=24), W / 2, 1400, 0.5 + 0.5 * ease_back(p), ease_out(p))
    if t > 3.6:
        import numpy as np
        rng = np.random.default_rng(5); d = ImageDraw.Draw(c); tt = t - 3.6
        for k in range(46):
            ang = rng.uniform(0, 2 * math.pi); sp = rng.uniform(300, 750)
            x = W / 2 + math.cos(ang) * sp * tt; y = 1400 + math.sin(ang) * sp * tt + 500 * tt * tt
            if tt > 2.2 or not (40 < x < W - 40 and 40 < y < H - 40): continue
            r = 9 + k % 3 * 3
            d.rounded_rectangle((x - r, y - r / 2, x + r, y + r / 2), 3, fill=[YEL, CYAN, WHITE, ORANGE, RED][k % 5])
    # check: 10,95 + 9,05 = 20
    pop(c, text_img('Vérif : 10,95 + 9,05 = 20 ✓'.replace(' ✓', ''), 46, WHITE, 'SemiBold'), W / 2, 1530, t, 4.2)

def s_piege(c, t):
    head(c, t)
    pop(c, pill('Le piège du CEB', 62, WHITE, RED, padx=40, pady=20), W / 2, 480, t, 0.0)
    slide(c, text_img('Oublier qu’il y a 3 cahiers :', 52, WHITE, 'SemiBold'), W / 2, 650, t, 0.5)
    slide(c, text_img('2,40 € + 1,85 € = 4,25 €', 64, CREAM), W / 2, 790, t, 1.0)
    slide(c, text_img('20 € − 4,25 € = 15,75 €', 64, CREAM), W / 2, 910, t, 1.6)
    p = prog(t, 2.3, 0.35)
    if p > 0:
        ImageDraw.Draw(c).line((185, 912, 180 + 720 * ease_out(p), 912), fill=RED, width=10)
    pb = prog(t, 2.4, 0.4)
    if pb > 0: paste(c, R.XBADGE, W / 2, 1020, 0.5 + 0.5 * ease_back(pb), ease_out(pb))
    pop(c, text_img('FAUX !', 110, RED, 'Display'), W / 2, 1150, t, 2.6)
    pop(c, text_img('Relis l’énoncé : chaque nombre compte', 46, YEL, 'Bold'), W / 2, 1300, t, 3.4)

ATOI = ['Tom achète 4 glaces à 1,75 €.', 'Il paie avec un billet de 10 €.', 'Combien lui rend-on ?']
def s_atoi(c, t):
    head(c, t)
    pop(c, text_img('À toi !', 140, YEL, 'Display'), W / 2, 500, t, 0.0)
    problem_card(c, t, 0.5, ATOI, y0=650, size=56)
    pop(c, pill('Ta réponse en commentaire', 52, INK, YEL, padx=36, pady=22), W / 2, 1140, t, 2.0)
    pa = prog(t, 2.4, 0.4)
    if pa > 0: paste(c, text_img('↓', 120, YEL), W / 2, 1260 + math.sin(t * 6) * 14, 1, ease_out(pa))
    owl(c, t, x=W - 230, y=1520)

def s_cta(c, t):
    p = prog(t, 0.0, 0.6)
    paste(c, OWL_BIG, W / 2, 620 + (1 - ease_out(p)) * 200 + math.sin(t * 2.4) * 10, 1, ease_out(p))
    pop(c, text_img('Fiches CEB et corrigés', 72, WHITE, 'Bold'), W / 2, 1000, t, 0.5)
    pop(c, text_img('gratuits sur', 72, WHITE, 'Bold'), W / 2, 1090, t, 0.65)
    pop(c, pill('profmathia.be', 96, INK, YEL, padx=56, pady=26), W / 2, 1250, t, 1.0)
    pop(c, text_img('Révise le CEB pas à pas', 50, CYAN, 'SemiBold'), W / 2, 1400, t, 1.5)

R.SCENES = [('c01_hook', s_hook, 5.0), ('c02_methode', s_methode, 5.4), ('c03_step1', s_step1, 4.6),
            ('c04_step2', s_step2, 4.6), ('c05_step3', s_step3, 6.0), ('c06_piege', s_piege, 5.4),
            ('c07_atoi', s_atoi, 5.4), ('c08_cta', s_cta, 4.2)]
STEP = [(0.3, 'pop'), (0.8, 'pop'), (1.8, 'tick'), (2.8, 'pop')]
R.CUES = {'c01_hook': [(0.1, 'pop'), (0.7, 'whoosh'), (2.6, 'pop')],
          'c02_methode': [(0.0, 'pop'), (0.6, 'whoosh'), (1.5, 'whoosh'), (2.4, 'whoosh'), (3.6, 'pop')],
          'c03_step1': STEP, 'c04_step2': STEP, 'c05_step3': STEP + [(3.4, 'win'), (4.2, 'tick')],
          'c06_piege': [(0.0, 'pop'), (1.0, 'whoosh'), (1.6, 'whoosh'), (2.3, 'buzz')],
          'c07_atoi': [(0.0, 'pop'), (0.5, 'whoosh'), (2.0, 'pop')],
          'c08_cta': [(0.5, 'pop'), (1.0, 'win')]}

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'stills':
        for n, f, d in R.SCENES: frame(f, d - 0.3).save(f'{R.OUT}/still_{n}.png')
        sys.exit()
    for n, f, d in R.SCENES:
        render_scene(n, f, d); print('ok', n, flush=True)
