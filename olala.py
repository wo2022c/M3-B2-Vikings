"""Appel d'Olala mini en local, avec une sortie JSON imposée par un schéma.

Exemple fourni pour la tâche 3, adapté :
- llama.cpp (fork OVHai-LLM, commit 7c8d1e7) tourne dans un conteneur, cf. olala/Dockerfile ;
- classer_olala() lance llama-completion par « docker run » (Linux, macOS et Windows), ou LLAMA_EXE
  s'il pointe vers un llama-completion compilé sur le poste ; OLALA_GGUF désigne les poids (.env) ;
- llama-cli de ce fork échoue dès qu'un schéma JSON est imposé (« Failed to initialize samplers »).
  Le prompt est donc construit ici avec le gabarit d'Olala (olala/chat_template.jinja, copié de
  la fiche Hugging Face), raisonnement désactivé, puis passé à llama-completion avec le schéma.

classer_olala_serveur() envoie le même prompt au conteneur llama-server (docker-compose.yml) :
le modèle reste chargé entre deux avis.
"""
import json
import os
import re
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path

import jinja2
from dotenv import load_dotenv

ROOT = Path(__file__).parent
load_dotenv(ROOT / ".env")
SCHEMA = ROOT / "schema_avis.json"
OLALA_URL = os.environ.get("OLALA_URL", "http://127.0.0.1:8090")
OLALA_IMAGE = os.environ.get("OLALA_IMAGE", "olala-llama:7c8d1e7")


def _gabarit():
    source = (ROOT / "olala" / "chat_template.jinja").read_text(encoding="utf-8")
    # {% generation %} est une balise propre à transformers : sans effet sur le rendu
    source = re.sub(r"\{%-?\s*(end)?generation\s*-?%\}", "", source)
    env = jinja2.Environment(trim_blocks=True, lstrip_blocks=True, extensions=["jinja2.ext.loopcontrols"])
    return env.from_string(source)


GABARIT = _gabarit()


def construire_prompt(texte: str, consigne: str) -> str:
    """Consigne en message système, avis en message utilisateur, réponse ouverte dans le canal final."""
    prompt = GABARIT.render(
        messages=[{"role": "system", "content": consigne}, {"role": "user", "content": "Avis : " + texte}],
        add_generation_prompt=True, reasoning_effort="disabled",  # sans raisonnement
    )
    return prompt + "<|channel_start|>final<|content|>"


def _llama_completion() -> tuple[list[str], str, str]:
    """Début de la commande, puis chemins des poids et du schéma tels que llama-completion les voit."""
    gguf = Path(os.environ["OLALA_GGUF"])
    gguf = gguf if gguf.is_absolute() else ROOT / gguf  # chemin relatif : depuis la racine du dépôt
    if os.environ.get("LLAMA_EXE"):  # llama.cpp compilé sur le poste
        return [os.environ["LLAMA_EXE"]], str(gguf), str(SCHEMA)
    # Sinon, le conteneur : un lancement par avis, sans accès réseau, fichiers en lecture seule
    debut = ["docker", "run", "--rm", "--network", "none",
             "-v", f"{gguf.parent.resolve()}:/modele:ro", "-v", f"{ROOT.resolve()}:/depot:ro",
             "--entrypoint", "llama-completion", OLALA_IMAGE]
    return debut, f"/modele/{gguf.name}", f"/depot/{SCHEMA.name}"


def classer_olala(texte: str, consigne: str, n_max: int = 160) -> tuple[dict, float]:
    """Classe un avis. Renvoie (réponse décodée, secondes). Réponse vide si le JSON est illisible."""
    debut_commande, gguf, schema = _llama_completion()
    commande = [
        *debut_commande, "-m", gguf,
        "-no-cnv", "-p", construire_prompt(texte, consigne),  # prompt déjà mis en forme
        "-jf", schema,                              # la sortie doit respecter le schéma
        "-n", str(n_max), "-t", os.environ.get("THREADS", "6"), "-c", "4096",
        "-fa", "on", "-nr",                         # réglages processeur conseillés par la fiche
        "--temp", "0.8", "--top-p", "0.9", "--top-k", "40",  # réglages conseillés sur la fiche du modèle
        "--no-display-prompt",
    ]
    debut = time.perf_counter()
    sortie = subprocess.run(commande, capture_output=True, text=True, encoding="utf-8", errors="replace")
    secondes = time.perf_counter() - debut
    blocs = re.findall(r"\{.*\}", sortie.stdout, re.S)
    try:
        return json.loads(blocs[-1]), secondes
    except (IndexError, json.JSONDecodeError):
        return {}, secondes


def attendre_serveur(delai: float = 120) -> None:
    """Attend que le conteneur llama-server ait chargé le modèle."""
    fin = time.time() + delai
    while time.time() < fin:
        try:
            with urllib.request.urlopen(OLALA_URL + "/health", timeout=2) as r:
                if json.load(r).get("status") == "ok":  # réponse propre à llama-server
                    return
        except (urllib.error.URLError, ConnectionError, json.JSONDecodeError):
            pass
        time.sleep(1)
    raise TimeoutError(f"llama-server ne répond pas sur {OLALA_URL}")


def classer_olala_serveur(texte: str, consigne: str, n_max: int = 160, temperature: float = 0.8) -> tuple[dict, float]:
    """Comme classer_olala(), via l'API du conteneur llama-server. temperature=0 : réponse déterministe."""
    corps = {
        "prompt": construire_prompt(texte, consigne),
        "json_schema": json.loads(SCHEMA.read_text()),  # la sortie doit respecter le schéma
        "n_predict": n_max,
        "temperature": temperature, "top_p": 0.9, "top_k": 40,  # 0.8 : réglage conseillé sur la fiche du modèle
        "cache_prompt": True,                           # l'en-tête commun n'est calculé qu'une fois
    }
    requete = urllib.request.Request(OLALA_URL + "/completion", data=json.dumps(corps).encode(),
                                     headers={"Content-Type": "application/json"})
    debut = time.perf_counter()
    with urllib.request.urlopen(requete, timeout=300) as r:
        contenu = json.load(r)["content"]
    secondes = time.perf_counter() - debut
    try:
        return json.loads(contenu), secondes
    except json.JSONDecodeError:
        return {}, secondes
