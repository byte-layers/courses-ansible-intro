---
title: "03 - Retrouver la machine par un inventaire dynamique"
description: "Écrire aws_ec2.yml, un inventaire qui demande à AWS les machines étiquetées Role=web, l'afficher avec ansible-inventory --graph, puis pinguer la machine en SSH."
---

L'adresse de la machine change à chaque création. Plutôt que de la recopier dans un `inventory.ini`, on demande à AWS la liste des machines à chaque lancement : c'est un **inventaire dynamique**. Cette étape est un **objectif**.

## 03.1 - Écrire l'inventaire aws_ec2.yml

<!-- goal: configure -->

Un inventaire dynamique est un fichier YAML qui nomme un **plugin d'inventaire** et ses réglages. Celui d'AWS, `amazon.aws.aws_ec2`, interroge l'API à chaque commande. Son nom de fichier doit finir par `aws_ec2.yml` : c'est ainsi qu'Ansible reconnaît à qui le confier.

🚧 **À écrire** : créez `~/byte-layers/ansible/ec2/aws_ec2.yml` à partir de ce squelette.

```yaml
plugin: amazon.aws.aws_ec2
regions:
  - eu-west-3
filters:
  # TODO : le filtre tag:Role, valeur web
  instance-state-name: running
hostnames:
  - ip-address
keyed_groups:
  # TODO : une entrée key tags.Role, avec un prefix vide et separator vide :
  #        le groupe s'appellera alors web, comme dans group_vars/
```

| Réglage | Rôle |
|---|---|
| `filters` | ne garde que les machines qui correspondent, avec les mêmes filtres que l'API d'EC2 |
| `hostnames: [ip-address]` | nomme chaque hôte par son IP publique, qui sert aussi à le joindre |
| `keyed_groups` | crée un groupe par valeur d'une donnée de la machine : ici, la valeur de son étiquette `Role` |

Le groupe `web` est celui de `group_vars/web.yml`, copié du lab précédent : la machine reçoit ses variables, mot de passe chiffré compris, sans rien changer.

📖 [L'inventaire amazon.aws.aws_ec2](https://docs.ansible.com/ansible/latest/collections/amazon/aws/aws_ec2_inventory.html) · [keyed_groups](https://docs.ansible.com/ansible/latest/collections/amazon/aws/aws_ec2_inventory.html#parameter-keyed_groups)

```hint
Sous `filters:`, `tag:Role: web`. Sous `keyed_groups:`, une entrée `- key: tags.Role`, puis `prefix: ""` et `separator: ""` au même niveau que `key`.
```

````solution
`aws_ec2.yml` :

```yaml
plugin: amazon.aws.aws_ec2
regions:
  - eu-west-3
filters:
  tag:Role: web
  instance-state-name: running
hostnames:
  - ip-address
keyed_groups:
  - key: tags.Role
    prefix: ""
    separator: ""
```
````

```verify
F=~/byte-layers/ansible/ec2/aws_ec2.yml
[ -f "$F" ] || { echo "Pas de aws_ec2.yml dans ~/byte-layers/ansible/ec2."; exit 1; }
grep -q 'TODO' "$F" && { echo "aws_ec2.yml : il reste un TODO."; exit 1; }
grep -Eq 'tag:Role: *"?web"?' "$F" || { echo "aws_ec2.yml : il manque le filtre tag:Role: web."; exit 1; }
grep -Eq 'key: *tags\.Role' "$F" || { echo "aws_ec2.yml : keyed_groups doit utiliser key: tags.Role."; exit 1; }
echo "L'inventaire dynamique est écrit."
```

## 03.2 - Afficher l'inventaire et pinguer la machine

<!-- goal: run, connect, observe -->

`ansible-inventory --graph` affiche les groupes et les hôtes que voit Ansible ; `ansible.cfg` désigne déjà `aws_ec2.yml` comme inventaire :

```exec
cd ~/byte-layers/ansible/ec2 && ansible-inventory --graph
```

La machine apparaît par son IP, dans le groupe `web` :

```text
@all:
  |--@ungrouped:
  |--@aws_ec2:
  |  |--15.237.xx.xx
  |--@web:
  |  |--15.237.xx.xx
```

Joignez-la, cette fois en SSH, avec l'utilisateur et la clé de `ansible.cfg` :

```exec
cd ~/byte-layers/ansible/ec2 && ansible web -m ping
```

`"ping": "pong"`. Amazon Linux a déjà Python : le rôle `bootstrap_python` n'aura rien à faire. Si le ping répond `UNREACHABLE`, la machine finit peut-être de démarrer : attendez trente secondes et relancez. `Permission denied (publickey)` : la clé de `ansible.cfg` n'est pas celle envoyée à AWS en 02.

```verify
cd ~/byte-layers/ansible/ec2 2>/dev/null || exit 1
ansible-inventory --graph 2>/dev/null | grep -A1 '@web:' | grep -Eq '[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+' || { echo "Le groupe web est vide : vérifiez les filtres de aws_ec2.yml, et que la machine tourne."; exit 1; }
ansible web -m ping 2>/dev/null | grep -q '"pong"' || { echo "Le ping SSH ne répond pas pong : relancez ansible web -m ping et lisez l'erreur."; exit 1; }
echo "Ansible trouve la machine par AWS et la joint en SSH."
```
