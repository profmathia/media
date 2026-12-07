# media – images des publications ProfMathia

Ce dépôt héberge (via GitHub Pages) les images publiées sur la Page Facebook et le compte Pinterest de ProfMathia.
Les adresses publiques sont de la forme : `https://profmathia.github.io/media/posts/AAAA-MM-JJ/nom-facebook.png`

## Contenu

- `modele/creer_visuels.py` : le modèle ProfMathia (hibou en haut à droite, grande bande bleue « GRATUIT » + « profmathia.be »).
  - Facebook : carré 1080 × 1080
  - Pinterest : vertical 1000 × 1500
- `modele/logo.png` : le hibou ProfMathia. Remplacez-le par une version plus grande (PNG transparent, 300 px ou plus) pour un rendu plus net.
- `modele/polices/` : police Inter (licence libre SIL OFL, voir `LICENCE-Inter.txt`).
- `fiches/` : déposez ici des images de fiches si vous voulez qu'elles apparaissent au centre des visuels.
- `posts/AAAA-MM-JJ/` : les fichiers de chaque semaine (JSON + images générées).
- `publie.json` : la liste des pages de profmathia.be déjà publiées, pour ne jamais publier deux fois la même fiche.

## Fonctionnement

Chaque matin (6 h 33), la tâche planifiée « Publications ProfMathia » programme dans Buffer les publications du jour :
- Pinterest : 4 épingles FR (07:35, 10:35, 13:35, 16:35) + 4 épingles NL (09:05, 12:05, 15:05, 20:35)
- Facebook : 1 post FR (18:05) + 1 post NL (19:35)

Visuels : image de la fiche du site ou modèle ProfMathia (bande « GRATUIT » en FR, « GRATIS » en NL).
Les liens portent un suivi `utm_source=pinterest` / `utm_source=facebook` pour mesurer les visites.
