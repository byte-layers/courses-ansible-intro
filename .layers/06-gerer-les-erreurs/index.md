---
title: "Gérer les erreurs : block, rescue, always"
description: "Regrouper des tâches, prévoir un retour arrière quand l'une échoue, et tracer chaque tentative"
objectives:
  - Regrouper des tâches dans un block
  - Écrire un retour arrière avec rescue, et identifier la tâche qui a échoué
  - Exécuter des tâches dans tous les cas avec always
  - Distinguer block/rescue, ignore_errors et failed_when
competencies:
  - block, rescue, always
  - Variables ansible_failed_task et ansible_failed_result
  - Lecture du PLAY RECAP (failed, rescued)
---

Jusqu'ici, quand une tâche échouait, le playbook s'arrêtait net et laissait la machine dans l'état
où l'échec l'avait trouvée. Ce chapitre montre comment **prévoir l'échec** : regrouper des tâches,
revenir en arrière si l'une d'elles échoue, et garder une trace de chaque tentative.

Il ne dépend que de l'installation faite aux chapitres 1 et 2 : il prépare lui-même son conteneur
et ses fichiers, dans `atelier/erreurs/`. Comptez 25 minutes. La première étape présente le principe, la
seconde le met en pratique sur un changement de configuration d'Apache ; son quiz noté valide le
chapitre.
