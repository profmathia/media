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
- Pinterest : 10 épingles (5 FR + 5 NL)
- TikTok : 10 images verticales (5 FR + 5 NL)
- Facebook : 3 posts (FR et NL en alternance)

Visuels : `modele/creer_visuels.py` produit pour chaque page une image Facebook (1080×1080), une épingle (1000×1500) et une image TikTok (1080×1920, dans les zones sûres de TikTok). Bande « GRATUIT » en FR, « GRATIS » en NL.
Les liens portent un suivi `utm_source=pinterest` / `facebook` / `tiktok` pour mesurer les visites.

## Règle : visuels = uniquement medias-utilisateur/ (depuis le 7/12)
Toutes les publications utilisent seulement les médias de `medias-utilisateur/` (fiches, werkbladen, images, vidéos). Plus d'images de profmathia.be, plus de visuels créés au modèle.

## Ancienne règle : visuels lisibles
Ne jamais publier directement une image de profmathia.be/images/ (560×792, trop petite et illisible sur mobile).
Toujours créer le visuel au modèle maison (`modele/creer_visuels.py`, aperçu dessiné en gros caractères)
ou utiliser un média de `medias-utilisateur/` en haute résolution.

## Règle : images Facebook au format 4:5 (depuis le 12/12)
Sur téléphone, Facebook coupe le haut des images verticales (le « profmathia.be » disparaît).
Pour Facebook, toujours passer l'image par `python3 modele/format_facebook.py <image>` :
elle est posée entière sur un fond crème 1080 × 1350 (4:5) dans `posts/facebook/`, et c'est ce fichier qu'on publie.
Pinterest et TikTok gardent l'image d'origine.

## Secondaire (depuis le 21/12)
- Fiches créées avec le modèle des fiches du primaire : `python3 modele/secondaire/construire.py` (contenu dans `modele/secondaire/fiches.json`, modèle `modele/creer_fiche.py`).
- Dossiers : `fiches-1re-secondaire`, `fiches-2e-secondaire`, `fiches-3e-secondaire` (FR) ; `werkbladen-1ste-middelbaar`, `werkbladen-2de-middelbaar`, `werkbladen-3de-middelbaar` (NL).
- En attente : les .json ont une remarque « en attente » tant que l'adresse des pages du secondaire n'est pas connue → pas encore publiées.
