"""Crée les fiches du secondaire (FR seulement, pas de NL) à partir de modele/secondaire/fiches.json.
Usage : python3 modele/secondaire/construire.py"""
import json, os, sys, collections
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(os.path.dirname(ICI))
sys.path.insert(0, os.path.dirname(ICI))
from creer_fiche import fiche

NIV = {1: ("1re", "1ste"), 2: ("2e", "2de"), 3: ("3e", "3de"), 4: ("4e", ""), 5: ("5e", ""), 6: ("6e", "")}
SLUG_NL = {"nombres-relatifs": "gehele-getallen", "priorites": "volgorde-bewerkingen", "reduire-expressions": "lettervormen-herleiden",
           "equations": "vergelijkingen", "puissances": "machten", "pythagore": "pythagoras"}
compte = collections.Counter()
for d in json.load(open(os.path.join(ICI, "fiches.json"), encoding="utf-8")):
    a = d["annee"]; compte[a] += 1; n = compte[a]
    if a == "ce1d":
        c = d["fr"]; out = os.path.join(RACINE, "medias-utilisateur", "fiches-ce1d-secondaire"); os.makedirs(out, exist_ok=True)
        nom = f"fiche-ce1d-{n:03d}-{d['id'].split('-', 2)[2]}"
        fiche(dict(langue="fr", niveau="CE1D (2e-3e sec.)", bande="CE1D MATHS", numero=f"FICHE {n:02d}", titre=c["titre"], cadres=c["cadres"]), os.path.join(out, nom + ".png"))
        json.dump({"type": "image", "langue": "fr", "page": d["page"], "sujet": f"Fiche CE1D maths n°{n} : {c['titre']}", "reseaux": ["pinterest", "facebook"]},
                  open(os.path.join(out, nom + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("fiches-ce1d-secondaire/" + nom + ".png"); continue
    fr, nl = NIV[a]
    slug = d["id"].split("-", 2)[2]
    for langue in ("fr",):  # secondaire : français seulement (demande du 21/12)
        c = d[langue]
        if langue == "fr":
            dossier = f"fiches-{fr}-secondaire"; nom = f"fiche-{fr}-sec-{n:03d}-{slug}"
            p = dict(langue="fr", niveau=f"{fr} secondaire", bande=f"{fr} SECONDAIRE".upper().replace("RE ", "re ").replace("E S", "e S"), numero=f"FICHE {n:02d}")
            sujet = f"Fiche {fr} secondaire n°{n} : {c['titre']}"
        else:
            dossier = f"werkbladen-{nl}-middelbaar"; nom = f"werkblad-{nl}-mid-{n:03d}-{SLUG_NL.get(slug, slug)}"
            p = dict(langue="nl", niveau=f"{nl} middelbaar", bande=f"{nl.upper()} MIDDELBAAR", numero=f"WERKBLAD {n:02d}")
            sujet = f"Werkblad {nl} middelbaar nr. {n}: {c['titre']}"
        p.update(titre=c["titre"], cadres=c["cadres"])
        out = os.path.join(RACINE, "medias-utilisateur", dossier); os.makedirs(out, exist_ok=True)
        fiche(p, os.path.join(out, nom + ".png"))
        meta = {"type": "image", "langue": langue, "page": d["page"],
                "sujet": sujet, "reseaux": ["pinterest", "facebook"]}
        json.dump(meta, open(os.path.join(out, nom + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(dossier + "/" + nom + ".png")
