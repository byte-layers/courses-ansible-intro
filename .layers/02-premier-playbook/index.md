---
title: "Premier playbook"
description: "Transformer un conteneur Debian nu en serveur web Apache, constater l'idempotence, entrevoir les rôles"
objectives:
  - Lire un inventaire au format INI comme YAML, et en écrire un en INI
  - Amorcer Python sur une cible minimale avec le module raw
  - Écrire un playbook qui gère un paquet, un fichier et un service
  - Constater l'idempotence et la correction d'une dérive
  - Extraire des tâches dans un premier rôle
competencies:
  - Structure d'un playbook (play, hosts, tasks)
  - Modules raw, apt, copy et service
  - Idempotence et absence de state dans Ansible
  - Arborescence minimale d'un rôle
---

Dans ce chapitre, vous partez d'un conteneur **`debian:12`** nu et vous en faites un serveur web
Apache, entièrement décrit dans un playbook. L'image est volontairement minimale, pour vous faire
rencontrer un piège classique : **elle n'a pas Python**.

Le chapitre avance en cinq étapes : préparer la cible et son inventaire, amorcer Python, écrire
le playbook Apache, constater l'idempotence, puis extraire un premier rôle. La dernière étape se
termine par le nettoyage et le quiz noté qui valide le chapitre.

Tous les fichiers de ce chapitre vont dans le dossier `atelier/apache/`.
