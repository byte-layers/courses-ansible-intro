---
title: "Les secrets : Ansible Vault"
description: "Chiffrer un mot de passe dans le dépôt, s'en servir pour protéger une page, et le fournir à l'exécution"
objectives:
  - Expliquer pourquoi un secret ne doit jamais être en clair dans un dépôt
  - Chiffrer une variable avec ansible-vault encrypt_string
  - Fournir le mot de passe du vault à l'exécution, en interactif ou par fichier
  - Situer Ansible Vault face à un serveur de secrets comme HashiCorp Vault
competencies:
  - ansible-vault (encrypt_string, create, edit, view, rekey)
  - --ask-vault-pass et --vault-password-file
  - Module community.general.htpasswd
  - Gestion du mot de passe du vault en CI
---

Vos variables sont désormais rangées dans `group_vars/web.yml`, un fichier destiné à être
versionné.
Certaines valeurs, pourtant, sont **sensibles** : un mot de passe, un jeton d'API. Les écrire en
clair dans un dépôt, c'est les donner à quiconque peut le lire, et pour toujours, puisque
l'historique de git les garde.

La réponse d'Ansible est **Ansible Vault** : il chiffre les valeurs sensibles **dans** le dépôt,
et ne les déchiffre qu'au moment de l'exécution. Ce chapitre en pose le principe, puis l'applique
à un cas concret : protéger la page de `layers-web1` par un mot de passe chiffré.

Vous continuez dans `atelier/apache/`, avec le conteneur `layers-web1` du chapitre précédent.
