---
title: "02 - Créer la machine avec Ansible"
description: "Écrire provision.yml, qui crée sur AWS la paire de clés, un security group ouvert à votre seule IP et une instance EC2 Amazon Linux 2023, le lancer, puis le relancer sans rien changer."
---

Le playbook `provision.yml` tourne sur `localhost` : chaque tâche appelle l'API d'AWS depuis votre poste. Il crée la clé, le pare-feu et la machine, et décrit, comme toujours, un **état voulu**. Cette étape est un **objectif**, suivi d'une expérience.

## 02.1 - Écrire le playbook de création

<!-- goal: configure -->

> ℹ️ **Rappel : la machine et son pare-feu.** Une instance EC2 démarre depuis une **image** (AMI) et a un **type** (taille). Son pare-feu est un **security group** : la liste de ce qui peut entrer. Tout cela vit dans une **région**, ici Paris, `eu-west-3`. Le détail est dans le lab [Créer une machine EC2 gratuite avec Terraform](https://byte-layers.com/fr/labs/terraform-aws-ec2).

Le squelette donne les variables, les deux premières tâches et la structure des suivantes. Chaque `# TODO` nomme l'option à écrire.

🚧 **À écrire** : créez `~/byte-layers/ansible/ec2/provision.yml` à partir de ce squelette.

```yaml
- name: Créer la machine web sur AWS
  hosts: localhost
  gather_facts: false
  vars:
    aws_region: eu-west-3
    machine_name: layers-ansible-web
  tasks:
    - name: Trouver mon adresse IP publique
      ansible.builtin.uri:
        url: https://checkip.amazonaws.com
        return_content: true
      register: my_ip

    - name: Envoyer la clé SSH publique à AWS
      amazon.aws.ec2_key:
        region: "{{ aws_region }}"
        name: byte-layers-ansible
        key_material: "{{ lookup('ansible.builtin.file', '~/.ssh/byte-layers-ansible.pub') }}"

    - name: Ouvrir SSH et HTTP à mon IP seulement
      amazon.aws.ec2_security_group:
        region: "{{ aws_region }}"
        name: "{{ machine_name }}"
        description: SSH et HTTP depuis une seule IP
        rules:
          # TODO : une règle proto tcp, ports [22, 80], cidr_ip mon IP en /32
          # (my_ip.content contient l'adresse, suivie d'un retour à la ligne)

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
        # TODO : image_id, l'image_id de la plus récente des amis.images
        #        (filtre sort(attribute='creation_date') puis last)
        instance_type: t3.micro
        key_name: byte-layers-ansible
        # TODO : security_group, le nom du security group créé plus haut
        # TODO : network, avec assign_public_ip à true
        # TODO : exact_count, 1 : une seule machine de ce nom, ni plus ni moins
        tags:
          Role: web
        wait: true
      register: ec2

    - name: Afficher l'adresse de la machine
      ansible.builtin.debug:
        msg: "{{ machine_name }} : {{ ec2.instances[0].public_ip_address }}"
```

| Tâche | Ce qu'elle fait |
|---|---|
| `uri` sur `checkip.amazonaws.com` | demande votre IP publique à un service d'AWS ; `return_content` garde la réponse dans `my_ip.content` |
| `ec2_key` | crée sur AWS une paire de clés nommée `byte-layers-ansible`, à partir de votre clé publique ; le `lookup` lit le fichier **sur votre poste** |
| `ec2_security_group` | crée le pare-feu ; `rules` liste ce qui peut entrer |
| `ec2_ami_info` | liste les images publiées par Amazon dont le nom correspond au motif |
| `ec2_instance` | crée la machine, puis attend qu'elle tourne (`wait`) |

`t3.micro` fait partie de l'offre gratuite des comptes AWS récents ; sur un compte créé avant juillet 2025, l'offre gratuite porte sur `t2.micro` ou `t3.micro` selon la région. Le lab Terraform choisit ce type par une source de données ; ici, on l'écrit.

📖 [ec2_security_group : rules](https://docs.ansible.com/ansible/latest/collections/amazon/aws/ec2_security_group_module.html#parameter-rules) · [ec2_instance : paramètres](https://docs.ansible.com/ansible/latest/collections/amazon/aws/ec2_instance_module.html#parameters) · [Le filtre sort de Jinja2](https://jinja.palletsprojects.com/en/stable/templates/#jinja-filters.sort)

```hint
Règle : `- proto: tcp`, `ports: [22, 80]`, `cidr_ip: "{{ my_ip.content | trim }}/32"` (`trim` retire le retour à la ligne). Image : `image_id: "{{ (amis.images | sort(attribute='creation_date') | last).image_id }}"`. Puis `security_group: "{{ machine_name }}"`, `network:` avec `assign_public_ip: true` en dessous, et `exact_count: 1`.
```

````solution
`provision.yml` :

```yaml
- name: Créer la machine web sur AWS
  hosts: localhost
  gather_facts: false
  vars:
    aws_region: eu-west-3
    machine_name: layers-ansible-web
  tasks:
    - name: Trouver mon adresse IP publique
      ansible.builtin.uri:
        url: https://checkip.amazonaws.com
        return_content: true
      register: my_ip

    - name: Envoyer la clé SSH publique à AWS
      amazon.aws.ec2_key:
        region: "{{ aws_region }}"
        name: byte-layers-ansible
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
        key_name: byte-layers-ansible
        security_group: "{{ machine_name }}"
        network:
          assign_public_ip: true
        exact_count: 1
        tags:
          Role: web
        wait: true
      register: ec2

    - name: Afficher l'adresse de la machine
      ansible.builtin.debug:
        msg: "{{ machine_name }} : {{ ec2.instances[0].public_ip_address }}"
```
````

```verify
F=~/byte-layers/ansible/ec2/provision.yml
[ -f "$F" ] || { echo "Pas de provision.yml dans ~/byte-layers/ansible/ec2."; exit 1; }
grep -q 'TODO' "$F" && { echo "provision.yml : il reste un TODO."; exit 1; }
grep -Eq 'ports: *\[ *22, *80 *\]' "$F" || { echo "provision.yml : la règle du security group doit ouvrir les ports [22, 80]."; exit 1; }
grep -q '/32' "$F" || { echo "provision.yml : cidr_ip doit finir par /32, votre seule IP."; exit 1; }
grep -Eq 'exact_count: *1' "$F" || { echo "provision.yml : il manque exact_count: 1."; exit 1; }
grep -Eq 'assign_public_ip: *true' "$F" || { echo "provision.yml : il manque assign_public_ip: true sous network."; exit 1; }
grep -q 'image_id:' "$F" || { echo "provision.yml : il manque image_id."; exit 1; }
cd ~/byte-layers/ansible/ec2 && ansible-playbook provision.yml --syntax-check -i localhost, >/dev/null 2>&1 || { echo "provision.yml ne passe pas la vérification de syntaxe : ansible-playbook provision.yml --syntax-check -i localhost,"; exit 1; }
echo "provision.yml est écrit."
```

## 02.2 - Lancer la création

<!-- goal: run, observe -->

L'inventaire `aws_ec2.yml` n'existe pas encore : `-i localhost,` donne à Ansible un inventaire d'un seul hôte, votre poste (la virgule finale dit « une liste », pas un fichier).

```exec
cd ~/byte-layers/ansible/ec2 && ansible-playbook -i localhost, provision.yml
```

La création de la machine prend une à deux minutes, le temps qu'elle démarre. La dernière tâche affiche son adresse :

```text
TASK [Afficher l'adresse de la machine] ****************************************
ok: [localhost] => {
    "msg": "layers-ansible-web : 15.237.xx.xx"
}

PLAY RECAP *********************************************************************
localhost                  : ok=6    changed=3    unreachable=0    failed=0    skipped=0
```

`Error ... VPC ... no default subnet` ou `No default subnet for availability zone` : le réseau par défaut de votre compte n'a plus de sous-réseau. Recréez-en un depuis la console VPC (*Your VPCs*, puis *Actions*, *Create default subnet*), ou ajoutez `vpc_subnet_id:` avec l'identifiant d'un sous-réseau public à la tâche « Créer la machine ».

<!-- capture: la console EC2, liste Instances, la machine layers-ansible-web en Running avec son IP publique -->

```verify
cd ~/byte-layers/ansible/ec2 2>/dev/null || exit 1
n=$(ansible localhost -m amazon.aws.ec2_instance_info -a 'region=eu-west-3 filters={"tag:Name":"layers-ansible-web","instance-state-name":"running"}' 2>/dev/null | grep -c '"instance_id"')
[ "$n" = "1" ] || { echo "Il y a $n machine(s) layers-ansible-web en marche au lieu d'une : relancez ansible-playbook -i localhost, provision.yml et lisez l'erreur."; exit 1; }
echo "La machine layers-ansible-web tourne sur AWS."
```

## 02.3 - Relancer la création sans rien changer

<!-- goal: run, observe -->

🧪 Prédisez le récap, puis relancez :

```exec
cd ~/byte-layers/ansible/ec2 && ansible-playbook -i localhost, provision.yml
```

`changed=0` : aucune seconde machine. `ec2_instance` a cherché les machines nommées `layers-ansible-web`, en a trouvé une, et `exact_count: 1` était satisfait. Sans state, Ansible retrouve ce qu'il gère **par ses étiquettes** : renommez la machine dans la console, et il en créerait une autre.

⚖️ Le pare-feu se rejoue de la même façon : `ec2_security_group` remplace les règles de la console par celles du playbook (`purge_rules`, vrai par défaut). Ajoutez une règle à la main dans la console, relancez : `changed=1`, la règle disparaît, sans rapport sur ce qui avait dérivé. Terraform, lui, l'aurait montrée dans son `plan` avant de rien toucher.
