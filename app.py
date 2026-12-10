"""Anti-Arnaque : le serveur web (Flask).

Ce fichier ne contient AUCUNE logique de détection : il reçoit les demandes,
appelle le moteur (dossier analyse/) et affiche les pages (dossier templates/).
"""
import os
import random

from flask import Flask, jsonify, redirect, render_template, request, session, url_for

from analyse import analyser, analyser_lien, analyser_numero, niveau_risque
from analyse.quiz import QUESTIONS

app = Flask(__name__)

# La clé secrète signe le cookie de session (utilisé par le quiz).
# En production, on la met dans une variable d'environnement, jamais dans le code.
app.secret_key = os.environ.get("SECRET_KEY") or os.urandom(32)

# On refuse les envois de plus de 20 Ko (protection contre les abus)
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024

EXEMPLES = [
    "Colissimo : votre colis est bloqué (adresse incomplète). Réglez 1,99€ de frais sous 24h : "
    "https://colissimo-suivi.top/fr",
    "Coucou maman, mon téléphone est cassé, c'est mon nouveau numéro. Tu peux m'avancer 300€ ? "
    "C'est urgent, je te rembourse demain.",
    "Service Fraude : une opération suspecte de 850€ a été détectée. Pour l'annuler, "
    "communiquez-nous le code que vous allez recevoir par SMS.",
    "Salut ! On se retrouve à 19h devant le cinéma ?",
]


# ---------------------------------------------------------------------------
# En-têtes de sécurité : ajoutés à TOUTES les réponses
# ---------------------------------------------------------------------------
@app.after_request
def entetes_securite(reponse):
    # CSP : le navigateur n'exécute que les scripts et styles venant de notre propre site
    reponse.headers["Content-Security-Policy"] = (
        "default-src 'self'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'self'"
    )
    reponse.headers["X-Content-Type-Options"] = "nosniff"
    reponse.headers["X-Frame-Options"] = "DENY"
    reponse.headers["Referrer-Policy"] = "no-referrer"
    return reponse


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------
@app.route("/", methods=["GET", "POST"])
def accueil():
    resultat, message = None, ""
    if request.method == "POST":
        message = request.form.get("message", "")
        if message.strip():
            resultat = analyser(message)
    return render_template("index.html", resultat=resultat, message=message,
                           exemples=EXEMPLES, page="accueil")


@app.route("/lien", methods=["GET", "POST"])
def lien():
    resultat, saisie = None, ""
    if request.method == "POST":
        saisie = request.form.get("lien", "").strip()[:2000]
        if saisie:
            resultat = analyser_lien(saisie)
            resultat["niveau"] = niveau_risque(resultat["score"])
    return render_template("lien.html", resultat=resultat, saisie=saisie, page="lien")


@app.route("/numero", methods=["GET", "POST"])
def numero():
    resultat, saisie, rappel = None, "", False
    if request.method == "POST":
        saisie = request.form.get("numero", "").strip()[:30]
        rappel = request.form.get("rappel") == "oui"
        if saisie:
            resultat = analyser_numero(saisie, rappel_demande=rappel)
            resultat["niveau"] = niveau_risque(resultat["score"])
    return render_template("numero.html", resultat=resultat, saisie=saisie,
                           rappel=rappel, page="numero")


@app.route("/quiz")
def quiz():
    # Nouvelle partie : on mélange l'ordre des questions et on remet le score à zéro
    if "ordre" not in session or request.args.get("nouveau"):
        ordre = list(range(len(QUESTIONS)))
        random.shuffle(ordre)
        session.update(ordre=ordre, position=0, points=0, reponse=None)

    position = session["position"]
    if position >= len(QUESTIONS):
        return render_template("quiz.html", fini=True, points=session["points"],
                               total=len(QUESTIONS), page="quiz")

    question = QUESTIONS[session["ordre"][position]]
    return render_template("quiz.html", fini=False, question=question, position=position + 1,
                           total=len(QUESTIONS), points=session["points"],
                           reponse=session.get("reponse"), page="quiz")


@app.route("/quiz/repondre", methods=["POST"])
def quiz_repondre():
    if "ordre" not in session or session.get("reponse") is not None:
        return redirect(url_for("quiz"))
    question = QUESTIONS[session["ordre"][session["position"]]]
    choix = request.form.get("choix") == "arnaque"
    juste = choix == question["arnaque"]
    session["points"] += int(juste)
    session["reponse"] = {"juste": juste}
    return redirect(url_for("quiz"))


@app.route("/quiz/suivant", methods=["POST"])
def quiz_suivant():
    if "ordre" in session:
        session["position"] += 1
        session["reponse"] = None
    return redirect(url_for("quiz"))


@app.route("/urgence")
def urgence():
    return render_template("urgence.html", page="urgence")


@app.route("/a-propos")
def a_propos():
    return render_template("a_propos.html", page="a_propos")


# ---------------------------------------------------------------------------
# API JSON : pour qu'un autre programme puisse utiliser le moteur
#   curl -X POST http://127.0.0.1:5000/api/analyser -H "Content-Type: application/json" \
#        -d '{"message": "Votre colis est bloqué..."}'
# ---------------------------------------------------------------------------
@app.route("/api/analyser", methods=["POST"])
def api_analyser():
    donnees = request.get_json(silent=True) or {}
    message = donnees.get("message", "")
    if not isinstance(message, str) or not message.strip():
        return jsonify({"erreur": "Champ 'message' manquant ou vide."}), 400
    return jsonify(analyser(message))


# ---------------------------------------------------------------------------
# Erreurs
# ---------------------------------------------------------------------------
@app.errorhandler(404)
def page_introuvable(_erreur):
    return render_template("erreur.html", code=404, texte="Cette page n'existe pas.", page=""), 404


@app.errorhandler(413)
def trop_gros(_erreur):
    return render_template("erreur.html", code=413, texte="Message trop long (20 Ko maximum).", page=""), 413


if __name__ == "__main__":
    # 127.0.0.1 = accessible seulement depuis ta machine. debug=True jamais en production.
    app.run(host="127.0.0.1", port=5000, debug=True)
