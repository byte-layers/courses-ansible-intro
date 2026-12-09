---
title: "02 - Joindre la cible et y amorcer Python"
description: "Démarrer un conteneur debian:12, le déclarer dans un inventaire, constater que le ping d'Ansible échoue faute de Python, puis installer Python avec le module raw."
---

La cible est un conteneur `debian:12`, une Debian minimale. Vous le déclarez à Ansible, vous le joignez, et vous tombez sur le piège classique des images minimales : il n'y a pas de Python. La première section est un **support** ; les suivantes sont des **objectifs**.

## 02.1 - Démarrer un conteneur Debian nu

Ce conteneur joue le rôle d'un serveur fraîchement livré. Créez le dossier du lab, puis démarrez-le :

```exec
mkdir -p ~/byte-layers/ansible/web && cd ~/byte-layers/ansible/web
```

Le conteneur publie son port 80 sur votre poste, pour que vous puissiez ouvrir la page web qu'Ansible y installera :

```exec
docker run -d --init --name layers-web1 -p 127.0.0.1:28081:80 debian:12 sleep infinity
```

| Morceau | Rôle |
|---|---|
| `-d` | lance le conteneur en arrière-plan |
| `--init` | ajoute un petit processus d'init qui ramasse les processus terminés ; sans lui, Apache s'arrête mal dans un conteneur |
| `--name layers-web1` | le nom du conteneur, qu'Ansible utilisera pour le joindre |
| `-p 127.0.0.1:28081:80` | publie le port 80 du conteneur sur le port 28081 de votre poste, en local seulement |
| `debian:12 sleep infinity` | une Debian minimale qui reste allumée sans rien faire |

Si Docker répond `port is already allocated`, un autre programme occupe le port 28081 : `docker ps` le montre dans la colonne `PORTS`. Si le nom est déjà pris, un ancien `layers-web1` traîne : `docker rm -f layers-web1`, puis relancez.

```verify
[ "$(docker container inspect -f '{{.State.Running}}' layers-web1 2>/dev/null)" = "true" ] || { echo "Le conteneur layers-web1 n'existe pas ou est arrêté : lancez le bloc docker run."; exit 1; }
docker container inspect -f '{{json .HostConfig.PortBindings}}' layers-web1 | grep -q '"28081"' || { echo "layers-web1 tourne, mais sans le port 28081 : docker rm -f layers-web1, puis relancez le bloc."; exit 1; }
echo "layers-web1 tourne, port 80 publié sur 127.0.0.1:28081."
```

## 02.2 - Déclarer la cible dans l'inventaire

<!-- goal: run -->

L'**inventaire** est la liste des machines qu'Ansible peut configurer, les **hôtes**, rangés en **groupes**. Le vôtre tient en deux lignes, au format INI : un groupe `web`, qui contient l'hôte `layers-web1`.

```exec
cd ~/byte-layers/ansible/web && cat > inventory.ini <<'EOF'
[web]
layers-web1 ansible_connection=community.docker.docker
EOF
```

`ansible_connection` est une **variable de connexion** : elle dit à Ansible comment joindre l'hôte. Sa valeur est le plugin de la collection installée à l'étape 01 : Ansible passe par Docker et entre dans le conteneur qui porte ce nom, sans SSH. Pour un vrai serveur, on écrirait son adresse dans `ansible_host` et Ansible prendrait SSH, la connexion par défaut.

```mermaid
flowchart LR
  P["poste : ansible"] -->|"plugin community.docker.docker"| D["Docker"]
  D -->|"docker exec"| C["conteneur layers-web1"]
  P -.->|"copie le module, Python l'exécute"| C
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `cat > inventory.ini` | écrit ce que `cat` reçoit dans le fichier `inventory.ini`, en l'écrasant s'il existe |
> | `<<'EOF'` … `EOF` | un *heredoc* : les lignes entre les deux marqueurs sont le texte reçu ; les apostrophes autour du premier `EOF` empêchent le shell de remplacer quoi que ce soit dedans |

Un second fichier, `ansible.cfg`, règle Ansible pour ce dossier. Il évite de répéter `-i inventory.ini` à chaque commande, et fait taire un avertissement sur l'interpréteur Python trouvé sur la cible :

```exec
cd ~/byte-layers/ansible/web && cat > ansible.cfg <<'EOF'
[defaults]
inventory = inventory.ini
interpreter_python = auto_silent
EOF
```

Ansible lit le `ansible.cfg` du dossier courant : lancez toujours ses commandes depuis `~/byte-layers/ansible/web`.

📖 [Construire un inventaire](https://docs.ansible.com/ansible/latest/inventory_guide/intro_inventory.html) · [Les variables de connexion](https://docs.ansible.com/ansible/latest/inventory_guide/intro_inventory.html#connecting-to-hosts-behavioral-inventory-parameters) · [Le fichier ansible.cfg](https://docs.ansible.com/ansible/latest/reference_appendices/config.html#the-configuration-file)

```verify
D=~/byte-layers/ansible/web
[ -f "$D/inventory.ini" ] || { echo "Pas de inventory.ini dans $D."; exit 1; }
grep -q '^\[web\]' "$D/inventory.ini" || { echo "inventory.ini : il manque le groupe [web]."; exit 1; }
grep -Eq '^layers-web1 +ansible_connection=community\.docker\.docker' "$D/inventory.ini" || { echo "inventory.ini : il manque la ligne de l'hôte layers-web1."; exit 1; }
grep -Eq '^inventory *= *inventory\.ini' "$D/ansible.cfg" 2>/dev/null || { echo "ansible.cfg : il manque inventory = inventory.ini."; exit 1; }
cd "$D" && ansible-inventory --graph 2>/dev/null | grep -q 'layers-web1' || { echo "Ansible ne voit pas layers-web1 : lancez ansible-inventory --graph depuis $D."; exit 1; }
echo "L'inventaire déclare layers-web1 dans le groupe web."
```

## 02.3 - Lancer un ping et lire l'échec

<!-- goal: run, observe -->

🧪 La commande `ansible` lance **une seule tâche**, sans fichier : c'est le mode **ad-hoc**, pratique pour tester. Le module `ping` ne fait rien d'autre que vérifier qu'Ansible peut joindre l'hôte et y exécuter du code. Lancez-le sur le groupe `web` :

```exec
cd ~/byte-layers/ansible/web && ansible web -m ping
```

`-m` choisit le **module**, la brique d'action. Le ping échoue :

```text
layers-web1 | FAILED! => {
    "changed": false,
    "module_stderr": "/bin/sh: 1: /usr/bin/python3: not found\n",
    "msg": "The module interpreter '/usr/bin/python3' was not found.",
    "rc": 127
}
```

Ansible est bien entré dans le conteneur : c'est un shell du conteneur qui répond `python3: not found`. Mais pour exécuter une tâche, Ansible **copie le module sur la cible et le lance avec Python**. Une image minimale n'en a pas : il faut l'installer d'abord.

## 02.4 - Amorcer Python avec le module raw

<!-- goal: run, observe -->

Un seul module se passe de Python : `raw`. Il envoie une commande shell brute, comme on la taperait. Le playbook `bootstrap.yml` s'en sert deux fois : chercher `python3`, puis l'installer avec `apt-get` s'il manque.

> ℹ️ **Rappel : un playbook.** C'est un fichier YAML qui contient une liste de **plays**. Un play applique une liste de **tâches** à des hôtes de l'inventaire (`hosts`) ; chaque tâche appelle un module. Vous lancez un playbook avec `ansible-playbook`.

```exec
cd ~/byte-layers/ansible/web && cat > bootstrap.yml <<'EOF'
- name: Amorcer Python sur les cibles minimales
  hosts: web
  gather_facts: false
  tasks:
    - name: Chercher python3
      ansible.builtin.raw: command -v python3
      register: pycheck
      changed_when: false
      failed_when: false

    - name: Installer python3 s'il manque
      ansible.builtin.raw: apt-get update && apt-get install -y python3
      when: pycheck.rc != 0
EOF
```

| Ligne | Rôle |
|---|---|
| `hosts: web` | le play s'applique au groupe `web` de l'inventaire |
| `gather_facts: false` | Ansible ne collecte pas d'informations sur la cible avant les tâches : cette collecte demande Python, absent ici |
| `ansible.builtin.raw` | le module `raw`, désigné par son nom complet : `ansible.builtin` est la collection livrée avec le moteur |
| `register: pycheck` | garde le résultat de la tâche dans la variable `pycheck` |
| `changed_when: false`, `failed_when: false` | chercher ne change rien, et ne pas trouver n'est pas une erreur |
| `when: pycheck.rc != 0` | la seconde tâche ne tourne que si la recherche a échoué (code de retour différent de 0) |

Lancez-le :

```exec
cd ~/byte-layers/ansible/web && ansible-playbook bootstrap.yml
```

Ansible affiche chaque tâche et son résultat, puis un **récap** par hôte :

```text
TASK [Chercher python3] ********************************************************
ok: [layers-web1]

TASK [Installer python3 s'il manque] *******************************************
changed: [layers-web1]

PLAY RECAP *********************************************************************
layers-web1                : ok=2    changed=1    unreachable=0    failed=0    skipped=0
```

`ok` : la tâche a réussi sans rien changer. `changed` : elle a modifié la cible. Relancez maintenant le ping :

```exec
cd ~/byte-layers/ansible/web && ansible web -m ping
```

Il répond `"ping": "pong"` : la cible est prête.

📖 [Le module raw](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/raw_module.html) · [Les playbooks](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_intro.html)

```verify
cd ~/byte-layers/ansible/web 2>/dev/null || { echo "Le dossier ~/byte-layers/ansible/web manque."; exit 1; }
[ -f bootstrap.yml ] || { echo "Pas de bootstrap.yml dans ~/byte-layers/ansible/web."; exit 1; }
docker exec layers-web1 sh -c 'command -v python3' >/dev/null 2>&1 || { echo "python3 n'est toujours pas dans layers-web1 : lancez ansible-playbook bootstrap.yml."; exit 1; }
ansible web -m ping 2>/dev/null | grep -q '"pong"' || { echo "Le ping d'Ansible ne répond pas pong : relancez-le et lisez l'erreur."; exit 1; }
echo "Python est sur la cible, Ansible la joint."
```
