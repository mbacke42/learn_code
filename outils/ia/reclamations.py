"""Écrit donnees/ia/reclamations.csv : 200 réclamations de clients d'un transporteur, avec leur catégorie.
Elles servent de fil rouge au module Ingénierie d'IA (vecteur d'une phrase, classement, RAG, évaluation).
Les textes sont fabriqués à partir de modèles, toujours les mêmes (graine fixe) : lancer python3 outils/ia/reclamations.py"""
import csv
import pathlib
import random

ICI = pathlib.Path(__file__).resolve().parents[2]

MODELES = {
    "retard": [
        "Mon {colis} devait arriver ce matin et le {camion} n'est toujours pas passé.",
        "Livraison prévue à 9 h, il est midi : quel retard !",
        "Le {chauffeur} a appelé : {bouchon} sur l'A4, la livraison aura du retard.",
        "Trois heures d'attente pour une livraison promise avant 10 h.",
        "Encore un retard sur la tournée de Reims, c'est la deuxième fois cette semaine.",
        "Le suivi indique « en cours de livraison » depuis hier, aucune nouvelle du {colis}.",
        "Votre {chauffeur} est arrivé avec quatre heures de retard, mon magasin était fermé.",
        "Le {camion} est resté bloqué dans un {bouchon}, mon {colis} arrive demain : inacceptable.",
    ],
    "colis_abime": [
        "Le {colis} est arrivé {abime}, impossible de vendre la marchandise.",
        "Le {carton} était {abime} à la livraison, j'ai fait des réserves sur le bon.",
        "Deux {colis} sur cinq sont arrivés {abime}, le reste est intact.",
        "La palette est arrivée renversée, un {carton} complètement {abime}.",
        "Votre {chauffeur} a livré un {colis} {abime}, je refuse la livraison.",
        "Le {carton} a été {abime} pendant le transport, il faut le reprendre.",
        "J'ai reçu mon {colis} {abime} et mouillé, que dois-je faire ?",
        "Un {carton} {abime} à l'arrivée au dépôt de Tagnon, photos en pièce jointe.",
    ],
    "froid": [
        "Les produits {surgeles} sont arrivés décongelés, la chaîne du {froid} a été rompue.",
        "Le {frigo} du {camion} était en panne, la température est montée à 12 °C.",
        "La température de la livraison surgelée n'était pas respectée à l'arrivée.",
        "Le relevé de température montre une rupture du {froid} pendant deux heures.",
        "Mes yaourts ont voyagé hors {frigo}, la température était trop haute.",
        "Livraison de produits {surgeles} laissée sur le quai pendant une heure, au soleil.",
        "Le groupe {frigo} de la remorque s'est arrêté, toute la marchandise surgelée est perdue.",
        "À la réception, la sonde indiquait une température de 8 °C pour du {surgele}.",
    ],
    "facture": [
        "La {facture} de janvier compte deux fois la même livraison.",
        "Le prix facturé ne correspond pas au devis, je demande un remboursement.",
        "J'attends toujours le remboursement promis pour le {colis} perdu.",
        "Erreur sur la {facture} : on m'applique le tarif express alors que j'ai payé le standard.",
        "Pourquoi le prix de la tournée a-t-il augmenté de 15 % sans prévenir ?",
        "Je conteste la {facture} n° 4521, la livraison n'a jamais eu lieu.",
        "Le remboursement du transport annulé n'apparaît pas sur mon compte.",
        "La {facture} indique un supplément carburant que le contrat ne prévoit pas.",
    ],
    "dangereux": [
        "Un {colis} {inflammable} a été livré sans étiquette de danger.",
        "Le {chauffeur} n'avait pas la formation pour transporter des produits {inflammables}.",
        "Des bidons {inflammables} ont été chargés à côté de produits alimentaires.",
        "Le {camion} transportait des produits {explosifs} sans les panneaux orange.",
        "Fuite d'un produit {inflammable} dans la remorque, le {chauffeur} a dû s'arrêter.",
        "Le bon de livraison ne mentionne pas que le {colis} contient un produit explosif.",
        "Aérosols {inflammables} livrés en plein soleil sur le quai, c'est dangereux.",
        "Votre dépôt a stocké nos produits {explosifs} avec des produits ordinaires.",
    ],
}
SYNONYMES = {
    "colis": ["colis", "paquet"], "carton": ["carton", "colis"], "camion": ["camion", "chauffeur"],
    "chauffeur": ["chauffeur", "livreur"], "bouchon": ["bouchon", "embouteillage"],
    "abime": ["abîmé", "cassé", "écrasé"], "surgele": ["surgelé"], "surgeles": ["surgelés", "frais"],
    "froid": ["froid"], "frigo": ["frigo", "réfrigérateur"], "facture": ["facture"],
    "inflammable": ["inflammable"], "inflammables": ["inflammables"], "explosifs": ["explosifs"],
}
DEBUTS = ["", "", "Bonjour, ", "Bonjour, ", "Madame, Monsieur, ", "Bonsoir, "]
FINS = ["", "", " Merci de me rappeler.", " Cordialement.", " C'est urgent.", " Merci de faire le nécessaire.", " Je suis très déçu."]


def fabriquer(n_par_categorie=40, graine=7):
    rng = random.Random(graine)
    lignes = []
    for cat, modeles in MODELES.items():
        vus = set()
        while len([l for l in lignes if l["categorie"] == cat]) < n_par_categorie:
            m = rng.choice(modeles)
            t = m.format(**{k: rng.choice(v) for k, v in SYNONYMES.items()})
            d = rng.choice(DEBUTS)
            t = d + (t[0].lower() + t[1:] if d else t) + rng.choice(FINS)
            if t in vus:
                continue
            vus.add(t)
            lignes.append({"texte": t, "categorie": cat})
    rng.shuffle(lignes)
    for i, l in enumerate(lignes, 1):
        l["id"] = i
    return lignes


if __name__ == "__main__":
    lignes = fabriquer()
    with open(ICI / "donnees" / "ia" / "reclamations.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ["id", "texte", "categorie"])
        w.writeheader()
        w.writerows(lignes)
    print(len(lignes), "réclamations écrites")
