---
title: "La cible et son inventaire"
description: "Un conteneur debian:12 nu, et les deux formats d'inventaire"
---

## Démarrer la cible

La cible de ce chapitre est un conteneur `debian:12`, nommé `layers-web1`. Comme au chapitre
précédent, il exécute `sleep infinity` pour rester allumé. Une différence : il **publie son
port 80** sur le port `28081` de votre machine, limité à `127.0.0.1`. Vous pourrez ainsi ouvrir
la page web produite par Ansible directement depuis votre poste, sans l'exposer sur le réseau.

```exec
label: Démarrer le conteneur layers-web1
---
# Télécharger l'image une seule fois, avec un message clair hors ligne
if ! docker image inspect debian:12 >/dev/null 2>&1; then
  echo "Téléchargement de debian:12 (première fois seulement)…"
  docker pull -q debian:12 || { echo "Téléchargement impossible : vérifiez votre connexion"; exit 0; }
fi

# Ne pas recréer le conteneur s'il existe déjà
if docker container inspect layers-web1 >/dev/null 2>&1; then
  docker start layers-web1 >/dev/null
  echo "layers-web1 existait déjà : il est démarré"
elif docker run -d --name layers-web1 -p 127.0.0.1:28081:80 debian:12 sleep infinity >/dev/null; then
  echo "layers-web1 démarré, port 80 publié sur 127.0.0.1:28081"
else
  # Docker a pu laisser un conteneur créé mais jamais démarré : on le retire
  docker rm -f layers-web1 >/dev/null 2>&1
  echo "Échec du démarrage : lisez l'erreur de Docker ci-dessus"
fi
```

| Option | Rôle |
|---|---|
| `--name layers-web1` | le nom du conteneur, que l'inventaire reprendra comme nom d'hôte |
| `-p 127.0.0.1:28081:80` | publie le port 80 du conteneur sur le port 28081 de votre poste, en local seulement |
| `debian:12 sleep infinity` | une Debian minimale qui reste allumée sans rien faire |

Si le port 28081 est déjà pris sur votre machine, `docker run` le signale par
`port is already allocated`. Les vérifications du chapitre attendent ce port : retrouvez le
conteneur qui l'occupe avec `docker ps` (colonne `PORTS`), arrêtez-le, puis relancez le bloc.

```verify
c=layers-web1
etat=$(docker container inspect -f '{{.State.Running}}' "$c" 2>/dev/null)
if [ "$etat" != "true" ]; then
  echo "le conteneur $c n'existe pas ou est arrêté : lancez le bloc ci-dessus"
  exit 1
fi
if ! docker container inspect -f '{{json .HostConfig.PortBindings}}' "$c" | grep -q '"28081"'; then
  echo "$c tourne, mais son port 80 n'est pas publié sur 28081 : supprimez-le (docker rm -f $c) et relancez le bloc"
  exit 1
fi
echo "$c tourne, port 80 publié sur 127.0.0.1:28081"
```

## L'inventaire, en INI ou en YAML

L'inventaire déclare les **hôtes**, rangés en **groupes**, avec d'éventuelles **variables**. Il
existe en deux formats équivalents. Le format **INI** est compact :

```ini
# Exemple : un groupe "web", un hôte, des variables
[web]
web1 ansible_connection=community.docker.docker http_port=80

[web:vars]
admin_email=ops@example.com
```

La section `[web:vars]` déclare des variables communes à **tous** les hôtes du groupe `web`. Le
même inventaire au format **YAML** est plus verbeux, mais plus lisible quand il grossit :

```yaml
# Exemple : le même inventaire, au format YAML
all:
  children:
    web:
      vars:
        admin_email: ops@example.com      # variable commune au groupe
      hosts:
        web1:
          ansible_connection: community.docker.docker
          http_port: 80                   # variable propre à l'hôte
```

En YAML, tout part du groupe implicite `all`, qui contient toujours tous les hôtes ; ses
`children` sont les groupes, ici `web`. Ces exemples mélangent deux sortes de variables :

| Variable | Sorte | Qui l'utilise |
|---|---|---|
| `ansible_connection` | **variable de connexion**, reconnue par Ansible (comme `ansible_host`, `ansible_user`) | Ansible lui-même, pour joindre l'hôte |
| `http_port`, `admin_email` | **variable « métier »**, inventée par vous | vos tâches et vos templates |

Les variables métier deviennent vraiment utiles avec les templates, dans un prochain chapitre.

> 📖 [Construire un inventaire](https://docs.ansible.com/ansible/latest/inventory_guide/intro_inventory.html)

## Écrire l'inventaire du chapitre

Pour ce chapitre, on garde le format INI et une seule ligne d'hôte. Créez le dossier
`atelier/apache/` à la racine du dépôt, puis, dedans, le fichier `inventory.ini` :

🚧 **À compléter** — `atelier/apache/inventory.ini`

```ini
[web]
# TODO : l'hôte layers-web1, joint par le plugin de connexion Docker
```

```verify
f=atelier/apache/inventory.ini
if [ ! -f "$f" ]; then echo "absent : $f (créez-le à la racine du dépôt, dans atelier/apache/)"; exit 1; fi
if ! grep -q '^\[web\]' "$f"; then echo "le groupe [web] manque dans $f"; exit 1; fi
if ! grep -q '^layers-web1 .*ansible_connection=community.docker.docker' "$f"; then
  echo "la ligne de l'hôte layers-web1, avec ansible_connection=community.docker.docker, manque dans $f"
  exit 1
fi
echo "inventaire correct : $f"
```

```hint
C'est la même forme que l'inventaire du chapitre précédent : un nom d'hôte, puis
`ansible_connection=…` sur la même ligne.
```

````solution
Le fichier `atelier/apache/inventory.ini` complet :

```ini
[web]
layers-web1 ansible_connection=community.docker.docker
```
````
