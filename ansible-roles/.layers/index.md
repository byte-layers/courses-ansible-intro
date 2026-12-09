---
title: "Structurer un projet Ansible en rôles"
description: "Lab Ansible : découper le playbook en deux rôles, bootstrap_python et apache, ranger chaque fichier à sa place, surcharger une valeur par défaut, rattraper une configuration refusée avec block et rescue, puis installer un rôle et des collections depuis requirements.yml."
tags:
  - lab
  - ansible
  - configuration-management
difficulty: intermediate
duration: 45
introTitle: "Le lab"
requires: "0.4.0"
options:
  allowManualProgress: false
  autoCompleteOnNext: unverifiable
contract:
  goal: "Découper le playbook en deux rôles, bootstrap_python et apache, ranger chaque fichier à sa place, surcharger une valeur par défaut, installer un rôle et des collections depuis requirements.yml, et rattraper une tâche en échec avec block et rescue."
  goal_verbs: [create, configure, run, observe]
  level: intermediate
  profile: [learner, professional]
  knows: ["Ansible Vault (ansible-vault)"]
  subject: [rôle, ansible-galaxy role init, "--init-path", tasks/, handlers/, templates/, defaults/, vars/, meta/, "roles:", priorité des variables, requirements.yml, Ansible Galaxy, block, rescue, always]
  scaffold: kit
  scaffold_reason: "Le playbook du lab 3 est le point de départ ; le geste est de le découper, pas de le réécrire."
  exercise: fill-in
  exercise_reason: "La structure d'un rôle est imposée par Ansible : les fichiers sont donnés à leur place avec leurs clés, l'apprenant remplit ce qui dit où va quoi et ce qui se surcharge."
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-09
---

Le `site.yml` du lab [Protéger un secret avec Ansible Vault](https://byte-layers.com/fr/labs/ansible-vault) fait tout : amorcer Python, installer, protéger, générer, démarrer. Pour le réutiliser sur un autre projet, ou sur une autre machine, on le découpe en **rôles** : des dossiers à la structure imposée, qui rangent tâches, handlers, templates et valeurs par défaut chacun à sa place. Le playbook se réduit alors à une liste de rôles.

| Étape | Ce que vous faites | Rôle |
|---|---|---|
| 01 | Retrouver le projet du lab précédent | support |
| 02 | Créer les squelettes des rôles `bootstrap_python` et `apache` | objectif |
| 03 | Ranger tâches, handler, templates et valeurs par défaut dans les rôles | objectif |
| 04 | Réduire `site.yml` aux rôles, surcharger une valeur par défaut | objectif et deux expériences |
| 05 | Rattraper une configuration refusée avec `block` et `rescue` | objectif et une expérience |
| 06 | Installer un rôle de Galaxy depuis `requirements.yml` | objectif |

**Niveau** : vous avez écrit un playbook avec variables, templates, handler et un secret chiffré. **Les fichiers sont donnés avec leurs clés** : vous remplacez chaque `"____"` en suivant son commentaire. La solution est disponible en dernier recours.

**Ce qu'il faut** : Ansible, Docker, `curl`, Git, et la passphrase `.vault-pass` du lab précédent.

**Vos fichiers** vivent dans `~/byte-layers/ansible/web`. Le lab [Créer et configurer une machine EC2 avec Ansible](https://byte-layers.com/fr/labs/ansible-aws-ec2) reprend les rôles de ce dossier ; la dernière étape propose de supprimer le conteneur `layers-web1`, dont il n'a plus besoin.
