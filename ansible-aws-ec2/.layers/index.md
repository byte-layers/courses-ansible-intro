---
title: "Créer et configurer une machine EC2 avec Ansible"
description: "Lab Ansible sur AWS : créer une machine EC2 gratuite à Paris avec la collection amazon.aws, la retrouver par un inventaire dynamique, la configurer en SSH avec le rôle apache rendu multi-distribution, puis la détruire par un playbook inverse."
tags:
  - lab
  - ansible
  - aws
  - cloud
difficulty: intermediate
duration: 60
introTitle: "Le lab"
requires: "0.4.0"
options:
  allowManualProgress: false
  autoCompleteOnNext: unverifiable
contract:
  goal: "Créer une machine EC2 avec Ansible, la retrouver par un inventaire dynamique, la configurer en SSH avec le rôle apache rendu multi-distribution, puis la détruire par un playbook inverse."
  goal_verbs: [install, configure, run, connect, observe, deploy]
  level: intermediate
  profile: [learner, professional]
  knows: ["un compte AWS et une clé d'accès dans un profil (terraform-aws-ec2 ou équivalent)", "SSH : clé, connexion", "les rôles Ansible (ansible-roles)"]
  subject: [amazon.aws, boto3, ec2_key, ec2_security_group, ec2_instance, exact_count, tags, Owner, "hosts: localhost", inventaire dynamique, aws_ec2, keyed_groups, "ansible-inventory --graph", ansible_user, ec2-user, become, dnf, package, include_vars, "state: absent"]
  scaffold: kit
  scaffold_reason: "Le rôle apache du lab 4 est repris, puis rendu multi-distribution ; les fichiers AWS sont donnés, à lancer et à faire varier."
  exercise: given
  exercise_reason: "Le sujet est le chemin de l'API à l'inventaire puis à SSH, pas la syntaxe des modules AWS : le code donné laisse le temps de prédire, lancer et observer ; quatre blancs portent sur ce qui change d'un apprenant ou d'un système à l'autre (le nom de l'apprenant, le paquet et le groupe d'Apache sous RedHat), et une partie finale moins guidée fait passer à deux machines."
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-13
---

Ansible configure d'habitude des machines qui existent déjà, comme le conteneur Debian du lab [Structurer un projet Ansible en rôles](https://byte-layers.com/fr/labs/ansible-roles). Il sait aussi **créer** l'infrastructure : une machine, son pare-feu, sa clé SSH, chez un fournisseur de cloud. Ce lab le fait sur AWS, avec une machine **EC2** de l'offre gratuite à Paris, puis la configure avec le rôle `apache` de ce lab, cette fois en **SSH** et sur **Amazon Linux**. Le même rôle, rendu multi-distribution, sert le conteneur Debian et la machine cloud. En équipe, c'est souvent Terraform qui crée les machines ; Ansible seul suffit quand on veut un seul outil pour créer et configurer quelques machines, comme ici.

```mermaid
flowchart LR
    P["Votre poste<br/>Ansible + boto3"] -- "API AWS<br/>(provision.yml)" --> A["AWS eu-west-3<br/>clé, pare-feu, machine"]
    P -- "inventaire dynamique<br/>(aws_ec2.yml)" --> A
    P -- "SSH ec2-user<br/>(site.yml)" --> M["Machine EC2<br/>Amazon Linux 2023 + Apache"]
```

| Étape | Ce que vous faites | En plus |
|---|---|---|
| 01 | Préparer le poste : boto3, la collection AWS, le projet, une clé SSH | une expérience 🧪 |
| 02 | Créer la clé, le pare-feu et la machine avec Ansible | une expérience 🧪 |
| 03 | Retrouver la machine par un inventaire dynamique | une expérience 🧪 |
| 04 | Rendre le rôle `apache` multi-distribution | la seule partie reprise à modifier |
| 05 | Configurer la machine en SSH, tester la page | deux expériences 🧪 |
| 06 | À vous : passer à deux machines | une consigne seule, moins guidée |
| 07 | Tout détruire par un playbook inverse | une expérience 🧪 |

**Comment se passe le lab** : les fichiers sont **donnés**. Vous les créez en lançant la commande qui les écrit, puis vous les lancez, et chaque partie vous fait **prédire** un résultat, le **constater**, puis faire varier une valeur. Quatre valeurs sont à trouver, marquées `____` : votre nom (deux fois) et deux noms propres à Amazon Linux, au fichier de l'étape 04. L'étape 06 ne donne qu'une consigne : vous y faites seul ce que les étapes précédentes ont montré.

**Niveau** : vous avez écrit des rôles Ansible, vous savez vous connecter en SSH avec une clé, et vous avez un accès AWS.

**Ce qu'il faut** : Ansible, Python, `ssh`, `curl`, le dossier `~/byte-layers/ansible/web` du lab précédent (ou son rattrapage), et un **accès AWS** dans `~/.aws/credentials` : une clé d'accès d'un utilisateur IAM qui a le droit de gérer EC2, comme à l'étape 01 du lab [Créer une machine EC2 gratuite avec Terraform](https://byte-layers.com/fr/labs/terraform-aws-ec2), ou celle d'un compte de formation.

**Ce que ça coûte** : rien dans l'offre gratuite d'AWS ou sur un compte de formation, si vous allez jusqu'à l'étape 07, qui détruit tout. Une machine oubliée continue de tourner, et de compter.

**Vos fichiers** vivent dans `~/byte-layers/ansible/ec2`. La clé SSH du lab est dans `~/.ssh/byte-layers-ansible` ; la dernière étape dit comment la retirer.
