# Recommandation : brique d'analyse de priorité des avis

Pour : Karim — Rédigé par : Wassim — 9 décembre 2026

Chiffres mesurés sur 60 avis annotés, dont 10 urgences hautes. Détail dans `notebooks/02_evaluation.ipynb`.

<!-- toc -->
## Sommaire

- [En une phrase](#en-une-phrase)
- [Modèle retenu, champ par champ](#modèle-retenu-champ-par-champ)
- [Ce qu'on ne peut pas promettre](#ce-quon-ne-peut-pas-promettre)
- [Coût](#coût)
- [Ce qu'il faut prévoir autour](#ce-quil-faut-prévoir-autour)
<!-- /toc -->

## En une phrase

Gemma 4 E2B, servi en local par Ollama, remplit les quatre champs en 2 secondes par avis sur un poste sans GPU et a trouvé les 10 urgences du jeu de test sans fausse alerte ; ces chiffres restent à confirmer sur des avis neufs avant tout engagement.

## Modèle retenu, champ par champ

Un seul modèle et un seul appel par avis : Gemma 4 E2B (`gemma4:e2b-it-q4_K_M`), consigne v4, température 0, sortie JSON imposée.

| Champ | Modèle et réglage | Ce qu'on peut promettre (chiffres) |
|---|---|---|
| Urgence | Gemma 4 E2B | 10 urgences hautes trouvées sur 10. Aucune fausse alerte sur 50 avis non urgents. |
| Motif | Gemma 4 E2B, même appel | Bon motif pour 43 avis sur 60 (72 %). |
| Profil | Gemma 4 E2B, même appel | Bon profil pour 52 avis sur 60 (87 %). Un profil est inventé pour 1 avis sur 33 qui n'en donnent pas. |
| Demande d'argent | Gemma 4 E2B, même appel | 10 demandes trouvées sur 10. 1 fausse détection sur 50. |

Modèles écartés :

- Olala, consigne v4 (5,3 s par avis) : 10 urgences sur 10 et 1 fausse alerte. Il reconnaît mieux le niveau `moyenne` (22 plaintes sur 25) et le motif `sante` (4 sur 4). Il est deux fois plus lent et invente un profil pour 8 avis sur 33. À reprendre si le niveau `moyenne` doit déclencher une action.
- Strands Decider 2B (modèle de décision, 7,8 s par avis) : 7 urgences sur 10, ou 10 avec 4 fausses alertes en abaissant le seuil.
- Laya (modèle de décision, 0,5 s par avis) : 1 urgence trouvée sur 10.

## Ce qu'on ne peut pas promettre

- **Zéro urgence ratée.** Avec 10 urgences dans le test, le taux réel se situe entre 72 % et 100 % (intervalle à 95 %).
- **Zéro fausse alerte.** Aucune sur 50 avis, mais le taux réel peut atteindre 7 %. La limite de 10 fausses alertes par jour serait alors atteinte vers 140 avis non urgents par jour.
- **Un niveau `moyenne` fiable.** 11 plaintes `moyenne` sur 25 sont classées `basse` : des plaintes sérieuses sans demande d'argent (cafards, bruit, attente). Seul le niveau `haute` peut déclencher une action.
- **Le motif `sante`.** 2 avis sur 4 sont trouvés. Les deux autres restent classés en urgence `haute`.
- **Les mêmes chiffres sur des avis neufs.** La consigne a été réglée sur ces 60 avis, pour Olala. Gemma n'a été lancé qu'une fois.
- **Un profil pour chaque avis.** 33 avis sur 60 ne disent pas qui écrit. Le chiffre de 87 % est incertain : 6 annotations de profil contredisent le texte de l'avis.
- **Un motif pour les problèmes de sécurité** (gaz, intrusion). La grille n'a pas de catégorie pour eux.
- **Le même comportement** sur des avis longs, dans une autre langue, ou après un changement de consigne ou de modèle.

## Coût

- Temps par avis : 2,3 s (processeur i5 à 8 cœurs, 15 Go de mémoire, sans GPU).
- Volume quotidien : non communiqué. 1 000 avis prennent 38 min sur un poste. Un poste traite jusqu'à 37 000 avis par jour.
- Énergie pour 1 000 avis : environ 29 Wh. C'est une estimation, avec 45 W supposés à pleine charge, non mesurés.
- Aucun service en ligne. Le modèle occupe 4,6 Go sur le disque et 5 Go de mémoire.

## Ce qu'il faut prévoir autour

- **Licence.** Celle de Gemma 4 est à vérifier avant un usage commercial.
- **Relecture humaine.** Chaque alerte est lue par une personne. Chaque semaine, 50 avis non signalés sont relus pour compter les urgences ratées.
- **Un nouveau jeu de test avant la mise en service.** Au moins 200 avis jamais utilisés pour régler la consigne, dont 30 urgences hautes, annotés par deux personnes.
- **Une consigne adaptée à Gemma.** Elle est à écrire et à mesurer sur ce nouveau jeu, pour relever le niveau `moyenne`.
- **Suivi dans le temps.** Chaque semaine : nombre d'alertes, de fausses alertes et d'urgences ratées. Les 60 avis sont repassés à chaque changement de consigne ou de modèle.
- **Limites du jeu de test.** 60 avis fictifs, annotés par une seule personne, 10 urgences. Les urgences y pèsent 17 %, plus que dans le flux réel.
