#!/usr/bin/env python3
"""Vidéo verticale ProfMathia : un problème type CE1D (mise en équation)."""
import sys, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
import render_ceb as C
from render import *

def head(c, t): header(c, t, 'Spécial CE1D · 2e secondaire')

def step(c, t, n, col, label, recall, line1, line2, s1=84, s2=104):
    head(c, t)
    paste(c, pill(f'Étape {n}', 44, WHITE, col, padx=30, pady=12), W / 2, 450)
    pop(c, text_img(label, 66, YEL, 'Display'), W / 2, 560, t, 0.05)
    pop(c, text_img(recall, 46, CYAN, 'SemiBold'), W / 2, 670, t, 0.3)
    p = prog(t, 0.8, 0.5)
    if p > 0:
        paste(c, card(980, 360, (255, 255, 255, 235), col, 8, r=44), W / 2, 930, 0.85 + 0.15 * ease_back(p), ease_out(p))
        paste(c, text_img(line1, s1, INK, 'Bold'), W / 2, 860, 1, ease_out(p))
    pop(c, text_img(line2, s2, col, 'Display'), W / 2, 1010, t, 1.8)

PROB = ['Le périmètre d’un rectangle vaut 46 cm.', 'Sa longueur mesure 5 cm de plus', 'que sa largeur.', 'Quelles sont ses dimensions ?']

def s_hook(c, t):
    head(c, t)
    pop(c, text_img('Un problème', 104, YEL, 'Display'), W / 2, 480, t, 0.1)
    pop(c, text_img('type CE1D', 104, YEL, 'Display'), W / 2, 600, t, 0.25)
    C.problem_card(c, t, 0.7, PROB, y0=720, size=46)
    bubble(c, 'Tu poses l’équation ?', 340, 1260, t, 2.8, size=50)
    owl(c, t, x=W - 220, y=1480, t0=0.3)

def s_methode(c, t):
    head(c, t)
    pop(c, text_img('La méthode', 96, YEL, 'Display'), W / 2, 470, t, 0.0)
    rows = [(1, 'Je choisis l’inconnue x', ORANGE), (2, 'Je mets en équation', BLUE), (3, 'Je résous et je vérifie', GREEN)]
    for k, (n, txt, col) in enumerate(rows):
        p = prog(t, 0.6 + k * 0.9, 0.5)
        if p <= 0: continue
        y = 640 + k * 190; x = 70 - 140 * (1 - ease_out(p))
        paste(c, card(940, 160, (255, 255, 255, 235), r=36), x + 470, y + 80, 1, ease_out(p))
        paste(c, num_badge(n, col), x + 95, y + 80, 1, ease_out(p))
        im = text_img(txt, 52, INK, 'Bold')
        paste(c, im, x + 170 + im.width / 2, y + 80, 1, ease_out(p))
    pop(c, text_img('Et une phrase-réponse avec l’unité !', 46, WHITE, 'SemiBold'), W / 2, 1270, t, 3.6)
    owl(c, t, x=W - 230, y=1500)

def s_step1(c, t):
    step(c, t, 1, ORANGE, 'Choisir l’inconnue', 'on ne connaît pas la largeur', 'largeur : x', 'longueur : x + 5')
    owl(c, t, x=W - 230, y=1450)

def s_step2(c, t):
    step(c, t, 2, BLUE, 'Mettre en équation', 'périmètre = 2 × (longueur + largeur)', '2 × (x + 5 + x) = 46', '4x + 10 = 46', s1=78)
    owl(c, t, x=W - 230, y=1450)

def s_step3(c, t):
    step(c, t, 3, GREEN, 'Résoudre', '− 10 puis ÷ 4 des deux côtés', '4x = 36', 'x = 9')
    p = prog(t, 2.8, 0.6)
    if p > 0:
        paste(c, pill('Largeur 9 cm · Longueur 14 cm', 54, INK, YEL, padx=36, pady=24), W / 2, 1260, 0.5 + 0.5 * ease_back(p), ease_out(p))
    if t > 3.0:
        import numpy as np
        rng = np.random.default_rng(7); d = ImageDraw.Draw(c); tt = t - 3.0
        for k in range(46):
            ang = rng.uniform(0, 2 * math.pi); sp = rng.uniform(300, 750)
            x = W / 2 + math.cos(ang) * sp * tt; y = 1260 + math.sin(ang) * sp * tt + 500 * tt * tt
            if tt > 2.2 or not (40 < x < W - 40 and 40 < y < H - 40): continue
            r = 9 + k % 3 * 3
            d.rounded_rectangle((x - r, y - r / 2, x + r, y + r / 2), 3, fill=[YEL, CYAN, WHITE, ORANGE, RED][k % 5])
    pop(c, text_img('Vérif : 2 × (14 + 9) = 46', 50, WHITE, 'SemiBold'), W / 2, 1400, t, 3.8)

def s_piege(c, t):
    head(c, t)
    pop(c, pill('Le piège du CE1D', 62, WHITE, RED, padx=40, pady=20), W / 2, 480, t, 0.0)
    slide(c, text_img('Oublier le « × 2 » du périmètre :', 52, WHITE, 'SemiBold'), W / 2, 650, t, 0.5)
    slide(c, text_img('x + 5 + x = 46', 72, CREAM), W / 2, 790, t, 1.0)
    slide(c, text_img('x = 20,5 cm', 72, CREAM), W / 2, 910, t, 1.6)
    p = prog(t, 2.3, 0.35)
    if p > 0: ImageDraw.Draw(c).line((330, 912, 330 + 420 * ease_out(p), 912), fill=RED, width=10)
    pb = prog(t, 2.4, 0.4)
    if pb > 0: paste(c, R.XBADGE, W / 2, 1040, 0.5 + 0.5 * ease_back(pb), ease_out(pb))
    pop(c, text_img('FAUX !', 110, RED, 'Display'), W / 2, 1190, t, 2.6)
    pop(c, text_img('Un rectangle a 2 longueurs et 2 largeurs', 44, YEL, 'Bold'), W / 2, 1340, t, 3.4)

ATOI = ['La somme de trois nombres', 'entiers consécutifs vaut 75.', 'Quels sont ces nombres ?']
def s_atoi(c, t):
    head(c, t)
    pop(c, text_img('À toi !', 140, YEL, 'Display'), W / 2, 500, t, 0.0)
    C.problem_card(c, t, 0.5, ATOI, y0=650, size=56)
    pop(c, text_img('Indice : x, x + 1, x + 2', 50, CYAN, 'SemiBold'), W / 2, 1090, t, 1.8)
    pop(c, pill('Ta réponse en commentaire', 52, INK, YEL, padx=36, pady=22), W / 2, 1210, t, 2.4)
    pa = prog(t, 2.8, 0.4)
    if pa > 0: paste(c, text_img('↓', 120, YEL), W / 2, 1330 + math.sin(t * 6) * 14, 1, ease_out(pa))
    owl(c, t, x=W - 230, y=1580)

def s_cta(c, t):
    p = prog(t, 0.0, 0.6)
    paste(c, OWL_BIG, W / 2, 620 + (1 - ease_out(p)) * 200 + math.sin(t * 2.4) * 10, 1, ease_out(p))
    pop(c, text_img('Révise le CE1D maths', 72, WHITE, 'Bold'), W / 2, 1000, t, 0.5)
    pop(c, text_img('gratuitement sur', 72, WHITE, 'Bold'), W / 2, 1090, t, 0.65)
    pop(c, pill('profmathia.be', 96, INK, YEL, padx=56, pady=26), W / 2, 1250, t, 1.0)
    pop(c, text_img('Fiches de la 1re à la 6e secondaire', 46, CYAN, 'SemiBold'), W / 2, 1400, t, 1.5)

R.SCENES = [('d01_hook', s_hook, 5.2), ('d02_methode', s_methode, 5.4), ('d03_step1', s_step1, 4.4),
            ('d04_step2', s_step2, 4.8), ('d05_step3', s_step3, 5.8), ('d06_piege', s_piege, 5.4),
            ('d07_atoi', s_atoi, 5.6), ('d08_cta', s_cta, 4.2)]
STEP = [(0.3, 'pop'), (0.8, 'pop'), (1.8, 'tick')]
R.CUES = {'d01_hook': [(0.1, 'pop'), (0.7, 'whoosh'), (2.8, 'pop')],
          'd02_methode': [(0.0, 'pop'), (0.6, 'whoosh'), (1.5, 'whoosh'), (2.4, 'whoosh'), (3.6, 'pop')],
          'd03_step1': STEP, 'd04_step2': STEP, 'd05_step3': STEP + [(2.8, 'win'), (3.8, 'tick')],
          'd06_piege': [(0.0, 'pop'), (1.0, 'whoosh'), (1.6, 'whoosh'), (2.3, 'buzz')],
          'd07_atoi': [(0.0, 'pop'), (0.5, 'whoosh'), (1.8, 'tick'), (2.4, 'pop')],
          'd08_cta': [(0.5, 'pop'), (1.0, 'win')]}

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'stills':
        for n, f, d in R.SCENES: frame(f, d - 0.3).save(f'{R.OUT}/still_{n}.png')
        sys.exit()
    for n, f, d in R.SCENES:
        render_scene(n, f, d); print('ok', n, flush=True)
