"""Tests automatiques : on vérifie que le moteur détecte ce qu'il doit détecter.

Lancer :  python -m pytest -v
Chaque fonction qui commence par test_ est un test. `assert` = "je vérifie que...".
"""
import pytest

from analyse import analyser, analyser_lien, analyser_numero
from analyse.quiz import QUESTIONS
from analyse.texte import contient, distance_levenshtein, sans_accents
from app import app


# --- Outils de texte ---------------------------------------------------------

def test_sans_accents():
    assert sans_accents("IMPÔTS Bloqué") == "impots bloque"


def test_mot_entier_seulement():
    assert contient("la caf vous ecrit", "caf")
    assert not contient("rendez-vous au cafe", "caf")


def test_distance_levenshtein():
    assert distance_levenshtein("paypal", "paypa1") == 1
    assert distance_levenshtein("ameli", "ameli") == 0


# --- Messages ------------------------------------------------------------------

@pytest.mark.parametrize("message", [
    "Votre colis est bloqué, réglez 1,99€ sous 24h : https://colissimo-suivi.top",
    "Coucou maman, c'est mon nouveau numéro, tu peux m'avancer 300€ ? C'est urgent, je te rembourse.",
    "Une opération suspecte a été détectée. Pour l'annuler, communiquez-nous le code que vous allez recevoir par SMS.",
])
def test_arnaques_detectees(message):
    assert analyser(message)["score"] >= 30


@pytest.mark.parametrize("message", [
    "Salut, on se voit à 19h au café ?",
    "Je pars maintenant, tu as vu le prix du pain ?",
    "Ton colis arrive demain, bisous",
])
def test_messages_normaux(message):
    assert analyser(message)["score"] < 30


def test_quiz_coherent_avec_le_moteur():
    """Chaque question du quiz doit être bien classée par le moteur."""
    for q in QUESTIONS:
        score = analyser(q["message"])["score"]
        if q["arnaque"]:
            assert score >= 30, q["message"]
        else:
            assert score < 30, q["message"]


def test_message_vide():
    assert analyser("")["score"] == 0


def test_message_trop_long_tronque():
    assert analyser("a" * 10000)["longueur"] == 5000


# --- Liens ---------------------------------------------------------------------

def test_vrai_site_officiel():
    r = analyser_lien("https://www.ameli.fr/assure")
    assert r["officiel"] and r["score"] == 0


def test_faux_domaine_deguise():
    r = analyser_lien("ameli.fr.securite-compte.com/login")
    assert r["domaine_principal"] == "securite-compte.com"
    assert r["score"] >= 40


@pytest.mark.parametrize("lien", ["paypa1.com", "amaz0n-fr.shop", "arneli.fr"])
def test_typosquatting(lien):
    assert analyser_lien(lien)["score"] >= 30


def test_lien_avec_arobase():
    assert analyser_lien("http://paypal.com@site-pirate.xyz")["score"] >= 35


def test_raccourcisseur():
    assert analyser_lien("bit.ly/3xYz")["score"] >= 25


# --- Numéros --------------------------------------------------------------------

def test_numero_surtaxe():
    r = analyser_numero("08 99 12 34 56")
    assert "surtaxé" in r["type"] and r["score"] >= 30


def test_numero_demarchage():
    assert analyser_numero("0948123456")["type"] == "Démarchage commercial"


def test_numero_officiel_connu():
    assert analyser_numero("0 892 705 705")["score"] == 0


def test_numero_international():
    r = analyser_numero("+44 20 1234 5678", rappel_demande=True)
    assert "Royaume-Uni" in r["type"] and r["score"] >= 30


# --- Site web --------------------------------------------------------------------

@pytest.fixture
def client():
    app.config["TESTING"] = True
    return app.test_client()


@pytest.mark.parametrize("page", ["/", "/lien", "/numero", "/quiz", "/urgence", "/a-propos"])
def test_pages_accessibles(client, page):
    assert client.get(page).status_code == 200


def test_page_404(client):
    assert client.get("/nimporte-quoi").status_code == 404


def test_xss_neutralise(client):
    """Le HTML tapé par l'utilisateur doit être affiché, jamais exécuté."""
    r = client.post("/", data={"message": "<script>alert(1)</script> urgent"})
    assert b"<script>alert(1)" not in r.data


def test_entetes_securite(client):
    r = client.get("/")
    assert "default-src 'self'" in r.headers["Content-Security-Policy"]
    assert r.headers["X-Frame-Options"] == "DENY"


def test_api(client):
    r = client.post("/api/analyser", json={"message": "Payez 2€ sous 24h sur bit.ly/x"})
    assert r.status_code == 200 and r.get_json()["score"] > 0
    assert client.post("/api/analyser", json={}).status_code == 400


def test_quiz_complet(client):
    client.get("/quiz?nouveau=1")
    for _ in QUESTIONS:
        client.post("/quiz/repondre", data={"choix": "arnaque"})
        client.post("/quiz/suivant")
    assert "/ 10".encode() in client.get("/quiz").data
