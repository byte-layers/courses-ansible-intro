---
title: "02 - Créer la machine avec Ansible"
description: "Donner son nom au projet, lancer provision.yml qui crée sur AWS la paire de clés, le pare-feu et la machine, puis le relancer sans rien changer pour voir exact_count et les étiquettes rendre la création idempotente."
---

Ansible crée la machine comme il installe un paquet : un playbook décrit l'état voulu, et les modules de `amazon.aws` le comparent à ce qui existe chez AWS. Vous donnez votre nom au projet, lisez le playbook, puis le lancez et le relancez.

## 02.1 - Donner votre nom au projet

<!-- goal: configure -->

Plusieurs apprenants peuvent partager un même compte AWS, celui d'une formation par exemple. Pour que deux machines ne se marchent pas dessus, tout ce que le lab crée porte votre nom : la machine, son pare-feu, sa paire de clés, et une étiquette `Owner`. Ce nom vit dans un seul fichier, `aws.yml`, que les playbooks chargent.

🚧 **À compléter** : écrivez `~/byte-layers/ansible/ec2/aws.yml` avec ce contenu, et remplacez le `____`.

```yaml
aws_region: eu-west-3
learner: "____" # votre nom, minuscules ; en formation : votre utilisateur IAM
machine_name: "{{ learner }}-ansible-web"
key_name: "{{ learner }}-ansible"
```

Les deux dernières lignes construisent les noms à partir de `learner` : avec `learner: "alice"`, la machine s'appelle `alice-ansible-web`. Sur votre propre compte, n'importe quel nom convient.

````solution
`aws.yml` :

```yaml
aws_region: eu-west-3
learner: "alice"
machine_name: "{{ learner }}-ansible-web"
key_name: "{{ learner }}-ansible"
```
````

```verify
F=~/byte-layers/ansible/ec2/aws.yml
[ -f "$F" ] || { echo "Pas de aws.yml dans ~/byte-layers/ansible/ec2."; exit 1; }
grep -q '____' "$F" && { echo "aws.yml : il reste une valeur ____ à remplir."; exit 1; }
grep -Eq '^learner: *"?[a-z0-9][a-z0-9._-]*"?' "$F" || { echo "aws.yml : learner doit être votre nom, en minuscules, sans espace, par exemple learner: \"alice\"."; exit 1; }
echo "Le projet porte votre nom."
```

## 02.2 - Créer le playbook de création

Le playbook tourne sur `localhost`, votre poste : chaque tâche appelle l'API d'AWS. Créez-le :

```exec
cd ~/byte-layers/ansible/ec2 && cat > provision.yml <<'EOF'
- name: Créer la machine web sur AWS
  hosts: localhost
  connection: local
  gather_facts: false
  vars:
    ansible_python_interpreter: "{{ ansible_playbook_python }}"
  vars_files:
    - aws.yml
  tasks:
    - name: Trouver mon adresse IP publique
      ansible.builtin.uri:
        url: https://checkip.amazonaws.com
        return_content: true
      register: my_ip

    - name: Envoyer la clé SSH publique à AWS
      amazon.aws.ec2_key:
        region: "{{ aws_region }}"
        name: "{{ key_name }}"
        key_material: "{{ lookup('ansible.builtin.file', '~/.ssh/byte-layers-ansible.pub') }}"

    - name: Ouvrir SSH et HTTP à mon IP seulement
      amazon.aws.ec2_security_group:
        region: "{{ aws_region }}"
        name: "{{ machine_name }}"
        description: SSH et HTTP depuis une seule IP
        rules:
          - proto: tcp
            ports: [22, 80]
            cidr_ip: "{{ my_ip.content | trim }}/32"

    - name: Trouver la dernière image Amazon Linux 2023
      amazon.aws.ec2_ami_info:
        region: "{{ aws_region }}"
        owners: [amazon]
        filters:
          name: "al2023-ami-2023.*-kernel-*-x86_64"
      register: amis

    - name: Créer la machine
      amazon.aws.ec2_instance:
        region: "{{ aws_region }}"
        name: "{{ machine_name }}"
        image_id: "{{ (amis.images | sort(attribute='creation_date') | last).image_id }}"
        instance_type: t3.micro
        key_name: "{{ key_name }}"
        network_interfaces:
          - assign_public_ip: true
            groups: ["{{ machine_name }}"]
        exact_count: 1
        tags:
          Role: web
          Owner: "{{ learner }}"
        wait: true
      register: ec2

    - name: Afficher les adresses des machines
      ansible.builtin.debug:
        msg: "{{ ec2.instances | map(attribute='public_ip_address') | list }}"
EOF
```

> ℹ️ **Rappel : la machine et son pare-feu.** Une instance EC2 démarre depuis une **image** (AMI) et a un **type** (taille). Son pare-feu est un **security group** : la liste de ce qui peut entrer. Tout cela vit dans une **région**, ici Paris, `eu-west-3`. Le détail est dans le lab [Créer une machine EC2 gratuite avec Terraform](https://byte-layers.com/fr/labs/terraform-aws-ec2).

| Tâche | Ce qu'elle fait |
|---|---|
| `connection: local` | exécute les tâches sur place, sans SSH : un `localhost` nommé dans l'inventaire, comme avec `-i localhost,`, serait sinon joint en SSH, comme n'importe quel hôte |
| `ansible_python_interpreter` | fait tourner les modules avec le Python d'Ansible lui-même, `ansible_playbook_python`, celui où boto3 est installé ; sans lui, Ansible prendrait le premier `python3` venu sur votre poste |
| `vars_files: [aws.yml]` | charge votre nom, la région et les noms qui en découlent |
| `uri` sur `checkip.amazonaws.com` | demande votre IP publique à un service d'AWS ; `return_content` garde la réponse dans `my_ip.content` |
| `ec2_key` | crée sur AWS une paire de clés à votre nom, à partir de votre clé publique ; le `lookup` lit le fichier **sur votre poste** |
| `ec2_security_group` | crée le pare-feu ; `rules` n'ouvre SSH (22) et HTTP (80) qu'à votre IP, `/32` voulant dire « cette adresse seule » ; `trim` retire le retour à la ligne de la réponse |
| `ec2_ami_info` | liste les images publiées par Amazon dont le nom correspond au motif ; le filtre `sort` puis `last` garde la plus récente |
| `ec2_instance` | crée la machine, avec une interface réseau qui a une IP publique (`assign_public_ip`) et le pare-feu de la tâche précédente (`groups`), et attend qu'elle tourne (`wait`) |
| `exact_count: 1` | veut **exactement une** machine de ce nom : Ansible en crée une s'il n'y en a pas, en détruit s'il y en a trop |
| `tags` | les étiquettes de la machine : `Role` dira à l'inventaire que c'est un serveur web, `Owner` qu'elle est à vous |

`t3.micro` fait partie de l'offre gratuite des comptes AWS récents ; sur un compte créé avant juillet 2025, l'offre gratuite porte sur `t2.micro` ou `t3.micro` selon la région.

📖 [ec2_instance : exact_count](https://docs.ansible.com/ansible/latest/collections/amazon/aws/ec2_instance_module.html#parameter-exact_count) · [ec2_security_group : rules](https://docs.ansible.com/ansible/latest/collections/amazon/aws/ec2_security_group_module.html#parameter-rules) · [vars_files](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_variables.html#defining-variables-in-included-files-and-roles)

```verify
cd ~/byte-layers/ansible/ec2 2>/dev/null || { echo "Le dossier ~/byte-layers/ansible/ec2 n'existe pas : revoyez l'étape 01."; exit 1; }
[ -f provision.yml ] || { echo "Pas de provision.yml : lancez la commande qui l'écrit."; exit 1; }
ansible-playbook -i localhost, provision.yml --syntax-check >/dev/null 2>&1 || { echo "provision.yml ne passe pas la vérification de syntaxe : ansible-playbook -i localhost, provision.yml --syntax-check"; exit 1; }
echo "provision.yml est en place."
```

## 02.3 - Lancer la création

<!-- goal: run, observe, deploy -->

L'inventaire de `ansible.cfg`, `aws_ec2.yml`, n'existe pas encore : `-i localhost,` donne à Ansible un inventaire d'un seul hôte, votre poste (la virgule finale dit « une liste », pas un fichier).

```exec
cd ~/byte-layers/ansible/ec2 && ansible-playbook -i localhost, provision.yml
```

La création prend une à deux minutes, le temps que la machine démarre. La dernière tâche affiche son adresse :

```text
TASK [Afficher les adresses des machines] **************************************
ok: [localhost] => {
    "msg": [
        "15.237.xx.xx"
    ]
}

PLAY RECAP *********************************************************************
localhost                  : ok=6    changed=3    unreachable=0    failed=0    skipped=0
```

`changed=3` : la paire de clés, le pare-feu et la machine. Les trois autres tâches ne font que lire.

`No default subnet for availability zone` : le réseau par défaut de votre compte n'a plus de sous-réseau. Recréez-en un depuis la console VPC (*Your VPCs*, puis *Actions*, *Create default subnet*), ou ajoutez `vpc_subnet_id:` avec l'identifiant d'un sous-réseau public à la tâche « Créer la machine ».

```verify
cd ~/byte-layers/ansible/ec2 2>/dev/null || exit 1
L=$(sed -nE 's/^learner: *"?([a-z0-9._-]+)"?.*/\1/p' aws.yml)
n=$(ansible localhost -m amazon.aws.ec2_instance_info -a "region=eu-west-3 filters={\"tag:Name\":\"$L-ansible-web\",\"instance-state-name\":\"running\"}" 2>/dev/null | grep -c '"instance_id"')
[ "$n" = "1" ] || { echo "Il y a $n machine(s) $L-ansible-web en marche au lieu d'une : relancez ansible-playbook -i localhost, provision.yml et lisez l'erreur."; exit 1; }
echo "La machine $L-ansible-web tourne sur AWS."
```

## 02.4 - Relancer la création sans rien changer

<!-- goal: run, observe -->

🧪 Avant de relancer, prédisez :

```quiz
prompt: "Vous relancez provision.yml sans rien changer. Que fait la tâche « Créer la machine » ?"
answers:
  - "Elle crée une seconde machine"
  - "Elle trouve la machine existante et ne fait rien"
  - "Elle détruit la machine et en recrée une"
correct: 2
explanation: "ec2_instance cherche d'abord chez AWS les machines qui correspondent, puis compare leur nombre à exact_count. Le récap de la relance vous dira si votre prédiction était juste."
```

Relancez le playbook, sans rien y changer :

```exec
cd ~/byte-layers/ansible/ec2 && ansible-playbook -i localhost, provision.yml
```

```quiz
title: "Qu'avez-vous observé ?"
tracksProgress: true
showNotice: false
questions:
  - prompt: "Le récap dit changed=0. Comment ec2_instance a-t-il su que la machine existait déjà ?"
    answers:
      - "Il a lu un fichier d'état laissé par le premier lancement"
      - "Il a reconnu l'IP de la machine dans ~/.ssh/known_hosts"
      - "Il a cherché chez AWS les machines nommées comme machine_name, sur la même image, en a trouvé une, et exact_count: 1 était satisfait"
    correct: 3
    explanation: "Ansible n'a pas de fichier d'état, le « state » de Terraform : il retrouve ce qu'il gère chez AWS, ici par l'étiquette Name et l'image. Renommez la machine dans la console, ou qu'AWS publie une nouvelle image Amazon Linux entre deux lancements, et il en créerait une autre."
  - prompt: "Quelqu'un ajoute à la main, dans la console, une règle au security group, puis vous relancez provision.yml. Que se passe-t-il ?"
    answers:
      - "changed=0 : Ansible ne touche pas à ce qu'il n'a pas créé"
      - "changed=1 : la règle ajoutée disparaît, sans que rien ne signale la dérive"
      - "Le playbook s'arrête et affiche la différence"
    correct: 2
    explanation: "ec2_security_group remplace les règles par celles du playbook (purge_rules, vrai par défaut). Terraform, lui, aurait montré la dérive dans son plan avant de rien toucher."
```

