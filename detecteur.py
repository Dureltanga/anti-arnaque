import re
from urllib.parse import urlparse

# Mots typiques des arnaques
MOTS_URGENCE = ["urgent", "immédiatement", "dernier rappel", "dernier avis", "sous 24h",
                "sous 48h", "suspendu", "bloqué", "expire", "action requise","rapidement", "maintenant", "dernière chance", "impayée", "sous peine", "dangereux"]
MOTS_ARGENT = ["frais", "payer", "paiement", "carte bancaire", "remboursement",
               "amende", "cpf", "virement", "coordonnées bancaires", "cadeaux","gain exceptionnel", "vous avez gagné"]

# Organismes souvent usurpés et leurs vrais domaines
ORGANISMES = {
    "ameli": ["ameli.fr"],
    "caf": ["caf.fr"],
    "impots": ["impots.gouv.fr"],
    "antai": ["antai.gouv.fr"],
    "laposte": ["laposte.fr"],
    "colissimo": ["colissimo.fr", "laposte.fr"],
    "chronopost": ["chronopost.fr"],
    "moncompteformation": ["moncompteformation.gouv.fr"],
}

RACCOURCISSEURS = ["bit.ly", "tinyurl.com", "cutt.ly", "t.ly", "is.gd", "rb.gy", "shorturl.at", "tiny.cc"]
EXTENSIONS_LOUCHES = [".xyz", ".top", ".click", ".icu", ".shop", ".info", ".online", ".site", ".live"]

FORME_LIEN = re.compile(r"^(https?://)?([a-z0-9-]+\.)+[a-z]{2,}(/.*)?$")


def extraire_liens(texte):
    """Repère tout ce qui ressemble à un lien, avec ou sans http."""
    liens = []
    for mot in texte.split():
        mot = mot.strip(".,;:!?()\"'")
        if FORME_LIEN.match(mot):
            liens.append(mot)
    return liens


def analyser_lien(lien):
    """Renvoie une liste de (points, raison) pour un lien."""
    alertes = []
    url = lien if lien.startswith("http") else "http://" + lien
    domaine = urlparse(url).hostname or ""
    domaine = domaine.removeprefix("www.")
    morceaux = re.split(r"[.-]", domaine)

    if domaine in RACCOURCISSEURS:
        alertes.append((25, f"Lien raccourci ({domaine}) : la vraie destination est cachée"))
    if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", domaine):
        alertes.append((30, f"Le lien pointe vers une adresse IP ({domaine}) au lieu d'un nom de site"))
    if lien.startswith("http://"):
        alertes.append((10, "Le lien n'est pas sécurisé (http au lieu de https)"))
    for ext in EXTENSIONS_LOUCHES:
        if domaine.endswith(ext):
            alertes.append((15, f"Extension {ext} très utilisée par les sites d'arnaque"))
    for nom, vrais_domaines in ORGANISMES.items():
        officiel = any(domaine == d or domaine.endswith("." + d) for d in vrais_domaines)
        if nom in morceaux and not officiel:
            alertes.append((40, f"Le site {domaine} imite {nom} mais ce n'est PAS son vrai site ({vrais_domaines[0]})"))
    return alertes


def analyser(texte):
    t = texte.lower()
    score = 0
    raisons = []

    urgence = [m for m in MOTS_URGENCE if m in t]
    if urgence:
        score += min(15 * len(urgence), 30)
        raisons.append("Pression / urgence : " + ", ".join(urgence))

    argent = [m for m in MOTS_ARGENT if m in t]
    if argent:
        score += min(15 * len(argent), 30)
        raisons.append("Demande d'argent ou de données bancaires : " + ", ".join(argent))

    liens = extraire_liens(t)
    if liens:
        score += 10
        raisons.append(f"{len(liens)} lien(s) dans le message")
        for lien in liens:
            for points, raison in analyser_lien(lien):
                score += points
                raisons.append(raison)

    score = min(score, 100)
    if score >= 60:
        niveau, classe = "Très probablement une arnaque", "rouge"
    elif score >= 30:
        niveau, classe = "Message suspect", "orange"
    else:
        niveau, classe = "Pas de signal fort (reste prudent)", "vert"

    return {"score": score, "niveau": niveau, "classe": classe, "raisons": raisons}