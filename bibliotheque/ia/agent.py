"""Les outils d'un agent : une fonction Python décrite pour que le modèle sache quand et comment l'appeler."""
import inspect
import os

from .commun import ICI

TYPES = {int: "entier", float: "nombre", str: "texte", bool: "oui/non"}


def outil(fonction):
    """Décorateur : ajoute à la fonction sa description pour le modèle (nom, rôle, paramètres)."""
    sig = inspect.signature(fonction)
    fonction.schema = {
        "nom": fonction.__name__,
        "description": inspect.getdoc(fonction) or "",
        "parametres": {n: TYPES.get(p.annotation, "texte") for n, p in sig.parameters.items()},
    }
    return fonction


def schema_base():
    """Les tables de la base de livraisons et leurs colonnes, à donner au modèle."""
    return ("livraisons(id, client_id, chauffeur_id, jour, distance, poids, prix, retard)\n"
            "chauffeurs(id, nom, agence, embauche)\n"
            "clients(id, nom, ville, secteur)")


_BASE = None


def _connexion():
    import duckdb
    c = duckdb.connect()
    d = os.path.join(ICI, "donnees", "sql")
    for f in sorted(os.listdir(d)):
        if f.endswith(".csv"):
            chemin = os.path.join(d, f).replace("'", "''")
            c.execute(f"CREATE TABLE {f[:-4]} AS SELECT * FROM read_csv('{chemin}', header=true)")
    c.execute("SET enable_external_access = false")
    return c


def _base():
    global _BASE
    if _BASE is None:
        _BASE = _connexion()
    return _BASE


def _propre(v):
    n = type(v).__name__
    return float(v) if n == "Decimal" else str(v) if n in ("date", "datetime", "Timestamp") else v


class BaseLivraisons:
    """Une copie neuve de la base des livraisons, en mémoire. base.executer(requete) exécute N'IMPORTE QUELLE
    requête, même DELETE ou DROP : c'est à toi d'écrire les garde-fous. Rien n'est jamais modifié sur le disque."""

    def __init__(self):
        self._c = _connexion()

    def executer(self, requete):
        try:
            cur = self._c.execute(requete)
            if cur.description is None:
                return {"lignes_modifiees": 0}
            cols = [d[0] for d in cur.description]
            lignes = cur.fetchmany(200)
        except Exception as e:
            return {"erreur": str(e).split("\n")[0][:200]}
        if cols == ["Count"]:
            return {"lignes_modifiees": int(lignes[0][0])}
        return [{c: _propre(v) for c, v in zip(cols, l)} for l in lignes]

    def compter(self, table="livraisons"):
        return int(self._c.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0])

    def __repr__(self):
        return f"BaseLivraisons ({self.compter()} livraisons)"


@outil
def executer_sql(requete: str):
    """Exécute une requête SQL en lecture seule sur la base des livraisons, et renvoie les lignes du résultat."""
    if not requete.strip().lower().startswith(("select", "with")):
        return {"erreur": "Refusé : cet outil accepte seulement des requêtes SELECT, en lecture seule."}
    try:
        cur = _base().execute(requete)
        cols = [d[0] for d in cur.description]
        lignes = cur.fetchmany(20)
    except Exception as e:
        return {"erreur": str(e).split("\n")[0][:200]}
    return [{c: _propre(v) for c, v in zip(cols, l)} for l in lignes]
