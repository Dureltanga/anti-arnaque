"""Analyse d'un numéro de téléphone (plan de numérotation français)."""
import re

from .regles import INDICATIFS, NUMEROS_CONNUS, PREFIXES_DEMARCHAGE, REGIONS

# Numéros français écrits de toutes les façons : 06 12 34 56 78, +33 6..., 0033 6...
FORME_NUMERO_FR = re.compile(r"(?:\+33\s?|0033\s?|\b0)[1-9](?:[\s.-]?\d{2}){4}\b")


def extraire_numeros(texte):
    """Trouve les numéros français dans un message."""
    return list(dict.fromkeys(m.group(0) for m in FORME_NUMERO_FR.finditer(texte)))


def nettoyer(numero):
    """'+33 6 12-34.56.78' -> ('0612345678', None) ; '+237 6...' -> ('6...', '237')."""
    brut = re.sub(r"[^\d+]", "", numero)
    if brut.startswith("00"):
        brut = "+" + brut[2:]
    if brut.startswith("+33"):
        return "0" + brut[3:], None
    if brut.startswith("+"):
        chiffres = brut[1:]
        for longueur in (3, 2, 1):  # on teste les indicatifs les plus longs d'abord
            if chiffres[:longueur] in INDICATIFS:
                return chiffres[longueur:], chiffres[:longueur]
        return chiffres, "?"
    return brut, None


def formater(numero):
    """'0612345678' -> '06 12 34 56 78'."""
    if len(numero) == 10:
        return " ".join(numero[i:i + 2] for i in range(0, 10, 2))
    return numero


def analyser_numero(numero, rappel_demande=False):
    """Classe le numéro et donne un niveau de risque.

    rappel_demande = True si c'était un appel manqué ou si on te demande de rappeler.
    """
    propre, indicatif = nettoyer(numero)
    alertes = []
    infos = []
    type_numero = "Inconnu"

    def alerte(points, texte):
        alertes.append({"points": points, "texte": texte})

    if not propre or not propre.isdigit():
        return {"numero": numero, "valide": False, "score": 0, "type": "Numéro invalide",
                "alertes": [], "infos": ["Ce n'est pas un numéro de téléphone valide."]}

    if propre in NUMEROS_CONNUS:
        return {"numero": formater(propre), "valide": True, "score": 0, "type": "Numéro officiel connu",
                "alertes": [], "infos": [NUMEROS_CONNUS[propre]]}

    # --- Numéro étranger ------------------------------------------------------
    if indicatif:
        pays = INDICATIFS.get(indicatif, "pays non reconnu")
        type_numero = f"Numéro étranger (+{indicatif}, {pays})" if indicatif != "?" else "Numéro étranger"
        infos.append("Un numéro étranger n'est pas suspect en soi (famille, amis à l'étranger).")
        if rappel_demande:
            alerte(35, "Appel manqué d'un numéro étranger inconnu : ne rappelle pas. C'est l'arnaque "
                       "au rappel (« Wangiri ») : l'appel peut te coûter très cher.")
        else:
            alerte(10, "Numéro étranger inconnu : reste prudent si tu ne connais personne là-bas.")

    # --- Numéros courts (SMS+, services) ----------------------------------------
    elif len(propre) <= 6:
        type_numero = "Numéro court"
        infos.append("Les numéros courts servent aux services (SMS+, jeux, services clients).")
        alerte(15, "Un SMS vers un numéro court peut être payant. Ne réponds pas à un inconnu.")

    elif len(propre) != 10 or not propre.startswith("0"):
        return {"numero": numero, "valide": False, "score": 0, "type": "Format non reconnu",
                "alertes": [], "infos": ["Un numéro français a 10 chiffres et commence par 0."]}

    # --- Numéros français à 10 chiffres --------------------------------------
    elif propre[:4] in PREFIXES_DEMARCHAGE:
        type_numero = "Démarchage commercial"
        infos.append("Depuis 2023, l'ARCEP impose ces préfixes aux plateformes de démarchage.")
        alerte(20, "C'est un numéro de démarchage : une entreprise veut te vendre quelque chose. "
                   "Tu peux le bloquer sans risque.")

    elif propre[:2] in ("06", "07"):
        type_numero = "Mobile"
        infos.append("Un 06 ou 07 ne prouve rien : les escrocs utilisent beaucoup de mobiles "
                     "et de cartes SIM jetables.")
        if rappel_demande:
            alerte(10, "Si tu ne connais pas ce numéro, ne rappelle pas : laisse un message vocal venir.")

    elif propre[:2] in REGIONS:
        type_numero = f"Fixe géographique ({REGIONS[propre[:2]]})"
        infos.append("Numéro fixe classique, au prix d'un appel normal.")

    elif propre[:3] == "080" and propre[3] in "012345":
        type_numero = "Numéro vert (gratuit)"
        infos.append("Les numéros 0800 à 0805 sont gratuits pour l'appelant.")

    elif propre[:3] == "080":
        type_numero = "Numéro spécial au prix d'un appel normal"
        infos.append("Les 0806 à 0809 coûtent le prix d'un appel classique.")

    elif propre[:3] in ("081", "082"):
        type_numero = "Numéro surtaxé (tarif modéré)"
        alerte(20, "Numéro payant : l'appel coûte plus cher qu'un appel normal.")

    elif propre[:3] == "089":
        type_numero = "Numéro surtaxé (tarif élevé)"
        alerte(30, "Numéro très surtaxé : c'est le préféré des arnaques « rappelez-nous d'urgence ».")
        if rappel_demande:
            alerte(20, "On te demande de rappeler un 089 : c'est un signal d'arnaque fort.")

    elif propre[:2] == "09":
        type_numero = "Fixe non géographique (box Internet / VoIP)"
        infos.append("Ces numéros s'obtiennent très facilement, y compris depuis l'étranger.")
        alerte(5, "Numéro facile à obtenir : ne prouve pas l'identité de l'appelant.")

    infos.append("Un numéro affiché peut être FALSIFIÉ (« spoofing »), même celui de ta banque. "
                 "En cas de doute, raccroche et rappelle toi-même le numéro officiel.")

    score = min(sum(a["points"] for a in alertes), 100)
    return {
        "numero": formater(propre) if not indicatif else f"+{indicatif} {propre}",
        "valide": True,
        "type": type_numero,
        "score": score,
        "alertes": alertes,
        "infos": infos,
    }
