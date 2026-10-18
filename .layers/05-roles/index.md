---
title: "Structurer avec les rôles"
description: "Factoriser le playbook Apache en rôle, comprendre defaults et priorités, déclarer ses dépendances"
objectives:
  - Décrire l'arborescence standard d'un rôle
  - Distinguer defaults/ et vars/
  - Transformer un playbook en rôle réutilisable
  - Déclarer et installer des rôles et collections externes avec requirements.yml
competencies:
  - ansible-galaxy role init
  - defaults/, vars/, handlers/, templates/ et tasks/ d'un rôle
  - Priorité des variables entre defaults, group_vars et -e
  - requirements.yml et ansible-galaxy install
---

Votre playbook a bien grossi : des tâches, deux templates, un handler, des variables, un secret.
Au chapitre 2, vous aviez extrait l'amorçage Python dans un petit rôle à une seule partie. Ce
chapitre fait la même chose **pour de vrai** avec tout le serveur Apache, maintenant qu'il y a des
handlers, des templates et des valeurs par défaut à ranger.

Le chapitre avance en trois étapes : la structure d'un rôle, le refactor du playbook, puis la
réutilisation de rôles et de collections publiés par d'autres. Il se termine par le nettoyage et
le quiz noté.

Vous continuez dans `atelier/apache/`, avec le conteneur `layers-web1` et le fichier
`.vault-pass` du chapitre précédent.
