# 🛡️ Anti-Arnaque

Site web qui analyse un SMS, un mail ou un lien et indique s'il ressemble à une arnaque
(faux colis, fausse Ameli, faux remboursement...), avec un score de risque et les raisons.

## Ce qu'il détecte
- Mots d'urgence et de pression
- Demandes d'argent ou de données bancaires
- Liens raccourcis, adresses IP, extensions douteuses, http non sécurisé
- Faux domaines qui imitent un organisme officiel

## Lancer le projet
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    python3 app.py

Puis ouvrir http://127.0.0.1:5000

## Stack
Python, Flask, Jinja2, HTML/CSS