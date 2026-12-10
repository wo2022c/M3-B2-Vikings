"""Appel d'un LLM servi par Ollama en local (bonus), avec la même consigne et le même schéma JSON qu'Olala.

Conteneur défini dans docker-compose.yml (service ollama, port 11434). Le modèle se télécharge une fois :
    docker compose exec ollama ollama pull gemma4:e2b-it-q4_K_M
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
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")
OLLAMA_MODELE = os.environ.get("OLLAMA_MODELE", "gemma4:e2b-it-q4_K_M")
THREADS = int(os.environ.get("THREADS", "8"))
SCHEMA = ROOT / "schema_avis.json"


def attendre_ollama(delai: float = 120) -> list[str]:
    """Attend le serveur et renvoie les modèles déjà téléchargés."""
    fin = time.time() + delai
    while time.time() < fin:
        try:
            with urllib.request.urlopen(OLLAMA_URL + "/api/tags", timeout=2) as r:
                return [m["name"] for m in json.load(r)["models"]]
        except (urllib.error.URLError, ConnectionError, json.JSONDecodeError):
            time.sleep(2)
    raise TimeoutError(f"pas de réponse de {OLLAMA_URL}")


def classer_ollama(texte: str, consigne: str, modele: str = OLLAMA_MODELE, n_max: int = 160,
                   temperature: float = 0) -> tuple[dict, float]:
    """Classe un avis. Renvoie (les quatre champs, secondes). temperature=0 : réponse déterministe."""
    corps = {
        "model": modele,
        "messages": [{"role": "system", "content": consigne}, {"role": "user", "content": "Avis : " + texte}],
        "format": json.loads(SCHEMA.read_text()),  # la sortie doit respecter le schéma
        "think": False,                            # pas de raisonnement avant la réponse, comme pour Olala
        "stream": False,
        "options": {"temperature": temperature, "num_predict": n_max, "num_thread": THREADS, "num_ctx": 4096},
    }
    requete = urllib.request.Request(OLLAMA_URL + "/api/chat", data=json.dumps(corps).encode(),
                                     headers={"Content-Type": "application/json"})
    debut = time.perf_counter()
    with urllib.request.urlopen(requete, timeout=600) as r:
        contenu = json.load(r)["message"]["content"]
    secondes = time.perf_counter() - debut
    try:
        return json.loads(contenu), secondes
    except json.JSONDecodeError:
        return {}, secondes
