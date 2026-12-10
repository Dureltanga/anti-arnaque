# 🛡️ Anti-Arnaque

Site web qui aide n'importe qui à repérer les arnaques du quotidien : faux colis, faux conseiller
bancaire, « Coucou maman », fausse Ameli, faux support technique, faux acheteur Vinted...

## Fonctionnalités
- **Analyse de message** (SMS, mail, WhatsApp) : score de risque 0-100, type d'arnaque probable, explication de chaque signal
- **Analyse de lien** : vrai domaine, faux organisme, typosquatting (paypa1, amaz0n), punycode, liens raccourcis, adresses IP
- **Analyse de numéro** : surtaxé, démarchage (préfixes ARCEP), étranger / Wangiri, numéros officiels
- **Quiz « Arnaque ou pas ? »** : 10 vrais cas pour s'entraîner
- **Mode urgence** : que faire si on s'est fait avoir, contacts officiels
- **API JSON** : `POST /api/analyser`
- Thème clair / sombre, responsive mobile, aucune dépendance externe

## Sécurité et vie privée
- Aucun message stocké, aucun appel à un service extérieur
- En-têtes de sécurité (CSP, X-Frame-Options, nosniff, Referrer-Policy)
- Échappement automatique Jinja (anti-XSS), taille des entrées limitée

## Lancer le projet
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    python3 app.py

Puis ouvrir http://127.0.0.1:5000

## Tests
    python3 -m pytest -v

## Structure
    app.py              serveur web (routes, sécurité)
    analyse/regles.py   toutes les règles de détection (mots-clés, domaines, préfixes)
    analyse/texte.py    outils texte (accents, mots entiers, distance de Levenshtein)
    analyse/message.py  analyse d'un message et calcul du score
    analyse/liens.py    analyse d'une URL
    analyse/telephone.py analyse d'un numéro
    analyse/quiz.py     questions du quiz
    templates/          pages HTML (Jinja)
    static/             CSS et JavaScript
    tests/              tests automatiques (pytest)

## Stack
Python, Flask, Jinja2, HTML/CSS/JS, pytest
