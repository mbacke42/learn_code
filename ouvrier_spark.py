"""L'ouvrier Spark : un programme qui reste allumé, pour que Java ne redémarre pas à chaque exécution.

Le serveur lui envoie une demande par ligne (JSON) ; il répond par une ligne qui commence par REPONSE.
Entre deux codes, il efface ce que le code précédent a laissé dans Spark (vues SQL, mémoire cache),
pour qu'un exercice ne réussisse jamais grâce au code d'avant."""
import json
import os
import sys

_ici = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _ici)                # lancé avec -I : on ajoute seulement ce dossier, comme moteur.py
import moteur                           # noqa: E402
import moteur_spark                     # noqa: E402
import moteur_sql                       # noqa: E402
sys.path.remove(_ici)

MARQUE = "REPONSE "
canal = sys.stdout              # les print de l'élève sont capturés par moteur ; ceci reste le vrai canal


def nettoyer():
    """Repart d'un Spark propre, sans redémarrer Java."""
    for d in (moteur_spark._vus, moteur_spark._parts, moteur_spark._fenetres):
        d.clear()
    moteur_spark._remplis.clear()
    try:
        from pyspark.sql import SparkSession
        s = SparkSession.getActiveSession()
        if s is not None:
            for t in s.catalog.listTables():
                if t.isTemporary:
                    s.catalog.dropTempView(t.name)
            s.catalog.clearCache()
    except Exception:
        pass                    # Spark arrêté par le code d'avant : il redémarrera tout seul


def traiter(demande):
    if (demande.get("exercice") or {}).get("sql"):
        return moteur_sql.corriger(demande["code"], demande["exercice"])
    if not demande.get("exercice") and moteur_sql.est_sql(demande["code"]):
        return moteur_sql.executer(demande["code"])[0]
    if demande.get("exercice"):
        return moteur.corriger(demande["code"], demande["exercice"])
    return moteur.propre(moteur.executer(demande["code"]))


if __name__ == "__main__":
    moteur_spark.preparer()
    dossier = os.getcwd()
    for ligne in sys.stdin:
        if not ligne.strip():
            continue
        os.chdir(dossier)
        nettoyer()
        try:
            r = traiter(json.loads(ligne))
        except Exception as e:                       # ne doit pas arriver : moteur rattrape les erreurs de l'élève
            r = {"steps": [], "lignes": {}, "trop": False, "sortie": "",
                 "erreur": {"type": type(e).__name__, "ligne": None, "fr": "Le programme s'est arrêté.", "msg": str(e)[:300]}}
        canal.write(MARQUE + json.dumps(r) + "\n")
        canal.flush()
