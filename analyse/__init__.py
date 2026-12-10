"""Le moteur d'analyse de l'Anti-Arnaque.

On importe ici les fonctions utiles pour pouvoir écrire simplement :
    from analyse import analyser, analyser_lien, analyser_numero
"""
from .liens import analyser_lien
from .message import analyser, niveau_risque
from .telephone import analyser_numero

__all__ = ["analyser", "analyser_lien", "analyser_numero", "niveau_risque"]
