"""Appel des modèles de décision de type Jev servis en local : Laya et Strands Decider.

Les deux exposent la même API (POST /v1/systemone). Conteneurs définis dans docker-compose.yml :
service laya (jev/Dockerfile), service strands (strands/Dockerfile).
Chaque question porte une liste fermée d'options : le modèle ne génère pas de texte,
il renvoie l'option choisie et une probabilité par option.
"""
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).parent
load_dotenv(ROOT / ".env")
LAYA_URL = os.environ.get("LAYA_URL", "http://127.0.0.1:8091")
STRANDS_URL = os.environ.get("STRANDS_URL", "http://127.0.0.1:8092")


def attendre_laya(delai: float = 900, url: str = LAYA_URL) -> dict:
    """Attend que le serveur ait chargé le modèle (le premier démarrage télécharge les poids)."""
    fin = time.time() + delai
    while time.time() < fin:
        try:
            with urllib.request.urlopen(url + "/health", timeout=2) as r:
                etat = json.load(r)
                if etat.get("status") == "ok" and etat.get("loaded", True):  # loaded : propre à Laya
                    return etat
        except (urllib.error.URLError, ConnectionError, json.JSONDecodeError):
            pass
        time.sleep(2)
    raise TimeoutError(f"pas de réponse de {url}")


def decider(texte: str, questions: dict, modele: str | None = "multilingual",
            url: str = LAYA_URL) -> tuple[dict, float]:
    """Pose les questions sur un avis. Renvoie (réponses par question, secondes)."""
    corps = {"state": texte, "questions": questions}
    if modele:  # Laya : choix du checkpoint ; Strands n'en sert qu'un
        corps["model"] = modele
    requete = urllib.request.Request(url + "/v1/systemone", data=json.dumps(corps).encode(),
                                     headers={"Content-Type": "application/json"})
    debut = time.perf_counter()
    with urllib.request.urlopen(requete, timeout=120) as r:
        resultat = json.load(r)
    return resultat["answers"], time.perf_counter() - debut
