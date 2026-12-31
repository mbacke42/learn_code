"""Outils pour écrire les leçons « Écrire ses fonctions ».

On reprend ceux du module d'IA (explications, questions, vérification par le vrai moteur), et on ajoute :
- T : des appels de fonction dont la réponse attendue est calculée avec la solution (avec, au besoin,
  du code avant l'appel, une erreur attendue, ou une variable à regarder après) ;
- methode : le gabarit des 4 étapes, que l'élève complète au-dessus de sa fonction ;
- trous : le code de la leçon avec des trous, pour la partie Compléter.
"""
import io
import json
import pathlib
import sys

ICI = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ICI))
sys.path.insert(0, str(ICI / "outils" / "ia"))
import moteur  # noqa: E402
from commun import E, D, exo, valeurs, verifier, ecrire  # noqa: E402,F401

MODULE = "Fondements Python pour la data"


def _json(v):
    return json.loads(json.dumps(moteur.simple(v), ensure_ascii=False))


def T(solution, *tests):
    """Les appels vérifiés. Un test est un texte (l'appel) ou un dict : appel, avant, puis, leve, aide."""
    out = []
    for t in tests:
        c = {"appel": t} if isinstance(t, str) else dict(t)
        esp = moteur.neuf(solution)
        vieux, sys.stdout = sys.stdout, io.StringIO()
        try:
            if c.get("avant"):
                exec(c["avant"], esp)
            if c.get("leve"):
                try:
                    eval(c["appel"], esp)
                except Exception as e:
                    assert type(e).__name__ == c["leve"], (c, e)
                else:
                    raise AssertionError(("la solution ne lève pas", c))
            else:
                c.setdefault("attendu", _json(eval(c["appel"], esp)))
                if "puis" in c:
                    c.setdefault("puis_attendu", _json(eval(c["puis"], esp)))
        finally:
            sys.stdout = vieux
        if c.get("avant") or "puis" in c or c.get("leve"):
            c["neuf"] = True
        out.append(c)
    return out


def ex(solution, bravo, tests=(), noms=(), affiche=(), requis=(), interdits=(), exemples=None, autres=(), erreurs=(), fichiers=()):
    """Un exercice : des appels (tests), des variables attendues (noms, valeurs prises dans la solution), etc."""
    e = {"entrees": {}, "attendus": valeurs(solution, noms) if noms else {}, "autres": list(autres), "affiche": list(affiche),
         "erreurs": list(erreurs), "bravo": bravo}
    if tests:
        e["appels"] = T(solution, *tests)
    if requis:
        e["requis"] = [list(r) for r in requis]
    if interdits:
        e["interdits"] = [list(r) for r in interdits]
    if exemples:
        e["exemples_eleve"] = {"fonction": exemples[0], "mini": exemples[1] if len(exemples) > 1 else 2}
    if fichiers:
        e["fichiers"] = list(fichiers)
    return e


def autre_fichier(solution, noms, avant="donnees/commandes.csv", apres="donnees/commandes_b.csv"):
    """Le même programme sur un autre fichier : repère un résultat écrit à la main."""
    return {"entrees": {}, "fichiers": {avant: apres}, "attendus": valeurs(solution.replace(avant, apres), noms)}


def methode(recoit="", renvoie="", exemples=(), etapes="", sig=None, corps="    pass"):
    """Le gabarit des 4 étapes. Les exemples vides restent à écrire par l'élève."""
    lignes = [f"# 1. Elle reçoit : {recoit}".rstrip(), f"# 2. Elle renvoie : {renvoie}".rstrip(),
              "# 3. Mes exemples (un par ligne, ils serviront de tests) :"]
    lignes += [f"#    {x}".rstrip() for x in exemples] or ["#    "]
    lignes += [f"# 4. Les étapes en français : {etapes}".rstrip()]
    if sig:
        lignes += [sig, corps]
    return "\n".join(lignes) + "\n"


def trous(code, places):
    """places = [(numéro de ligne, mot), …] : le premier mot trouvé sur cette ligne devient ___."""
    lignes = code.split("\n")
    out = []
    for n, mot in places:
        l = lignes[n - 1]
        assert mot in l, (n, mot, l)
        lignes[n - 1] = l.replace(mot, "___", 1)
        out.append(mot)
    return "\n".join(lignes), out


def C(code, places, consigne, indices, bravo):
    """La partie Compléter."""
    t, mots = trous(code, places)
    return {"consigne": consigne, "code": t, "trous": [{"ok": [m], "indice": i} for m, i in zip(mots, indices)], "bravo": bravo}


def R(consigne, code, exercice, solution):
    """Une partie Réparer."""
    return {"consigne": consigne, "code": code, "exercice": {**exercice, "solution_reparee": solution}}


def X(n, niveau, titre, consigne, indice, code, solution, pourquoi, exercice):
    return exo(titre, consigne, indice, solution, pourquoi, exercice, n, niveau, code)
