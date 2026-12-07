"""Modèle ProfMathia : crée le visuel Facebook (1080x1080), l'épingle Pinterest (1000x1500) et l'image TikTok (1080x1920)
d'une fiche, à partir d'un fichier JSON.

Usage :  python3 modele/creer_visuels.py posts/2026-12-14/3e-tables.json
Sortie : posts/2026-12-14/3e-tables-facebook.png, -pinterest.png et -tiktok.png

Champs du JSON :
  niveau            "3e PRIMAIRE"
  titre_facebook    "Les tables, sans stress !"   (accroche courte, 2 lignes max)
  titre_pinterest   "Tables de multiplication"    (mots-clés, 2-3 lignes max)
  sous_titre        "Leçon · exercices · corrigé · jeu · DYS"
  atouts            ["Leçon claire", "Exercices en 3 niveaux", ...]   (3 à 5)
  langue            "fr" (défaut) ou "nl" → la bande affiche « GRATUIT » ou « GRATIS »
  apercu            soit {"image": "fiches/3e-primaire-les-tables.jpg"}  (vraie image de fiche)
                    soit {"entete": "Tables × 2 · 3 · 4 · 5",
                          "lignes": ["3 × 4 = ___", ...], "consigne": "Colorie ..."}
Si apercu.image est donné mais introuvable, l'aperçu dessiné est utilisé s'il existe.
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
POLICES = os.path.join(ICI, "polices")

FOND = (255, 246, 230)
BLEU = (30, 64, 175)
ORANGE = (234, 88, 12)
TEXTE = (30, 30, 40)
JAUNE = (253, 218, 36)
PECHE = (253, 186, 116)


def police(nom, taille):
    return ImageFont.truetype(os.path.join(POLICES, nom), int(taille))


def couper(draw, texte, fnt, largeur):
    """Coupe le texte en lignes qui tiennent dans `largeur` pixels."""
    mots, lignes, cur = texte.replace(" !", " !").replace(" :", " :").replace(" ?", " ?").split(" "), [], ""
    for m in mots:
        essai = (cur + " " + m).strip()
        if draw.textlength(essai, font=fnt) <= largeur or not cur:
            cur = essai
        else:
            lignes.append(cur)
            cur = m
    if cur:
        lignes.append(cur)
    return lignes


def titre_ajuste(draw, texte, nom_police, taille_max, largeur, max_lignes):
    taille = taille_max
    while taille > 30:
        fnt = police(nom_police, taille)
        lignes = couper(draw, texte, fnt, largeur)
        if len(lignes) <= max_lignes and all(draw.textlength(l, font=fnt) <= largeur for l in lignes):
            return fnt, lignes
        taille -= 4
    fnt = police(nom_police, taille)
    return fnt, couper(draw, texte, fnt, largeur)


def carte_dessinee(apercu, larg, haut, echelle=1.0):
    carte = Image.new("RGBA", (larg, haut), (0, 0, 0, 0))
    c = ImageDraw.Draw(carte)
    r = int(22 * echelle)
    c.rounded_rectangle([0, 0, larg - 1, haut - 1], r, fill="white", outline=(220, 210, 190), width=3)
    bande = int(80 * echelle)
    c.rounded_rectangle([0, 0, larg - 1, bande], r, fill=BLEU)
    c.rectangle([0, bande - r, larg - 1, bande], fill=BLEU)
    fnt_e, l_e = titre_ajuste(c, apercu.get("entete", ""), "Inter-Bold.otf", 36 * echelle, larg - 60 * echelle, 1)
    c.text((30 * echelle, bande / 2), l_e[0] if l_e else "", font=fnt_e, fill="white", anchor="lm")
    lignes = apercu.get("lignes", [])[:6]
    taille = 42 * echelle
    while taille > 22 and any(c.textlength(l, font=police("Inter-SemiBold.otf", taille)) > larg - 80 * echelle for l in lignes):
        taille -= 2
    fnt = police("Inter-SemiBold.otf", taille)
    zone = haut - bande - 100 * echelle
    pas = min(zone / max(len(lignes), 1), 95 * echelle)
    y = bande + 30 * echelle
    for l in lignes:
        c.text((40 * echelle, y), l, font=fnt, fill=TEXTE)
        y += pas
    if apercu.get("consigne"):
        fc = police("Inter-Regular.otf", 30 * echelle)
        c.text((40 * echelle, haut - 50 * echelle), couper(c, apercu["consigne"], fc, larg - 80 * echelle)[0],
               font=fc, fill=(100, 100, 110), anchor="lm")
    return carte


def carte_image(chemin, larg, haut):
    img = Image.open(chemin).convert("RGB")
    img.thumbnail((larg - 24, haut - 24), Image.LANCZOS)
    carte = Image.new("RGBA", (img.width + 24, img.height + 24), (0, 0, 0, 0))
    ImageDraw.Draw(carte).rounded_rectangle([0, 0, carte.width - 1, carte.height - 1], 18, fill="white",
                                            outline=(220, 210, 190), width=3)
    carte.paste(img, (12, 12))
    return carte


def carte(apercu, larg, haut, echelle):
    chemin = apercu.get("image")
    if chemin:
        chemin = chemin if os.path.isabs(chemin) else os.path.join(RACINE, chemin)
        if os.path.exists(chemin):
            return carte_image(chemin, larg, haut)
    return carte_dessinee(apercu, larg, haut, echelle)


def coller_avec_ombre(img, crt, x, y, angle):
    crt = crt.rotate(angle, expand=True, resample=Image.BICUBIC)
    pad = 40
    ombre = Image.new("RGBA", (crt.width + 2 * pad, crt.height + 2 * pad), (0, 0, 0, 0))
    ombre.paste((0, 0, 0, 55), (pad, pad), mask=crt.split()[3])
    ombre = ombre.filter(ImageFilter.GaussianBlur(14))
    img.alpha_composite(ombre, (int(x - pad + 14), int(y - pad + 18)))
    img.alpha_composite(crt, (int(x), int(y)))


def medaillon_logo(img, taille, cx, cy):
    logo = Image.open(os.path.join(ICI, "logo.png")).convert("RGBA")
    ombre = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(ombre).ellipse([cx - taille / 2, cy - taille / 2 + 8, cx + taille / 2, cy + taille / 2 + 8],
                                  fill=(0, 0, 0, 45))
    img.alpha_composite(ombre.filter(ImageFilter.GaussianBlur(10)))
    k = 4
    S = taille * k
    anneau = 6 * k
    m = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(m)
    d.ellipse([0, 0, S - 1, S - 1], fill=BLEU)
    d.ellipse([anneau, anneau, S - 1 - anneau, S - 1 - anneau], fill="white")
    inner = S - 2 * anneau
    l = logo.resize((int(inner * 0.8), int(inner * 0.8 * logo.height / logo.width)), Image.LANCZOS)
    calque = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    calque.alpha_composite(l, ((S - l.width) // 2, (S - l.height) // 2))
    masque = Image.new("L", (S, S), 0)
    ImageDraw.Draw(masque).ellipse([anneau + 2 * k, anneau + 2 * k, S - 1 - anneau - 2 * k, S - 1 - anneau - 2 * k],
                                   fill=255)
    calque.putalpha(Image.composite(calque.split()[3], Image.new("L", (S, S), 0), masque))
    m.alpha_composite(calque)
    img.alpha_composite(m.resize((taille, taille), Image.LANCZOS), (int(cx - taille / 2), int(cy - taille / 2)))


def facebook(p, sortie):
    gratuit = "GRATIS" if p.get("langue") == "nl" else "GRATUIT"
    W = H = 1080
    img = Image.new("RGBA", (W, H), FOND + (255,))
    d = ImageDraw.Draw(img)
    d.text((70, 80), p["niveau"].upper(), font=police("Inter-Bold.otf", 40), fill=ORANGE)
    fnt, lignes = titre_ajuste(d, p["titre_facebook"], "InterDisplay-Bold.otf", 80, 720, 2)
    y = 135
    for l in lignes:
        d.text((70, y), l, font=fnt, fill=BLEU)
        y += int(fnt.size * 1.16)
    y = max(y + 40, 370)
    fa = police("Inter-Medium.otf", 36)
    for a in p.get("atouts", [])[:5]:
        a = couper(d, a, fa, 430)[0]
        d.ellipse([72, y + 10, 96, y + 34], fill=ORANGE)
        d.text((116, y), a, font=fa, fill=TEXTE)
        y += 64
    coller_avec_ombre(img, carte(p["apercu"], 400, 480, 0.86), 610, 330, 5)
    medaillon_logo(img, 170, 935, 130)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 860, W, H], fill=BLEU)
    fg = police("InterDisplay-Bold.otf", 78)
    w = d.textlength(gratuit, font=fg)
    d.rounded_rectangle([50, 888, 50 + w + 60, 1052], 30, fill=JAUNE)
    d.text((80, 970), gratuit, font=fg, fill=BLEU, anchor="lm")
    d.text((W - 50, 970), "profmathia.be", font=police("InterDisplay-Bold.otf", 72), fill="white", anchor="rm")
    img.convert("RGB").save(sortie, optimize=True)


def pinterest(p, sortie):
    gratuit = "GRATIS" if p.get("langue") == "nl" else "GRATUIT"
    W, H = 1000, 1500
    img = Image.new("RGBA", (W, H), FOND + (255,))
    d = ImageDraw.Draw(img)
    d.text((70, 80), p["niveau"].upper(), font=police("Inter-Bold.otf", 44), fill=ORANGE)
    fnt, lignes = titre_ajuste(d, p["titre_pinterest"], "InterDisplay-Bold.otf", 100, 860, 3)
    y = 140
    for i, l in enumerate(lignes):
        largeur_max = 640 if i == 0 else 860  # laisser la place au hibou sur la 1re ligne
        if d.textlength(l, font=fnt) > largeur_max and i == 0:
            fnt, lignes = titre_ajuste(d, p["titre_pinterest"], "InterDisplay-Bold.otf", 100, 640, 3)
            break
    for l in lignes:
        d.text((70, y), l, font=fnt, fill=BLEU)
        y += int(fnt.size * 1.1)
    if p.get("sous_titre"):
        fs = police("Inter-Medium.otf", 36)
        d.text((70, y + 15), couper(d, p["sous_titre"], fs, 860)[0], font=fs, fill=TEXTE)
        y += 70
    haut_dispo = 1220 - (y + 40)
    h_carte = max(min(haut_dispo, 700), 520)
    y_carte = y + 30 + (haut_dispo - h_carte) / 2
    coller_avec_ombre(img, carte(p["apercu"], 680, h_carte, 1.0), 140, y_carte, -4)
    medaillon_logo(img, 190, 845, 140)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 1260, W, H], fill=BLEU)
    fg = police("InterDisplay-Bold.otf", 92)
    w = d.textlength(gratuit, font=fg)
    d.rounded_rectangle([(W - w) / 2 - 40, 1285, (W + w) / 2 + 40, 1395], 28, fill=JAUNE)
    d.text((W / 2, 1340), gratuit, font=fg, fill=BLEU, anchor="mm")
    d.text((W / 2, 1450), "profmathia.be", font=police("InterDisplay-Bold.otf", 70), fill="white", anchor="mm")
    img.convert("RGB").save(sortie, optimize=True)


def tiktok(p, sortie):
    """Image verticale 1080x1920 pour TikTok. Zones sûres : rien d'important dans les 250 px du haut,
    les 420 px du bas ni les 150 px de droite (boutons et texte de TikTok)."""
    gratuit = "GRATIS" if p.get("langue") == "nl" else "GRATUIT"
    W, H = 1080, 1920
    img = Image.new("RGBA", (W, H), FOND + (255,))
    d = ImageDraw.Draw(img)
    d.text((80, 270), p["niveau"].upper(), font=police("Inter-Bold.otf", 48), fill=ORANGE)
    fnt, lignes = titre_ajuste(d, p["titre_pinterest"], "InterDisplay-Bold.otf", 104, 680, 3)
    y = 335
    for l in lignes:
        d.text((80, y), l, font=fnt, fill=BLEU)
        y += int(fnt.size * 1.1)
    if p.get("sous_titre"):
        fs = police("Inter-Medium.otf", 38)
        d.text((80, y + 15), couper(d, p["sous_titre"], fs, 820)[0], font=fs, fill=TEXTE)
        y += 75
    haut_dispo = 1215 - (y + 40)
    h_carte = max(min(haut_dispo, 640), 460)
    coller_avec_ombre(img, carte(p["apercu"], 700, h_carte, 1.0), 110, y + 40 + (haut_dispo - h_carte) / 2, -4)
    medaillon_logo(img, 190, 830, 330)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 1250, W, 1480], fill=BLEU)
    fg = police("InterDisplay-Bold.otf", 92)
    w = d.textlength(gratuit, font=fg)
    d.rounded_rectangle([(930 - w) / 2 - 40, 1270, (930 + w) / 2 + 40, 1380], 28, fill=JAUNE)
    d.text((465, 1325), gratuit, font=fg, fill=BLEU, anchor="mm")
    d.text((465, 1435), "profmathia.be", font=police("InterDisplay-Bold.otf", 66), fill="white", anchor="mm")
    img.convert("RGB").save(sortie, optimize=True)


if __name__ == "__main__":
    for chemin in sys.argv[1:]:
        with open(chemin, encoding="utf-8") as f:
            p = json.load(f)
        base = os.path.splitext(chemin)[0]
        facebook(p, base + "-facebook.png")
        pinterest(p, base + "-pinterest.png")
        tiktok(p, base + "-tiktok.png")
        print("OK :", base + "-facebook.png", base + "-pinterest.png", base + "-tiktok.png")
