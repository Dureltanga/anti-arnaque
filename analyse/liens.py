"""Analyse détaillée d'un lien (URL)."""
import re
from urllib.parse import urlparse

from .regles import (EXTENSIONS_LOUCHES, MARQUES_TYPOSQUATTING, MOTS_LOUCHES_URL,
                     ORGANISMES, RACCOURCISSEURS, SUFFIXES_DOUBLES)
from .texte import dechiffrer, distance_levenshtein

# Un "mot" qui ressemble à un lien : avec ou sans http, avec ou sans www
FORME_LIEN = re.compile(r"^(https?://)?([a-z0-9-]+\.)+[a-z]{2,}(:\d+)?(/\S*)?$", re.IGNORECASE)
FORME_IP = re.compile(r"^\d{1,3}(\.\d{1,3}){3}$")


def extraire_liens(texte):
    """Repère tout ce qui ressemble à un lien dans un texte."""
    liens = []
    for mot in texte.split():
        mot = mot.strip(".,;:!?()[]<>\"'«»")
        if "@" in mot and not mot.lower().startswith("http"):
            continue  # c'est une adresse mail, pas un lien
        if FORME_LIEN.match(mot) or mot.lower().startswith(("http://", "https://")):
            if mot not in liens:
                liens.append(mot)
    return liens


def domaine_principal(hote):
    """'secure.ameli.fr.verif-compte.com' -> 'verif-compte.com'.

    C'est la partie qui compte vraiment : c'est elle qu'on achète.
    Tout ce qui est à gauche, n'importe qui peut l'écrire.
    (Version simplifiée : les pros utilisent la "Public Suffix List".)
    """
    morceaux = hote.split(".")
    for suffixe in SUFFIXES_DOUBLES:
        if hote.endswith("." + suffixe):
            return ".".join(morceaux[-3:])
    return ".".join(morceaux[-2:])


def est_officiel(hote, domaines):
    return any(hote == d or hote.endswith("." + d) for d in domaines)


def marques_imitees(hote):
    """Renvoie les organismes dont le nom apparaît dans l'hôte sans que ce soit leur vrai site."""
    trouves = []
    morceaux = re.split(r"[.-]", hote)
    colle = hote.replace("-", "").replace(".", "")
    for nom, domaines in ORGANISMES.items():
        # Noms courts (caf, ants, sfr) : morceau exact, sinon "cafe" déclencherait "caf"
        present = nom in morceaux if len(nom) <= 4 else nom in colle
        if present and not est_officiel(hote, domaines):
            trouves.append((nom, domaines[0]))
    return trouves


def typosquatting(hote):
    """Détecte les fautes volontaires : paypa1.com, amazon-fr.co, arneli.fr ..."""
    nom = domaine_principal(hote).split(".")[0]
    # On teste le nom entier ET chaque morceau : "amaz0n-fr" -> "amaz0n-fr", "amaz0n", "fr"
    candidats = [nom] + nom.split("-")
    for marque in MARQUES_TYPOSQUATTING:
        for candidat in candidats:
            if candidat == marque:
                continue
            if dechiffrer(candidat) == marque:
                return marque, "des chiffres ou des lettres remplacent les vraies lettres"
            if len(candidat) >= 5 and distance_levenshtein(candidat, marque) == 1:
                return marque, "une seule lettre diffère du vrai nom"
    return None


def analyser_lien(lien):
    """Renvoie un dictionnaire complet sur le lien."""
    brut = lien.strip()
    url = brut if re.match(r"^https?://", brut, re.IGNORECASE) else "http://" + brut
    parse = urlparse(url)
    hote = (parse.hostname or "").lower()
    if hote.startswith("www."):
        hote = hote[4:]

    alertes = []   # (points, texte)
    bons_points = []

    def alerte(points, texte):
        alertes.append({"points": points, "texte": texte})

    if not hote:
        return {"lien": brut, "valide": False, "score": 0, "alertes": [], "bons_points": []}

    principal = hote if FORME_IP.match(hote) else domaine_principal(hote)
    sous_domaines = hote[: -len(principal)].rstrip(".") if hote != principal else ""

    # --- Les contrôles ------------------------------------------------------
    if hote in RACCOURCISSEURS:
        alerte(25, f"Lien raccourci ({hote}) : la vraie destination est cachée.")

    if FORME_IP.match(hote):
        alerte(30, f"Le lien pointe vers une adresse IP ({hote}) au lieu d'un nom de site.")

    if "@" in parse.netloc:
        alerte(35, "Le lien contient un « @ » : tout ce qui est avant est ignoré par le navigateur, "
                   "c'est une technique de déguisement.")

    if "xn--" in hote:
        alerte(35, "Nom de domaine en « punycode » (xn--) : il peut utiliser des lettres étrangères "
                   "qui ressemblent aux nôtres (а cyrillique au lieu de a).")

    if brut.lower().startswith("http://"):
        alerte(10, "Connexion non chiffrée (http au lieu de https).")
    elif brut.lower().startswith("https://"):
        bons_points.append("Connexion chiffrée (https). Attention : les sites d'arnaque l'ont aussi.")

    if parse.port and parse.port not in (80, 443):
        alerte(10, f"Port inhabituel ({parse.port}) dans l'adresse.")

    for ext in EXTENSIONS_LOUCHES:
        if hote.endswith(ext):
            alerte(15, f"Extension {ext} très utilisée par les sites d'arnaque (pas chère, peu contrôlée).")
            break

    officiel = False
    for nom, vrai in marques_imitees(hote):
        if vrai in sous_domaines or nom in sous_domaines.replace("-", ""):
            alerte(45, f"« {nom} » est placé AVANT le vrai domaine pour te tromper : "
                       f"le site réel est {principal}, pas {vrai}.")
        else:
            alerte(40, f"Le site {principal} utilise le nom « {nom} » mais ce n'est PAS son vrai site ({vrai}).")
    for nom, domaines in ORGANISMES.items():
        if est_officiel(hote, domaines):
            officiel = True
            bons_points.append(f"Domaine officiel reconnu : {principal}.")
            break
    if hote.endswith(".gouv.fr") and not officiel:
        officiel = True
        bons_points.append("Domaine en .gouv.fr : réservé à l'administration française.")

    typo = None if officiel else typosquatting(hote)
    if typo:
        marque, raison = typo
        alerte(35, f"Le nom « {principal} » imite « {marque} » : {raison}.")

    if sous_domaines.count(".") >= 2:
        alerte(10, f"Beaucoup de sous-domaines ({sous_domaines}) : souvent pour noyer le vrai nom.")

    if principal.count("-") >= 2:
        alerte(10, "Nom de domaine avec beaucoup de tirets (ex : suivi-colis-livraison.com).")

    if not officiel:
        chemin = (hote + parse.path + parse.query).lower()
        louches = [m for m in MOTS_LOUCHES_URL if m in chemin]
        if louches:
            alerte(min(5 * len(louches), 15), "Mots typiques du phishing dans l'adresse : " + ", ".join(louches) + ".")

    if len(brut) > 100:
        alerte(5, "Adresse très longue : souvent pour cacher la partie importante.")

    score = min(sum(a["points"] for a in alertes), 100)
    if officiel and score < 30:
        score = 0

    return {
        "lien": brut,
        "valide": True,
        "hote": hote,
        "domaine_principal": principal,
        "sous_domaines": sous_domaines,
        "https": brut.lower().startswith("https://"),
        "officiel": officiel,
        "score": score,
        "alertes": sorted(alertes, key=lambda a: -a["points"]),
        "bons_points": bons_points,
    }
