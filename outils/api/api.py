"""Écrit et vérifie l'étape « Construire une API » (leçons 435 à 439), juste avant le projet « mettre ton modèle en Docker ».

Lance depuis la racine du projet : python outils/api/api.py
Chaque leçon est jouée avec le vrai moteur et le vrai FastAPI ; chaque solution doit passer et chaque code de départ échouer.
Le parcours est renuméroté d'après l'ordre des étapes : le programme peut être relancé.
"""
import json
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
os.chdir(os.path.dirname(os.path.dirname(ICI)))

import lecons_api as A  # noqa: E402
from commun_fn import verifier, ecrire  # noqa: E402

BUT = "Tu sauras écrire une API FastAPI qui reçoit des paramètres, sert ton modèle et se teste avant d'être livrée."
TEXTES = {"lecons/lecon_441.json": [("et les étapes Docker 2 à 4.", "les étapes Docker sur les images et les ports, et l'étape « Construire une API ».")],
          "lecons/parcours.json": [("les Fondements (étape 3 : les tableaux)", "les Fondements (étape « Les tableaux »)")]}


def parcours():
    p = json.load(open("lecons/parcours.json", encoding="utf-8"))
    ids = {l["id"] for l in A.LECONS}
    p = [x for x in p if x["id"] not in ids]
    i441 = next(i for i, x in enumerate(p) if x["id"] == 441)
    neuves = [{"id": l["id"], "module": A.MODULE, "etape": 0, "etape_titre": A.ETAPE_TITRE, "but": BUT, "numero": 0, "titre": l["titre"], "sujet": A.SUJETS[l["id"]]}
              for l in A.LECONS]
    p = p[:i441] + neuves + p[i441:]
    ordre, compte = [], {}
    for x in p:
        if x["module"] != A.MODULE:
            continue
        if x["etape_titre"] not in ordre:
            ordre.append(x["etape_titre"])
        x["etape"] = ordre.index(x["etape_titre"]) + 1
        compte[x["etape"]] = compte.get(x["etape"], 0) + 1
        x["numero"] = compte[x["etape"]]
    json.dump(p, open("lecons/parcours.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    for x in p:
        if x["module"] != A.MODULE:
            continue
        for nom in (f"lecons/lecon_{x['id']:02d}.json", f"lecons/lecon_{x['id']}.json"):
            if os.path.exists(nom):
                l = json.load(open(nom, encoding="utf-8"))
                if l.get("etape") != x["etape"] or l.get("numero") != x["numero"]:
                    l["etape"], l["numero"] = x["etape"], x["numero"]
                    json.dump(l, open(nom, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
                break
    for f, reps in TEXTES.items():
        t = open(f, encoding="utf-8").read()
        for a, b in reps:
            t = t.replace(a, b)
        open(f, "w", encoding="utf-8").write(t)


if __name__ == "__main__":
    pb = verifier(A.LECONS, A.EXOS)
    if pb:
        print("\nÀ CORRIGER :")
        for x in pb:
            print(" ", x)
        sys.exit(1)
    ecrire(A.LECONS, A.EXOS, [])
    parcours()
    sys.path.insert(0, os.path.join(os.path.dirname(ICI), "modules"))
    from modules import reorganiser  # noqa: E402
    reorganiser(False)
    print(f"\n{len(A.LECONS)} leçons écrites, {sum(len(v) for v in A.EXOS.values())} exercices.")
