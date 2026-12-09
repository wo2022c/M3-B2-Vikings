# Veille : modèles de décision de type Jev en open source

Binôme : Wassim — … — Date de la veille : 9 décembre 2026

Contraintes de la brique : tout tourne en local, sans entraînement, sur un poste sans GPU (12 cœurs, 15 Go de RAM). Les avis sont en français.

<!-- toc -->
## Sommaire

- [Principe](#principe)
- [Modèles recensés](#modèles-recensés)
- [Critères de choix et modèle retenu](#critères-de-choix-et-modèle-retenu)
- [Ce que nous n'avons pas pu vérifier](#ce-que-nous-navons-pas-pu-vérifier)
<!-- /toc -->

## Principe

Un modèle de type Jev ne rédige pas de réponse. Il reçoit un texte (l'état), une question et une liste fermée d'options. Il attribue un score à chaque option, puis convertit les scores en probabilités (softmax). Il renvoie l'option la plus probable avec la distribution complète.

Différences avec un LLM génératif comme Olala :
- la réponse est toujours une des options prévues, sans JSON à décoder ni à réparer ;
- un seul passage dans le modèle par question, au lieu d'une génération token par token, d'où un temps de réponse court et stable ;
- une probabilité par option (par exemple `p_haute`), ce qui permet de régler un seuil d'alerte ;
- pas d'explication en texte, et une qualité qui dépend de la formulation des options.

Jev lui-même (TypeSafe AI) est fermé et accessible uniquement par API. Il est donc exclu par la règle « tout tourne sur nos machines ».

## Modèles recensés

| Modèle | Source (lien, date) | Principe | Modèle de base, taille | Licence du code | Licence des poids | Dernière mise à jour | Processeur seul ? | Français ? | Installé ? |
|---|---|---|---|---|---|---|---|---|---|
| Laya multilingual | [HF convaiinnovations/laya](https://huggingface.co/convaiinnovations/laya), sortie 18/09/2026 | Encodeur bidirectionnel, une tête de décision, un passage par question ; types `choice`, `score`, `noul` | mmBERT-base, 322 M | Apache-2.0 | Apache-2.0 | paquet `laya` 0.5.13, 07/12/2026 | Oui (193 à 464 ms par requête annoncés) | Oui, plus de 100 langues ; français non chiffré | Oui, conteneur (tâche 5) |
| Laya (anglais) | [HF convaiinnovations/laya](https://huggingface.co/convaiinnovations/laya), 18/09/2026 | Idem | ModernBERT-large, 421 M | Apache-2.0 | Apache-2.0 | 07/12/2026 | Oui | Non (anglais) | Non |
| Strands Decider 2B | [GitHub strands-labs/strands-decider](https://github.com/strands-labs/strands-decider), 01/10/2026 | Tête de génération retirée, tête de score d'environ 1 M de paramètres | Qwen3.5-2B, 1,9 B | non vérifiée | Apache-2.0 | paquet `strands-decider` 0.4.0, 20/11/2026 | Oui (CPU, GPU ou Apple) | Non indiqué | Oui, conteneur (tâche 5) |
| Verdict 1.4 | [GitHub Heman10x-NGU/Verdict-open-jev](https://github.com/Heman10x-NGU/Verdict-open-jev) | Encodeur bidirectionnel avec tête GLiClass | 151 M | Apache-2.0 | Apache-2.0 | Non indiquée | Oui (1,2 Go) | Non indiqué | Non |
| GLiNER2.5-multi-Decide | [GitHub fastino-ai/GLiNER2](https://github.com/fastino-ai/GLiNER2) | Encodeur, classification par schéma ; confiance de l'option retenue seulement | mDeBERTa-v3-base, 287 M | Apache-2.0 | Non vérifiée (Apache-2.0 pour gliner2-large-v1) | paquet `gliner2` 2.2.0, 20/11/2026 | Oui (« CPU first ») | Oui, multilingue | Non |
| GLiClass v3.0 | [HF knowledgator/gliclass-base-v3.0](https://huggingface.co/knowledgator/gliclass-base-v3.0), article du 11/08/2025 | Classifieur zero-shot, un passage, un score par étiquette | Encodeur non précisé, 187 M | Apache-2.0 (paquet) | Apache-2.0 | paquet `gliclass` 0.1.22, 31/10/2026 | Probable, non chiffré | Non indiqué | Non |
| d1-2B / d1-3B | [HF LiquidAI/d1-2B](https://huggingface.co/LiquidAI/d1-2B) | Toutes les questions en un passage, score des options par emplacement | 1,9 B / 3,1 B | Non indiquée | LFM Open License v1.0 (usage commercial sous 10 M$ de CA) | Non indiquée | Non indiqué (5,4 / 9,2 Go) | Non indiqué | Non |
| Kev | [GitHub jaredpalmer/kev](https://github.com/jaredpalmer/kev) | Fine-tuning complet d'un LLM, score des options | Qwen3.8-27B, 27 B ; version 0.8 B | Non indiquée | Apache-2.0 | Non indiquée | 0,8 B sur Mac (MLX) ; 27 B sur GPU 80 Go | Non indiqué | Non |
| pplx-decider v1.3 | [HF perplexity-ai/pplx-decider-v1.3](https://huggingface.co/perplexity-ai/pplx-decider-v1.3), 09/11/2026 | Tête de lecture qui note jusqu'à 255 options | Qwen3.8-27B, 27 B | Non indiquée | Apache-2.0 | 09/11/2026 | Non (GPU, environ 49 Gio) | Non indiqué | Non |
| Clef / Clef-flash (Cloudflare) | [HF Cloudflare/clef](https://huggingface.co/Cloudflare/clef), 01/10/2026 | Tête de schéma sur les derniers états cachés | Qwen3.8-27B / Qwen3.5-9B | Non indiquée | Apache-2.0 | Non indiquée | Non (GPU Blackwell) | Non indiqué | Non |
| Karpo Decision 31B | [HF MachinePulseAI/karpo-decision-31B](https://huggingface.co/MachinePulseAI/karpo-decision-31B), 05/11/2026 | LLM fine-tuné, couche linéaire qui note 255 codes d'options | Gemma 4 31B | Non indiquée | Apache-2.0 | 05/11/2026 | Non (GPU, 62,5 Go) | Non indiqué | Non |
| Mammoth-1 | [HF baselabs/mammoth-1](https://huggingface.co/baselabs/mammoth-1), 21/10/2026 | LLM post-entraîné, calibration (Brier), option « je ne sais pas » | Qwen3.5-27B, 27 B | Non indiquée | MIT | 21/10/2026 | Non (GPU) | Non indiqué | Non |
| DiffusionGemma 26B-A4B | [HF google/diffusiongemma-26B-A4B-it](https://huggingface.co/google/diffusiongemma-26B-A4B-it) | Modèle de diffusion, un token masqué par question | 26 B (4 B actifs) | Non indiquée | Apache-2.0 | Non indiquée | Non (GPU 24 Go ou Mac) | Non indiqué | Non |

Repères :
- [OpenJev](https://github.com/razorback16/openjev) (Apache-2.0) n'est pas un modèle. C'est un serveur compatible avec l'API de Jev, qui lance chaque modèle dans un conteneur Docker (Laya, Verdict, d1, pplx-decider, Clef…).
- Le [Jev Decision Index](https://huggingface.co/spaces/multimodalart/jev-decision-index) compare les modèles ouverts sur 37 jeux de test. Scores relevés au 21/11/2026 : Jev 1.14 60,2 ; pplx-decider v1.3 67,7 ; Clef 54,9 ; Strands Decider 2B 20,7 ; GLiNER2.5-Decide 10,1 ; Laya 9,2.
- Les modèles de plus de 9 B demandent un GPU de 24 à 96 Go. Ils sont hors de portée de notre poste.

## Critères de choix et modèle retenu

Critères, dans l'ordre :
1. Tourne sur processeur seul, en un temps compatible avec 60 avis et plusieurs essais.
2. Lit le français.
3. Licence des poids ouverte, y compris pour un usage commercial.
4. Renvoie une probabilité par option, pour régler un seuil sur `p_haute`.
5. S'installe avec `pip`, sans serveur à monter.

Seuls Laya, Strands Decider 2B, Verdict, GLiNER2.5-multi-Decide et GLiClass passent le critère 1.

**Modèle retenu : Laya multilingual** (`pip install laya`, checkpoint multilingue).
- Seul modèle qui coche les cinq critères.
- Ses types de question correspondent aux quatre champs : `choice` pour `urgence`, `motif` et `profil`, `noul` (probabilité de « oui ») pour `demande_argent`.
- Les définitions de la grille d'annotation peuvent être passées comme critères de chaque option.

Points de vigilance :
- Score faible au Decision Index (9,2) et résultat proche du hasard en zero-shot sur le jeu « typed-decisions » (0,35) d'après sa fiche.
- Probabilités trop confiantes à la sortie, d'après la fiche : un seuil fixé sur `p_haute` est à mesurer, pas à supposer.

**Second candidat à tester si Laya déçoit : Strands Decider 2B.** Il a un meilleur score au Decision Index (20,7) et tourne sur processeur, mais il est plus lent (1,9 B paramètres) et son support du français n'est pas documenté.

Résultat mesuré en tâche 5 (60 avis, sans entraînement) :
- Laya multilingual : 1 urgence haute sur 10 avec l'option la plus probable ; il faut un seuil de 0,05 pour les trouver toutes, avec 39 fausses alertes sur 50. Inutilisable pour l'urgence.
- Strands Decider 2B : 7 sur 10 avec l'option la plus probable ; 10 sur 10 avec 2 à 4 fausses alertes pour un seuil de 0,25 à 0,30. 7,8 s par avis sur processeur, préchauffage de 10 min au démarrage.

Le second candidat est donc meilleur que le modèle retenu au départ : le score au Decision Index (20,7 contre 9,2) annonçait mieux l'écart que la taille ou la licence.

## Ce que nous n'avons pas pu vérifier

- La qualité en français : aucun modèle ne publie de score sur du français.
- Les temps sur notre poste : les temps annoncés viennent d'autres machines, non précisées.
- La calibration des probabilités sur nos avis.
- Les licences du code de Strands Decider, Kev, d1 et des modèles 27 B : non indiquées sur les pages lues.
- Les scores du Decision Index : ils diffèrent selon les pages et les dates (Laya 6,0 au 06/10, 9,2 au 21/11), et les chiffres de Cloudflare sont auto-déclarés.
- Une partie des informations vient de blogs ([Pinggy, 18/11/2026](https://pinggy.io/blog/best_open_source_jev_alternatives_self_hosted_decision_models/), [eesel, 06/10/2026](https://www.eesel.ai/fr/blog/modeles-de-decision-expliques)) et non des fiches officielles.
