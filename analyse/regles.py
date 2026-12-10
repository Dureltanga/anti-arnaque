"""
Toutes les "connaissances" de l'Anti-Arnaque sont ici : mots-clés, organismes,
types d'arnaques, préfixes téléphoniques.
Pour améliorer la détection, c'est CE fichier qu'on modifie, pas le code.
(Les mots sont écrits sans accents : le texte analysé est aussi "désaccentué".)
"""

# ---------------------------------------------------------------------------
# 1. Signaux généraux : présents dans presque toutes les arnaques
# ---------------------------------------------------------------------------

# Chaque groupe : titre affiché, points par mot trouvé, plafond de points, mots
SIGNAUX = {
    "urgence": {
        "titre": "Pression et urgence",
        "explication": "L'escroc veut que tu agisses vite, sans réfléchir.",
        "points": 12,
        "plafond": 30,
        "mots": [
            "urgent", "urgente", "urgence", "alerte", "immediatement", "rapidement", "dernier rappel", "dernier avis",
            "derniere chance", "sous 24h", "sous 48h", "sous 24 heures", "sans delai",
            "suspendu", "bloque", "bloquee", "expire", "expiration", "action requise",
            "avant ce soir", "aujourd'hui seulement", "derniere relance", "impaye", "impayee",
            "sera supprime", "sera desactive", "poursuites", "huissier",
        ],
    },
    "argent": {
        "titre": "Demande d'argent",
        "explication": "On te demande de payer, même une petite somme.",
        "points": 12,
        "plafond": 30,
        "mots": [
            "frais", "payer", "paiement", "reglement", "regler", "virement", "remboursement",
            "amende", "majoration", "cotisation", "1,99", "2,99", "0,99", "frais de port",
            "frais de douane", "taxe",
        ],
    },
    "donnees": {
        "titre": "Demande de données sensibles",
        "explication": "Aucun organisme sérieux ne demande ces informations par message.",
        "points": 20,
        "plafond": 40,
        "mots": [
            "code secret", "code confidentiel", "cryptogramme", "numero de carte",
            "coordonnees bancaires", "rib", "iban", "piece d'identite", "mot de passe",
            "code de validation", "code de verification", "code recu par sms", "identifiant",
            "date d'expiration", "carte vitale", "code que vous allez recevoir",
            "recevoir par sms", "code par sms", "communiquez-nous le code", "communiquer le code",
        ],
    },
    "paiement_louche": {
        "titre": "Moyen de paiement typique des escrocs",
        "explication": "Ces moyens de paiement sont intraçables et non remboursables.",
        "points": 20,
        "plafond": 40,
        "mots": [
            "pcs", "transcash", "neosurf", "paysafecard", "carte google play", "carte itunes",
            "carte steam", "coupon", "recharge", "western union", "mandat cash", "moneygram",
            "bitcoin", "crypto", "usdt",
        ],
    },
    "canal": {
        "titre": "Changement de canal de discussion",
        "explication": "L'escroc veut t'emmener sur une messagerie où il est moins contrôlé.",
        "points": 10,
        "plafond": 20,
        "mots": [
            "whatsapp", "telegram", "contactez-moi sur", "ecrivez-moi sur", "ajoute-moi",
            "repondez a ce numero", "rappelez le", "rappelez au",
        ],
    },
    "impersonnel": {
        "titre": "Formule impersonnelle",
        "explication": "Un vrai organisme connaît ton nom et l'utilise.",
        "points": 8,
        "plafond": 8,
        "mots": [
            "cher client", "chere cliente", "cher utilisateur", "cher(e) client(e)",
            "madame, monsieur", "cher abonne", "chere abonnee",
        ],
    },
}

# ---------------------------------------------------------------------------
# 2. Types d'arnaques : servent à dire "ça ressemble à une arnaque au ..."
# ---------------------------------------------------------------------------

TYPES_ARNAQUE = [
    {
        "id": "colis",
        "nom": "Faux colis / fausse livraison",
        "icone": "📦",
        "mots": ["colis", "livraison", "livreur", "chronopost", "colissimo", "mondial relay",
                 "dhl", "ups", "fedex", "la poste", "point relais", "adresse incomplete",
                 "reexpedition", "suivi de votre"],
        "conseil": "Vérifie ton suivi directement dans l'appli ou le site du transporteur, "
                   "jamais via le lien reçu. Un transporteur ne te demande pas de payer par SMS.",
    },
    {
        "id": "banque",
        "nom": "Faux conseiller bancaire",
        "icone": "🏦",
        "mots": ["conseiller", "service fraude", "operation suspecte", "paiement suspect",
                 "valider l'operation", "annuler l'operation", "opposition", "securiser votre compte",
                 "compte securise", "cle digitale", "pour l'annuler", "coursier", "recuperer votre carte",
                 "banque", "compte bancaire"],
        "conseil": "Raccroche et rappelle toi-même le numéro au dos de ta carte. Ta banque ne te "
                   "demandera JAMAIS un code reçu par SMS, ni de valider une opération pour l'annuler.",
    },
    {
        "id": "administration",
        "nom": "Fausse administration",
        "icone": "🏛️",
        "mots": ["ameli", "assurance maladie", "caf", "impots", "tresor public", "antai", "avis de contravention",
                 "cpf", "compte formation", "ants", "france travail", "pole emploi", "urssaf",
                 "trop-percu", "remboursement d'impot", "dossier", "service public"],
        "conseil": "Connecte-toi toi-même sur le site officiel (en .gouv.fr ou ameli.fr). "
                   "L'administration ne demande jamais de payer ou de donner ta carte par SMS.",
    },
    {
        "id": "proche",
        "nom": "Faux proche (« Coucou maman »)",
        "icone": "👨‍👩‍👧",
        "mots": ["coucou maman", "coucou papa", "salut maman", "salut papa", "mon telephone est casse",
                 "j'ai change de numero", "nouveau numero", "mon nouveau numero", "tu peux m'avancer",
                 "je te rembourse", "c'est moi", "telephone tombe"],
        "conseil": "Appelle ton proche sur son ANCIEN numéro ou pose une question que seul lui "
                   "connaît. Ne fais aucun virement avant d'avoir entendu sa voix.",
    },
    {
        "id": "gain",
        "nom": "Faux gain / loterie",
        "icone": "🎁",
        "mots": ["vous avez gagne", "tu as gagne", "felicitations", "gagnant", "tirage au sort",
                 "lot a recuperer", "cadeau", "cadeaux", "gain exceptionnel", "bon d'achat",
                 "carte cadeau", "iphone offert", "recompense"],
        "conseil": "On ne gagne pas à un jeu auquel on n'a pas participé. Si on te demande des "
                   "frais pour récupérer un lot, c'est une arnaque.",
    },
    {
        "id": "investissement",
        "nom": "Faux placement / crypto",
        "icone": "📈",
        "mots": ["investissement", "investir", "rendement", "trading", "placement", "forex",
                 "benefices garantis", "sans risque", "doubler", "plateforme", "trader", "crypto",
                 "bitcoin"],
        "conseil": "Un rendement garanti et élevé n'existe pas. Vérifie la plateforme sur la "
                   "liste noire de l'AMF avant de verser le moindre euro.",
    },
    {
        "id": "emploi",
        "nom": "Fausse offre d'emploi",
        "icone": "💼",
        "mots": ["offre d'emploi", "travail a domicile", "sans experience", "remunere", "remuneration",
                 "salaire", "mission simple", "liker", "recrutement", "job", "par jour"],
        "conseil": "Un employeur ne te demande jamais d'avancer de l'argent ni de payer une "
                   "formation pour commencer. Les « missions » de likes rémunérés sont des pièges.",
    },
    {
        "id": "support",
        "nom": "Faux support technique",
        "icone": "🖥️",
        "mots": ["virus", "ordinateur infecte", "support microsoft", "support technique",
                 "infecte", "anydesk", "teamviewer", "prise en main", "licence expiree", "appareil est bloque",
                 "technicien", "pirate"],
        "conseil": "Microsoft, Apple ou ton FAI n'appellent jamais pour un virus. N'installe "
                   "aucun logiciel de prise en main à distance à la demande d'un inconnu.",
    },
    {
        "id": "compte",
        "nom": "Vol de compte (identifiants)",
        "icone": "🔑",
        "mots": ["verifier votre compte", "confirmer votre identite", "mettre a jour vos informations",
                 "connexion inhabituelle", "reactiver", "netflix", "paypal", "apple", "icloud",
                 "compte sera", "verification", "identifiants"],
        "conseil": "Ne te connecte jamais via un lien reçu. Ouvre toi-même l'appli ou tape "
                   "l'adresse du site. Active la double authentification partout.",
    },
    {
        "id": "annonce",
        "nom": "Faux acheteur / fausse annonce",
        "icone": "🏷️",
        "mots": ["leboncoin", "vinted", "acheteur", "paiement securise", "recevoir l'argent",
                 "recevoir votre paiement", "je suis a l'etranger", "transporteur prive",
                 "caution", "annonce"],
        "conseil": "Reste dans la messagerie de la plateforme. Un lien pour « recevoir ton "
                   "argent » qui demande ta carte bancaire sert en réalité à te débiter.",
    },
]

# ---------------------------------------------------------------------------
# 3. Organismes souvent imités et leurs VRAIS domaines
# ---------------------------------------------------------------------------

ORGANISMES = {
    "ameli": ["ameli.fr"],
    "caf": ["caf.fr"],
    "impots": ["impots.gouv.fr"],
    "antai": ["antai.gouv.fr"],
    "ants": ["ants.gouv.fr"],
    "urssaf": ["urssaf.fr"],
    "francetravail": ["francetravail.fr"],
    "moncompteformation": ["moncompteformation.gouv.fr"],
    "servicepublic": ["service-public.fr", "service-public.gouv.fr"],
    "laposte": ["laposte.fr", "laposte.net"],
    "colissimo": ["colissimo.fr", "laposte.fr"],
    "chronopost": ["chronopost.fr"],
    "mondialrelay": ["mondialrelay.fr"],
    "dhl": ["dhl.com", "dhl.fr"],
    "amazon": ["amazon.fr", "amazon.com"],
    "paypal": ["paypal.com", "paypal.fr"],
    "netflix": ["netflix.com"],
    "apple": ["apple.com", "icloud.com"],
    "microsoft": ["microsoft.com", "live.com", "office.com", "outlook.com"],
    "google": ["google.com", "google.fr"],
    "leboncoin": ["leboncoin.fr"],
    "vinted": ["vinted.fr", "vinted.com"],
    "bnpparibas": ["bnpparibas", "bnpparibas.fr", "bnpparibas.com"],
    "societegenerale": ["societegenerale.fr"],
    "creditagricole": ["credit-agricole.fr", "credit-agricole.com"],
    "labanquepostale": ["labanquepostale.fr"],
    "caisseepargne": ["caisse-epargne.fr"],
    "lcl": ["lcl.fr"],
    "orange": ["orange.fr", "orange.com"],
    "sfr": ["sfr.fr"],
    "edf": ["edf.fr"],
}

# Noms plus "marquants" à surveiller pour les fautes volontaires (paypa1, amaz0n...)
MARQUES_TYPOSQUATTING = [
    "ameli", "impots", "laposte", "colissimo", "chronopost", "amazon", "paypal",
    "netflix", "apple", "microsoft", "google", "leboncoin", "vinted", "orange",
]

RACCOURCISSEURS = [
    "bit.ly", "tinyurl.com", "cutt.ly", "t.ly", "is.gd", "rb.gy", "shorturl.at",
    "tiny.cc", "ow.ly", "buff.ly", "s.id", "t.co", "goo.su", "urlz.fr",
]

EXTENSIONS_LOUCHES = [
    ".xyz", ".top", ".click", ".icu", ".shop", ".info", ".online", ".site", ".live",
    ".buzz", ".rest", ".cfd", ".sbs", ".support", ".help", ".vip", ".lol", ".app",
]

MOTS_LOUCHES_URL = [
    "login", "verify", "verification", "secure", "securite", "update", "confirm",
    "compte", "account", "paiement", "payment", "remboursement", "suivi", "tracking",
    "livraison", "colis", "client", "auth", "billing", "facture",
]

# Domaines "à deux étages" pour bien trouver le vrai nom de domaine
SUFFIXES_DOUBLES = ["gouv.fr", "co.uk", "org.uk", "com.fr", "asso.fr", "com.au", "co.jp"]

# ---------------------------------------------------------------------------
# 4. Téléphonie française
# ---------------------------------------------------------------------------

# Préfixes réservés au démarchage commercial (ARCEP, depuis le 1er janvier 2023)
PREFIXES_DEMARCHAGE = ["0162", "0163", "0270", "0271", "0377", "0378",
                       "0424", "0425", "0568", "0569", "0948", "0949"]

REGIONS = {
    "01": "Île-de-France",
    "02": "Nord-Ouest",
    "03": "Nord-Est",
    "04": "Sud-Est",
    "05": "Sud-Ouest",
}

NUMEROS_CONNUS = {
    "0892705705": "Serveur interbancaire d'opposition carte bancaire (officiel, surtaxé)",
    "0805805817": "Info Escroqueries, police et gendarmerie (officiel, gratuit)",
    "33700": "Signalement des SMS et appels indésirables (officiel, gratuit)",
    "116006": "Aide aux victimes, ministère de la Justice (officiel)",
}

INDICATIFS = {
    "1": "États-Unis / Canada", "7": "Russie", "31": "Pays-Bas", "32": "Belgique",
    "34": "Espagne", "39": "Italie", "41": "Suisse", "44": "Royaume-Uni", "49": "Allemagne",
    "212": "Maroc", "213": "Algérie", "216": "Tunisie", "221": "Sénégal", "223": "Mali",
    "225": "Côte d'Ivoire", "228": "Togo", "229": "Bénin", "234": "Nigeria",
    "237": "Cameroun", "241": "Gabon", "242": "Congo", "243": "RD Congo",
    "351": "Portugal", "352": "Luxembourg", "86": "Chine", "91": "Inde",
}
