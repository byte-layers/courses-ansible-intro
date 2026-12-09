---
title: "Paramétrer un playbook Ansible"
description: "Lab Ansible : ranger les valeurs d'un playbook dans des variables de groupe, lire les facts de la cible, générer la page et la configuration d'Apache avec des templates Jinja2, et voir un handler ne recharger Apache que quand sa configuration change."
tags:
  - lab
  - ansible
  - configuration-management
difficulty: beginner
duration: 40
introTitle: "Le lab"
requires: "0.4.0"
options:
  allowManualProgress: false
  autoCompleteOnNext: unverifiable
contract:
  goal: "Paramétrer le playbook par des variables de groupe, lire les facts de la cible, générer la configuration d'Apache avec un template Jinja2, et constater qu'un handler ne recharge Apache que si cette configuration change."
  goal_verbs: [run, observe]
  level: beginner
  profile: [learner, professional]
  knows: ["lancer un playbook sur un conteneur (ansible-first-playbook)"]
  subject: [variable, vars, group_vars, host_vars, "-e / --extra-vars", priorité des variables, debug, facts, setup, gather_facts, ansible_os_family, when, loop, package, include_vars, template, Jinja2, filtre, handler, notify]
  scaffold: kit
  scaffold_reason: "Le lab repart du serveur Apache du lab 1 (ou de sa solution, par le rattrapage) : le sujet est ce qu'on y ajoute, pas sa remise en place."
  exercise: given
  exercise_reason: "Variables, facts, templates et handlers se comprennent en les faisant varier : les fichiers sont donnés, chaque 🧪 change une valeur ou le template, relance, et observe ce qui change et ce qui part."
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-09
---

Le playbook du lab [Configurer un premier serveur avec Ansible](https://byte-layers.com/fr/labs/ansible-first-playbook) écrit ses valeurs en dur : le texte de la page est dans la tâche. Pour servir plusieurs sites, ou le même site sur plusieurs serveurs, on sépare **les valeurs** (les variables) **de la façon de faire** (les tâches), et on **génère** les fichiers de configuration à partir de modèles. Ce lab transforme le serveur web dans ce sens, puis observe le mécanisme qui évite de redémarrer un service pour rien : le **handler**.

| Étape | Ce que vous faites | Rôle |
|---|---|---|
| 01 | Retrouver le serveur web du lab précédent | support |
| 02 | Ranger les valeurs dans des variables, lire les facts | objectif |
| 03 | Générer la page et la configuration d'Apache avec des templates | objectif |
| 04 | Faire varier titre, adresse et ligne de commande, observer le handler | quatre expériences |

**Niveau** : vous avez lancé un playbook sur le conteneur `layers-web1`. Comme au lab précédent, **tous les fichiers vous sont donnés** : vous les créez, vous lancez, puis chaque 🧪 change une valeur et vous fait lire ce qu'Ansible a fait.

**Ce qu'il faut** : Ansible, la collection `community.docker`, Docker et `curl`, installés au lab précédent.

**Vos fichiers** vivent dans `~/byte-layers/ansible/web`, le dossier du lab précédent : ce lab y remplace `site.yml` et ajoute `group_vars/` et `templates/`. Le conteneur `layers-web1` reste en place à la fin, pour le lab suivant.
