"""Petits outils pour préparer et fouiller le texte."""
import re
import unicodedata


def sans_accents(texte):
    """'Impôts Bloqué' -> 'impots bloque' : minuscules et sans accents.

    NFD sépare chaque lettre de son accent (é -> e + ´),
    puis on jette les accents (catégorie Unicode 'Mn').
    """
    decompose = unicodedata.normalize("NFD", texte.lower())
    texte = "".join(c for c in decompose if unicodedata.category(c) != "Mn")
    # Les apostrophes "typographiques" deviennent des apostrophes simples
    return texte.replace("’", "'").replace("‘", "'")


def contient(texte, mot):
    """Cherche un mot ENTIER : 'caf' trouve 'la caf' mais pas 'cafe'.

    (?<!\\w) = pas de lettre juste avant, (?!\\w) = pas de lettre juste après.
    re.escape protège les caractères spéciaux comme le point de '1,99'.
    """
    motif = r"(?<!\w)" + re.escape(mot) + r"(?!\w)"
    return re.search(motif, texte) is not None


def mots_trouves(texte, liste):
    """Renvoie la liste des mots de `liste` présents dans `texte` (déjà normalisé)."""
    return [mot for mot in liste if contient(texte, mot)]


def ratio_majuscules(texte):
    """Part des lettres écrites en MAJUSCULES (entre 0 et 1)."""
    lettres = [c for c in texte if c.isalpha()]
    if not lettres:
        return 0.0
    return sum(1 for c in lettres if c.isupper()) / len(lettres)


def distance_levenshtein(a, b):
    """Nombre minimal de modifications (ajout, suppression, remplacement)
    pour passer de `a` à `b`. Exemple : paypal -> paypa1 = 1.

    Algorithme classique de programmation dynamique, ligne par ligne.
    """
    if len(a) < len(b):
        a, b = b, a
    precedente = list(range(len(b) + 1))
    for i, ca in enumerate(a, start=1):
        actuelle = [i]
        for j, cb in enumerate(b, start=1):
            cout = 0 if ca == cb else 1
            actuelle.append(min(
                precedente[j] + 1,         # suppression
                actuelle[j - 1] + 1,       # ajout
                precedente[j - 1] + cout,  # remplacement
            ))
        precedente = actuelle
    return precedente[-1]


# Chiffres et symboles utilisés pour imiter des lettres : amaz0n, paypa1, g00gle
SUBSTITUTIONS = str.maketrans({"0": "o", "1": "l", "3": "e", "4": "a", "5": "s", "7": "t", "$": "s", "@": "a"})


def dechiffrer(mot):
    """'amaz0n' -> 'amazon', 'paypa1' -> 'paypal', et 'rn' collé -> 'm' ('arneli' -> 'ameli')."""
    return mot.translate(SUBSTITUTIONS).replace("rn", "m").replace("vv", "w")
