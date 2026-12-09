---
title: "La gestion de configuration"
description: "Ce qu'est la gestion de configuration : décrire l'état voulu d'une machine, rattraper la dérive, la distinguer du provisionnement, tirer ou pousser la configuration, avec ou sans agent, et relancer sans rien casser grâce à l'idempotence."
tags:
  - bit
  - ansible
  - iac
difficulty: beginner
duration: 10
requires: "0.8.0"
contract:
  goal: "Expliquer ce qu'est la gestion de configuration, ce qui la distingue du provisionnement, et comment Ansible l'applique : sans agent, en poussant la configuration, de façon idempotente."
  level: beginner
  profile: [learner, professional]
  knows: ["ce qu'est l'infrastructure as code (infrastructure-as-code)", "ce qu'est un serveur, un paquet, un service"]
  subject: [gestion de configuration, état voulu, dérive de configuration, provisionner, configurer, agent, push, pull, agentless, idempotence, Ansible, Puppet, Salt]
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-09
---

Installer nginx sur un serveur, déposer son fichier de configuration, démarrer le service : à la main, c'est dix minutes. Sur trente serveurs, refait à chaque mise à jour, c'est une source d'oublis et de différences que personne ne voit. La **gestion de configuration** confie ce travail à un outil, à partir d'une description écrite une fois.

**Pour qui** : toute personne qui sait ce qu'est un serveur, un paquet et un service, et qui connaît l'idée de l'infrastructure as code, présentée dans [L'infrastructure as code avec Terraform](https://byte-layers.com/fr/bits/infrastructure-as-code).

> 📅 **Sources vérifiées le 9 décembre 2026** : docs.ansible.com, puppet.com, docs.saltproject.io.

# La gestion de configuration

## 1 - L'état voulu d'une machine

Un serveur web doit avoir nginx installé, son fichier `site.conf` à jour et le service démarré.

```scene
lesson: assets/configuration-management.scene.json
step: desired
```

On écrit ces trois exigences dans un fichier : c'est l'**état voulu** de la machine. L'outil de gestion de configuration le lit, regarde ce qui existe sur la machine, élément par élément, et ne corrige que les **écarts** : un paquet absent, un fichier ancien, un service arrêté. On ne lui dit pas quelles commandes taper, on lui dit ce qui doit être vrai.

> 💡 **« Terraform gère un état, Ansible non » ?** Le mot « état » désigne deux choses. L'**état voulu**, c'est ce fichier : les deux outils en ont un, le code Terraform comme le playbook Ansible. Le **state** de Terraform est autre chose : un **registre** où il note ce qu'il a créé, par exemple « la machine `web` du code, c'est l'instance `i-0abc` ». Ansible n'a pas de registre : à chaque lancement, il interroge la machine elle-même, qui fait foi, et la compare à l'état voulu. Relancé, il ne corrige donc que ce qui manque, sans rien avoir noté (la section 5 y revient) ; et ce qu'on a retiré du fichier, il ne le voit plus, donc il ne le supprime pas.

## 2 - La dérive de configuration

Trois serveurs identiques, configurés le même jour.

```scene
lesson: assets/configuration-management.scene.json
step: drift
```

Avec le temps, une retouche à la main pour dépanner, une mise à jour faite sur un seul serveur, et les machines ne se ressemblent plus. Cet écart silencieux est la **dérive de configuration** : un serveur se comporte autrement que les autres, et personne ne sait plus pourquoi. Réappliquer l'état voulu fait disparaître les écarts, **sur ce que le fichier décrit** : un paquet installé à la main et absent du fichier reste là.

## 3 - Créer la machine, puis la remplir

Une machine passe par deux métiers avant de servir.

```scene
lesson: assets/configuration-management.scene.json
step: provision
```

Le **provisionnement** crée l'infrastructure : la machine, son réseau, son disque. C'est historiquement le métier de Terraform, mais Ansible sait aussi le faire. La **gestion de configuration** règle l'intérieur : paquets, fichiers, services, comptes. C'est le terrain d'Ansible, de Puppet ou de Salt. Les deux se suivent, et le fichier d'état voulu sert à chaque machine nouvelle : une machine remplacée se reconfigure à l'identique.

## 4 - Tirer la configuration, ou la pousser

L'état voulu doit voyager jusqu'aux machines. Deux familles d'outils s'y prennent différemment.

```scene
lesson: assets/configuration-management.scene.json
step: pushpull
```

Avec Puppet ou Chef, un **agent**, un programme installé sur chaque machine, demande régulièrement sa configuration à un serveur et l'applique : la machine la **tire** (*pull*). Salt a aussi un agent sur chaque machine, mais c'est son serveur qui lui **pousse** les ordres, par une connexion ouverte en permanence. Ansible n'installe **aucun agent** (*agentless*) : on lance l'outil depuis un **poste de contrôle**, qui se connecte aux machines, en SSH le plus souvent, et leur **pousse** les tâches (*push*).

> ⚖️ **Remarque.** Sans agent, il n'y a rien à installer ni à mettre à jour sur les cibles, mais rien ne se passe tant qu'on ne lance pas l'outil. Avec un agent, la machine se corrige seule, à intervalle régulier, au prix d'un programme à maintenir partout.

## 5 - Relancer sans rien casser

Le même fichier, lancé deux fois sur la même machine.

```scene
lesson: assets/configuration-management.scene.json
step: idempotent
```

Au premier passage, l'outil corrige trois écarts : trois **changements**. Au second, tout est déjà conforme : aucun changement. Un outil qui donne le même résultat, qu'on le lance une fois ou dix, est **idempotent**. C'est ce qui rend la gestion de configuration sûre : on relance après chaque modification du fichier, ou simplement pour vérifier, sans craindre de tout réinstaller.

## 6 - En situation

Sauriez-vous reconnaître chaque situation ?

```quiz
title: "La gestion de configuration en situation"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Créer quatre machines virtuelles et leur réseau chez un fournisseur de cloud."
    answers:
      - "Du provisionnement"
      - "De la gestion de configuration"
    correct: 1
    explanation: "On crée l'infrastructure elle-même : c'est du provisionnement, le terrain d'un outil comme Terraform."
  - prompt: "Un serveur sur dix a un fichier de configuration modifié à la main il y a six mois. Comment s'appelle cet écart ?"
    answers:
      - "Une dérive de configuration"
      - "Un échec de provisionnement"
    correct: 1
    explanation: "Le serveur ne correspond plus à l'état voulu, sans que personne ne l'ait décidé : c'est une dérive."
  - prompt: "Un outil se connecte aux machines en SSH quand on le lance, sans rien installer dessus. Quel modèle ?"
    answers:
      - "Pull, avec un agent"
      - "Push, sans agent"
    correct: 2
    explanation: "Le poste de contrôle pousse les tâches au moment où on lance l'outil : c'est le modèle d'Ansible."
  - prompt: "On relance une configuration déjà appliquée, sans rien changer au fichier. Qu'attend-on ?"
    answers:
      - "Que l'outil réinstalle tout, par sécurité"
      - "Aucun changement : tout est déjà conforme"
    correct: 2
    explanation: "Un outil idempotent ne corrige que les écarts ; sans écart, il ne change rien."
```

## Récap

- La **gestion de configuration** décrit l'**état voulu** d'une machine (paquets, fichiers, services) et laisse un outil corriger les écarts.
- L'**état voulu** est le fichier ; le **state** de Terraform est un registre de ce qu'il a créé. Sans registre, Ansible relit la machine à chaque lancement.
- La **dérive de configuration** est l'écart qui s'installe avec le temps ; réappliquer l'état voulu la rattrape, sur ce que le fichier décrit.
- Le **provisionnement** crée les machines, la gestion de configuration les remplit : deux métiers qui se suivent.
- **Pull** : un agent sur chaque machine tire sa configuration (Puppet, Chef). **Push** : un poste de contrôle la pousse, **sans agent** (Ansible).
- Un outil **idempotent** ne change rien quand tout est conforme : on peut le relancer sans crainte.

Comment Ansible exécute ses tâches, de la connexion au résultat : [Comment Ansible exécute une tâche](https://byte-layers.com/fr/bits/ansible-execution-model).

> 📖 [Ansible : introduction](https://docs.ansible.com/ansible/latest/getting_started/introduction.html) · [Glossaire Ansible : idempotence](https://docs.ansible.com/ansible/latest/reference_appendices/glossary.html#term-Idempotency) · [Puppet : architecture agent et serveur](https://www.puppet.com/docs/puppet/8/architecture.html) · [Salt : vue d'ensemble](https://docs.saltproject.io/salt/user-guide/en/latest/topics/overview.html)

```ack
J'ai compris
```
