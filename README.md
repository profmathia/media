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

Chaque lundi, la tâche planifiée « Publications ProfMathia » :
1. choisit 5 pages de profmathia.be pas encore publiées ;
2. alterne les langues et les visuels : lundi FR (image du site), mardi NL (modèle), mercredi FR (modèle), jeudi NL (image du site ou modèle), vendredi FR (image du site). En NL, la bande affiche « GRATIS » ;
3. pousse les images ici, puis programme dans Buffer une publication par jour (lundi → vendredi) sur Facebook et Pinterest.
