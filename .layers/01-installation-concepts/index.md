---
title: "Installation et concepts"
description: "Ce qu'est Ansible, comment il joint ses cibles, et un premier ping vers un conteneur"
objectives:
  - Expliquer ce que font un outil de gestion de configuration et Ansible en particulier
  - Nommer les briques d'Ansible (poste de contrôle, inventaire, module, playbook, collection)
  - Comprendre le rôle du plugin de connexion
  - Joindre un conteneur Docker avec Ansible, sans SSH
competencies:
  - Vocabulaire de base d'Ansible
  - Vérification d'un poste de contrôle Ansible
  - Inventaire minimal et commande ad hoc (ping)
---

Ce chapitre pose les bases : d'abord les **concepts** (une étape à lire, avec un petit quiz pour
vous tester), puis la **pratique** : vérifier votre poste, installer la collection
`community.docker` et faire répondre un conteneur à un `ping` Ansible.

Le quiz noté de la seconde étape valide le chapitre.
