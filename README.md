# Escale Atlantique — Trier les avis par priorité

> Squelette de départ du brief **M3-B2** (FastIA).

## Structure

```
data/avis_annotes.csv        # 60 avis du flux, masqués, annotés à la main
data/grille_annotation.md    # les règles d'annotation, et les cas discutables
schema_avis.json             # schéma JSON des quatre champs à produire
olala.py                     # classer_olala() : exemple d'appel d'Olala en local 
jev.py                       # decider() : appel de Laya et de Strands Decider en local
llm_ollama.py                # classer_ollama() : appel d'un LLM servi par Ollama (bonus)
notebooks/
  01_exploration.ipynb       # binôme : Olala, consignes, modèle Jev, temps 
  02_evaluation.ipynb        # individuel : métriques, comparaison, erreurs 
resultats/                   # un CSV par modèle et par consigne (format dans LISEZMOI.md)
VEILLE_JEV.md                # gabarit de la veille 
RECOMMANDATION.md            # gabarit de la recommandation 
```

## Démarrage

```bash
cp .env.example .env
```

```bash
python -m venv .venv
```

```bash
.venv\Scripts\Activate.ps1
```

```bash
pip install -r requirements.txt
```

Olala et le modèle de type Jev ne s'installent pas avec `requirements.txt` : leur installation fait partie du travail (tâches 2, 3 et 5).

### Olala (tâche 3)

La version de llama.cpp qui prend en charge Olala (fork OVHai-LLM, commit `7c8d1e7`) est compilée dans un conteneur, pour processeur seul :

```bash
docker build -t olala-llama:7c8d1e7 olala/
```

Poids conseillés pour un processeur x86 (5,6 Go, non versionnés) :

```bash
hf download OVHaiLLM/Olala-v1.0-mini-7A1B-GGUF Olala-v1.0-mini-7A1B-q5_k_m.gguf --local-dir models
```

Le notebook démarre le serveur et lui envoie chaque avis (`classer_olala_serveur()`, port 8090) :

```bash
docker compose up -d olala
```

`classer_olala()` reste disponible : il lance un conteneur par avis (`docker run`, sans accès réseau), sous Linux, macOS ou Windows.

### Ollama (bonus)

Un autre LLM local, Gemma 4 E2B (4,6 Go), est servi par Ollama dans un conteneur (port 11434) :

```bash
docker compose up -d ollama
```

```bash
docker compose exec ollama ollama pull gemma4:e2b-it-q4_K_M
```

`notebooks/02_evaluation.ipynb` ne relance le classement que si `resultats/ollama_gemma4_e2b.csv` manque.

## Règle

Tout tourne sur votre poste. Les avis ne sont jamais envoyés à un service en ligne ; seuls les modèles sont téléchargés.

## Données

Avis fictifs, créés pour la formation, déjà masqués. Les annotations sont celles d'une seule personne : certaines sont discutables.
