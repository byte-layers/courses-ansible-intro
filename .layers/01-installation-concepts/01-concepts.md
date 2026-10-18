---
title: "Ansible en quelques notions"
description: "Gestion de configuration, architecture, plugin de connexion, vocabulaire"
---

## Qu'est-ce qu'Ansible ?

**Ansible** est un outil de **gestion de configuration** : on décrit l'**état voulu** d'une
machine (paquets installés, services démarrés, fichiers en place) dans des **playbooks**, et
Ansible l'applique. Quatre propriétés le caractérisent, et vous les verrez toutes en pratique
dans ce cours :

| Notion | Ce que ça veut dire |
|---|---|
| **Sans agent** (*agentless*) | aucun logiciel à installer en permanence sur les cibles : Ansible s'y connecte au moment d'agir |
| **Push** | c'est votre poste qui **pousse** la configuration vers les cibles, pas les cibles qui viennent la chercher |
| **Idempotent** | rejouer un playbook ne change rien si l'état est déjà le bon |
| **Déclaratif** | on écrit le résultat attendu (un paquet *présent*, un service *démarré*), pas la suite de commandes |

> 📖 [Documentation Ansible](https://docs.ansible.com/ansible/latest/)

Vous croiserez souvent Ansible aux côtés de **Terraform**. Les deux sont complémentaires :
Terraform **crée** l'infrastructure (machines virtuelles, réseaux, conteneurs), Ansible
**configure** ce qu'il y a dedans (installer, paramétrer, déployer). Autrement dit, Terraform
construit la boîte et Ansible la remplit.

## L'architecture

Ansible est écrit en Python et fonctionne **sans serveur central** : tout part d'un **poste de
contrôle** (*control node*), votre machine ou un runner de CI, qui pousse la configuration vers
les cibles. Le schéma ci-dessous montre ce qui vit sur le poste de contrôle, et ce qui se passe
pour chaque tâche :

```text
   POSTE DE CONTRÔLE (Python)                        CIBLES
  ┌──────────────────────────────┐
  │  ansible-core (le moteur)    │   pour chaque tâche :     ┌──────────────────┐
  │  vos playbooks (.yml)        │   1. se connecter    ───► │ serveur web 1    │
  │  l'inventaire des cibles     │   2. envoyer le module ─► ├──────────────────┤
  │  les collections installées  │   3. l'exécuter      ───► │ serveur web 2    │
  └──────────────────────────────┘   4. relire le résultat   ├──────────────────┤
                                                             │ base de données  │
                                                             └──────────────────┘
```

Voici le rôle de chaque brique :

| Brique | À quoi elle sert |
|---|---|
| **Poste de contrôle** | la machine d'où l'on **lance** Ansible ; il lui faut Python |
| **ansible-core** | le moteur qui lit vos playbooks et orchestre l'exécution |
| **Inventaire** | la **liste des cibles** à configurer, rangées en groupes, avec leurs variables |
| **Module** | une action concrète (`apt`, `service`, `copy`…), **envoyée puis exécutée sur la cible** |
| **Playbook** | un fichier `.yml` qui dit **quoi faire** (les tâches) et **où** (les groupes de l'inventaire) |
| **Plugin** | un point d'extension d'Ansible, dont le **plugin de connexion** (la façon de joindre une cible) |
| **Collection** | un paquet téléchargeable qui apporte des modules et des plugins supplémentaires |

Le déroulé d'une tâche mérite qu'on s'y arrête : le poste de contrôle ouvre une connexion vers la
cible, lui **envoie** le module, le **lance sur place**, puis relit le résultat (renvoyé en JSON).
Rien ne reste installé sur la cible, d'où le « sans agent ». En revanche, la plupart des modules
sont écrits en Python : **la cible doit avoir Python**. Vous rencontrerez ce piège au chapitre
suivant.

## La notion clé : le plugin de connexion

Ansible joint chaque cible grâce à un **plugin de connexion**. Le playbook reste **le même** ;
seule la façon de se connecter change selon la cible. C'est ce qui permet à Ansible de configurer
bien plus que des serveurs Linux :

| Cible | Plugin de connexion | Exemple d'usage |
|---|---|---|
| Serveur ou VM | `ssh` (par défaut) | le cas classique, avec `ansible_host`, `ansible_user`… |
| **Conteneur Docker** (ce cours) | **`community.docker.docker`** | exécuter les tâches dans un conteneur avec `docker exec`, **sans SSH** |
| Équipement réseau (Cisco, Arista…) | `network_cli`, `httpapi` | configurer des switchs et des routeurs comme du code |
| Windows | `winrm`, `psrp` | gérer un parc mixte |
| Pod Kubernetes | `kubernetes.core.kubectl` | exécuter des tâches dans un pod |
| Le poste de contrôle lui-même | `local` | générer des fichiers, appeler une API cloud |

Ce cours cible des **conteneurs** avec `community.docker.docker`. Il vaut mieux commencer ainsi
pour une raison simple : pas de serveur SSH à installer dans les images, pas de clés à gérer.
Ansible passe par la commande `docker exec` pour exécuter ses tâches directement dans le
conteneur. Et le même playbook fonctionnerait contre un vrai serveur en passant la connexion à
`ssh` (avec, le plus souvent, une élévation de privilèges que vous découvrirez au chapitre
suivant).

> 📖 [Plugins de connexion](https://docs.ansible.com/ansible/latest/plugins/connection.html) ·
> [Collection `community.docker`](https://docs.ansible.com/ansible/latest/collections/community/docker/)

## Le vocabulaire de l'exécution

Avant de lancer quoi que ce soit, voici les termes que vous manipulerez dans tout le cours :

| Terme | En une phrase |
|---|---|
| **Tâche** (*task*) | une action unitaire (« installer Apache ») réalisée par un module |
| **Play** | un ensemble de tâches appliqué à un groupe de cibles de l'inventaire |
| **Playbook** | un fichier `.yml` qui contient un ou plusieurs plays : votre recette |
| **Rôle** | un ensemble de tâches rangé et réutilisable (aperçu au chapitre suivant) |

Il existe deux façons de lancer Ansible :

- en **ad hoc**, une seule tâche en ligne de commande : `ansible <groupe> -m <module>`. C'est
  pratique pour tester, par exemple avec un `ping` ;
- avec un **playbook**, des tâches écrites dans un fichier : `ansible-playbook mon-playbook.yml`.
  C'est l'usage normal, car le fichier se versionne dans git.

`ansible-core` ne fournit que les modules de base, nommés `ansible.builtin.*`. Le reste vit dans
des **collections**, à installer depuis **Ansible Galaxy**, le registre public des collections.
C'est justement d'une collection que vous aurez besoin pour parler aux conteneurs.

## Testez-vous

Ce quiz ne compte pas dans la progression : il vous permet de vérifier que les notions sont en
place avant de passer à la pratique.

```quiz
title: Les notions d'Ansible — entraînement
tracksProgress: false
showNotice: false
questions:
  - prompt: Que signifie « Ansible est sans agent » ?
    answers:
      - "Aucun logiciel n'est installé en permanence sur les cibles : Ansible s'y connecte au moment d'agir"
      - "Les cibles n'ont besoin de rien du tout, pas même de Python"
      - "Ansible n'a pas besoin d'être installé sur le poste de contrôle"
    correct: 1
    explanation: |
      Rien ne reste installé sur la cible, mais la plupart des modules sont exécutés en Python
      sur place : la cible doit donc avoir Python. Ansible, lui, est installé sur le poste de
      contrôle.
  - prompt: Vous rejouez un playbook sur une machine déjà dans l'état voulu. Que se passe-t-il ?
    answers:
      - "Ansible réinstalle tout, par sécurité"
      - "Rien ne change : c'est l'idempotence"
      - "Ansible refuse de s'exécuter une seconde fois"
    correct: 2
    explanation: |
      Chaque module vérifie l'état réel avant d'agir et n'agit que si nécessaire. Rejouer un
      playbook est donc sûr.
  - prompt: Pour passer d'un conteneur Docker à un vrai serveur, que faut-il changer en priorité ?
    answers:
      - "Réécrire les tâches du playbook"
      - "Le plugin de connexion de la cible, dans l'inventaire, avec ses paramètres (adresse, utilisateur)"
      - "La version d'ansible-core"
    correct: 2
    explanation: |
      Le playbook décrit l'intention ; le plugin de connexion s'adapte à la cible. On passe de
      `community.docker.docker` à `ssh` (avec l'adresse et l'utilisateur de la machine).
  - prompt: Où se trouvent les modules qui ne sont pas dans ansible.builtin ?
    answers:
      - "Dans des collections, installées depuis Ansible Galaxy"
      - "Sur les cibles, installés par le gestionnaire de paquets"
      - "Dans le playbook lui-même"
    correct: 1
    explanation: |
      `ansible-core` ne fournit que `ansible.builtin.*`. Le reste (Docker, réseau, cloud…) est
      distribué en collections, qu'on installe avec `ansible-galaxy collection install`.
```
