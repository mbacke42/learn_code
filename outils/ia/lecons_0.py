"""Étapes 1 et 2 du module Ingénierie d'IA, refaites pour que l'élève code lui-même chaque mécanisme :
les paires d'un tokeniseur BPE, la similarité cosinus, le vecteur d'une phrase, l'attention, la softmax
avec température, et la boucle qui écrit une phrase token après token. La bibliothèque ia ne fournit
que ce qu'on ne peut pas recoder ici (le tokeniseur entraîné, les vecteurs de démonstration, le petit
modèle de mots). Chaque leçon a 2 ou 3 codes à réparer et 6 exercices, du facile au difficile."""
from commun import MODULE, A, D, E, F, att, autre, calc, exo, valeurs

L, EXOS, PARCOURS = [], {}, []
ETAPES = {
    1: ("Comment un LLM lit le texte", "Objectif : comprendre ce que reçoit vraiment un modèle : des tokens, puis des vecteurs, et chercher par le sens."),
    2: ("L'attention et la génération", "On codera l'attention d'un Transformer et la boucle qui écrit une phrase, token après token."),
}


def lecon(id, etape, numero, titre, sujet, conseil, **k):
    L.append({"id": id, "module": MODULE, "etape": etape, "numero": numero, "titre": titre, **k})
    PARCOURS.append({"id": id, "module": MODULE, "etape": etape, "etape_titre": ETAPES[etape][0], "but": ETAPES[etape][1],
                     "numero": numero, "titre": titre, "sujet": sujet, "conseil": conseil})


# ====================================================================== 601 · les tokens
C601 = '''import ia
from collections import Counter
mots = ["colis", "colis", "colis", "client", "client", "camion"]
paires = Counter()
for mot in mots:
    for a, b in zip(mot, mot[1:]):
        paires[a + b] += 1
meilleure, nb = paires.most_common(1)[0]
print(paires.most_common(3))
print("première fusion :", meilleure, nb, "fois")
tok = ia.Tokeniseur()
morceaux = tok.decouper("Le colis surgelé est arrivé en retard.")
print(morceaux)
print(len(morceaux), "tokens pour 7 mots")'''

S601_COUT = '''import ia
tok = ia.Tokeniseur()
jetons_question = len(tok.decouper("Où est mon colis ?"))
jetons_reponse = len(tok.decouper("Votre colis arrivera demain avant midi."))
cout = jetons_question * 0.003 / 1000 + jetons_reponse * 0.015 / 1000
print(jetons_question, jetons_reponse, cout)'''
S601_RATIO = '''import ia
tok = ia.Tokeniseur()
texte = ia.lire_procedures()["dangereux"]
ratio = len(tok.decouper(texte)) / len(texte.split())
print(ratio)'''
S601_FREQ = '''from collections import Counter
freq = {"colis": 3, "client": 2, "camion": 1}
paires = Counter()
for mot, n in freq.items():
    for a, b in zip(mot, mot[1:]):
        paires[a + b] += n
meilleure, nb = paires.most_common(1)[0]
print(meilleure, nb)'''
S601_COUPE = '''import ia
tok = ia.Tokeniseur()
mots = ["livraison", "surgelé", "remboursement", "inflammable", "camion"]
plus_coupe = max(mots, key=lambda m: len(tok.decouper(m)))
print(plus_coupe)'''
S601_FUSION = '''def fusionner(morceaux, paire):
    sortie, i = [], 0
    while i < len(morceaux):
        if i + 1 < len(morceaux) and (morceaux[i], morceaux[i + 1]) == paire:
            sortie.append(morceaux[i] + morceaux[i + 1])
            i += 2
        else:
            sortie.append(morceaux[i])
            i += 1
    return sortie'''
D601_TROIS = '''from collections import Counter
mots = ["colis", "colis", "colis", "client", "client", "camion"]
morceaux = [list(m) for m in mots]
''' + S601_FUSION + '''
regles = []
'''
S601_TROIS = D601_TROIS + '''for _ in range(3):
    paires = Counter()
    for m in morceaux:
        for a, b in zip(m, m[1:]):
            paires[(a, b)] += 1
    meilleure = paires.most_common(1)[0][0]
    regles.append(meilleure[0] + meilleure[1])
    morceaux = [fusionner(m, meilleure) for m in morceaux]
print(regles)
print(morceaux[0], morceaux[3])'''
S601_ECRIRE = '''from collections import Counter
def compter_paires(mots):
    paires = Counter()
    for mot in mots:
        for a, b in zip(mot, mot[1:]):
            paires[a + b] += 1
    return dict(paires)
print(compter_paires(["colis", "client"]))'''

lecon(601, 1, 1, "Comment un tokeniseur découpe-t-il le texte ?", "Tokens, BPE, coût d'un appel", "les Fondements (boucles, dictionnaires)",
      intro="Un LLM ne lit ni lettres ni mots : il lit des tokens. Pour les fabriquer, l'algorithme BPE part des lettres et fusionne, encore et encore, la paire de voisins la plus fréquente dans les textes. "
            "On va coder soi-même ce comptage de paires, puis regarder le résultat de 600 fusions sur une vraie phrase. Les tokens comptent : c'est ainsi qu'on paie un modèle.",
      deja="Les boucles for, zip, les dictionnaires et len.",
      nouveau="Le comptage des paires voisines (le cœur de BPE), Counter, most_common, et le nombre de tokens d'un texte.",
      code=C601,
      explications={
          "1": E("Charger la petite bibliothèque d'IA de l'appli : ici, pour son tokeniseur déjà entraîné.", [["import ia", "tokeniseur, vecteurs, modèle simulé…"]], "ia.Tokeniseur n'existe pas."),
          "2": E("Counter est un dictionnaire qui compte : une clé absente vaut 0, donc on peut ajouter 1 sans vérifier.", [["Counter()", "un dictionnaire de comptes, qui commence à 0"]], "il faudrait tester à la main si chaque paire existe déjà."),
          "3": E("Un tout petit « corpus » : les textes sur lesquels le tokeniseur apprend. « colis » revient trois fois.", [], "il n'y a rien à compter."),
          "4": E("Le compteur des paires de lettres voisines, vide au départ.", [], "on ne peut pas compter."),
          "5": E("Parcourt chaque mot du corpus.", [["for mot in mots:", "un tour par mot, doublons compris"]], "on ne regarderait aucun mot."),
          "6": E("zip(mot, mot[1:]) associe chaque lettre à la suivante : c-o, o-l, l-i, i-s.", [["mot[1:]", "le mot sans sa première lettre"], ["zip(…, …)", "avance dans les deux en même temps"]], "on ne verrait pas les paires de voisins."),
          "7": E("Ajouter 1 au compte de la paire. a + b colle les deux lettres : « l » + « i » donne « li ».", [["+= 1", "ajoute 1 au compte"]], "rien ne serait compté."),
          "8": E("La paire la plus fréquente, et son nombre : « li », 5 fois (3 dans colis, 2 dans client). C'est elle que BPE fusionne en premier.", [["most_common(1)", "la liste du 1er plus fréquent : [(paire, nombre)]"], ["[0]", "le premier élément de cette liste"], ["meilleure, nb =", "range la paire et le nombre dans deux variables"]], "on ne saurait pas quoi fusionner."),
          "9": E("Les 3 paires les plus fréquentes.", [], "on ne voit pas le classement."),
          "10": E("Afficher la première fusion. Un vrai tokeniseur recommence : il remplace l, i par li partout, recompte, refusionne… des milliers de fois.", [], "on ne voit pas le résultat."),
          "11": E("Le tokeniseur de l'appli : 600 fusions apprises sur les textes de l'entreprise.", [["ia.Tokeniseur()", "un vrai BPE, en petit"]], "on ne peut pas découper la phrase."),
          "12": E("Découper une vraie phrase. « ▁ » marque un début de mot. « colis » et « retard », fréquents, tiennent en un token ; « surgelé », plus rare, est coupé en morceaux.", [["tok.decouper(…)", "la liste des tokens"]], "on ne voit pas comment le modèle lit la phrase."),
          "13": E("Afficher les tokens.", [], "on ne voit pas le découpage."),
          "14": E("14 tokens pour 7 mots : la ponctuation et les mots rares en ajoutent. On paie au token, pas au mot.", [], "on ne voit pas la différence."),
      },
      deviner=[
          D("Le corpus contient 3 fois « colis » et 2 fois « client ».", "meilleure, nb = paires.most_common(1)[0]", "Quelle paire sera fusionnée en premier ?",
            [("« co », la première paire de colis", "Non : « co » n'apparaît que 3 fois. BPE choisit la paire la plus fréquente dans tout le corpus."),
             ("« li », présente dans les deux mots", "Oui : 3 fois dans colis et 2 fois dans client, 5 fois en tout."),
             ("« ca », la première du dernier mot", "Non : une seule fois.")], 1),
          D("« surgelé » est rare dans les textes de l'entreprise.", 'tok.decouper("surgelé")', "Combien de tokens donne-t-il ?",
            [("Un seul : c'est un mot", "Non : seuls les mots fréquents finissent en un token, car leurs paires ont été fusionnées très tôt."),
             ("Plusieurs morceaux : ▁sur, g, el, é", "Oui : le tokeniseur assemble un mot rare avec des morceaux plus petits qu'il connaît."),
             ("Aucun : le modèle ignore ce mot", "Non : au pire, on découpe lettre par lettre. Un tokeniseur ne bloque jamais.")], 1),
          D("Un modèle facture 0,003 € pour 1 000 tokens.", "len(morceaux)", "Pourquoi compter en tokens plutôt qu'en mots ?",
            [("Parce que le prix, la vitesse et la taille maximale d'une demande se comptent en tokens", "Oui : la fenêtre de contexte, la facture et le temps de réponse dépendent du nombre de tokens."),
             ("Parce qu'un token est toujours un mot", "Non : ici, 14 tokens pour 7 mots."),
             ("Pour rien : seuls les mots comptent", "Non : le modèle ne voit jamais de mots, seulement des numéros de tokens.")], 0),
      ],
      completer={"consigne": "Remplir ce qui manque pour associer chaque lettre à sa voisine, puis trouver la paire la plus fréquente.",
                 "code": C601.replace("zip(mot, mot[1:])", "zip(mot, mot[___:])").replace("paires.most_common(1)[0]", "paires.___(1)[0]"),
                 "trous": [{"ok": ["1"], "indice": "Premier trou : le mot décalé d'une lettre commence à la position…"},
                           {"ok": ["most_common"], "indice": "Deuxième trou : la méthode de Counter qui donne les plus fréquents."}],
                 "bravo": "C'est juste : c'est exactement le premier pas de l'entraînement d'un tokeniseur BPE."},
      reparer=[
          {"consigne": "Ce code ne plante pas, mais il annonce la mauvaise fusion, avec 1 seule fois. Regarder la ligne qui compte.",
           "code": C601.replace("paires[a + b] += 1", "paires[a + b] = 1"),
           "exercice": att({"meilleure": "li", "nb": 5}, "Réparé : = 1 remettait le compte à 1 à chaque fois ; += 1 l'augmente.", affiche=["meilleure"])},
          {"consigne": "Ce code ne plante pas, mais ses « paires » sont des lettres doublées : cc, oo, ll… Trouve l'oubli.",
           "code": C601.replace("zip(mot, mot[1:])", "zip(mot, mot)"),
           "exercice": att({"meilleure": "li", "nb": 5}, "Réparé : sans [1:], chaque lettre était associée à elle-même au lieu de sa voisine.", affiche=["meilleure"])},
          {"consigne": "Ce code plante au moment de découper la phrase. Lire l'erreur.",
           "code": C601.replace("tok = ia.Tokeniseur()", "tok = ia.Tokeniseur"),
           "exercice": A(C601, ["morceaux"], "Réparé : sans parenthèses, tok était la recette du tokeniseur, pas un tokeniseur prêt à servir.")},
      ],
      ecrire={"consigne": "Écrire une fonction compter_paires(mots) qui reçoit une liste de mots et renvoie un dictionnaire : pour chaque paire de lettres voisines (comme « li »), le nombre de fois qu'elle apparaît dans tous les mots.",
              "indices": ["Reprendre les lignes 4 à 7 de la leçon, dans une fonction.", "Le paramètre s'appelle mots : n'utilise pas la liste de la leçon.", "Terminer par return dict(paires)."],
              "solution": S601_ECRIRE,
              "exercice": F(S601_ECRIRE, ['compter_paires(["ab", "ab", "bc"])', 'compter_paires(["colis"])', 'compter_paires(["camion", "client"])'],
                            "C'est juste : la fonction est le premier pas de l'entraînement d'un tokeniseur.")},
      )
EXOS[601] = [
    exo("Combien coûte une question ?", "Un client demande « Où est mon colis ? » et le modèle répond « Votre colis arrivera demain avant midi. ». Compter les tokens de la question dans jetons_question, ceux de la réponse dans jetons_reponse, puis calculer cout : 0,003 € pour 1 000 tokens en entrée (la question) et 0,015 € pour 1 000 tokens en sortie (la réponse). Afficher les trois.",
        "cout = jetons_question * 0.003 / 1000 + jetons_reponse * 0.015 / 1000", S601_COUT,
        "La réponse coûte plus que la question : elle est plus longue, et la sortie coûte 5 fois plus cher. C'est vrai chez tous les fournisseurs.",
        calc(S601_COUT, ["jetons_question", "jetons_reponse", "cout"],
             {"jetons_question": "Découper exactement « Où est mon colis ? », avec le point d'interrogation.", "jetons_reponse": "Découper exactement la réponse, avec son point final.", "cout": "La sortie coûte 0.015 pour 1 000 tokens."},
             "C'est juste.", contient=[["Tokeniseur", "Compter avec le tokeniseur : tok = ia.Tokeniseur()."]]), 1, "Facile"),
    exo("Tokens par mot", "Pour la procédure « dangereux » (texte = ia.lire_procedures()[\"dangereux\"]), calculer ratio : le nombre de tokens divisé par le nombre de mots. L'afficher.",
        "len(tok.decouper(texte)) / len(texte.split())", S601_RATIO,
        "Ce rapport sert à estimer un coût avant d'appeler le modèle. Sur ce texte technique, il dépasse 2 tokens par mot.",
        calc(S601_RATIO, ["ratio"], {"ratio": "Diviser le nombre de tokens par le nombre de mots du même texte."}, "C'est juste.", marge=1e-3), 2, "Facile"),
    exo("Tenir compte des fréquences", "Les vrais corpus donnent chaque mot avec son nombre d'apparitions. Avec freq = {\"colis\": 3, \"client\": 2, \"camion\": 1}, compte les paires en ajoutant à chaque fois le nombre d'apparitions du mot (et non 1). Ranger la paire la plus fréquente dans meilleure et son compte dans nb, puis les afficher.",
        "for mot, n in freq.items(): … paires[a + b] += n", S601_FREQ,
        "Compter avec les fréquences évite de répéter les mots : c'est ainsi qu'on traite des milliards de mots.",
        att(valeurs(S601_FREQ, ["meilleure", "nb"]), "C'est juste.", affiche=["meilleure"], entrees={"freq": {"colis": 3, "client": 2, "camion": 1}},
            autres=[autre(S601_FREQ, {"freq": {"camion": 5, "colis": 1, "client": 1}}, ["meilleure", "nb"])]), 3, "Moyen",
        code='from collections import Counter\nfreq = {"colis": 3, "client": 2, "camion": 1}\n'),
    exo("Le mot le plus découpé", "Parmi mots = [\"livraison\", \"surgelé\", \"remboursement\", \"inflammable\", \"camion\"], trouve celui qui donne le plus de tokens avec le tokeniseur de l'appli. Le ranger dans plus_coupe et l'afficher.",
        "max(mots, key=lambda m: len(tok.decouper(m))), ou une boucle qui garde le meilleur.", S601_COUPE,
        "Les mots rares coûtent plus cher et sont plus difficiles pour le modèle : il doit les reconstituer à partir de morceaux.",
        att(valeurs(S601_COUPE, ["plus_coupe"]), "C'est juste.", affiche=["plus_coupe"], entrees={"mots": ["livraison", "surgelé", "remboursement", "inflammable", "camion"]},
            autres=[autre(S601_COUPE, {"mots": ["colis", "réfrigérateur", "retard"]}, ["plus_coupe"])]), 4, "Moyen",
        code='import ia\ntok = ia.Tokeniseur()\nmots = ["livraison", "surgelé", "remboursement", "inflammable", "camion"]\n'),
    exo("Écrire la fusion", "Écrire fusionner(morceaux, paire) : morceaux est une liste de morceaux de mot (comme [\"c\", \"o\", \"l\", \"i\", \"s\"]) et paire un couple (comme (\"l\", \"i\")). La fonction renvoie la liste où chaque paire de voisins égale à paire est collée en un seul morceau : [\"c\", \"o\", \"li\", \"s\"].",
        "Avancer avec un indice i dans une boucle while. Si morceaux[i] et morceaux[i + 1] forment la paire, ajoute les deux collés et avance de 2 ; sinon, ajoute morceaux[i] et avance de 1.",
        S601_FUSION + '\nprint(fusionner(["c", "o", "l", "i", "s"], ("l", "i")))',
        "C'est l'autre moitié de BPE : compter, fusionner, recommencer. Attention au dernier morceau, qui n'a pas de voisin.",
        F(S601_FUSION, ['fusionner(["c", "o", "l", "i", "s"], ("l", "i"))', 'fusionner(["a", "a", "a"], ("a", "a"))', 'fusionner(["x"], ("x", "y"))', 'fusionner(["▁", "c", "l", "i", "e", "n", "t"], ("c", "l"))'],
          "C'est juste, y compris pour « aaa » (on colle les deux premiers, le dernier reste seul)."), 5, "Difficile"),
    exo("Trois fusions de suite", "Le code de départ donne le corpus, ses morceaux (une liste de lettres par mot) et fusionner. Répéter 3 fois : compter les paires voisines dans les morceaux, prendre la plus fréquente (avec most_common), ajoute à regles les deux morceaux collés, et la fusionner dans tous les mots. Afficher regles.",
        "Dans la boucle, compter les paires (a, b) des listes de morceaux, pas des mots d'origine : les morceaux grandissent à chaque tour.",
        S601_TROIS,
        "On vient d'entraîner un vrai tokeniseur BPE, en petit. Celui de l'appli fait la même chose 600 fois ; ceux des vrais modèles, environ 100 000 fois.",
        A(S601_TROIS, ["regles", "morceaux"], "C'est juste : après trois fusions, « colis » n'est plus qu'un morceau ou presque."), 6, "Difficile", code=D601_TROIS),
]

# ====================================================================== 602 · les embeddings et la similarité cosinus
C602 = '''import ia
import numpy as np
colis = ia.vecteur("colis")
paquet = ia.vecteur("paquet")
facture = ia.vecteur("facture")
def cosinus(u, v):
    return u @ v / (np.linalg.norm(u) * np.linalg.norm(v))
print(ia.DIMENSIONS)
print(colis)
print(round(cosinus(colis, paquet), 3), round(cosinus(colis, facture), 3))
scores = {m: cosinus(colis, ia.vecteur(m)) for m in ia.mots_connus()}
voisins = sorted(scores, key=scores.get, reverse=True)
print(voisins[:4])'''

S602_SIM = '''import ia
import numpy as np
def cosinus(u, v):
    return u @ v / (np.linalg.norm(u) * np.linalg.norm(v))
sim_abime = cosinus(ia.vecteur("cassé"), ia.vecteur("abîmé"))
sim_camion = cosinus(ia.vecteur("cassé"), ia.vecteur("camion"))
print(sim_abime, sim_camion)'''
S602_DIM = '''import ia
mot = "surgelé"
v = ia.vecteur(mot)
dimension = ia.DIMENSIONS[v.argmax()]
print(dimension)'''
S602_NORME = '''import ia
import numpy as np
v = ia.vecteur("camion")
norme = np.sqrt((v ** 2).sum())
print(norme)'''
S602_DOUBLE = '''import ia
import numpy as np
def cosinus(u, v):
    return u @ v / (np.linalg.norm(u) * np.linalg.norm(v))
colis = ia.vecteur("colis")
double = 2 * colis
cos_double = cosinus(colis, double)
dist_double = np.linalg.norm(colis - double)
print(cos_double, dist_double)'''
S602_ECRIRE = '''import ia
import numpy as np
def cosinus(u, v):
    return u @ v / (np.linalg.norm(u) * np.linalg.norm(v))
def plus_proche(mot, candidats):
    v = ia.vecteur(mot)
    return max(candidats, key=lambda c: cosinus(v, ia.vecteur(c)))
print(plus_proche("cassé", ["camion", "abîmé", "facture"]))'''
S602_VOISINS = '''import ia
import numpy as np
def cosinus(u, v):
    return u @ v / (np.linalg.norm(u) * np.linalg.norm(v))
def voisins(mot, k):
    v = ia.vecteur(mot)
    autres = [m for m in ia.mots_connus() if m != mot]
    return sorted(autres, key=lambda m: cosinus(v, ia.vecteur(m)), reverse=True)[:k]
print(voisins("camion", 3))'''
S602_MATRICE = '''import ia
import numpy as np
noms = ia.mots_connus()
M = np.array([ia.vecteur(m) for m in noms])
N = M / np.linalg.norm(M, axis=1, keepdims=True)
S = N @ N.T
np.fill_diagonal(S, -1)
i, j = np.unravel_index(S.argmax(), S.shape)
paire = sorted([noms[i], noms[j]])
print(paire, S[i, j])'''

lecon(602, 1, 2, "Comment mesurer que deux mots ont le même sens ?", "Embeddings, similarité cosinus, plus proches voisins", "les bases de NumPy (Fondements)",
      intro="Après les tokens, le modèle remplace chaque morceau par un vecteur : l'embedding. Des mots de sens proche ont des vecteurs qui pointent dans la même direction. "
            "On va coder la similarité cosinus, qui mesure cet angle, puis classer tous les mots du plus proche au plus lointain. C'est exactement ce que fait la recherche d'un RAG.",
      deja="Les tableaux NumPy, @, les fonctions et les dictionnaires.",
      nouveau="L'embedding, la similarité cosinus, et la recherche des plus proches voisins.",
      code=C602,
      explications={
          "1": E("Charger la bibliothèque d'IA de l'appli : ici, pour ses vecteurs de démonstration.", [], "ia.vecteur n'existe pas."),
          "2": E("Charger NumPy pour calculer sur les vecteurs.", [], "np.linalg.norm n'existe pas."),
          "3": E("Le vecteur de « colis » : 8 nombres, un par dimension de sens. Dans un vrai modèle, il y en a des centaines, sans nom, appris pendant l'entraînement.", [["ia.vecteur(…)", "un embedding de démonstration, sur 8 dimensions nommées"]], "on n'a rien à comparer."),
          "4": E("Le vecteur de « paquet », un mot de sens très proche.", [], "on n'a pas de mot proche."),
          "5": E("Le vecteur de « facture », un mot d'un autre domaine.", [], "on n'a pas de mot éloigné."),
          "6": E("La similarité cosinus : le produit scalaire, divisé par la longueur des deux vecteurs.", [["def cosinus(u, v):", "une fonction qui reçoit deux vecteurs"]], "on ne peut pas mesurer la ressemblance."),
          "7": E("Le résultat va de −1 à 1. 1 : même direction, même sens. 0 : aucun rapport.", [["u @ v", "le produit scalaire : la somme des produits case par case"], ["np.linalg.norm(u)", "la longueur du vecteur"]], "la fonction ne renvoie rien."),
          "8": E("Le nom des 8 dimensions.", [], "on ne sait pas ce que veut dire chaque nombre."),
          "9": E("Le vecteur de « colis » : fort sur la dimension colis, un peu sur transport et client.", [], "on ne voit pas à quoi ressemble un embedding."),
          "10": E("0,995 entre colis et paquet, 0,199 entre colis et facture.", [["round(…, 3)", "arrondit à 3 chiffres"]], "on ne voit pas le résultat."),
          "11": E("La similarité entre « colis » et chacun des 26 mots connus, dans un dictionnaire {mot: score}.", [["{m: … for m in …}", "construit un dictionnaire en une ligne"]], "on ne peut pas classer les mots."),
          "12": E("Trier les mots du plus proche au plus lointain.", [["key=scores.get", "trie selon le score de chaque mot"], ["reverse=True", "du plus grand au plus petit"]], "les mots resteraient dans l'ordre alphabétique."),
          "13": E("Les 4 plus proches : colis lui-même, puis paquet, carton… Un moteur de recherche par le sens fait exactement ça, avec des documents à la place des mots.", [["voisins[:4]", "les 4 premiers"]], "on ne voit pas le classement."),
      },
      deviner=[
          D("« colis » et « paquet » veulent presque dire la même chose.", "cosinus(colis, paquet)", "Quelle valeur attend-on ?",
            [("Proche de 1", "Oui : 0,995. Les deux vecteurs pointent presque dans la même direction."),
             ("Proche de 0", "Non : 0 voudrait dire aucun rapport."),
             ("Proche de −1", "Non : −1 voudrait dire des sens opposés.")], 0),
          D("La formule divise par la longueur des deux vecteurs.", "u @ v / (np.linalg.norm(u) * np.linalg.norm(v))", "À quoi sert la division ?",
            [("À ne garder que la direction : un vecteur deux fois plus long ne change pas le résultat", "Oui : on compare des sens, pas des longueurs. Un long document et une courte question restent comparables."),
             ("À aller plus vite", "Non : elle ajoute même un calcul."),
             ("À rien : u @ v suffit", "Non : sans elle, les vecteurs longs paraîtraient toujours plus proches.")], 0),
          D("Un client écrit « mon carton est cassé » ; la procédure s'intitule « colis abîmé ».", "voisins = sorted(scores, …)", "Pourquoi une recherche par embeddings la trouve-t-elle ?",
            [("Parce qu'elle compare le sens : cassé et abîmé ont des vecteurs proches", "Oui : une recherche par mots-clés raterait, car aucun mot n'est en commun."),
             ("Parce qu'elle corrige l'orthographe", "Non : ce n'est pas son rôle."),
             ("Parce qu'elle compte les lettres communes", "Non : « cassé » et « abîmé » n'ont presque aucune lettre en commun.")], 0),
      ],
      completer={"consigne": "Remplir la formule de la similarité cosinus, puis le tri du plus proche au plus lointain.",
                 "code": C602.replace("return u @ v /", "return u ___ v /").replace("reverse=True", "reverse=___"),
                 "trous": [{"ok": ["@"], "indice": "Premier trou : l'opérateur du produit scalaire de NumPy."},
                           {"ok": ["True"], "indice": "Deuxième trou : on veut les plus grands scores en premier."}],
                 "bravo": "C'est juste : c'est la formule de toutes les recherches par embeddings."},
      reparer=[
          {"consigne": "Ce code ne plante pas, mais ses similarités dépassent 1. Il manque une partie de la formule.",
           "code": C602.replace("return u @ v / (np.linalg.norm(u) * np.linalg.norm(v))", "return u @ v"),
           "exercice": A(C602, ["voisins"], "Réparé : sans la division par les longueurs, on mesure aussi la taille des vecteurs, pas seulement leur direction.",
                         requis=[(r"norm", "Diviser par la longueur des deux vecteurs, avec np.linalg.norm.")])},
          {"consigne": "Ce code ne plante pas, mais il affiche les mots les plus éloignés de « colis ». Regarder le tri.",
           "code": C602.replace("reverse=True", "reverse=False"),
           "exercice": A(C602, ["voisins"], "Réparé : sans reverse=True, sorted range du plus petit au plus grand score.")},
      ],
      ecrire={"consigne": "Écrire une fonction plus_proche(mot, candidats) qui renvoie, parmi la liste candidats, le mot dont le vecteur est le plus proche de celui de mot (selon la similarité cosinus).",
              "indices": ["Recopier d'abord la fonction cosinus de la leçon.", "Calculer le score de chaque candidat et garder le meilleur.", "max(candidats, key=lambda c: cosinus(v, ia.vecteur(c)))"],
              "solution": S602_ECRIRE,
              "exercice": F(S602_ECRIRE, ['plus_proche("cassé", ["camion", "abîmé", "facture"])', 'plus_proche("bouchon", ["retard", "colis", "prix"])', 'plus_proche("frigo", ["explosif", "surgelé", "client"])'],
                            "C'est juste : on vient d'écrire un petit moteur de recherche par le sens.")},
      )
EXOS[602] = [
    exo("Cassé ou camion ?", "Calculer sim_abime, la similarité cosinus entre « cassé » et « abîmé », et sim_camion, celle entre « cassé » et « camion ». Les afficher.",
        "Recopier la fonction cosinus, puis l'appeler deux fois.", S602_SIM, "Deux mots d'un même domaine ont un cosinus proche de 1, deux mots sans rapport un cosinus proche de 0.",
        calc(S602_SIM, ["sim_abime", "sim_camion"], {"sim_abime": "Comparer les vecteurs de « cassé » et « abîmé ».", "sim_camion": "Comparer les vecteurs de « cassé » et « camion »."}, "C'est juste."), 1, "Facile"),
    exo("La dimension la plus forte", "Pour mot = \"surgelé\", trouver le nom de la dimension où son vecteur a la plus grande valeur. Le ranger dans dimension et l'afficher.",
        "v.argmax() donne la position de la plus grande valeur ; ia.DIMENSIONS[position] donne son nom.", S602_DIM,
        "Dans un vrai modèle, les dimensions n'ont pas de nom : c'est pour ça qu'on compare des vecteurs entiers plutôt que de les lire.",
        att(valeurs(S602_DIM, ["dimension"]), "C'est juste.", affiche=["dimension"], entrees={"mot": "surgelé"}, autres=[autre(S602_DIM, {"mot": "facture"}, ["dimension"])]), 2, "Facile",
        code='import ia\nmot = "surgelé"\n'),
    exo("La longueur à la main", "Calculer norme, la longueur du vecteur de « camion », sans np.linalg.norm : la racine carrée de la somme des carrés de ses 8 nombres. L'afficher.",
        "v ** 2 met chaque case au carré ; .sum() additionne ; np.sqrt prend la racine.", S602_NORME,
        "C'est le théorème de Pythagore, en 8 dimensions. np.linalg.norm fait exactement ce calcul.",
        att(valeurs(S602_NORME, ["norme"]), "C'est juste.", affiche=["norme"], interdits=[(r"linalg", "Calculer la longueur sans np.linalg.norm : racine de la somme des carrés.")]), 3, "Moyen"),
    exo("La direction, pas la longueur", "Calculer double = 2 * colis (le vecteur de « colis », deux fois plus long). Ranger dans cos_double la similarité cosinus entre colis et double, et dans dist_double la distance entre eux (np.linalg.norm(colis - double)). Afficher les deux.",
        "Recopier cosinus. La distance est la longueur de la différence.", S602_DOUBLE,
        "Le cosinus vaut 1 : même direction, donc même sens. La distance, elle, n'est pas nulle. C'est pour ça qu'on préfère le cosinus pour comparer des textes de longueurs différentes.",
        calc(S602_DOUBLE, ["cos_double", "dist_double"], {"cos_double": "Le cosinus de deux vecteurs de même direction.", "dist_double": "np.linalg.norm(colis - double)"}, "C'est juste."), 4, "Moyen"),
    exo("Les k plus proches voisins", "Écrire voisins(mot, k) qui renvoie la liste des k mots connus les plus proches de mot, du plus proche au plus lointain, sans compter mot lui-même.",
        "Enlever mot de ia.mots_connus(), trie les autres par cosinus décroissant, garde les k premiers.", S602_VOISINS,
        "C'est la recherche des k plus proches voisins : la même idée que le k-NN du module Machine learning, avec le cosinus comme mesure.",
        F(S602_VOISINS, ['voisins("camion", 3)', 'voisins("facture", 2)', 'voisins("surgelé", 1)'], "C'est juste."), 5, "Moyen"),
    exo("Toutes les paires d'un coup", "Sans boucle sur les paires : empiler les vecteurs des 26 mots connus dans une matrice M (une ligne par mot), divise chaque ligne par sa longueur, et calculer S = N @ N.T, la matrice de toutes les similarités. Mettre la diagonale à −1 (un mot avec lui-même), trouve la paire de mots différents la plus proche, et la ranger, triée par ordre alphabétique, dans paire. L'afficher.",
        "np.linalg.norm(M, axis=1, keepdims=True) donne la longueur de chaque ligne ; np.fill_diagonal(S, -1) ; np.unravel_index(S.argmax(), S.shape) donne la ligne et la colonne du maximum.",
        S602_MATRICE, "Une base vectorielle fait ce calcul en une seule multiplication de matrices pour des millions de documents : c'est pour ça que les GPU sont si utiles.",
        A(S602_MATRICE, ["paire"], "C'est juste : une seule multiplication de matrices, et toutes les similarités sont là.", requis=[(r"@|\.dot\(|matmul", "Calculer toutes les similarités d'un coup, avec N @ N.T.")]), 6, "Difficile"),
]

# ====================================================================== 617 · le vecteur d'une phrase
C617 = '''import ia
import re
import numpy as np
import pandas as pd
def cosinus(u, v):
    n = np.linalg.norm(u) * np.linalg.norm(v)
    return u @ v / n if n > 0 else 0.0
def vecteur_phrase(texte):
    mots = [m for m in re.findall(r"\\w+", texte.lower()) if m in ia.mots_connus()]
    if not mots:
        return np.zeros(len(ia.DIMENSIONS))
    return np.mean([ia.vecteur(m) for m in mots], axis=0)
df = pd.read_csv("donnees/ia/reclamations.csv")
q = vecteur_phrase("Mon carton est arrivé écrasé")
df["score"] = [cosinus(q, vecteur_phrase(t)) for t in df["texte"]]
k = 3
meilleurs = df.sort_values("score", ascending=False).head(k)
print(meilleurs[["texte", "categorie", "score"]])
print("catégorie la plus proche :", meilleurs["categorie"].iloc[0])'''

ENTETE617 = C617.split("df = pd.read_csv")[0]
S617_CONNUS = '''import ia
import re
phrase = "Le chauffeur a livré un colis cassé"
connus = [m for m in re.findall(r"\\w+", phrase.lower()) if m in ia.mots_connus()]
print(connus)'''
S617_ORDRE = ENTETE617 + '''sim_ordre = cosinus(vecteur_phrase("le colis est arrivé en retard"), vecteur_phrase("en retard, le colis est arrivé"))
sim_negation = cosinus(vecteur_phrase("le colis est cassé"), vecteur_phrase("le colis n'est pas cassé"))
print(sim_ordre, sim_negation)'''
S617_ECRIRE = ENTETE617 + '''df = pd.read_csv("donnees/ia/reclamations.csv")
def categorie(texte):
    q = vecteur_phrase(texte)
    scores = [cosinus(q, vecteur_phrase(t)) for t in df["texte"]]
    return df["categorie"].iloc[int(np.argmax(scores))]
print(categorie("Le frigo est tombé en panne"))'''
S617_GROUPES = C617.split("k = 3")[0] + '''moyennes = df.groupby("categorie")["score"].mean()
meilleure_categorie = moyennes.idxmax()
print(moyennes)
print(meilleure_categorie)'''
S617_PLURIELS = '''import ia
import re
import pandas as pd
def mots_connus_de(texte):
    connus = []
    for m in re.findall(r"\\w+", texte.lower()):
        if m in ia.mots_connus():
            connus.append(m)
        elif m.endswith("s") and m[:-1] in ia.mots_connus():
            connus.append(m[:-1])
    return connus
df = pd.read_csv("donnees/ia/reclamations.csv")
dangereux = df[df["categorie"] == "dangereux"]
nb_vides = sum(len(mots_connus_de(t)) == 0 for t in dangereux["texte"])
print(nb_vides)'''
S617_CENTRES = ENTETE617 + '''df = pd.read_csv("donnees/ia/reclamations.csv")
X = np.array([vecteur_phrase(t) for t in df["texte"]])
categories = sorted(df["categorie"].unique())
centres = np.array([X[(df["categorie"] == c).to_numpy()].mean(axis=0) for c in categories])
Xn = X / np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-12)
Cn = centres / np.linalg.norm(centres, axis=1, keepdims=True)
predites = [categories[i] for i in (Xn @ Cn.T).argmax(axis=1)]
precision = (np.array(predites) == df["categorie"].to_numpy()).mean()
print(precision)'''

lecon(617, 1, 3, "Comment représenter une phrase entière ?", "Vecteur d'une phrase, recherche dans des réclamations", "la leçon précédente et pandas",
      etapes_max=6000,
      curseurs=[{"nom": "k", "min": 1, "max": 10, "pas": 1, "decimales": 0, "ligne": 16, "aide": "Le nombre de réclamations les plus proches à afficher."}],
      intro="Un assistant ne compare pas des mots, il compare des phrases : la question d'un client et 200 réclamations déjà classées. L'idée la plus simple : le vecteur d'une phrase est la moyenne des vecteurs de ses mots. "
            "On va l'écrire, chercher les réclamations les plus proches d'un nouveau message, et découvrir ses limites. Ce sont elles qui ont mené aux Transformers.",
      deja="La similarité cosinus, pandas, les listes en compréhension.",
      nouveau="Le vecteur d'une phrase (la moyenne de ses mots), la recherche du message le plus proche, et le cas d'une phrase sans mot connu.",
      code=C617,
      explications={
          "1": E("La bibliothèque d'IA de l'appli, pour les vecteurs.", [], "ia.vecteur n'existe pas."),
          "2": E("re trouve les mots d'un texte, sans la ponctuation.", [["import re", "les expressions régulières"]], "re.findall n'existe pas."),
          "3": E("NumPy, pour les moyennes de vecteurs.", [], "np.mean n'existe pas."),
          "4": E("pandas, pour le fichier de réclamations.", [], "pd.read_csv n'existe pas."),
          "5": E("La similarité cosinus de la leçon précédente, avec une protection.", [], "on ne peut pas comparer deux phrases."),
          "6": E("Le produit des deux longueurs. Il vaut 0 si l'un des vecteurs est nul.", [], "la protection ne pourrait rien tester."),
          "7": E("Si l'un des vecteurs est nul, on renvoie 0 au lieu de diviser par 0.", [["… if n > 0 else 0.0", "une condition en une ligne"]], "une phrase sans mot connu donnerait nan, un résultat illisible."),
          "8": E("La fonction qui transforme une phrase en vecteur.", [], "on ne peut pas représenter une phrase."),
          "9": E("Les mots de la phrase, en minuscules, qui ont un vecteur.", [["re.findall(r\"\\w+\", …)", "la liste des mots, sans ponctuation"], ["if m in ia.mots_connus()", "garde seulement les mots qui ont un vecteur"]], "on chercherait un vecteur pour « mon » ou « est », qui n'en ont pas."),
          "10": E("Si aucun mot n'est connu…", [["if not mots:", "vrai quand la liste est vide"]], "np.mean d'une liste vide planterait à moitié et donnerait nan."),
          "11": E("…on renvoie un vecteur de zéros : la phrase ne ressemble à rien.", [["np.zeros(8)", "8 zéros"]], "le cas vide ne serait pas traité."),
          "12": E("La moyenne des vecteurs des mots, case par case.", [["np.mean(…, axis=0)", "la moyenne de chaque colonne : une dimension à la fois"]], "la fonction ne renverrait rien."),
          "13": E("Les 200 réclamations, avec leur catégorie : retard, colis_abime, froid, facture, dangereux.", [], "il n'y a rien où chercher."),
          "14": E("Le vecteur du nouveau message.", [], "on n'a rien à comparer."),
          "15": E("La similarité entre le message et chacune des 200 réclamations, dans une nouvelle colonne.", [["[… for t in df[\"texte\"]]", "un score par réclamation"]], "on ne peut pas classer les réclamations."),
          "16": E("Le nombre de réclamations à montrer. Déplacer le curseur.", [], "on ne saurait pas combien en garder."),
          "17": E("Les k plus proches.", [["sort_values(…, ascending=False)", "du plus grand score au plus petit"], [".head(k)", "les k premières lignes"]], "on ne voit pas les plus proches."),
          "18": E("Elles parlent toutes de cartons et de colis abîmés, alors que le message ne contient ni « abîmé » ni « cassé ».", [], "on ne voit pas le résultat."),
          "19": E("La catégorie de la réclamation la plus proche : c'est déjà un classement automatique.", [[".iloc[0]", "la première ligne"]], "on ne voit pas la catégorie proposée."),
      },
      deviner=[
          D("« Mon carton est arrivé écrasé » : seuls « carton » et « écrasé » ont un vecteur.", "vecteur_phrase(\"Mon carton est arrivé écrasé\")", "Que vaut le vecteur de la phrase ?",
            [("La moyenne des vecteurs de « carton » et « écrasé »", "Oui : les autres mots sont ignorés. Le vecteur est fort sur les dimensions colis et dégât."),
             ("La somme de tous les mots, même inconnus", "Non : les mots sans vecteur ne peuvent pas compter."),
             ("Le vecteur de « carton », le premier mot connu", "Non : on fait la moyenne de tous les mots connus.")], 0),
          D("« le colis est cassé » et « le colis n'est pas cassé ».", "cosinus(vecteur_phrase(a), vecteur_phrase(b))", "Que vaut leur similarité ?",
            [("Proche de 0 : elles disent le contraire", "Non : « n » et « pas » n'ont pas de vecteur, et la moyenne ignore l'ordre des mots."),
             ("Exactement 1", "Oui : mêmes mots connus, même moyenne. C'est la grande limite de la moyenne : elle oublie l'ordre et la négation. L'attention, à l'étape suivante, corrige ça."),
             ("−1", "Non : la moyenne ne sait pas représenter un contraire.")], 1),
          D("Un message ne contient aucun mot connu, par exemple « Des bidons inflammables ont fui ».", "if not mots:", "Que se passerait-il sans les lignes 10 et 11 ?",
            [("np.mean d'une liste vide donnerait nan, et toutes les similarités aussi", "Oui : nan (« pas un nombre ») se propage dans tous les calculs. Il faut toujours prévoir le cas vide."),
             ("Rien : la phrase serait ignorée", "Non : elle aurait un vecteur illisible."),
             ("Python s'arrêterait toujours", "Non : NumPy affiche un avertissement et continue avec nan, ce qui est plus traître.")], 0),
      ],
      completer={"consigne": "Remplir ce qui manque : la moyenne case par case, puis le tri des scores.",
                 "code": C617.replace("axis=0)", "axis=___)").replace('sort_values("score", ascending=False)', 'sort_values("score", ascending=___)'),
                 "trous": [{"ok": ["0"], "indice": "Premier trou : on fait la moyenne de chaque dimension, donc le long des lignes : axis=…"},
                           {"ok": ["False"], "indice": "Deuxième trou : les plus grands scores d'abord."}],
                 "bravo": "C'est juste : on a un premier moteur de recherche sur ses propres messages."},
      reparer=[
          {"consigne": "Ce code plante au calcul des scores : les vecteurs des phrases n'ont pas tous la même taille. Regarder la moyenne.",
           "code": C617.replace("axis=0)", "axis=1)"),
           "exercice": A(C617, ["meilleurs"], "Réparé : axis=1 faisait la moyenne de chaque vecteur (un seul nombre par mot), au lieu de la moyenne de chaque dimension.")},
          {"consigne": "Ce code affiche des avertissements et des scores nan pour certaines réclamations. Il manque la protection.",
           "code": C617.replace("    n = np.linalg.norm(u) * np.linalg.norm(v)\n    return u @ v / n if n > 0 else 0.0", "    return u @ v / (np.linalg.norm(u) * np.linalg.norm(v))"),
           "exercice": A(C617, ["meilleurs"], "Réparé : une phrase sans mot connu a un vecteur nul, de longueur 0. Il faut tester ce cas avant de diviser.",
                         requis=[(r"if .*> *0|if .*== *0|if not", "Tester si le produit des longueurs vaut 0 avant de diviser.")])},
      ],
      ecrire={"consigne": "Écrire une fonction categorie(texte) qui renvoie la catégorie de la réclamation la plus proche de texte. Recopier d'abord cosinus et vecteur_phrase, et lire le fichier une seule fois, en dehors de la fonction.",
              "indices": ["Dans la fonction : le vecteur de texte, puis un score par réclamation.", "np.argmax(scores) donne la position du meilleur score.", "df[\"categorie\"].iloc[position]"],
              "solution": S617_ECRIRE,
              "exercice": F(S617_ECRIRE, ['categorie("Le frigo est tombé en panne")', 'categorie("Le prix de la facture est faux")', 'categorie("Un paquet inflammable dans le camion")'],
                            "C'est juste : le premier classeur de réclamations, sans aucun entraînement. C'est un k-NN avec k = 1.")},
      )
EXOS[617] = [
    exo("Les mots connus", "Pour phrase = \"Le chauffeur a livré un colis cassé\", ranger dans connus la liste des mots de la phrase, en minuscules, qui ont un vecteur. L'afficher.",
        "re.findall(r\"\\w+\", phrase.lower()), puis garde ceux qui sont dans ia.mots_connus().", S617_CONNUS,
        "Seuls ces mots comptent dans le vecteur de la phrase : tous les autres sont ignorés.",
        att(valeurs(S617_CONNUS, ["connus"]), "C'est juste.", affiche=["connus"], entrees={"phrase": "Le chauffeur a livré un colis cassé"},
            autres=[autre(S617_CONNUS, {"phrase": "Facture et remboursement du paquet"}, ["connus"])]), 1, "Facile",
        code='import ia\nimport re\nphrase = "Le chauffeur a livré un colis cassé"\n'),
    exo("L'ordre ne compte pas", "Avec cosinus et vecteur_phrase (déjà dans le code de départ), calculer sim_ordre entre « le colis est arrivé en retard » et « en retard, le colis est arrivé », puis sim_negation entre « le colis est cassé » et « le colis n'est pas cassé ». Afficher les deux.",
        "Deux appels à cosinus, chacun avec deux vecteur_phrase.", S617_ORDRE,
        "Les deux valent 1 : la moyenne oublie l'ordre et la négation. Pour un assistant, « pas cassé » et « cassé », c'est le contraire. Les Transformers règlent ça grâce à l'attention.",
        calc(S617_ORDRE, ["sim_ordre", "sim_negation"], {"sim_ordre": "Comparer les deux phrases sur le retard.", "sim_negation": "Comparer les deux phrases sur le colis cassé."}, "C'est juste."), 2, "Facile",
        code=ENTETE617),
    exo("Le score moyen par catégorie", "Reprendre la leçon jusqu'à la colonne score. Calculer ensuite, avec groupby, le score moyen de chaque catégorie, et ranger la catégorie dont la moyenne est la plus haute dans meilleure_categorie. L'afficher.",
        "df.groupby(\"categorie\")[\"score\"].mean(), puis .idxmax()", S617_GROUPES,
        "Comparer à toute une catégorie plutôt qu'au seul message le plus proche résiste mieux à un message mal classé.",
        A(S617_GROUPES, ["meilleure_categorie"], "C'est juste.", affiche=["meilleure_categorie"]), 3, "Moyen"),
    exo("Les pluriels oubliés", "Certains messages n'ont aucun mot connu, à cause des pluriels : « inflammables », « surgelés ». Écrire mots_connus_de(texte), qui garde un mot s'il est connu, ou bien, s'il finit par s et que le mot sans son s est connu, garde le mot sans s. Parmi les réclamations de la catégorie « dangereux », range dans nb_vides le nombre de celles qui n'ont toujours aucun mot connu. L'afficher.",
        "m[:-1] enlève la dernière lettre. sum(len(mots_connus_de(t)) == 0 for t in dangereux[\"texte\"]) compte les vides.", S617_PLURIELS,
        "C'est une normalisation, très simplifiée. Les vrais modèles n'en ont pas besoin : leurs tokens découpent « inflammables » en « inflammable » + « s ».",
        A(S617_PLURIELS, ["nb_vides"], "C'est juste : il en reste beaucoup moins.", affiche=["nb_vides"]), 4, "Moyen"),
    exo("Le centre de chaque catégorie", "Classe toutes les réclamations d'un coup. Calculer X, la matrice des vecteurs des 200 réclamations ; puis le centre de chaque catégorie (la moyenne de ses lignes), les catégories triées par ordre alphabétique. Chaque réclamation reçoit la catégorie du centre le plus proche (cosinus). Ranger dans precision la part de réclamations bien classées et l'afficher.",
        "Normaliser les lignes de X et des centres, puis (Xn @ Cn.T).argmax(axis=1) donne le centre le plus proche de chaque ligne. Attention aux lignes nulles : diviser par np.maximum(longueur, 1e-12).", S617_CENTRES,
        "C'est un classeur « au plus proche centre », sans apprentissage. On le comparera plus tard à une régression logistique et à un LLM, sur le même fichier.",
        calc(S617_CENTRES, ["precision"], {"precision": "La moyenne de (prédiction == vraie catégorie)."}, "C'est juste.", marge=1e-6), 5, "Difficile"),
    exo("Un message hors sujet", "Avec la fonction categorie de l'exercice « Écrire » (dans le code de départ), regarder ce qu'elle répond pour « Bonjour, je voudrais des renseignements ». Ranger sa réponse dans reponse, puis ranger dans score_max le meilleur score de similarité obtenu pour ce message. Afficher les deux.",
        "score_max : max(cosinus(vecteur_phrase(texte), vecteur_phrase(t)) for t in df[\"texte\"])",
        S617_ECRIRE.replace('print(categorie("Le frigo est tombé en panne"))', 'texte = "Bonjour, je voudrais des renseignements"\nreponse = categorie(texte)\nscore_max = max(cosinus(vecteur_phrase(texte), vecteur_phrase(t)) for t in df["texte"])\nprint(reponse, score_max)'),
        "Le classeur répond quand même une catégorie, au hasard du fichier, avec un score de 0. Un vrai système fixe un seuil : en dessous, il répond « je ne sais pas » ou passe la main à une personne.",
        A(S617_ECRIRE.replace('print(categorie("Le frigo est tombé en panne"))', 'texte = "Bonjour, je voudrais des renseignements"\nreponse = categorie(texte)\nscore_max = max(cosinus(vecteur_phrase(texte), vecteur_phrase(t)) for t in df["texte"])\nprint(reponse, score_max)'),
          ["reponse", "score_max"], "C'est juste : un score de 0 veut dire « aucune idée ».", affiche=["reponse"]), 6, "Moyen",
        code=S617_ECRIRE.replace('print(categorie("Le frigo est tombé en panne"))', '')),
]

# ====================================================================== 603 · l'attention
C603 = '''import numpy as np
mots = ["le", "colis", "est", "abîmé"]
Q = np.array([[0.2, 0.2], [0.4, 2.0], [0.2, 0.2], [2.0, 0.4]])
K = np.array([[0.2, 0.0], [2.0, 0.4], [0.2, 0.2], [0.4, 2.0]])
V = np.array([[0.0, 0.0], [1.0, 0.0], [0.0, 0.1], [0.0, 1.0]])
def softmax(x):
    e = np.exp(x - x.max(axis=1, keepdims=True))
    return e / e.sum(axis=1, keepdims=True)
d = Q.shape[1]
scores = Q @ K.T / np.sqrt(d)
poids = softmax(scores)
sortie = poids @ V
print(np.round(poids, 2))
print("« abîmé » regarde surtout :", mots[poids[3].argmax()])
print("nouveau vecteur de « abîmé » :", np.round(sortie[3], 2))'''

DEBUT603 = C603.split("print(np.round(poids, 2))")[0]
S603_COLIS = DEBUT603 + '''regarde_colis = mots[poids[:, 1].argmax()]
print(regarde_colis)'''
S603_SOMMES = DEBUT603 + '''sommes = poids.sum(axis=1)
print(sommes)'''
S603_SANS = DEBUT603 + '''poids_brut = softmax(Q @ K.T)
max_brut = poids_brut[3].max()
max_normal = poids[3].max()
print(max_brut, max_normal)'''
S603_MASQUE = DEBUT603 + '''scores_masques = scores.copy()
scores_masques[np.triu_indices(4, k=1)] = -np.inf
poids_masques = softmax(scores_masques)
print(np.round(poids_masques, 2))'''
S603_PROJ = '''import ia
import numpy as np
def softmax(x):
    e = np.exp(x - x.max(axis=1, keepdims=True))
    return e / e.sum(axis=1, keepdims=True)
X = np.array([ia.vecteur(m) for m in ["camion", "retard", "colis", "abîmé"]])
rng = np.random.default_rng(0)
Wq = rng.normal(size=(8, 2))
Wk = rng.normal(size=(8, 2))
Wv = rng.normal(size=(8, 2))
Q, K, V = X @ Wq, X @ Wk, X @ Wv
poids = softmax(Q @ K.T / np.sqrt(2))
sortie = poids @ V
print(np.round(poids, 2))'''
S603_TETES = DEBUT603 + '''tetes = []
for h in range(2):
    q, k, v = Q[:, h:h + 1], K[:, h:h + 1], V[:, h:h + 1]
    tetes.append(softmax(q @ k.T / np.sqrt(1)) @ v)
sortie_2tetes = np.concatenate(tetes, axis=1)
print(np.round(sortie_2tetes, 2))'''
S603_ECRIRE = '''import numpy as np
def softmax(x):
    e = np.exp(x - x.max(axis=1, keepdims=True))
    return e / e.sum(axis=1, keepdims=True)
def attention(Q, K, V):
    d = Q.shape[1]
    return softmax(Q @ K.T / np.sqrt(d)) @ V
print(attention(np.eye(2), np.eye(2), np.array([[1.0, 2.0], [3.0, 4.0]])))'''

lecon(603, 2, 1, "Comment le modèle relie-t-il les mots entre eux ?", "Attention, Q K V, softmax, masque", "les bases de NumPy (Fondements)",
      intro="La moyenne de l'étape 1 oublie qui fait quoi : dans « le colis est abîmé », c'est le colis qui est abîmé. L'attention règle ça : chaque mot pose une question (Q), chaque mot offre une clé (K), "
            "et la ressemblance entre les deux décide combien un mot regarde l'autre. Chaque mot reçoit alors un mélange des valeurs (V) des mots qu'il regarde. On va coder la softmax et l'attention, le cœur des Transformers.",
      deja="Les tableaux NumPy, le produit matriciel @ et la transposée .T.",
      nouveau="L'attention : requêtes, clés, valeurs, la division par √d, la softmax ligne par ligne, et le masque des modèles qui écrivent.",
      code=C603,
      explications={
          "1": E("Charger NumPy.", [], "np.array n'existe pas."),
          "2": E("Les 4 mots de la phrase.", [], "on ne sait pas quel mot est lequel."),
          "3": E("Les requêtes Q : pour chaque mot, ce qu'il cherche. « abîmé » (dernière ligne) cherche fort sur la 1re colonne. Dans un vrai modèle, Q est calculé à partir des embeddings, avec des poids appris.", [["Q", "une ligne par mot, ici 2 nombres par ligne"]], "les mots ne cherchent rien."),
          "4": E("Les clés K : pour chaque mot, ce qu'il offre. « colis » (2e ligne) offre fort sur la 1re colonne : il répond à la question de « abîmé ».", [["K", "comparées aux requêtes"]], "personne ne peut être trouvé."),
          "5": E("Les valeurs V : l'information que chaque mot transmet à ceux qui le regardent.", [["V", "ce qui sera mélangé"]], "l'attention ne transmettrait rien."),
          "6": E("La softmax transforme une ligne de scores en poids positifs qui font 1.", [["def softmax(x):", "une fonction qui reçoit un tableau de scores"]], "les scores ne deviendraient pas des proportions."),
          "7": E("L'exponentielle rend tout positif et accentue les écarts. On retire d'abord le maximum de chaque ligne : le résultat est le même, mais les grands nombres ne débordent plus.", [["np.exp", "l'exponentielle"], ["x.max(axis=1, keepdims=True)", "le maximum de chaque ligne, gardé en colonne"]], "un score de 1000 donnerait l'infini."),
          "8": E("Diviser chaque ligne par sa somme : chaque ligne fait 1.", [["e.sum(axis=1, keepdims=True)", "la somme de chaque ligne"]], "les poids ne feraient pas 1."),
          "9": E("La taille des requêtes : 2 ici, 64 ou 128 dans un vrai modèle.", [["Q.shape[1]", "le nombre de colonnes"]], "on ne pourrait pas diviser par √d."),
          "10": E("Comparer chaque requête à chaque clé : un tableau 4 × 4. Ligne i, colonne j : combien le mot i s'intéresse au mot j. On divise par √d pour que les scores ne grandissent pas avec la taille.", [["Q @ K.T", "toutes les comparaisons d'un coup"], [".T", "la transposée : les lignes deviennent des colonnes"], ["np.sqrt(d)", "la racine de d"]], "personne ne regarderait personne."),
          "11": E("Les poids d'attention : chaque ligne fait 1.", [], "les scores resteraient bruts."),
          "12": E("Chaque mot reçoit le mélange des valeurs des mots qu'il regarde, selon ses poids.", [["poids @ V", "une moyenne pondérée des valeurs"]], "l'attention ne changerait rien aux mots."),
          "13": E("La ligne de « abîmé » met presque tout son poids sur « colis ».", [["np.round(…, 2)", "arrondit pour lire"]], "on ne voit pas qui regarde qui."),
          "14": E("Le mot que « abîmé » regarde le plus : colis.", [["poids[3].argmax()", "la position du plus grand poids de la ligne 4"]], "on ne lit pas le résultat."),
          "15": E("« abîmé » contient maintenant l'information de « colis » : c'est ainsi qu'un Transformer sait de quoi parle chaque mot. Un vrai modèle répète ce calcul sur des dizaines de couches.", [], "on ne voit pas ce que l'attention transmet."),
      },
      deviner=[
          D("« abîmé » cherche fort sur la 1re colonne ; « colis » offre fort sur la 1re colonne.", "poids = softmax(scores)", "Quel mot « abîmé » regarde-t-il le plus ?",
            [("« le »", "Non : sa clé est faible."), ("« colis »", "Oui : sa requête et la clé de « colis » se ressemblent, donc leur produit est grand."), ("Lui-même", "Non : sa propre clé pointe vers l'autre colonne.")], 1),
          D("La softmax est appliquée ligne par ligne.", "e / e.sum(axis=1, keepdims=True)", "Que vaut la somme de chaque ligne de poids ?",
            [("1", "Oui : chaque mot partage 100 % de son attention entre les mots de la phrase."), ("4, le nombre de mots", "Non : on divise par la somme de la ligne."), ("Ça dépend des scores", "Non : c'est justement ce que garantit la softmax.")], 0),
          D("Dans un vrai modèle, d vaut 128 : les scores Q @ K.T deviennent très grands.", "scores = Q @ K.T / np.sqrt(d)", "Que se passerait-il sans la division par √d ?",
            [("Rien de spécial", "Non : de grands scores rendent la softmax extrême."),
             ("La softmax donnerait presque 1 à un seul mot et 0 aux autres, et le modèle apprendrait mal", "Oui : avec des poids tout ou rien, les gradients deviennent minuscules. La division garde des scores raisonnables."),
             ("Les poids ne feraient plus 1", "Non : la softmax fait toujours 1, quels que soient les scores.")], 1),
      ],
      completer={"consigne": "Remplir ce qui manque : la comparaison des requêtes aux clés, puis le mélange des valeurs.",
                 "code": C603.replace("scores = Q @ K.T", "scores = Q @ K.___").replace("sortie = poids @ V", "sortie = poids @ ___"),
                 "trous": [{"ok": ["T"], "indice": "Premier trou : il faut retourner K pour comparer chaque requête à chaque clé."},
                           {"ok": ["V"], "indice": "Deuxième trou : ce que les mots transmettent."}],
                 "bravo": "C'est juste : softmax(Q Kᵀ / √d) V, la formule de l'article « Attention is all you need »."},
      reparer=[
          {"consigne": "Ce code plante sur le calcul des scores. Lire l'erreur : les tailles ne vont pas ensemble.",
           "code": C603.replace("scores = Q @ K.T", "scores = Q @ K"),
           "exercice": A(C603, ["poids"], "Réparé : Q (4 × 2) @ K (4 × 2) est impossible ; Q @ K.T (4 × 2 @ 2 × 4) donne un tableau 4 × 4, une case par paire de mots.")},
          {"consigne": "Ce code ne plante pas, mais les lignes de poids ne font pas 1 : ce sont les colonnes qui font 1. Regarder la softmax.",
           "code": C603.replace("x.max(axis=1, keepdims=True)", "x.max(axis=0, keepdims=True)").replace("e.sum(axis=1, keepdims=True)", "e.sum(axis=0, keepdims=True)"),
           "exercice": A(C603, ["poids"], "Réparé : axis=1 travaille ligne par ligne. Chaque mot (une ligne) doit partager son attention entre les autres.")},
      ],
      ecrire={"consigne": "Écrire une fonction attention(Q, K, V) qui renvoie softmax(Q Kᵀ / √d) V, avec d le nombre de colonnes de Q. Recopier d'abord la softmax de la leçon.",
              "indices": ["d = Q.shape[1]", "Q @ K.T / np.sqrt(d)", "Terminer par : return softmax(…) @ V"],
              "solution": S603_ECRIRE,
              "exercice": F(S603_ECRIRE, ["attention(np.eye(2), np.eye(2), np.array([[1.0, 2.0], [3.0, 4.0]]))",
                                         "attention(np.array([[1.0, 0.0, 2.0]]), np.array([[1.0, 1.0, 0.0], [0.0, 0.0, 3.0]]), np.array([[5.0], [7.0]]))",
                                         "attention(np.zeros((3, 4)), np.ones((3, 4)), np.array([[1.0], [2.0], [6.0]]))"],
                            "C'est juste : c'est la fonction centrale de GPT, de Claude et de tous les Transformers.")},
      )
EXOS[603] = [
    exo("Qui regarde « colis » ?", "Avec le code de la leçon (déjà dans le code de départ), trouver quel mot regarde le plus « colis » : c'est la colonne 1 des poids. Ranger ce mot dans regarde_colis et l'afficher.",
        "poids[:, 1] est la colonne 1 ; .argmax() donne la ligne du plus grand poids.", S603_COLIS, "Une ligne dit qui un mot regarde ; une colonne dit qui le regarde.",
        A(S603_COLIS, ["regarde_colis"], "C'est juste.", affiche=["regarde_colis"]), 1, "Facile", code=DEBUT603),
    exo("Chaque ligne fait 1", "Vérifier la softmax : ranger dans sommes la somme de chaque ligne des poids, et l'afficher.", "poids.sum(axis=1)", S603_SOMMES,
        "Chaque mot répartit 100 % de son attention. C'est ce qui permet de lire les poids comme des proportions.",
        A(S603_SOMMES, ["sommes"], "C'est juste : 1 partout (à un arrondi près)."), 2, "Facile", code=DEBUT603),
    exo("Sans la division par √d", "Calculer poids_brut, les poids sans diviser par √d. Ranger dans max_brut le plus grand poids de la ligne de « abîmé » sans division, et dans max_normal le même avec la division (les poids de la leçon). Afficher les deux.",
        "softmax(Q @ K.T), puis poids_brut[3].max()", S603_SANS,
        "Sans la division, les poids sont plus extrêmes. Avec d = 2, l'écart est petit ; avec d = 128, il devient énorme.",
        calc(S603_SANS, ["max_brut", "max_normal"], {"max_brut": "Le maximum de la ligne 3 de softmax(Q @ K.T).", "max_normal": "Le maximum de la ligne 3 des poids de la leçon."}, "C'est juste."), 3, "Moyen", code=DEBUT603),
    exo("Le masque d'un modèle qui écrit", "Un modèle qui écrit ne doit pas regarder les mots qui ne sont pas encore écrits. Copier scores, mettre −∞ au-dessus de la diagonale (le mot i ne voit que les mots 0 à i), puis appliquer la softmax. Ranger le résultat dans poids_masques et l'afficher arrondi.",
        "scores_masques[np.triu_indices(4, k=1)] = -np.inf ; exp(−∞) vaut 0.", S603_MASQUE,
        "C'est le masque « causal » de GPT et de Claude. Le premier mot ne regarde que lui-même : sa ligne vaut [1, 0, 0, 0].",
        A(S603_MASQUE, ["poids_masques"], "C'est juste : chaque mot ne regarde que le passé."), 4, "Moyen", code=DEBUT603),
    exo("Les requêtes viennent des embeddings", "Dans un vrai modèle, Q, K et V sont calculés à partir des embeddings. Empiler dans X les vecteurs de « camion », « retard », « colis », « abîmé ». Avec rng = np.random.default_rng(0), tirer dans cet ordre Wq, Wk puis Wv, chacun avec rng.normal(size=(8, 2)). Calculer Q = X @ Wq, K = X @ Wk, V = X @ Wv, puis les poids d'attention (d = 2). Les ranger dans poids.",
        "Respecte l'ordre des tirages : Wq, puis Wk, puis Wv.", S603_PROJ,
        "Les matrices Wq, Wk, Wv sont les poids que le modèle apprend. Ici, elles sont tirées au hasard : les poids d'attention ne veulent encore rien dire. L'entraînement les ajuste pour que « abîmé » regarde « colis ».",
        A(S603_PROJ, ["poids"], "C'est juste : c'est exactement le calcul d'une couche d'attention, avant entraînement."), 5, "Difficile"),
    exo("Deux têtes", "Un Transformer fait plusieurs attentions en parallèle, les « têtes ». Ici, la tête 0 utilise seulement la colonne 0 de Q, K et V ; la tête 1, la colonne 1 (avec d = 1). Calculer la sortie de chaque tête, puis les coller côte à côte dans sortie_2tetes (un tableau 4 × 2). L'afficher arrondi.",
        "Q[:, h:h + 1] garde la colonne h sous forme de tableau 4 × 1. np.concatenate(liste, axis=1) colle les colonnes.", S603_TETES,
        "Chaque tête peut regarder autre chose : l'une le sujet, l'autre le temps du verbe. GPT-3 a 96 têtes par couche.",
        A(S603_TETES, ["sortie_2tetes"], "C'est juste."), 6, "Difficile", code=DEBUT603),
]

# ====================================================================== 604 · le mot suivant
C604 = '''import ia
import numpy as np
mm = ia.ModeleMots()
scores = mm.scores("camion")
mots = list(scores)
logits = np.array(list(scores.values()))
temperature = 1.0
def probabilites(logits, temperature):
    z = logits / temperature
    e = np.exp(z - z.max())
    return e / e.sum()
p = probabilites(logits, temperature)
glouton = mots[p.argmax()]
rng = np.random.default_rng(0)
tire = rng.choice(mots, p=p)
print({m: round(float(x), 2) for m, x in zip(mots, p)})
print("glouton :", glouton, "| tiré au hasard :", tire)'''

DEF604 = '''import ia
import numpy as np
mm = ia.ModeleMots()
scores = mm.scores("camion")
mots = list(scores)
logits = np.array(list(scores.values()))
def probabilites(logits, temperature):
    z = logits / temperature
    e = np.exp(z - z.max())
    return e / e.sum()
'''
S604_T = DEF604 + '''p_bas = probabilites(logits, 0.2)[0]
p_haut = probabilites(logits, 2.0)[0]
print(p_bas, p_haut)'''
S604_H = DEF604 + '''def entropie(p):
    return -(p * np.log(p)).sum()
h_bas = entropie(probabilites(logits, 0.5))
h_haut = entropie(probabilites(logits, 2.0))
print(h_bas, h_haut)'''
S604_MILLE = DEF604 + '''p = probabilites(logits, 1.0)
rng = np.random.default_rng(0)
tirages = rng.choice(mots, size=1000, p=p)
part = (tirages == mots[0]).mean()
print(part, p[0])'''
S604_TOPP = DEF604 + '''seuil = 0.8
p = probabilites(logits, 1.0)
ordre = np.argsort(p)[::-1]
cumul = np.cumsum(p[ordre])
n = int((cumul < seuil).sum()) + 1
gardes = [mots[i] for i in ordre[:n]]
print(gardes)'''
S604_ZERO = DEF604 + '''p_max = probabilites(logits, 0.01).max()
print(p_max)'''
S604_ECRIRE = '''import numpy as np
def top_k(p, k):
    garde = np.zeros_like(p)
    meilleurs = np.argsort(p)[::-1][:k]
    garde[meilleurs] = p[meilleurs]
    return garde / garde.sum()
print(top_k(np.array([0.5, 0.3, 0.2]), 2))'''

lecon(604, 2, 2, "Comment le modèle choisit-il le mot suivant ?", "Logits, softmax, température, top-k, top-p", "la leçon précédente",
      intro="Après ses couches d'attention, un LLM donne un score, un logit, à chaque token possible. Il les transforme en probabilités avec la softmax, puis en choisit un. "
            "La température règle l'audace du choix. On va coder ces probabilités, comparer le choix glouton et le tirage au hasard, et voir comment top-k et top-p évitent les mots absurdes.",
      deja="La softmax de la leçon précédente, NumPy et les dictionnaires.",
      nouveau="Les logits, la température, le choix glouton, le tirage au hasard, top-k et top-p.",
      code=C604,
      curseurs=[{"nom": "temperature", "min": 0.1, "max": 3, "pas": 0.1, "decimales": 1, "ligne": 7, "aide": "Basse : toujours le mot le plus probable. Haute : des mots plus surprenants."}],
      explications={
          "1": E("La bibliothèque d'IA, pour son petit modèle de mots.", [], "ia.ModeleMots n'existe pas."),
          "2": E("NumPy, pour les calculs.", [], "np.exp n'existe pas."),
          "3": E("Un tout petit modèle de langue : il a compté quels mots suivent quels mots dans les textes de l'entreprise. Un vrai LLM calcule ses scores avec des milliards de poids et tout le texte précédent, mais la suite du calcul est la même.", [["ia.ModeleMots()", "les scores du mot suivant"]], "on n'a pas de scores."),
          "4": E("Les scores des 5 mots qui peuvent suivre « camion ».", [["mm.scores(\"camion\")", "un dictionnaire {mot suivant: logit}"]], "il n'y a rien à choisir."),
          "5": E("Les mots candidats, dans l'ordre.", [["list(dictionnaire)", "la liste de ses clés"]], "on ne pourrait pas retrouver le mot choisi."),
          "6": E("Leurs logits, dans un tableau NumPy.", [], "on ne pourrait pas calculer dessus."),
          "7": E("La température. Déplacer le curseur pour voir son effet.", [], "on ne pourrait pas régler l'audace du modèle."),
          "8": E("Transformer des logits en probabilités, selon la température.", [], "on ne pourrait pas choisir."),
          "9": E("Diviser les logits par la température : une température basse écarte les scores, une haute les rapproche.", [], "la température ne servirait à rien."),
          "10": E("L'exponentielle, après avoir retiré le maximum, comme dans la softmax de la leçon précédente.", [], "les probabilités ne seraient pas positives."),
          "11": E("Diviser par la somme : les probabilités font 1.", [], "elles ne feraient pas 1."),
          "12": E("Les probabilités des 5 mots.", [], "il n'y a rien à tirer."),
          "13": E("Le choix glouton : toujours le plus probable. C'est ce que fait un modèle à température 0.", [["p.argmax()", "la position de la plus grande probabilité"]], "on ne verrait pas le choix le plus sûr."),
          "14": E("Un générateur de hasard, avec une graine fixe pour retrouver le même tirage.", [["default_rng(0)", "la graine 0"]], "on ne pourrait pas tirer au hasard."),
          "15": E("Le tirage : chaque mot a sa chance, selon sa probabilité. C'est ce que fait un modèle à température positive.", [["rng.choice(mots, p=p)", "tire un mot selon les probabilités p"]], "le modèle écrirait toujours la même chose."),
          "16": E("Les probabilités, lisibles.", [], "on ne les voit pas."),
          "17": E("Le choix glouton et le tirage.", [], "on ne voit pas les choix."),
      },
      deviner=[
          D("La température passe de 1 à 0,2.", "z = logits / temperature", "Que devient la probabilité du mot le plus probable ?",
            [("Elle augmente, presque jusqu'à 1", "Oui : diviser par 0,2 multiplie les écarts par 5. Le modèle devient prévisible."),
             ("Elle baisse", "Non : c'est l'effet d'une température haute."),
             ("Elle ne change pas", "Non : la température change toutes les probabilités, sauf si tous les scores sont égaux.")], 0),
          D("Un assistant doit extraire un numéro de colis d'un e-mail.", "temperature = …", "Quelle température choisir ?",
            [("Basse (0 à 0,3)", "Oui : on veut la même réponse exacte à chaque fois."), ("Haute (1,5 et plus)", "Non : le modèle pourrait inventer des chiffres."), ("Ça n'a aucune importance", "Non : la température change ce que le modèle écrit.")], 0),
          D("À température 3, le modèle peut tirer un mot très improbable.", "rng.choice(mots, p=p)", "Comment l'éviter sans tout rendre prévisible ?",
            [("Ne garder que les mots les plus probables avant de tirer (top-k, top-p)", "Oui : on coupe la longue traîne des mots absurdes, et on tire parmi les bons."),
             ("Tirer deux fois et garder le meilleur", "Non : ça ne change pas le risque d'un mot absurde."),
             ("Mettre la température à 0", "Non : le modèle deviendrait totalement prévisible.")], 0),
      ],
      completer={"consigne": "Remplir ce qui manque : la division par la température, puis le choix glouton.",
                 "code": C604.replace("z = logits / temperature", "z = logits / ___").replace("glouton = mots[p.argmax()]", "glouton = mots[p.___()]"),
                 "trous": [{"ok": ["temperature"], "indice": "Premier trou : le réglage de l'audace."},
                           {"ok": ["argmax"], "indice": "Deuxième trou : la position de la plus grande probabilité."}],
                 "bravo": "C'est juste : on sait ce que fait le réglage « temperature » de toutes les API de LLM."},
      reparer=[
          {"consigne": "Avec des logits 1 000 fois plus grands, ce code affiche « overflow » puis plante : les probabilités contiennent nan. Réparer la fonction, sans toucher aux logits.",
           "code": C604.replace("logits = np.array(list(scores.values()))", "logits = np.array(list(scores.values())) * 1000").replace("e = np.exp(z - z.max())", "e = np.exp(z)"),
           "exercice": {**A(C604.replace("logits = np.array(list(scores.values()))", "logits = np.array(list(scores.values())) * 1000"), ["p", "glouton"],
                            "Réparé : exp(3197) dépasse ce qu'un ordinateur sait écrire. En retirant le maximum, le plus grand exposant vaut 0 : le résultat est identique, sans débordement.",
                            requis=[(r"\* *1000", "Garder les logits multipliés par 1000.")]),
                        "solution_reparee": C604.replace("logits = np.array(list(scores.values()))", "logits = np.array(list(scores.values())) * 1000")}},
          {"consigne": "Ce code plante dans la fonction. Lire l'erreur.",
           "code": C604.replace("return e / e.sum()", "return e / e.sum"),
           "exercice": A(C604, ["p"], "Réparé : sans parenthèses, e.sum est la méthode elle-même, pas la somme.")},
      ],
      ecrire={"consigne": "Écrire une fonction top_k(p, k) qui reçoit un tableau de probabilités et renvoie un tableau de même taille : les k plus grandes probabilités sont gardées, les autres mises à 0, puis le tout est divisé par sa somme pour refaire 1.",
              "indices": ["np.argsort(p)[::-1][:k] donne les positions des k plus grandes.", "np.zeros_like(p) crée un tableau de zéros de même taille.", "Terminer par return garde / garde.sum()"],
              "solution": S604_ECRIRE,
              "exercice": F(S604_ECRIRE, ["top_k(np.array([0.5, 0.3, 0.2]), 2)", "top_k(np.array([0.1, 0.6, 0.3]), 1)", "top_k(np.array([0.25, 0.25, 0.4, 0.1]), 3)"],
                            "C'est juste : c'est le réglage top_k des API de LLM.")},
      )
EXOS[604] = [
    exo("Froid ou chaud", "Avec la fonction probabilites (dans le code de départ), ranger dans p_bas la probabilité du premier mot à température 0,2, et dans p_haut la même à température 2. Afficher les deux.",
        "probabilites(logits, 0.2)[0]", S604_T, "À 0,2, le premier mot est presque sûr. À 2, les autres mots ont leur chance.",
        calc(S604_T, ["p_bas", "p_haut"], {"p_bas": "Température 0.2.", "p_haut": "Température 2.0."}, "C'est juste."), 1, "Facile", code=DEF604),
    exo("Presque zéro", "Calculer p_max, la plus grande probabilité à température 0,01. L'afficher.", "probabilites(logits, 0.01).max()", S604_ZERO,
        "À température presque nulle, le tirage devient le choix glouton. Les API acceptent 0, ce qui veut dire : toujours le plus probable.",
        calc(S604_ZERO, ["p_max"], {"p_max": "Le maximum des probabilités à 0.01."}, "C'est juste."), 2, "Facile", code=DEF604),
    exo("Mesurer l'incertitude", "L'entropie mesure l'incertitude d'un choix : −Σ p × log(p). Écrire entropie(p), puis calculer h_bas à température 0,5 et h_haut à température 2. Afficher les deux.",
        "-(p * np.log(p)).sum()", S604_H, "Plus la température est haute, plus l'entropie l'est aussi : le modèle hésite davantage. C'est la même entropie que celle de la perte des réseaux de neurones.",
        calc(S604_H, ["h_bas", "h_haut"], {"h_bas": "L'entropie à 0.5.", "h_haut": "L'entropie à 2.0."}, "C'est juste."), 3, "Moyen", code=DEF604),
    exo("Mille tirages", "À température 1, tire 1 000 mots d'un coup (rng = np.random.default_rng(0), puis rng.choice(mots, size=1000, p=p)). Ranger dans part la proportion de tirages égaux au premier mot, et l'afficher à côté de sa probabilité.",
        "(tirages == mots[0]).mean()", S604_MILLE, "La proportion est proche de la probabilité, sans être égale : c'est le hasard. Deux appels au même modèle peuvent donc répondre différemment.",
        calc(S604_MILLE, ["part"], {"part": "La part de tirages égaux à mots[0]."}, "C'est juste.", marge=0.05), 4, "Moyen", code=DEF604),
    exo("Top-p", "Le top-p garde les mots les plus probables jusqu'à ce que leurs probabilités cumulées atteignent le seuil. Avec seuil = 0.8 et la température 1, ranger dans gardes la liste de ces mots, du plus probable au moins probable. L'afficher.",
        "np.argsort(p)[::-1] trie les positions ; np.cumsum fait le cumul. Garder les mots tant que le cumul est sous le seuil, plus celui qui le franchit.", S604_TOPP,
        "Le top-p s'adapte : si le modèle est sûr, il garde un mot ; s'il hésite, il en garde plusieurs. C'est le réglage top_p des API.",
        att(valeurs(S604_TOPP, ["gardes"]), "C'est juste.", affiche=["gardes"], entrees={"seuil": 0.8}, autres=[autre(S604_TOPP, {"seuil": 0.5}, ["gardes"])]), 5, "Difficile", code=DEF604 + "seuil = 0.8\n"),
    exo("Les probabilités sans NumPy", "Sans NumPy, avec le module math : écrire probas(scores, temperature), qui reçoit un dictionnaire {mot: logit} et renvoie un dictionnaire {mot: probabilité}.",
        "m = max(scores.values()), puis math.exp((s - m) / temperature) pour chaque mot, et divise par la somme.",
        '''import math
def probas(scores, temperature):
    m = max(scores.values())
    e = {mot: math.exp((s - m) / temperature) for mot, s in scores.items()}
    total = sum(e.values())
    return {mot: x / total for mot, x in e.items()}
print(probas({"arrive": 3.0, "part": 2.0}, 1.0))''',
        "Retirer le maximum avant l'exponentielle reste indispensable, même sans NumPy.",
        F('''import math
def probas(scores, temperature):
    m = max(scores.values())
    e = {mot: math.exp((s - m) / temperature) for mot, s in scores.items()}
    total = sum(e.values())
    return {mot: x / total for mot, x in e.items()}''', ['probas({"arrive": 3.0, "part": 2.0}, 1.0)', 'probas({"a": 1000.0, "b": 999.0, "c": 990.0}, 1.0)', 'probas({"x": 1.0, "y": 1.0}, 0.5)'],
          "C'est juste, même avec des logits de 1 000."), 6, "Moyen"),
]

# ====================================================================== 618 · écrire une phrase entière
C618 = '''import ia
import numpy as np
mm = ia.ModeleMots()
def probabilites(logits, temperature):
    z = logits / temperature
    e = np.exp(z - z.max())
    return e / e.sum()
def mot_suivant(mot, temperature, rng):
    scores = mm.scores(mot)
    p = probabilites(np.array(list(scores.values())), temperature)
    return str(rng.choice(list(scores), p=p))
rng = np.random.default_rng(0)
temperature = 0.7
phrase = ["le", "camion"]
for _ in range(7):
    phrase.append(mot_suivant(phrase[-1], temperature, rng))
texte = " ".join(phrase)
print(texte)'''

DEF618 = C618.split("rng = np.random.default_rng(0)")[0]
S618_GLOUTON = '''import ia
mm = ia.ModeleMots()
def generer_glouton(debut, n):
    phrase = [debut]
    for _ in range(n):
        scores = mm.scores(phrase[-1])
        phrase.append(max(scores, key=scores.get))
    return " ".join(phrase)
print(generer_glouton("le", 8))'''
S618_PROBA = DEF618 + '''phrase = ["le", "camion", "arrive", "en", "retard"]
proba = 1.0
for avant, apres in zip(phrase, phrase[1:]):
    scores = mm.scores(avant)
    p = probabilites(np.array(list(scores.values())), 1.0)
    proba = proba * p[list(scores).index(apres)]
print(proba)'''
S618_LOG = S618_PROBA.replace("proba = 1.0", "log_proba = 0.0").replace("proba = proba * p[list(scores).index(apres)]", "log_proba = log_proba + np.log(p[list(scores).index(apres)])").replace("print(proba)", "print(log_proba, np.exp(log_proba))")
S618_STOP = DEF618 + '''rng = np.random.default_rng(1)
phrase = ["le", "chauffeur"]
fin = {"client", "colis", "heures"}
while phrase[-1] not in fin and len(phrase) < 15:
    phrase.append(mot_suivant(phrase[-1], 0.7, rng))
texte = " ".join(phrase)
print(texte)'''
S618_TEMP = DEF618 + '''def generer(temperature):
    rng = np.random.default_rng(0)
    phrase = ["le"]
    for _ in range(10):
        phrase.append(mot_suivant(phrase[-1], temperature, rng))
    return phrase
nb_bas = len(set(generer(0.2)))
nb_haut = len(set(generer(3.0)))
print(nb_bas, nb_haut)'''
S618_REPET = '''import ia
mm = ia.ModeleMots()
def generer_sans_repetition(debut, n):
    phrase = [debut]
    for _ in range(n):
        scores = mm.scores(phrase[-1])
        neufs = [m for m in scores if m not in phrase]
        if not neufs:
            break
        phrase.append(max(neufs, key=scores.get))
    return " ".join(phrase)
print(generer_sans_repetition("le", 8))'''
S618_INCONNU = DEF618 + '''def generer_prudent(debut, n, rng):
    phrase = [debut]
    for _ in range(n):
        try:
            phrase.append(mot_suivant(phrase[-1], 0.7, rng))
        except KeyError:
            break
    return phrase
phrase = generer_prudent("trafic", 10, np.random.default_rng(0))
longueur = len(phrase)
print(phrase, longueur)'''

lecon(618, 2, 3, "Comment un LLM écrit-il une phrase entière ?", "Génération token par token, boucle, glouton contre tirage", "les deux leçons précédentes",
      curseurs=[{"nom": "temperature", "min": 0.1, "max": 3, "pas": 0.1, "decimales": 1, "ligne": 13, "aide": "Basse : le modèle répète ses mots favoris. Haute : il varie, jusqu'à l'absurde."}],
      intro="Un LLM n'écrit jamais une phrase d'un coup. Il choisit un mot, l'ajoute à la fin, et recommence avec la phrase allongée : c'est la génération « autorégressive ». "
            "On va écrire cette boucle, voir pourquoi le choix glouton tourne en rond, calculer la probabilité d'une phrase entière, et apprendre à arrêter la génération proprement.",
      deja="La fonction probabilites de la leçon précédente, les boucles for et while.",
      nouveau="La boucle de génération, la probabilité d'une phrase (et son logarithme), les conditions d'arrêt, et le cas d'un mot sans suite.",
      code=C618,
      explications={
          "1": E("La bibliothèque d'IA, pour le petit modèle de mots.", [], "ia.ModeleMots n'existe pas."),
          "2": E("NumPy.", [], "np.exp n'existe pas."),
          "3": E("Le petit modèle : les scores du mot suivant, pour chaque mot.", [], "on n'a pas de scores."),
          "4": E("La fonction de la leçon précédente.", [], "on ne pourrait pas transformer les scores en probabilités."),
          "5": E("Diviser par la température.", [], "la température ne servirait à rien."),
          "6": E("L'exponentielle, après avoir retiré le maximum.", [], "les grands scores déborderaient."),
          "7": E("Diviser par la somme.", [], "les probabilités ne feraient pas 1."),
          "8": E("Choisit le mot qui suit un mot donné : c'est un pas de génération.", [], "on ne pourrait pas avancer d'un mot."),
          "9": E("Les scores des mots qui peuvent suivre.", [], "il n'y a rien à choisir."),
          "10": E("Leurs probabilités, à la température demandée.", [], "il n'y a pas de probabilités."),
          "11": E("Tirer un mot. str(…) le transforme en texte ordinaire (NumPy renvoie un texte à lui).", [["rng.choice(liste, p=p)", "tire selon p"]], "la fonction ne renverrait rien."),
          "12": E("Le hasard, avec une graine fixe.", [], "on ne pourrait pas tirer."),
          "13": E("La température. Déplacer le curseur : à 0,1, le modèle répète ses mots favoris ; à 3, il part dans tous les sens.", [], "on ne pourrait pas régler l'audace du modèle."),
          "14": E("Le début de la phrase : le « prompt ».", [], "il n'y aurait rien à continuer."),
          "15": E("7 pas de génération.", [["for _ in range(7):", "7 tours ; _ veut dire qu'on n'utilise pas le numéro du tour"]], "on n'ajouterait qu'un mot."),
          "16": E("Choisit le mot qui suit le dernier mot de la phrase, et l'ajoute à la fin. Au tour suivant, c'est ce nouveau mot qui sert de point de départ.", [["phrase[-1]", "le dernier élément"], [".append(…)", "ajoute à la fin"]], "la phrase ne grandirait pas."),
          "17": E("Coller les mots avec des espaces.", [["\" \".join(liste)", "une seule chaîne de texte"]], "on n'aurait qu'une liste."),
          "18": E("La phrase écrite par le modèle. Ici, seul le dernier mot compte pour choisir le suivant ; un vrai LLM regarde tout ce qui précède grâce à l'attention, d'où des phrases bien plus cohérentes.", [], "on ne voit pas la phrase."),
      },
      deviner=[
          D("Chaque tour ajoute un mot.", "phrase.append(mot_suivant(phrase[-1], temperature, rng))", "D'où vient le mot qui sert de départ au tour suivant ?",
            [("Du début de la phrase", "Non : on part toujours du dernier mot ajouté."),
             ("Du mot que le modèle vient lui-même d'écrire", "Oui : le modèle se nourrit de sa propre sortie. Une erreur au début se propage donc dans toute la suite."),
             ("D'une liste fixée à l'avance", "Non : rien n'est fixé, sauf le début.")], 1),
          D("Le choix glouton prend toujours le mot le plus probable.", "generer_glouton(\"le\", 8)", "Que risque-t-il de se passer ?",
            [("La phrase tourne en rond : le client par le client…", "Oui : le même mot ramène toujours le même suivant. C'est pour ça qu'on tire au hasard, avec une température."),
             ("La phrase est toujours parfaite", "Non : le plus probable à chaque pas ne donne pas la meilleure phrase."),
             ("Le modèle s'arrête tout de suite", "Non : il continue tant qu'il a des scores.")], 0),
          D("Une phrase de 50 mots : on multiplie 50 probabilités inférieures à 1.", "proba = proba * p[…]", "Pourquoi additionne-t-on plutôt des logarithmes ?",
            [("Parce que le produit devient si petit que l'ordinateur l'arrondit à 0", "Oui : 0,1 multiplié 400 fois donne 0 pour l'ordinateur. La somme des logarithmes reste lisible : c'est la « log-probabilité »."),
             ("Pour aller plus vite", "Non : c'est une question de précision."),
             ("Parce que les probabilités sont négatives", "Non : ce sont leurs logarithmes qui le sont.")], 0),
      ],
      completer={"consigne": "Remplir ce qui manque : le mot de départ de chaque tour, puis l'ajout à la phrase.",
                 "code": C618.replace("phrase.append(mot_suivant(phrase[-1], temperature, rng))", "phrase.___(mot_suivant(phrase[___], temperature, rng))"),
                 "trous": [{"ok": ["append"], "indice": "Premier trou : la méthode qui ajoute à la fin d'une liste."},
                           {"ok": ["-1"], "indice": "Deuxième trou : la position du dernier élément."}],
                 "bravo": "C'est juste : cette boucle est celle de tous les LLM, à l'échelle des tokens."},
      reparer=[
          {"consigne": "Ce code ne plante pas, mais la phrase n'a aucun sens : chaque mot suit « le ». Regarder quel mot sert de départ.",
           "code": C618.replace("mot_suivant(phrase[-1], temperature, rng)", "mot_suivant(phrase[0], temperature, rng)"),
           "exercice": A(C618, ["texte"], "Réparé : phrase[0] est toujours le premier mot ; phrase[-1] est le dernier, celui qu'on vient d'écrire.")},
          {"consigne": "Ce code plante dans la boucle. Lire l'erreur.",
           "code": C618.replace("    phrase.append(mot_suivant(phrase[-1], temperature, rng))", "    phrase = phrase + mot_suivant(phrase[-1], temperature, rng)"),
           "exercice": A(C618, ["texte"], "Réparé : on ne peut pas ajouter un texte à une liste avec + ; .append(…) ajoute un élément.")},
          {"consigne": "Ce code ne plante pas, mais il répète le même mot à chaque tour. Regarder où est créé le hasard.",
           "code": C618.replace("rng = np.random.default_rng(0)\n", "").replace("    phrase.append(mot_suivant(phrase[-1], temperature, rng))", "    rng = np.random.default_rng(0)\n    phrase.append(mot_suivant(phrase[-1], temperature, rng))"),
           "exercice": A(C618, ["texte"], "Réparé : recréer le générateur à chaque tour rejoue le même premier tirage. On le crée une seule fois, avant la boucle.")},
      ],
      ecrire={"consigne": "Écrire une fonction generer_glouton(debut, n) qui part du mot debut et ajoute n mots, en prenant à chaque fois le mot au plus grand score. Elle renvoie la phrase, les mots séparés par des espaces.",
              "indices": ["phrase = [debut], puis une boucle de n tours.", "max(scores, key=scores.get) donne le mot au plus grand score.", "Terminer par return \" \".join(phrase)"],
              "solution": S618_GLOUTON,
              "exercice": F(S618_GLOUTON, ['generer_glouton("le", 8)', 'generer_glouton("chauffeur", 4)', 'generer_glouton("camion", 3)'],
                            "C'est juste. Regarder la phrase de 8 mots : elle tourne en rond, c'est le défaut du choix glouton.")},
      )
EXOS[618] = [
    exo("La probabilité d'une phrase", "Calculer proba, la probabilité que le modèle écrive « le camion arrive en retard » à température 1 : le produit des probabilités de chaque mot sachant le précédent. L'afficher.",
        "for avant, apres in zip(phrase, phrase[1:]) ; la probabilité de apres est p[list(scores).index(apres)].", S618_PROBA,
        "C'est ce que calcule un LLM pour noter un texte. Une phrase banale a une grande probabilité, une phrase étrange une très petite.",
        calc(S618_PROBA, ["proba"], {"proba": "Multiplier les 4 probabilités, en commençant à 1."}, "C'est juste."), 1, "Moyen", code=DEF618),
    exo("La log-probabilité", "Même phrase, mais additionne les logarithmes des probabilités au lieu de les multiplier. Ranger le total dans log_proba et l'afficher avec np.exp(log_proba).",
        "log_proba commence à 0 ; ajouter np.log(…) à chaque mot.", S618_LOG,
        "np.exp(log_proba) redonne la probabilité de l'exercice précédent. La perte d'entraînement d'un LLM est exactement cette log-probabilité, avec un signe moins.",
        calc(S618_LOG, ["log_proba"], {"log_proba": "Additionner les np.log des 4 probabilités."}, "C'est juste."), 2, "Moyen", code=DEF618),
    exo("S'arrêter à temps", "Un modèle s'arrête quand il écrit un token de fin, ou quand il atteint une longueur maximale. Avec rng = np.random.default_rng(1) et phrase = [\"le\", \"chauffeur\"], ajoute des mots (température 0,7) tant que le dernier mot n'est pas dans fin = {\"client\", \"colis\", \"heures\"} et que la phrase a moins de 15 mots. Ranger la phrase, en texte, dans texte.",
        "while phrase[-1] not in fin and len(phrase) < 15:", S618_STOP,
        "Les API ont les deux : un token de fin choisi par le modèle, et max_tokens fixé par l'appelant. Sans la limite, une boucle peut ne jamais s'arrêter, et coûter cher.",
        A(S618_STOP, ["texte"], "C'est juste.", affiche=["texte"]), 3, "Moyen", code=DEF618),
    exo("Un mot sans suite", "Certains mots n'ont jamais été vus suivis d'un autre : mm.scores lève alors une KeyError. Écrire generer_prudent(debut, n, rng) qui ajoute au plus n mots et s'arrête proprement à la première KeyError. Avec debut = \"trafic\", n = 10 et np.random.default_rng(0), range la liste obtenue dans phrase et sa longueur dans longueur.",
        "try: … except KeyError: break, autour de l'ajout d'un mot.", S618_INCONNU,
        "Un vrai programme qui appelle un modèle doit toujours prévoir ce qui peut mal tourner : une erreur, une réponse vide, un délai dépassé.",
        A(S618_INCONNU, ["phrase", "longueur"], "C'est juste : la génération s'arrête au lieu de planter."), 4, "Moyen", code=DEF618),
    exo("Comparer les températures", "Écrire generer(temperature) qui part de [\"le\"], crée rng = np.random.default_rng(0) au début de la fonction, et ajoute 10 mots. Ranger dans nb_bas le nombre de mots différents de la phrase à température 0,2, et dans nb_haut à température 3. Afficher les deux.",
        "len(set(phrase)) compte les mots différents.", S618_TEMP,
        "À température basse, le modèle répète les mêmes mots ; à température haute, il varie, au risque de dire n'importe quoi.",
        calc(S618_TEMP, ["nb_bas", "nb_haut"], {"nb_bas": "Les mots différents à 0.2.", "nb_haut": "Les mots différents à 3.0."}, "C'est juste."), 5, "Difficile", code=DEF618),
    exo("Empêcher les répétitions", "Écrire generer_sans_repetition(debut, n), comme le glouton de l'exercice « Écrire », mais qui ne reprend jamais un mot déjà dans la phrase : il prend le meilleur des mots nouveaux, et s'arrête s'il n'y en a plus.",
        "neufs = [m for m in scores if m not in phrase] ; if not neufs: break", S618_REPET,
        "Les API ont un réglage pour ça : la « pénalité de répétition » (frequency_penalty), qui baisse le score des tokens déjà écrits.",
        F(S618_REPET, ['generer_sans_repetition("le", 8)', 'generer_sans_repetition("chauffeur", 5)', 'generer_sans_repetition("camion", 6)'], "C'est juste : plus de boucle."), 6, "Difficile"),
]
