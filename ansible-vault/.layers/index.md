---
title: "Protéger un secret avec Ansible Vault"
description: "Lab Ansible : chiffrer un mot de passe avec Ansible Vault, s'en servir pour protéger une page Apache par authentification Basic, lancer le playbook avec la passphrase sans jamais la versionner, et déclarer les collections dans requirements.yml."
tags:
  - lab
  - ansible
  - security
difficulty: intermediate
duration: 40
introTitle: "Le lab"
requires: "0.4.0"
options:
  allowManualProgress: false
  autoCompleteOnNext: unverifiable
contract:
  goal: "Chiffrer un mot de passe avec Ansible Vault, s'en servir pour protéger une page Apache par authentification Basic, lancer le playbook sans jamais versionner la passphrase, et déclarer les collections nécessaires dans requirements.yml."
  goal_verbs: [secure, configure, run, observe]
  level: intermediate
  profile: [learner, professional]
  knows: ["variables, templates et handlers (ansible-variables-templates)", "Git : .gitignore"]
  subject: [Ansible Vault, ansible-vault, encrypt_string, "!vault", passphrase, "--ask-vault-pass", "--vault-password-file", community.general, htpasswd, .htaccess, AllowOverride, requirements.yml, variable CI de type File]
  scaffold: kit
  scaffold_reason: "Le serveur paramétré du lab 2 est le point de départ ; le lab y ajoute la protection et le secret."
  exercise: fill-in
  exercise_reason: "Le playbook et le template sont donnés avec leurs clés ; l'apprenant remplit les valeurs qui sont le sujet (variable chiffrée, module, fichier de mot de passe), chacune avec l'endroit où la trouver : il avance vite et décide ce qui compte."
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-09
---

Le serveur web du lab [Paramétrer un playbook Ansible](https://byte-layers.com/fr/labs/ansible-variables-templates) est ouvert à tous. Vous le protégez par un mot de passe. Ce mot de passe est une variable comme une autre, mais il ne peut pas vivre en clair dans un dépôt Git : vous le **chiffrez** avec **Ansible Vault**, qui le déchiffre au moment de l'exécution. Où ranger un secret, et pourquoi la clé qui le chiffre est le vrai problème, est expliqué dans le bit [Où ranger un secret d'infrastructure](https://byte-layers.com/fr/bits/secrets-management).

| Étape | Ce que vous faites | Rôle |
|---|---|---|
| 01 | Retrouver le serveur web, en faire un dépôt Git | support |
| 02 | Créer la passphrase du coffre, hors de Git ; chiffrer le mot de passe | objectif |
| 03 | Protéger la page : collections, playbook | objectif |
| 04 | Lancer sans puis avec la passphrase, tester la page | trois expériences |

**Niveau** : vous avez paramétré un playbook avec des variables, des templates et un handler. Ici, **les fichiers sont donnés avec leurs clés** : vous remplacez chaque valeur `"____"`, en suivant le commentaire qui dit où la trouver. La solution est disponible en dernier recours.

**Ce qu'il faut** : Ansible, Docker, `curl` et Git, dont vous savez faire un commit ([Premiers commits](https://byte-layers.com/fr/skills/git-first-commits)).

**Vos fichiers** vivent dans `~/byte-layers/ansible/web`, le dossier des labs précédents. Le conteneur `layers-web1` reste en place à la fin, pour le lab suivant.
