---
title: "Terraform et Ansible face à la même machine"
description: "Terraform et Ansible savent tous deux créer une machine dans le cloud. Ce bit les compare sur la même machine : la créer, prévoir un changement, voir une dérive, la détruire, fournir l'inventaire, puis choisir l'un, l'autre ou les deux."
tags:
  - bit
  - ansible
  - terraform
  - iac
difficulty: intermediate
duration: 10
requires: "0.8.0"
contract:
  goal: "Comparer Terraform et Ansible sur une même machine cloud : ce que chacun sait de ce qui existe, comment il la crée, la change, la détruit, voit une dérive et fournit l'inventaire, puis choisir l'un, l'autre ou les deux."
  level: intermediate
  profile: [learner, professional]
  knows: ["le state de Terraform (terraform-state)", "le modèle d'exécution d'Ansible (ansible-execution-model)"]
  subject: [provisionner, configurer, déclaratif, ordre des tâches, state, sans state, plan, "--check --diff", destroy, play inverse, dérive, inventaire généré, inventaire dynamique, immuable, mutable]
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-09
---

Terraform crée des machines dans le cloud ; Ansible aussi, avec ses modules pour AWS, Azure ou Google Cloud. Alors pourquoi deux outils ? Parce qu'ils ne se souviennent pas de la même façon de ce qu'ils ont fait. Terraform est **déclaratif**, on décrit le résultat et non les commandes, **avec un state**. Chaque tâche Ansible est déclarative aussi, mais le playbook s'exécute **dans l'ordre**, **sans state**. Ce bit pose la même machine devant les deux et regarde ce qui change.

**Pour qui** : toute personne qui connaît le state de Terraform, présenté dans [Le state de Terraform](https://byte-layers.com/fr/bits/terraform-state), et le fonctionnement d'Ansible, présenté dans [Comment Ansible exécute une tâche](https://byte-layers.com/fr/bits/ansible-execution-model).

> 📅 **Sources vérifiées le 9 décembre 2026** : developer.hashicorp.com, docs.ansible.com.

# Terraform et Ansible face à la même machine

## 1 - Créer la même machine

Une machine virtuelle, étiquetée `role=web`, créée une fois par chaque outil.

```scene
lesson: assets/terraform-vs-ansible.scene.json
step: create
```

Terraform crée la machine et inscrit son identifiant dans son **state** : la fois suivante, il sait qu'elle existe. Ansible n'a **pas de state** : sur AWS par exemple, le module `amazon.aws.ec2_instance` cherche d'abord les machines qui portent l'étiquette, puis en crée seulement s'il en manque ; `exact_count: 1` demande qu'il y en ait exactement une. Relancés, les deux ne créent rien de plus, mais l'un se fie à sa mémoire, l'autre à une **étiquette** qu'il ne faut pas oublier.

> ⚖️ **Remarque.** Le state a son prix : un fichier à héberger et partager dans l'équipe (un *backend*), à verrouiller pendant un `apply`, et qui contient parfois des secrets en clair.

## 2 - Voir le changement avant de l'appliquer

On veut une machine plus grande.

```scene
lesson: assets/terraform-vs-ansible.scene.json
step: change
```

`terraform plan` compare le code, le state et le cloud, puis annonce chaque ressource à créer, modifier ou détruire, avant que rien ne bouge. Ansible a un mode proche : `ansible-playbook --check --diff` simule le playbook et montre les différences, **tâche par tâche**, mais seulement pour les modules qui savent simuler. Le plan de Terraform est un bilan d'ensemble ; la simulation d'Ansible dépend de chaque module.

## 3 - Quand quelqu'un touche à la main

Quelqu'un ouvre un port dans la console du cloud, hors de tout outil : c'est une **dérive**.

```scene
lesson: assets/terraform-vs-ansible.scene.json
step: drift
```

Terraform la voit au prochain `plan`, **avant d'agir** : on décide d'annuler le geste ou de l'écrire dans le code. Ansible, relancé, remet la machine dans l'état décrit et marque la tâche `changed`, sans détailler ce qu'il a défait si l'on n'a pas demandé `--diff`. Dans les deux cas, seul ce qui est **décrit dans le code** est surveillé : une ressource créée à la main, que le code ne mentionne pas, échappe aux deux.

## 4 - Tout enlever

La machine ne sert plus.

```scene
lesson: assets/terraform-vs-ansible.scene.json
step: destroy
```

`terraform destroy` lit le state et supprime tout ce que Terraform a créé, dans le bon ordre. Ansible n'a rien noté : on écrit un **play inverse**, avec `state: absent` pour chaque ressource, la machine, son groupe de sécurité, sa paire de clés. Ce que ce play oublie **reste** dans le cloud, et continue d'être facturé.

> ⚠️ **Retirer une tâche du playbook ne supprime rien.** Sans state, Ansible ne sait pas qu'il avait créé la ressource.

## 5 - Qui dit à Ansible où est la machine

Une machine créée dans le cloud reçoit son adresse à la création. Il faut la transmettre à l'outil qui la configure.

```scene
lesson: assets/terraform-vs-ansible.scene.json
step: inventory
```

Première façon : Terraform **génère l'inventaire** d'Ansible à partir de son state, par exemple avec un fichier écrit en sortie. Seconde façon : un **inventaire dynamique**, comme le plugin `amazon.aws.aws_ec2`, interroge le cloud à chaque lancement et range les machines en groupes d'après leurs étiquettes. Il trouve aussi les machines créées par un autre outil, ou à la main, tant qu'elles portent la bonne étiquette.

## 6 - Choisir

Les deux outils se combinent souvent : Terraform crée, Ansible configure. Un dernier critère départage : **immuable** ou **mutable**. Une infrastructure immuable ne se modifie jamais en place : on remplace la machine par une neuve, préparée d'avance, ce qui va bien à Terraform. Une infrastructure mutable se met à jour en place, ce qui va bien à Ansible.

```quiz
title: "Terraform, Ansible, ou les deux ?"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "On veut voir tout ce qui va changer dans l'infrastructure avant d'appliquer quoi que ce soit."
    answers:
      - "Terraform et son plan"
      - "Ansible en mode normal"
    correct: 1
    explanation: "Le plan compare code, state et cloud pour toutes les ressources, avant tout changement."
  - prompt: "On supprime de son code la tâche ou la ressource qui créait une machine, puis on relance. Qui supprime la machine ?"
    answers:
      - "Ansible"
      - "Terraform"
    correct: 2
    explanation: "Terraform voit dans son state une ressource que le code ne décrit plus et la détruit. Ansible, sans state, ne fait rien."
  - prompt: "Des machines sont créées par plusieurs équipes, avec plusieurs outils. Comment Ansible les trouve-t-il toutes ?"
    answers:
      - "Avec un inventaire dynamique qui interroge le cloud"
      - "Avec un inventaire écrit à la main une fois pour toutes"
    correct: 1
    explanation: "L'inventaire dynamique lit le cloud à chaque lancement et groupe les machines par étiquette, quel que soit l'outil qui les a créées."
  - prompt: "On crée des machines, puis on installe et met à jour leurs logiciels en place, régulièrement."
    answers:
      - "Terraform seul"
      - "Terraform pour créer, Ansible pour configurer"
    correct: 2
    explanation: "Créer relève du provisionnement, mettre à jour en place de la gestion de configuration : chaque outil fait ce qu'il fait le mieux."
```

## Récap

- Terraform est **déclaratif, avec un state** ; chaque tâche Ansible est déclarative, mais le playbook s'exécute **dans l'ordre**, **sans state**.
- Pour ne pas recréer une machine, Terraform lit son state ; Ansible la retrouve par une **étiquette** (`exact_count`).
- `terraform plan` annonce tout avant d'agir ; `--check --diff` simule, module par module.
- Une **dérive** : Terraform la montre, Ansible la corrige en relançant, ou la montre avec `--check --diff` quand le module sait simuler. Aucun des deux ne voit ce que le code ne décrit pas.
- `terraform destroy` lit le state ; Ansible a besoin d'un **play inverse** complet.
- L'inventaire vient du state de Terraform ou d'un **inventaire dynamique**. Souvent, Terraform crée et Ansible configure.

> 📖 [Terraform : le state](https://developer.hashicorp.com/terraform/language/state) · [terraform plan](https://developer.hashicorp.com/terraform/cli/commands/plan) · [Le module amazon.aws.ec2_instance](https://docs.ansible.com/ansible/latest/collections/amazon/aws/ec2_instance_module.html) · [L'inventaire dynamique aws_ec2](https://docs.ansible.com/ansible/latest/collections/amazon/aws/aws_ec2_inventory.html) · [Le mode check d'Ansible](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_checkmode.html)

```ack
J'ai compris
```
