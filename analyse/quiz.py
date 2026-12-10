"""Les questions du quiz « Arnaque ou pas ? ».
Pour ajouter une question : copie un bloc et modifie-le.
"""

QUESTIONS = [
    {
        "expediteur": "COLIS-INFO",
        "message": "Votre colis n'a pas pu être livré (adresse incomplète). Mettez à jour vos "
                   "informations et réglez 1,99€ de frais : https://laposte-suivi-colis.top/fr",
        "arnaque": True,
        "explication": "Le vrai site de La Poste est laposte.fr. Ici le domaine est "
                       "laposte-suivi-colis.top, avec une extension douteuse et une demande de paiement.",
    },
    {
        "expediteur": "Maman",
        "message": "Tu rentres à quelle heure ce soir ? J'ai fait des courses, il reste du riz.",
        "arnaque": False,
        "explication": "Un proche connu, aucun lien, aucune demande d'argent ou de code : rien de suspect.",
    },
    {
        "expediteur": "+33 7 56 ** ** **",
        "message": "Coucou maman, mon téléphone est tombé dans l'eau, c'est mon nouveau numéro. "
                   "Tu peux m'avancer 450€ pour une facture urgente ? Je te rembourse demain.",
        "arnaque": True,
        "explication": "Arnaque au faux proche : nouveau numéro + urgence + argent. Appelle ton "
                       "enfant sur son ancien numéro avant toute chose.",
    },
    {
        "expediteur": "AMELI",
        "message": "Votre carte Vitale expire. Pour éviter la suspension de vos remboursements, "
                   "commandez la nouvelle sous 48h : ameli-renouvellement.com",
        "arnaque": True,
        "explication": "La carte Vitale n'expire pas comme une carte bancaire, et le vrai site est "
                       "ameli.fr. Urgence + faux domaine = arnaque.",
    },
    {
        "expediteur": "Ma Banque",
        "message": "Votre code de connexion est 482913. Ne le communiquez jamais, même à un "
                   "conseiller.",
        "arnaque": False,
        "explication": "C'est un vrai message de sécurité : il te donne un code que TU as demandé "
                       "et te dit de ne le donner à personne. Si quelqu'un te le demande ensuite, là c'est une arnaque.",
    },
    {
        "expediteur": "Service Fraude",
        "message": "Bonjour, une opération suspecte de 980€ a été détectée. Pour l'annuler, "
                   "communiquez-nous le code que vous allez recevoir par SMS.",
        "arnaque": True,
        "explication": "Le code reçu par SMS sert à VALIDER un paiement, jamais à l'annuler. "
                       "Ta banque ne te demandera jamais ce code.",
    },
    {
        "expediteur": "Recrutement",
        "message": "Job simple depuis chez vous ! Likez des vidéos et gagnez 300€ par jour. "
                   "Contactez-moi sur WhatsApp pour commencer.",
        "arnaque": True,
        "explication": "Arnaque à la mission : gains irréalistes, travail « simple », passage sur "
                       "WhatsApp. On finit toujours par te demander de « déposer » de l'argent.",
    },
    {
        "expediteur": "impots.gouv.fr",
        "message": "Votre avis d'impôt est disponible dans votre espace particulier. "
                   "Connectez-vous sur impots.gouv.fr pour le consulter.",
        "arnaque": False,
        "explication": "Pas de lien cliquable déguisé, pas d'urgence, pas de paiement : on te dit "
                       "juste d'aller toi-même sur le site officiel. C'est la bonne pratique.",
    },
    {
        "expediteur": "Acheteur Vinted",
        "message": "Bonjour je prends l'article ! J'ai payé, pour recevoir votre argent cliquez "
                   "ici et entrez votre carte bancaire : vinted-paiement-securise.shop",
        "arnaque": True,
        "explication": "Pour RECEVOIR de l'argent, on n'a jamais besoin de donner sa carte. Et le "
                       "lien n'est pas vinted.fr. Reste dans la messagerie de l'appli.",
    },
    {
        "expediteur": "Support Microsoft",
        "message": "ALERTE : votre ordinateur est infecté par un virus ! Appelez immédiatement "
                   "le 08 99 12 34 56 pour éviter la perte de vos données.",
        "arnaque": True,
        "explication": "Microsoft n'envoie pas d'alerte virus avec un numéro à appeler, encore "
                       "moins un 089 surtaxé. C'est l'arnaque au faux support technique.",
    },
]
