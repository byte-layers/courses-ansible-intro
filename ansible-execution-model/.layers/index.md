---
title: "Comment Ansible exécute une tâche"
description: "Du poste de contrôle à la cible : l'inventaire et le playbook, le plugin de connexion, le module copié puis lancé en Python sur la cible, les résultats ok, changed et failed, et pourquoi Ansible n'a ni state ni destroy."
tags:
  - bit
  - ansible
  - iac
difficulty: beginner
duration: 10
requires: "0.8.0"
contract:
  goal: "Expliquer comment Ansible exécute une tâche : du poste de contrôle à la cible par un plugin de connexion, le module copié puis lancé en Python, le résultat ok, changed ou failed, et pourquoi Ansible n'a ni state ni destroy."
  level: beginner
  profile: [learner, professional]
  knows: ["la gestion de configuration (configuration-management)", "SSH et Python, de nom"]
  subject: [poste de contrôle, inventaire, hôte, groupe, playbook, play, tâche, module, plugin de connexion, ssh, community.docker.docker, local, collection, Python sur la cible, raw, facts, ok, changed, failed, récap, pas de state]
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-09
---

Ansible configure des machines sans rien y installer à l'avance. Alors que se passe-t-il, concrètement, quand on lance un playbook ? Ce bit suit une tâche, du poste où l'on tape la commande jusqu'à la machine qu'elle configure, et revient avec son résultat.

**Pour qui** : toute personne qui connaît l'idée de la gestion de configuration, présentée dans [La gestion de configuration](https://byte-layers.com/fr/bits/configuration-management), et qui a entendu parler de SSH et de Python.

> 📅 **Sources vérifiées le 9 décembre 2026** : docs.ansible.com.

# Comment Ansible exécute une tâche

## 1 - Le playbook dit quoi, l'inventaire dit où

Tout part du **poste de contrôle** : la machine d'où l'on lance Ansible, un poste de travail ou un job de CI.

```scene
lesson: assets/ansible-execution-model.scene.json
step: inventory
```

Deux fichiers y sont écrits. L'**inventaire** liste les machines à configurer, les **hôtes**, rangés en **groupes** : ici `web` et `db`. Le **playbook**, en YAML, contient un ou plusieurs **plays** ; chaque play vise un groupe (`hosts: web`) et enchaîne des **tâches**. Le moteur, **ansible-core**, croise les deux : les tâches du play partent vers web1 et web2, pas vers db1.

## 2 - Un plugin de connexion par sorte de cible

Pour atteindre une cible, Ansible passe par un **plugin de connexion**.

```scene
lesson: assets/ansible-execution-model.scene.json
step: connection
```

Par défaut, c'est **SSH** : un serveur ou une machine virtuelle. Un conteneur Docker se joint sans SSH, par le plugin `community.docker.docker`, fourni par la **collection** `community.docker`, un paquet de modules et de plugins qu'on installe à part. D'autres plugins joignent Windows (`winrm`) ou le poste lui-même (`local`). La variable `ansible_connection` de l'inventaire choisit le plugin, cible par cible : entre un serveur Linux et un conteneur, le playbook ne change pas. Windows, lui, a ses propres modules (`ansible.windows.win_*`), exécutés en PowerShell et non en Python.

## 3 - Le trajet d'une tâche

Une tâche demande un résultat, par exemple « nginx doit être installé ».

```scene
lesson: assets/ansible-execution-model.scene.json
step: task
```

Chaque tâche appelle un **module** : `apt` pour les paquets, `copy` pour les fichiers, `service` pour les services. Ansible se connecte, **copie** le module sur la cible, le fait exécuter par **Python**, sur la cible, puis lit son résultat en JSON et efface la copie. Rien ne reste : pas d'agent.

> ⚖️ **Remarque.** Une connexion et une copie par tâche, c'est simple, mais lent sur des centaines de tâches. L'option `pipelining` de `ansible.cfg` envoie le module sans fichier temporaire et réduit ces allers-retours.

Au début de chaque play, le module `setup` collecte aussi des informations sur la cible, les **facts** (système, adresses), utilisables dans les tâches.

> ⚠️ **Si la cible n'a pas Python**, comme une image de conteneur minimale, les modules échouent. Le module `raw` fait exception : il envoie une commande shell brute, sans Python, ce qui sert à installer Python d'abord.

## 4 - ok, changed, failed

Trois tâches sur une même cible, et ce qu'elles rapportent.

```scene
lesson: assets/ansible-execution-model.scene.json
step: recap
```

Chaque tâche rend un résultat. **ok** : rien à faire, la cible était déjà conforme. **changed** : le module a corrigé quelque chose. **failed** : la tâche a échoué, et Ansible arrête les tâches suivantes **pour cette cible**, pas pour les autres. Le **récap** de fin (`PLAY RECAP`) compte ces résultats par hôte ; `ok` y inclut les tâches `changed`. Un second passage sans écart affiche `changed=0` : c'est l'idempotence, visible en un coup d'œil.

## 5 - Pas de mémoire, pas de destroy

Ansible ne garde aucune trace de ce qu'il a fait.

```scene
lesson: assets/ansible-execution-model.scene.json
step: nostate
```

Ansible n'a **pas de state** : pas de fichier qui note ce qu'il a créé. À chaque passage, il relit la cible, tâche par tâche. Conséquence : retirer une tâche du playbook ne défait rien, nginx reste installé. Pour l'enlever, on l'écrit, avec une tâche `state: absent`. Il n'existe pas non plus de commande qui détruit « tout ce qu'Ansible a fait », et un paquet installé à la main, absent du playbook, reste invisible.

## 6 - En situation

Sauriez-vous prévoir ce que fait Ansible ?

```quiz
title: "Une tâche Ansible en situation"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Un play commence par hosts: db. L'inventaire contient les groupes web (deux hôtes) et db (un hôte). Combien de machines reçoivent les tâches ?"
    answers:
      - "Une : l'hôte du groupe db"
      - "Trois : tout l'inventaire"
    correct: 1
    explanation: "Le play ne vise que le groupe nommé dans hosts."
  - prompt: "Une cible est un conteneur Docker sans serveur SSH. Comment Ansible le joint-il ?"
    answers:
      - "Impossible sans SSH"
      - "Par le plugin de connexion community.docker.docker, qui passe par Docker"
    correct: 2
    explanation: "Le plugin de connexion change selon la cible ; pour un conteneur, la collection community.docker en fournit un sans SSH."
  - prompt: "Sur une image minimale sans Python, la première tâche apt échoue. Pourquoi ?"
    answers:
      - "Le module est exécuté par Python sur la cible"
      - "apt ne fonctionne qu'en SSH"
    correct: 1
    explanation: "Les modules sont copiés puis lancés par Python sur la cible. Le module raw, qui n'en a pas besoin, sert à l'installer."
  - prompt: "On supprime du playbook la tâche qui installait un paquet, puis on relance. Que devient le paquet ?"
    answers:
      - "Il est désinstallé"
      - "Il reste installé"
    correct: 2
    explanation: "Sans state, Ansible ne sait pas qu'il l'avait installé. Pour le retirer, il faut une tâche avec state: absent."
```

## Récap

- Le **poste de contrôle** lance Ansible ; l'**inventaire** liste les hôtes par groupes, le **playbook** dit quelles tâches appliquer à quel groupe.
- Un **plugin de connexion** joint chaque cible : `ssh` par défaut, `community.docker.docker` pour un conteneur, `local` pour le poste lui-même.
- Pour chaque tâche, Ansible **copie un module** sur la cible, le fait exécuter par **Python**, lit le résultat, efface la copie. Sans Python, seul `raw` fonctionne.
- Chaque tâche rend **ok**, **changed** ou **failed** ; le **récap** les compte par hôte.
- **Pas de state** : retirer une tâche ne défait rien ; on écrit l'inverse (`state: absent`).

> 📖 [Introduction aux playbooks](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_intro.html) · [Les plugins de connexion](https://docs.ansible.com/ansible/latest/plugins/connection.html) · [Le plugin community.docker.docker](https://docs.ansible.com/ansible/latest/collections/community/docker/docker_connection.html) · [Le module raw](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/raw_module.html) · [Les variables de connexion](https://docs.ansible.com/ansible/latest/inventory_guide/connection_details.html)

```ack
J'ai compris
```
