---
title: "Variables, facts, templates et handlers"
description: "Rendre le playbook Apache paramétrable : variables, informations sur la cible, fichiers de configuration générés, rechargement sur changement"
objectives:
  - Définir des variables par groupe et les utiliser dans des tâches
  - Exploiter les facts collectés sur la cible
  - Écrire des conditions (when) et des boucles (loop)
  - Générer un fichier de configuration avec un template Jinja2
  - Recharger un service uniquement quand sa configuration change, avec un handler
competencies:
  - group_vars, debug et priorité des variables
  - Facts (gather_facts, module setup)
  - when et loop
  - Module template et syntaxe Jinja2
  - notify et handlers
---

Au chapitre précédent, toutes les valeurs du playbook étaient écrites en dur : le titre de la
page, les paquets, le contenu des fichiers. Ce chapitre rend le serveur Apache **paramétrable**
et **réactif**, en trois étapes :

1. **les variables** : sortir les valeurs du playbook pour les ranger à part ;
2. **les facts, les conditions et les boucles** : adapter les tâches à la cible ;
3. **les templates et les handlers** : générer la configuration d'Apache, et ne le recharger que
   lorsqu'elle change.

Vous continuez dans le dossier `atelier/apache/` du chapitre précédent, avec le même conteneur
`layers-web1`. Le quiz noté de la dernière étape valide le chapitre. Le conteneur, lui, reste
allumé à la fin : le chapitre suivant le réutilise.
