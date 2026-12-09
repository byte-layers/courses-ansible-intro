---
title: "Configurer un premier serveur avec Ansible"
description: "Lab Ansible : installer Ansible et la collection community.docker, joindre un conteneur Debian nu sans SSH, y amorcer Python, installer et démarrer Apache avec un playbook, constater qu'un second passage ne change rien, puis tout défaire par un playbook inverse."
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
  goal: "Installer Ansible et la collection community.docker, joindre un conteneur sans SSH, amorcer Python sur une cible minimale, lancer un playbook qui installe et démarre Apache, constater qu'un second passage ne change rien, puis défaire par un playbook inverse."
  goal_verbs: [install, run, observe]
  level: beginner
  profile: [learner, professional]
  knows: ["la ligne de commande : cd, ls, cat", "Docker : lancer un conteneur, docker ps, docker rm", "lire un fichier YAML"]
  subject: [ansible, ansible-core, ansible-galaxy, collection, community.docker, inventaire, inventory.ini, ansible_connection, ad-hoc, ping, module, raw, playbook, play, hosts, tasks, gather_facts, apt, copy, service, idempotence, changed, récap, "state: absent"]
  scaffold: from-scratch
  scaffold_reason: "On part d'un dossier vide et d'un conteneur nu : installer et lancer avec l'outil se fait de zéro, rien n'est à cacher dans un kit."
  exercise: given
  exercise_reason: "Ansible est nouveau pour ce public et le lab montre sa mécanique (connexion, amorçage, idempotence) : l'inventaire et le playbook sont donnés, l'apprenant les lance, puis change une valeur, relance et observe."
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-09
---

Ansible configure des machines à partir de fichiers que vous écrivez : vous décrivez l'état voulu, un paquet présent, un service démarré, un fichier en place, et Ansible fait ce qui manque. Ce lab le fait tourner sur la cible la plus simple à obtenir : **un conteneur Debian nu** sur votre poste. Ansible y entre sans SSH, par Docker ; tout ce que vous verrez vaut pour un vrai serveur, joint en SSH.

| Étape | Ce que vous faites | Rôle |
|---|---|---|
| 01 | Installer Ansible et la collection Docker | objectif |
| 02 | Démarrer la cible, la joindre, y amorcer Python | objectif |
| 03 | Installer et démarrer Apache avec un playbook | objectif |
| 04 | Rejouer le playbook, à l'identique puis après des changements | trois expériences |
| 05 | Défaire avec un playbook inverse | objectif |

**Niveau** : vous n'avez jamais utilisé Ansible. Vous savez lancer et supprimer un conteneur Docker ([Lancer, configurer et observer un conteneur](https://byte-layers.com/fr/skills/docker-run)), et lire un fichier YAML. **Tous les fichiers vous sont donnés** : vous les créez, vous lancez Ansible, puis vous changez une valeur et observez ce qu'il fait. Écrire vous-même vient dans les labs suivants. Comment Ansible exécute une tâche est expliqué dans le bit [Comment Ansible exécute une tâche](https://byte-layers.com/fr/bits/ansible-execution-model), à lire après ce lab.

**Ce qu'il faut** : un poste macOS, Linux ou Windows avec WSL 2, Docker qui tourne, Python 3.10 ou plus récent et `curl`. Une connexion Internet : Ansible, sa collection et les paquets Debian se téléchargent.

**Vos fichiers** vivent dans `~/byte-layers/ansible/web`. Les labs suivants reprennent ce dossier et le conteneur `layers-web1` : ne les supprimez pas à la fin.

**Sous Windows**, Ansible ne tourne pas directement : tapez les commandes dans un terminal **WSL 2** (Ubuntu), avec Docker Desktop relié à WSL.
