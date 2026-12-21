"""Modèle ProfMathia : crée une fiche d'exercices (1000 x 1500) dans le style des fiches du primaire
(en-tête profmathia.be + hibou, titre rouge, bande jaune du niveau, 6 cadres de couleur, bandeau rouge en bas).

Usage :  python3 modele/creer_fiche.py <fichier.json> [...]
Sortie : la même chose en .png, à côté du .json.

Champs du JSON :
  langue   "fr" ou "nl"
  titre    "Les nombres relatifs"
  niveau   "1re secondaire"          (petit texte de l'en-tête)
  bande    "1re SECONDAIRE"          (texte de la bande jaune)
  numero   "FICHE 01"  /  "WERKBLAD 01"
  cadres   5 cadres : {"titre": "...", "items": ["...", "...", "..."]}
           + 1 cadre problème : {"titre": "...", "probleme": "..."}
"""
import json
import re
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ICI = os.path.dirname(os.path.abspath(__file__))
POLICES = os.path.join(ICI, "polices")
HIBOU = os.path.join(os.path.dirname(ICI), "medias-utilisateur", "fiches-6e",
                     "fiche-6e-003-comparer-les-fractions.png")

BLEU_FOND = (20, 65, 191)
CREME = (255, 252, 241)
MARINE = (17, 45, 140)
NUIT = (8, 28, 80)
JAUNE = (253, 224, 71)
ROUGE = (220, 20, 60)
COULEURS = [(0, 110, 106), (22, 79, 190), (118, 42, 147), (157, 76, 0), (173, 57, 39), (176, 24, 92)]

TEXTES = {
    "fr": {"sous": "Exercices de maths gratuits", "maths": "MATHS", "calcul": "Calcul", "reponse": "Réponse",
           "pied": "Exercices gratuits sur"},
    "nl": {"sous": "Gratis wiskundeoefeningen", "maths": "WISKUNDE", "calcul": "Berekening", "reponse": "Antwoord",
           "pied": "Gratis oefeningen op"},
}


def f(nom, t):
    return ImageFont.truetype(os.path.join(POLICES, nom), int(t))


def clair(c, k=0.93):
    return tuple(int(v + (255 - v) * k) for v in c)


def centre(d, x, y, txt, fnt, fill):
    w = d.textlength(txt, font=fnt)
    d.text((x - w / 2, y), txt, font=fnt, fill=fill)


def ajuste(d, txt, nom, tmax, larg):
    t = tmax
    while d.textlength(txt, font=f(nom, t)) > larg and t > 14:
        t -= 1
    return f(nom, t)


def couper(d, txt, fnt, larg):
    lignes, cur = [], ""
    for m in txt.split(" "):
        e = (cur + " " + m).strip()
        if d.textlength(e, font=fnt) <= larg or not cur:
            cur = e
        else:
            lignes.append(cur)
            cur = m
    return lignes + ([cur] if cur else [])


def pointilles(d, x1, x2, y, c=(170, 170, 170)):
    for x in range(int(x1), int(x2), 7):
        d.ellipse((x, y, x + 2, y + 2), fill=c)


def fiche(p, sortie):
    T = TEXTES[p.get("langue", "fr")]
    img = Image.new("RGB", (1000, 1500), BLEU_FOND)
    d = ImageDraw.Draw(img)
    # points du fond
    for y in range(12, 1500, 48):
        for x in (12, 988):
            d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(70, 110, 215))
    d.rounded_rectangle((28, 20, 972, 1472), 40, fill=CREME)

    # en-tête
    d.rounded_rectangle((52, 50, 948, 182), 30, fill=NUIT)
    d.rounded_rectangle((52, 44, 948, 176), 30, fill=MARINE)
    if os.path.exists(HIBOU):
        src = Image.open(HIBOU).convert("RGB")
        med = src.crop((70, 55, 182, 167))
        masque = Image.new("L", med.size, 0)
        ImageDraw.Draw(masque).ellipse((0, 0, med.size[0] - 1, med.size[1] - 1), fill=255)
        img.paste(med, (70, 54), masque)
    d.rounded_rectangle((194, 54, 684, 140), 20, fill=JAUNE)
    fpm = ajuste(d, "profmathia.be", "InterDisplay-Bold.otf", 72, 460)
    centre(d, 439, 97 - fpm.size * 0.62, "profmathia.be", fpm, NUIT)
    centre(d, 439, 145, T["sous"], f("Inter-SemiBold.otf", 22), (255, 255, 255))
    d.line((698, 74, 698, 146), fill=(90, 115, 190), width=2)
    centre(d, 822, 78, T["maths"], f("Inter-Bold.otf", 26), (255, 255, 255))
    centre(d, 822, 116, p["niveau"], ajuste(d, p["niveau"], "Inter-Medium.otf", 20, 230), (255, 255, 255))

    # titre, bande jaune, numéro
    ft = ajuste(d, p["titre"], "Inter-Bold.otf", 52, 880)
    centre(d, 500, 196, p["titre"], ft, ROUGE)
    d.rounded_rectangle((62, 256, 938, 348), 46, fill=JAUNE)
    fb = ajuste(d, p["bande"], "InterDisplay-Bold.otf", 72, 840)
    centre(d, 500, 302 - fb.size * 0.62, p["bande"], fb, NUIT)
    fn = f("Inter-Bold.otf", 22)
    w = d.textlength(p["numero"], font=fn) + 80
    d.rounded_rectangle((500 - w / 2, 358, 500 + w / 2, 400), 21, fill=NUIT)
    centre(d, 500, 366, p["numero"], fn, (255, 255, 255))

    # 6 cadres
    xs = [(56, 493), (508, 945)]
    ys = [(416, 714), (731, 1029), (1046, 1344)]
    fi = f("Inter-Medium.otf", 30)
    for i, cad in enumerate(p["cadres"][:6]):
        x1, x2 = xs[i % 2]
        y1, y2 = ys[i // 2]
        c = COULEURS[i]
        d.rounded_rectangle((x1, y1 + 4, x2, y2 + 4), 18, fill=clair(c, 0.55))
        d.rounded_rectangle((x1, y1, x2, y2), 18, fill=c)
        d.rounded_rectangle((x1 + 3, y1 + 52, x2 - 3, y2 - 3), 15, fill=clair(c, 0.96))
        d.rectangle((x1 + 3, y1 + 52, x2 - 3, y1 + 70), fill=clair(c, 0.96))
        d.ellipse((x1 + 12, y1 + 12, x1 + 42, y1 + 42), fill=(255, 255, 255))
        centre(d, x1 + 27, y1 + 15, str(i + 1), f("Inter-Bold.otf", 20), c)
        fh = ajuste(d, cad["titre"], "Inter-Bold.otf", 27, x2 - x1 - 70)
        d.text((x1 + 54, y1 + 26 - fh.size * 0.62), cad["titre"], font=fh, fill=(255, 255, 255))
        if "items" in cad:
            for k, it in enumerate(cad["items"][:3]):
                yy = y1 + 78 + k * 73
                d.ellipse((x1 + 16, yy + 8, x1 + 40, yy + 32), fill=clair(c, 0.82))
                centre(d, x1 + 28, yy + 9, "abc"[k], f("Inter-Bold.otf", 15), c)
                fit = fi if d.textlength(it, font=fi) <= x2 - x1 - 80 else ajuste(d, it, "Inter-Medium.otf", 30, x2 - x1 - 80)
                d.text((x1 + 52, yy), it, font=fit, fill=(20, 20, 30))
                pointilles(d, x1 + 52, x2 - 18, yy + 52)
        else:
            fp = f("Inter-Medium.otf", 27)
            txt = re.sub(r" ([?!:;]|°C|cm²|cm|m²|km|m\b|€)", "\u00a0\\1", cad["probleme"])
            lignes = couper(d, txt, fp, x2 - x1 - 40)
            while len(lignes) > 4 and fp.size > 18:
                fp = f("Inter-Medium.otf", fp.size - 1)
                lignes = couper(d, txt, fp, x2 - x1 - 40)
            for k, l in enumerate(lignes):
                d.text((x1 + 20, y1 + 72 + k * fp.size * 1.3), l, font=fp, fill=(20, 20, 30))
            fl = f("Inter-Bold.otf", 19)
            for k, lab in enumerate((T["calcul"], T["reponse"])):
                yy = y2 - 74 + k * 34
                d.text((x1 + 20, yy), lab, font=fl, fill=c)
                pointilles(d, x1 + 30 + d.textlength(lab, font=fl), x2 - 18, yy + 16)

    # pied
    d.rounded_rectangle((56, 1360, 945, 1450), 20, fill=ROUGE)
    fpd = f("Inter-Bold.otf", 25)
    fsite = f("InterDisplay-Bold.otf", 50)
    w1 = d.textlength(T["pied"], font=fpd); w2 = d.textlength("profmathia.be", font=fsite)
    x = 500 - (w1 + 20 + w2 + 36) / 2
    d.text((x, 1405 - fpd.size * 0.62), T["pied"], font=fpd, fill=(255, 255, 255))
    xp = x + w1 + 20
    d.rounded_rectangle((xp, 1370, xp + w2 + 36, 1440), 16, fill=JAUNE)
    d.text((xp + 18, 1405 - fsite.size * 0.64), "profmathia.be", font=fsite, fill=NUIT)
    img.save(sortie)


if __name__ == "__main__":
    for chemin in sys.argv[1:]:
        with open(chemin, encoding="utf-8") as fh:
            p = json.load(fh)
        sortie = os.path.splitext(chemin)[0] + ".png"
        fiche(p, sortie)
        print("OK :", sortie)
