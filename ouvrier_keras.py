"""L'ouvrier Keras : un programme qui reste allumé, pour ne pas recharger Keras et JAX à chaque exécution.

Le serveur lui envoie une demande par ligne (JSON) ; il répond par une ligne qui commence par REPONSE.
Entre deux codes, il efface ce que le code précédent a laissé dans Keras (modèles, noms de couches),
pour qu'un exercice ne réussisse jamais grâce au code d'avant."""
import json
import os
import sys
import warnings

os.environ.setdefault("KERAS_BACKEND", "jax")
warnings.filterwarnings("ignore")       # JAX prévient qu'il calcule en 32 bits : rien à faire pour l'élève

_ici = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _ici)                # lancé avec -I : on ajoute seulement ce dossier, comme moteur.py
import moteur                           # noqa: E402
sys.path.remove(_ici)

MARQUE = "REPONSE "
canal = sys.stdout              # les print de l'élève sont capturés par moteur ; ceci reste le vrai canal


def nettoyer():
    """Repart d'un Keras propre, sans le recharger."""
    try:
        import keras
        keras.backend.clear_session()
    except Exception:
        pass


def traiter(demande):
    moteur.MAX = min(int(demande.get("etapes_max") or 600), 6000)
    if demande.get("exercice"):
        return moteur.corriger(demande["code"], demande["exercice"])
    return moteur.propre(moteur.executer(demande["code"]))


if __name__ == "__main__":
    try:
        import keras                    # noqa: F401  chargé une fois pour toutes
        import dessins
        dessins._installer_keras()
        dessins._fait.add("keras")
    except Exception:
        pass                            # Keras absent : le code de l'élève affichera lui-même l'erreur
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
