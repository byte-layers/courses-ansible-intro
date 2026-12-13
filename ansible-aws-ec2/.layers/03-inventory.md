---
title: "03 - Retrouver la machine par un inventaire dynamique"
description: "Écrire aws_ec2.yml, un inventaire qui demande à AWS vos machines étiquetées Role=web, l'afficher avec ansible-inventory --graph, pinguer la machine en SSH, puis voir les groupes changer avec keyed_groups."
---

L'adresse de la machine change à chaque création. Plutôt que de la recopier dans un `inventory.ini`, on demande à AWS la liste des machines à chaque lancement : c'est un **inventaire dynamique**.

## 03.1 - Écrire l'inventaire aws_ec2.yml

<!-- goal: configure -->

Un inventaire dynamique est un fichier YAML qui nomme un **plugin d'inventaire** et ses réglages. Celui d'AWS, `amazon.aws.aws_ec2`, interroge l'API à chaque commande. Son nom de fichier doit finir par `aws_ec2.yml` : c'est ainsi qu'Ansible reconnaît à qui le confier.

🚧 **À compléter** : écrivez `~/byte-layers/ansible/ec2/aws_ec2.yml` avec ce contenu, et remplacez le `____`.

```yaml
plugin: amazon.aws.aws_ec2
regions:
  - eu-west-3
filters:
  tag:Role: web
  tag:Owner: "____" # la valeur de learner dans aws.yml
  instance-state-name: running
hostnames:
  - ip-address
keyed_groups:
  - key: ec2_tags.Role
    prefix: ""
    separator: ""
```

| Réglage | Rôle |
|---|---|
| `filters` | ne garde que les machines qui correspondent, avec les mêmes filtres que l'API d'EC2 : un serveur web, à vous, en marche |
| `hostnames: [ip-address]` | nomme chaque hôte par son IP publique, qui sert aussi à le joindre |
| `keyed_groups` | crée un groupe par valeur d'une donnée de la machine : ici, la valeur de son étiquette `Role`, lue dans `ec2_tags`, sans préfixe |

Un fichier d'inventaire ne lit pas `aws.yml` : il est lu avant tout playbook. Votre nom s'y écrit donc une seconde fois.

Le groupe `web` est celui de `group_vars/web.yml`, copié du lab précédent : la machine recevra ses variables, mot de passe chiffré compris, sans rien changer.

📖 [L'inventaire amazon.aws.aws_ec2](https://docs.ansible.com/ansible/latest/collections/amazon/aws/aws_ec2_inventory.html) · [keyed_groups](https://docs.ansible.com/ansible/latest/collections/amazon/aws/aws_ec2_inventory.html#parameter-keyed_groups)

````solution
`aws_ec2.yml` :

```yaml
plugin: amazon.aws.aws_ec2
regions:
  - eu-west-3
filters:
  tag:Role: web
  tag:Owner: "alice"
  instance-state-name: running
hostnames:
  - ip-address
keyed_groups:
  - key: ec2_tags.Role
    prefix: ""
    separator: ""
```
````

```verify
D=~/byte-layers/ansible/ec2
F=$D/aws_ec2.yml
[ -f "$F" ] || { echo "Pas de aws_ec2.yml dans ~/byte-layers/ansible/ec2."; exit 1; }
grep -q '____' "$F" && { echo "aws_ec2.yml : il reste une valeur ____ à remplir."; exit 1; }
L=$(sed -nE 's/^learner: *"?([a-z0-9._-]+)"?.*/\1/p' "$D/aws.yml")
grep -Eq "tag:Owner: *\"?$L\"?" "$F" || { echo "aws_ec2.yml : tag:Owner doit valoir $L, comme learner dans aws.yml."; exit 1; }
echo "L'inventaire dynamique est écrit."
```

## 03.2 - Afficher l'inventaire et pinguer la machine

<!-- goal: run, connect, observe -->

`ansible-inventory --graph` affiche les groupes et les hôtes que voit Ansible ; `ansible.cfg` désigne déjà `aws_ec2.yml` comme inventaire :

```exec
cd ~/byte-layers/ansible/ec2 && ansible-inventory --graph
```

La machine apparaît par son IP, dans le groupe `web`. Au-dessus, un `DEPRECATION WARNING` annonce que la variable `tags` va disparaître au profit de `ec2_tags` : l'inventaire de ce lab utilise déjà `ec2_tags`, l'avertissement ne vous concerne pas.

Le graphe :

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

`"ping": "pong"`. Si le ping répond `UNREACHABLE`, la machine finit peut-être de démarrer : attendez trente secondes et relancez. `Permission denied (publickey)` : la clé de `ansible.cfg` n'est pas celle envoyée à AWS à l'étape 02.

```verify
cd ~/byte-layers/ansible/ec2 2>/dev/null || exit 1
ansible-inventory --graph 2>/dev/null | grep -A1 '@web:' | grep -Eq '[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+' || { echo "Le groupe web est vide : vérifiez les filtres de aws_ec2.yml, et que la machine tourne."; exit 1; }
ansible web -m ping 2>/dev/null | grep -q '"pong"' || { echo "Le ping SSH ne répond pas pong : relancez ansible web -m ping et lisez l'erreur."; exit 1; }
echo "Ansible trouve la machine par AWS et la joint en SSH."
```

## 03.3 - Faire varier les groupes

<!-- goal: run, observe -->

🧪 Dans `aws_ec2.yml`, remplacez `prefix: ""` par `prefix: "role"` et `separator: ""` par `separator: "_"`. Prédisez le nom du groupe, puis affichez l'inventaire :

```exec
cd ~/byte-layers/ansible/ec2 && ansible-inventory --graph
```

```quiz
title: "Qu'avez-vous observé ?"
tracksProgress: true
showNotice: false
questions:
  - prompt: "Comment s'appelle maintenant le groupe de la machine ?"
    answers:
      - "role_web"
      - "web"
      - "Role=web"
    correct: 1
    explanation: "keyed_groups assemble prefix, separator et la valeur de l'étiquette : role, _, web."
  - prompt: "Avec ce nom de groupe, que deviendrait le mot de passe de group_vars/web.yml au prochain lancement de site.yml ?"
    answers:
      - "Il ne serait plus chargé : group_vars/web.yml ne vaut que pour un groupe nommé web"
      - "Il serait chargé quand même, Ansible devine le groupe"
      - "Il serait chargé, mais en clair"
    correct: 1
    explanation: "Les fichiers de group_vars sont rattachés par le nom du groupe. C'est pour ça que le préfixe est vide : le groupe garde le nom de l'étiquette, web, celui des labs précédents."
```

Remettez `prefix: ""` et `separator: ""`, et vérifiez que le groupe `web` est revenu :

```exec
cd ~/byte-layers/ansible/ec2 && ansible-inventory --graph
```

```verify
cd ~/byte-layers/ansible/ec2 2>/dev/null || exit 1
ansible-inventory --graph 2>/dev/null | grep -q '@web:' || { echo "Le groupe s'appelle encore autrement que web : remettez prefix: \"\" et separator: \"\" dans aws_ec2.yml."; exit 1; }
echo "Le groupe web est revenu."
```

⚖️ L'inventaire trouve une machine par ses **étiquettes**, quel que soit l'outil qui l'a créée : une machine faite par Terraform ou à la main dans la console, étiquetée `Role=web` et `Owner` à votre nom, entrerait dans le groupe `web` et serait configurée par le même playbook. C'est la répartition courante en équipe, « Terraform crée, Ansible configure » : le bit [Terraform et Ansible face à face](https://byte-layers.com/fr/bits/terraform-vs-ansible) la montre, et le lab [Créer une machine EC2 gratuite avec Terraform](https://byte-layers.com/fr/labs/terraform-aws-ec2) fait la même machine côté Terraform.
