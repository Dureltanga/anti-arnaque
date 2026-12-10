"""Analyse complète d'un message (SMS, mail, message WhatsApp...)."""
from .liens import analyser_lien, extraire_liens
from .regles import SIGNAUX, TYPES_ARNAQUE
from .telephone import analyser_numero, extraire_numeros
from .texte import mots_trouves, ratio_majuscules, sans_accents
import re

# Un montant : "450€", "1,99 €", "300 euros"
FORME_MONTANT = re.compile(r"\d+(?:[.,]\d{1,2})?\s?(?:€|euros?\b|eur\b)", re.IGNORECASE)

TAILLE_MAX = 5000  # on ne lit pas plus de 5000 caractères (protection)


def niveau_risque(score):
    """Transforme un score 0-100 en verdict lisible."""
    if score >= 60:
        return {"classe": "danger", "titre": "Très probablement une arnaque",
                "resume": "Ne clique sur rien, ne réponds pas, ne paie rien."}
    if score >= 30:
        return {"classe": "attention", "titre": "Message suspect",
                "resume": "Plusieurs signaux d'alerte. Vérifie par un autre moyen avant d'agir."}
    if score > 0:
        return {"classe": "faible", "titre": "Peu de signaux d'alerte",
                "resume": "Rien de grave détecté, mais garde les bons réflexes."}
    return {"classe": "ok", "titre": "Aucun signal détecté",
            "resume": "Aucun piège connu repéré. Ça ne garantit pas que le message est sûr."}


def detecter_type(texte):
    """Trouve le type d'arnaque le plus probable (celui qui a le plus de mots trouvés)."""
    meilleur, meilleurs_mots = None, []
    for type_arnaque in TYPES_ARNAQUE:
        trouves = mots_trouves(texte, type_arnaque["mots"])
        if len(trouves) > len(meilleurs_mots):
            meilleur, meilleurs_mots = type_arnaque, trouves
    if meilleur is None:
        return None
    return {**meilleur, "trouves": meilleurs_mots}


def analyser(message):
    """Point d'entrée principal : renvoie un dictionnaire avec score, verdict et détails."""
    message = (message or "")[:TAILLE_MAX]
    texte = sans_accents(message)
    signaux = []

    # 1. Les signaux par mots-clés (urgence, argent, données...)
    for cle, groupe in SIGNAUX.items():
        trouves = mots_trouves(texte, groupe["mots"])
        if trouves:
            signaux.append({
                "cle": cle,
                "titre": groupe["titre"],
                "explication": groupe["explication"],
                "detail": ", ".join(trouves),
                "points": min(groupe["points"] * len(trouves), groupe["plafond"]),
            })

    montants = FORME_MONTANT.findall(message)
    if montants:
        signaux.append({"cle": "montant", "titre": "Montant d'argent mentionné",
                        "explication": "Un message inattendu qui parle d'argent mérite toujours une vérification.",
                        "detail": ", ".join(dict.fromkeys(montants)), "points": 10})

    # Le "combo" classique : on te presse ET on te demande de l'argent ou des codes
    cles = {s["cle"] for s in signaux}
    if cles & {"urgence"} and cles & {"argent", "montant", "donnees", "paiement_louche"}:
        signaux.append({"cle": "combo", "titre": "Urgence + argent ou données",
                        "explication": "La combinaison préférée des escrocs : te presser pour que tu paies sans réfléchir.",
                        "detail": "", "points": 15})

    # 2. La forme du message
    if len(message) > 20 and ratio_majuscules(message) > 0.4:
        signaux.append({"cle": "majuscules", "titre": "Beaucoup de MAJUSCULES",
                        "explication": "Crier attire l'œil et met la pression.",
                        "detail": "", "points": 8})
    if message.count("!") >= 3:
        signaux.append({"cle": "exclamations", "titre": "Beaucoup de points d'exclamation",
                        "explication": "Typique des messages qui veulent provoquer une émotion.",
                        "detail": f"{message.count('!')} « ! »", "points": 5})

    # 3. Le type d'arnaque reconnu
    type_arnaque = detecter_type(texte)
    if type_arnaque and len(type_arnaque["trouves"]) >= 2:
        nb = len(type_arnaque["trouves"])
        signaux.append({"cle": "type", "titre": f"Ressemble à : {type_arnaque['nom']}",
                        "explication": "Ce message reprend le vocabulaire d'une arnaque connue.",
                        "detail": ", ".join(type_arnaque["trouves"]), "points": min(10 + 5 * (nb - 2), 25)})

    # 4. Les liens : on garde les points du lien le plus dangereux
    liens = [analyser_lien(l) for l in extraire_liens(message)]
    liens = [l for l in liens if l["valide"]]
    if liens and all(l["officiel"] for l in liens):
        signaux.append({"cle": "liens", "titre": "Lien(s) vers un site officiel",
                        "explication": "Bon point, mais tape quand même l'adresse toi-même.",
                        "detail": ", ".join(l["domaine_principal"] for l in liens), "points": 0})
    elif liens:
        pire = max(l["score"] for l in liens)
        signaux.append({"cle": "liens", "titre": f"{len(liens)} lien(s) dans le message",
                        "explication": "Le lien est la porte d'entrée de la plupart des arnaques.",
                        "detail": "Détail ci-dessous", "points": 10 + min(pire, 60)})

    # 5. Les numéros de téléphone
    numeros = [analyser_numero(n, rappel_demande=True) for n in extraire_numeros(message)]
    if numeros:
        pire = max(n["score"] for n in numeros)
        if pire:
            signaux.append({"cle": "numeros", "titre": "Numéro de téléphone à risque",
                            "explication": "On te pousse à appeler un numéro douteux.",
                            "detail": "Détail ci-dessous", "points": min(pire, 40)})

    score = min(sum(s["points"] for s in signaux), 100)
    signaux.sort(key=lambda s: -s["points"])

    return {
        "score": score,
        "niveau": niveau_risque(score),
        "signaux": signaux,
        "type": type_arnaque if (type_arnaque and score >= 30) else None,
        "liens": liens,
        "numeros": numeros,
        "longueur": len(message),
    }
