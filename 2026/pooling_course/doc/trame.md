# Trame du cours — 60 minutes

Le cours part d’un réseau de communautés, présenté sous sa forme brute puis regroupée, pour donner une intuition du pooling. Après un rappel des MPNN et de leurs difficultés, il introduit le cadre SRC (sélection, réduction, connexion), puis compare les méthodes par sélection, affectation souple et affectation dure. Le fil conducteur est de comprendre quelles structures conserver pour la tâche et comment le changement d’échelle peut aider, sans présenter le pooling comme une solution automatique aux limites des MPNN. Les échanges avec les étudiants sont inclus dans les séquences ; les cinq dernières minutes sont réservées aux questions.

| Temps | Séquence | Objectif |
|---|---|---|
| Avant le début | Slide d’introduction en boucle | Accueillir avec le titre et une animation évoquant le pooling. |
| 0–5 min | Exemple introductif et objectifs | Comparer un réseau de communautés brut et regroupé ; donner l’intuition du changement d’échelle et annoncer le déroulé. |
| 5–9 min | Présentation personnelle | Présenter brièvement le parcours de doctorant et l’intérêt pour les structures utiles à l’apprentissage. |
| 9–13 min | Rappel des MPNN | Réactiver le message passing, les tâches sur graphes et le readout. |
| 13–25 min | Difficultés et besoin de changement d’échelle | Distinguer under-reaching, oversmoothing et oversquashing ; motiver une représentation explicite des relations entre groupes. |
| 25–36 min | Intuition et formalisation du pooling avec SRC | Faire proposer un regroupement, puis expliquer sélection, réduction et connexion ; distinguer pooling hiérarchique et global. |
| 36–49 min | Comparaison des méthodes | Comparer Top-k, DiffPool, MinCutPool et MIVSPool sur un même exemple : sélection, affectation souple et affectation dure ; discuter l’information conservée ou perdue. |
| 49–55 min | Synthèse et retour à la tâche | Reprendre l’exemple initial, discuter le choix d’une réduction selon la tâche et vérifier les idées clés avec les étudiants. |
| 55–60 min | Questions | Répondre aux questions et approfondir les points soulevés. |
