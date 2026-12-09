---
title: "Où ranger un secret d'infrastructure"
description: "Mot de passe, jeton, clé : pourquoi un secret commité est publié pour de bon, comment le chiffrer dans le dépôt avec Ansible Vault ou SOPS, où garder la clé qui ouvre les autres, et quand passer à un coffre central comme HashiCorp Vault ou AWS Secrets Manager."
tags:
  - bit
  - ansible
  - security
difficulty: beginner
duration: 10
requires: "0.8.0"
contract:
  goal: "Choisir où ranger un secret d'infrastructure (mot de passe, jeton, clé) : chiffré dans le dépôt, dans une variable de la CI ou dans un coffre central, et savoir qui garde la clé qui ouvre les autres."
  level: beginner
  profile: [learner, professional]
  knows: ["Git : un dépôt, un commit, l'historique", "ce qu'est un pipeline de CI"]
  subject: [secret, en clair, historique Git, chiffrement, clé de chiffrement, secret zéro, Ansible Vault, SOPS, variable CI masquée, variable de type File, coffre de secrets, HashiCorp Vault, AWS Secrets Manager, secret dynamique, rotation, audit, moindre privilège]
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-09
---

Une configuration d'infrastructure a besoin de **secrets** : le mot de passe d'une base de données, un jeton d'API, une clé privée. Le code, lui, vit dans un dépôt Git, partagé, cloné, sauvegardé. Ranger les deux au même endroit sans précaution, c'est publier le secret. Ce bit passe en revue les endroits possibles, du plus simple au plus outillé, et ce que chacun protège vraiment.

**Pour qui** : toute personne qui sait ce qu'est un dépôt Git, un commit et un pipeline de CI.

> 📅 **Sources vérifiées le 9 décembre 2026** : docs.github.com, docs.ansible.com, getsops.io, docs.gitlab.com, developer.hashicorp.com, docs.aws.amazon.com.

# Où ranger un secret d'infrastructure

## 1 - Un secret commité est publié pour de bon

Un mot de passe de base de données part dans un commit, par erreur.

```scene
lesson: assets/secrets-management.scene.json
step: history
```

On le retire au commit suivant : le fichier est propre, mais l'**historique** garde l'ancien commit, et `git log -p` le montre à qui le demande. Chaque clone, chaque fork, chaque sauvegarde en a une copie. On peut réécrire l'historique sur le serveur, mais on ne sait pas qui a vu le secret entre-temps, ni qui le garde dans l'historique de son clone local : ces copies échappent au nettoyage. Le seul remède sûr est la **rotation** : changer le mot de passe, pour que celui qui a fuité ne vaille plus rien.

> ⚠️ **Un dépôt privé ne protège pas mieux.** Tous ceux qui y ont accès, aujourd'hui et demain, et tous les outils branchés dessus, lisent l'historique entier.

## 2 - Chiffrer le secret dans le dépôt

Première solution : garder le secret dans le dépôt, mais **chiffré**.

```scene
lesson: assets/secrets-management.scene.json
step: encrypt
```

**Ansible Vault**, fourni avec Ansible, chiffre un fichier entier ou une seule valeur avec une passphrase. **SOPS**, indépendant d'Ansible, chiffre les valeurs d'un fichier YAML ou JSON en laissant les clés lisibles, avec une clé age, PGP ou celle d'un service de clés du cloud. Le fichier chiffré se versionne comme le reste ; au déploiement, l'outil le déchiffre en mémoire. Le secret est à l'abri, tant que la **clé de chiffrement**, elle, ne fuit pas.

> ⚖️ **Remarque.** Avec Ansible Vault, toute l'équipe partage la même passphrase : quand quelqu'un part, il faut la changer et rechiffrer les fichiers. SOPS accepte une clé par personne : on retire seulement la sienne.

## 3 - La clé qui ouvre les autres

Chiffrer ne fait pas disparaître le problème : il reste une clé à ranger.

```scene
lesson: assets/secrets-management.scene.json
step: zero
```

Pour une personne, la passphrase peut n'être écrite nulle part : l'outil la **demande à chaque lancement**, et elle la tape. Elle peut aussi être dans un fichier du poste, hors du dépôt et listé dans `.gitignore`. Pour un pipeline, dans une **variable de la CI** : **masquée** pour ne pas apparaître dans les journaux, et, sur GitLab par exemple, protégée pour ne servir qu'aux branches protégées, et de **type File** quand l'outil attend un fichier. Il y a toujours une première clé à protéger autrement que par chiffrement : c'est le **secret zéro**.

## 4 - Un coffre central de secrets

Quand les secrets se multiplient, on les sort du dépôt et on les demande au moment d'en avoir besoin.

```scene
lesson: assets/secrets-management.scene.json
step: vault
```

Un **coffre de secrets**, comme **HashiCorp Vault** (ou son fork libre OpenBao) ou, dans le cloud, **AWS Secrets Manager**, garde les secrets et les donne à qui prouve son identité. Une politique applique le **moindre privilège** : ce job lit cette base, rien d'autre. Chaque lecture est inscrite au journal d'**audit**. Le coffre sait aussi faire la **rotation** des mots de passe ; Vault et OpenBao créent même des **secrets dynamiques** : un identifiant fabriqué à la demande, qui expire seul au bout d'une heure.

> ⚖️ **Remarque.** Un coffre est un service de plus à faire tourner, sauvegarder et rendre disponible. Il ne supprime pas le secret zéro : le job doit encore prouver qui il est, par un jeton fourni par la CI ou par le rôle de sa machine dans le cloud.

## 5 - Choisir

Aucune solution n'est la meilleure partout ; tout dépend du nombre de secrets et de qui en a besoin.

```quiz
title: "Où ranger ce secret ?"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Un jeton d'API a été poussé dans un commit hier, puis retiré ce matin. Que faut-il faire d'abord ?"
    answers:
      - "Rien : le fichier est propre"
      - "Révoquer le jeton et en créer un nouveau"
    correct: 2
    explanation: "L'ancien commit garde le jeton, et des clones existent déjà. Seule la rotation le rend inutile."
  - prompt: "Une petite équipe a trois mots de passe pour un playbook Ansible et veut les garder avec le code."
    answers:
      - "Les chiffrer dans le dépôt avec Ansible Vault ou SOPS"
      - "Monter un coffre central dédié"
    correct: 1
    explanation: "Peu de secrets, une seule équipe : le chiffrement dans le dépôt suffit, avec la clé rangée hors du dépôt."
  - prompt: "Un pipeline doit déchiffrer ces fichiers. Où ranger la passphrase ?"
    answers:
      - "Dans une variable de la CI, masquée et protégée"
      - "Dans un fichier du dépôt, à côté des secrets"
    correct: 1
    explanation: "La clé ne va jamais avec ce qu'elle ouvre. La variable de CI, masquée et protégée, est le secret zéro du pipeline."
  - prompt: "Vingt services lisent la même base ; on veut savoir qui y accède et changer les mots de passe souvent."
    answers:
      - "Un fichier chiffré par service"
      - "Un coffre central, avec audit et rotation"
    correct: 2
    explanation: "Beaucoup de consommateurs, un besoin d'audit et de rotation : c'est le terrain d'un coffre comme HashiCorp Vault ou AWS Secrets Manager."
```

## Récap

- Un secret **commité** reste dans l'**historique** et dans chaque copie du dépôt : on le **change**, on ne se contente pas de l'effacer.
- **Ansible Vault** et **SOPS** chiffrent les secrets dans le dépôt ; le fichier chiffré se versionne.
- La clé qui ouvre les secrets, le **secret zéro**, vit ailleurs : tapée à chaque lancement, un fichier hors du dépôt, une **variable de CI masquée**, de type File au besoin.
- Un **coffre central** (HashiCorp Vault, AWS Secrets Manager) donne les secrets à qui prouve son identité, avec **moindre privilège**, **audit** et **rotation** ; Vault et OpenBao ajoutent les **secrets dynamiques**.
- Peu de secrets et une équipe : chiffrer dans le dépôt. Beaucoup de consommateurs et un besoin d'audit : un coffre.

> 📖 [GitHub : retirer des données sensibles d'un dépôt](https://docs.github.com/fr/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository) · [Ansible Vault](https://docs.ansible.com/ansible/latest/vault_guide/index.html) · [SOPS](https://getsops.io/docs/) · [GitLab CI : variables](https://docs.gitlab.com/ci/variables/) · [HashiCorp Vault](https://developer.hashicorp.com/vault/docs/what-is-vault) · [AWS Secrets Manager](https://docs.aws.amazon.com/secretsmanager/latest/userguide/intro.html)

```ack
J'ai compris
```
