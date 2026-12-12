#!/usr/bin/env python3
"""Prépare une image verticale pour Facebook sans qu'elle soit coupée.

Facebook (sur téléphone) coupe dans le fil les images plus hautes que 4:5 :
le haut (là où il y a « profmathia.be ») disparaît. Ce script place l'image
ENTIÈRE sur un fond crème au format 4:5 (1080 × 1350), sans rien couper.

Usage :
    python3 modele/format_facebook.py medias-utilisateur/fiches-6e/fiche-6e-014-....png
    → crée posts/facebook/fiche-6e-014-....jpg et affiche son chemin.
Une image déjà au format 4:5 ou plus large est simplement copiée en JPG.
"""
import os
import sys
from PIL import Image

LARGEUR, HAUTEUR = 1080, 1350
FOND = (255, 246, 230)
MARGE = 24  # petite marge pour que rien ne touche le bord


def convertir(source, dossier="posts/facebook"):
    img = Image.open(source).convert("RGB")
    w, h = img.size
    toile = Image.new("RGB", (LARGEUR, HAUTEUR), FOND)
    echelle = min((LARGEUR - 2 * MARGE) / w, (HAUTEUR - 2 * MARGE) / h)
    nw, nh = round(w * echelle), round(h * echelle)
    img = img.resize((nw, nh), Image.LANCZOS)
    toile.paste(img, ((LARGEUR - nw) // 2, (HAUTEUR - nh) // 2))
    os.makedirs(dossier, exist_ok=True)
    nom = os.path.splitext(os.path.basename(source))[0] + ".jpg"
    sortie = os.path.join(dossier, nom)
    toile.save(sortie, quality=90)
    return sortie


if __name__ == "__main__":
    for chemin in sys.argv[1:]:
        print(convertir(chemin))
