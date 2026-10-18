---
title: "Un premier ping"
description: "Vérifier le poste, installer community.docker, joindre un conteneur sans SSH"
objectives:
  - Vérifier que Docker, Ansible et curl sont présents
  - Installer la collection community.docker
  - Écrire un inventaire minimal et lancer une commande ad hoc
---

## Vérifier votre poste

Commençons par le poste de contrôle : c'est votre machine. Le bloc ci-dessous affiche la version
de chaque outil dont le cours a besoin, et signale ceux qui manquent.

```exec
label: Versions des outils
---
# Pour chaque outil, afficher sa version ou signaler son absence
for outil in docker ansible curl; do
  if command -v "$outil" >/dev/null 2>&1; then
    echo "OK      $outil : $("$outil" --version 2>/dev/null | head -1)"
  else
    echo "ABSENT  $outil"
  fi
done
```

Si Ansible manque, installez-le en suivant la
[documentation officielle](https://docs.ansible.com/ansible/latest/installation_guide/intro_installation.html)
(avec `pipx install ansible-core`, ou le paquet de votre distribution), puis relancez le bloc.
Sous Windows, tout le cours se suit depuis **WSL 2** : Ansible ne tourne pas nativement sous
Windows.

La vérification contrôle aussi que le démon Docker répond, car un client Docker installé mais
un Docker Desktop arrêté est l'erreur la plus fréquente à ce stade.

```verify
manque=0
for outil in docker ansible ansible-playbook curl; do
  if ! command -v "$outil" >/dev/null 2>&1; then
    echo "absent : $outil"
    manque=1
  fi
done
if [ "$manque" -eq 1 ]; then exit 1; fi

# Le client est là ; le démon répond-il ?
if ! docker info >/dev/null 2>&1; then
  echo "Docker est installé mais le démon ne répond pas : démarrez Docker (Docker Desktop ou le service docker)"
  exit 1
fi
echo "trouvés : docker (démon actif), ansible, ansible-playbook, curl"
```

```hint
Sous macOS : Docker Desktop doit être lancé (icône de la baleine). Sous Linux :
`sudo systemctl start docker`, et votre utilisateur doit être dans le groupe `docker`.
```

## Installer la collection community.docker

Le plugin de connexion vers les conteneurs, `community.docker.docker`, ne fait pas partie
d'`ansible-core` : il est fourni par la collection **`community.docker`**, qu'on installe avec
`ansible-galaxy`. Le bloc ci-dessous ne l'installe que si elle manque, car beaucoup
d'installations d'Ansible l'embarquent déjà.

```exec
label: Installer community.docker si besoin
---
# Déjà présente ? Alors on ne fait rien.
if ansible-galaxy collection list community.docker 2>/dev/null | grep -q '^community.docker '; then
  echo "community.docker est déjà installée :"
  ansible-galaxy collection list community.docker 2>/dev/null | grep '^community.docker '
  exit 0
fi

# Sinon, téléchargement depuis Ansible Galaxy (il faut du réseau)
ansible-galaxy collection install community.docker || { echo "Installation impossible : vérifiez votre connexion"; exit 0; }
```

> 📖 [Installer des collections](https://docs.ansible.com/ansible/latest/collections_guide/collections_installing.html)

```verify
if ansible-galaxy collection list community.docker 2>/dev/null | grep -q '^community.docker '; then
  echo "trouvée : $(ansible-galaxy collection list community.docker 2>/dev/null | grep '^community.docker ' | head -1)"
else
  echo "la collection community.docker n'est pas installée : lancez le bloc ci-dessus"
  exit 1
fi
```

## Démarrer une cible

Il faut maintenant quelque chose à joindre. Votre première cible est un conteneur
`python:3.12-slim` qui ne fait rien (`sleep infinity`) : il reste simplement allumé pour
qu'Ansible puisse y entrer. On choisit une image qui contient déjà Python, puisque les modules
Ansible en ont besoin ; le chapitre suivant traitera le cas d'une image **sans** Python.

```exec
label: Démarrer le conteneur layers-cible
---
# Télécharger l'image une seule fois (docker run le ferait, mais sans message clair hors ligne)
if ! docker image inspect python:3.12-slim >/dev/null 2>&1; then
  echo "Téléchargement de python:3.12-slim (première fois seulement)…"
  docker pull -q python:3.12-slim || { echo "Téléchargement impossible : vérifiez votre connexion"; exit 0; }
fi

# Ne pas recréer le conteneur s'il existe déjà
if docker container inspect layers-cible >/dev/null 2>&1; then
  docker start layers-cible >/dev/null
  echo "layers-cible existait déjà : il est démarré"
elif docker run -d --name layers-cible python:3.12-slim sleep infinity >/dev/null; then
  echo "layers-cible démarré"
else
  # Docker a pu laisser un conteneur créé mais jamais démarré : on le retire
  docker rm -f layers-cible >/dev/null 2>&1
  echo "Échec du démarrage : lisez l'erreur de Docker ci-dessus"
fi
```

```verify
c=layers-cible
etat=$(docker container inspect -f '{{.State.Running}}' "$c" 2>/dev/null)
if [ "$etat" = "true" ]; then
  echo "le conteneur $c tourne"
else
  echo "le conteneur $c n'existe pas ou est arrêté : lancez le bloc ci-dessus"
  exit 1
fi
```

## Écrire l'inventaire

L'**inventaire** dit à Ansible **qui** il doit joindre, et **comment**. Créez le dossier
`atelier/ping/` à la racine de ce dépôt, puis, dedans, un fichier `inventory.ini` avec ce
contenu :

```ini
[demo]
layers-cible ansible_connection=community.docker.docker
```

Ces deux lignes se lisent ainsi :

| Élément | Rôle |
|---|---|
| `[demo]` | déclare un **groupe** nommé `demo` ; on désignera les cibles par ce nom |
| `layers-cible` | un **hôte** du groupe ; avec la connexion Docker, c'est le **nom du conteneur** |
| `ansible_connection=community.docker.docker` | le **plugin de connexion** à utiliser pour cet hôte : `docker exec`, pas SSH |

> 📖 [Construire un inventaire](https://docs.ansible.com/ansible/latest/inventory_guide/intro_inventory.html)

```verify
f=atelier/ping/inventory.ini
if [ ! -f "$f" ]; then echo "absent : $f (créez-le à la racine du dépôt, dans atelier/ping/)"; exit 1; fi
if ! grep -q '^\[demo\]' "$f"; then echo "le groupe [demo] manque dans $f"; exit 1; fi
if ! grep -q '^layers-cible .*ansible_connection=community.docker.docker' "$f"; then
  echo "la ligne de l'hôte layers-cible, avec ansible_connection=community.docker.docker, manque dans $f"
  exit 1
fi
echo "inventaire correct : $f"
```

```hint
Le fichier doit s'appeler exactement `atelier/ping/inventory.ini`, chemin pris depuis la racine
du dépôt (le dossier qui contient `.layers/`). Le nom de l'hôte doit être identique au nom du
conteneur : `layers-cible`.
```

````solution
Depuis la racine du dépôt :

```bash
mkdir -p atelier/ping
printf '[demo]\nlayers-cible ansible_connection=community.docker.docker\n' > atelier/ping/inventory.ini
```
````

## Ping… pong

Tout est en place : un poste de contrôle, une collection, une cible et un inventaire. Lancez une
commande **ad hoc** : le module `ping` d'Ansible n'envoie pas de paquet réseau comme la commande
`ping` du système, il vérifie qu'Ansible sait **entrer** dans la cible et y **exécuter** un
module Python.

```exec
label: ansible ping
---
ansible -i atelier/ping/inventory.ini demo -m ping
```

Cette commande se lit ainsi : `-i` désigne l'inventaire, `demo` est le groupe visé, `-m ping`
le module à exécuter. Vous devriez obtenir :

```text
layers-cible | SUCCESS => {
    "ansible_facts": {
        "discovered_interpreter_python": "/usr/local/bin/python3.12"
    },
    "changed": false,
    "ping": "pong"
}
```

Pas d'inquiétude si un `[WARNING]` sur l'interpréteur Python s'affiche au-dessus : Ansible
signale simplement qu'il a **cherché lui-même** le Python de la cible. C'est attendu.

Retenez surtout ceci : Ansible est entré dans le conteneur **sans SSH**, par la connexion Docker,
et a répondu `pong`. C'est la mécanique que tout le cours réutilise.

```verify
if ansible -i atelier/ping/inventory.ini demo -m ping >/dev/null 2>&1; then
  echo "Ansible joint layers-cible : pong"
else
  echo "le ping échoue : vérifiez que layers-cible tourne et relisez l'erreur affichée par le bloc ansible ping"
  exit 1
fi
```

```hint
`UNREACHABLE` signifie le plus souvent que le conteneur ne s'appelle pas comme l'hôte de
l'inventaire, ou qu'il est arrêté : comparez avec `docker ps`.
```

```hint
Un message qui dit que le plugin de connexion `community.docker.docker` est introuvable
signifie que la collection n'est pas installée : revenez à la section précédente.
```

## Nettoyer

Le conteneur ne sert plus. Supprimez-le :

```exec
label: Supprimer layers-cible
---
docker rm -f layers-cible
```

```verify
if docker container inspect layers-cible >/dev/null 2>&1; then
  echo "layers-cible existe encore : lancez le bloc ci-dessus"
  exit 1
fi
echo "layers-cible supprimé"
```

## Quiz du chapitre

Ce quiz valide le chapitre.

```quiz
title: Installation et concepts — validation
tracksProgress: true
submitMode: last-only
questions:
  - prompt: Dans l'inventaire de cette étape, que représente layers-cible ?
    answers:
      - "Un groupe d'hôtes"
      - "Un hôte ; avec la connexion Docker, c'est le nom du conteneur à joindre"
      - "Le nom de l'image Docker"
      - "Un module Ansible"
    correct: 2
    explanation: |
      Les crochets déclarent un groupe (`[demo]`) ; les lignes en dessous sont des hôtes. Avec
      `community.docker.docker`, le nom de l'hôte sert de nom de conteneur.
  - prompt: Que vérifie réellement la commande ansible -m ping ?
    answers:
      - "Que la cible répond à un paquet ICMP"
      - "Qu'Ansible sait se connecter à la cible et y exécuter un module Python"
      - "Que le port 22 de la cible est ouvert"
      - "Que l'inventaire est syntaxiquement correct, sans se connecter"
    correct: 2
    explanation: |
      Le module `ping` d'Ansible n'a rien à voir avec la commande `ping` du système : il entre
      dans la cible par le plugin de connexion et y exécute un petit module. Il échoue donc si
      la cible n'a pas Python.
  - prompt: Pourquoi avoir installé la collection community.docker ?
    answers:
      - "Pour installer Docker sur le poste de contrôle"
      - "Pour obtenir le plugin de connexion qui exécute les tâches dans un conteneur"
      - "Parce qu'ansible-core ne sait pas lire les fichiers .ini"
      - "Pour pouvoir lancer des conteneurs avec docker run"
    correct: 2
    explanation: |
      Le plugin `community.docker.docker` vient de cette collection. Docker lui-même s'installe
      séparément, et `docker run` n'a pas besoin d'Ansible.
  - prompt: Quelles affirmations sur Ansible sont exactes ? (plusieurs réponses)
    answers:
      - "Il pousse la configuration depuis le poste de contrôle"
      - "Il garde un agent actif sur chaque cible"
      - "Le même playbook peut viser un conteneur ou un serveur : c'est surtout la connexion qui change"
      - "Il crée l'infrastructure, puis Terraform la configure"
    correct: [1, 3]
    explanation: |
      Ansible fonctionne en push, sans agent permanent, et le plugin de connexion rend le
      playbook largement indépendant du type de cible (sur un serveur, on ajoute souvent
      l'élévation de privilèges). Le partage habituel est l'inverse de la dernière
      réponse : Terraform crée l'infrastructure, Ansible la configure.
  - prompt: Votre ping renvoie UNREACHABLE alors que la collection est installée. Quelle est la cause la plus probable ?
    answers:
      - "La cible n'a pas de serveur SSH"
      - "Le conteneur est arrêté, ou ne porte pas le nom de l'hôte de l'inventaire"
      - "Il manque become: true"
      - "Le groupe [demo] devrait s'appeler [all]"
    correct: 2
    explanation: |
      Avec la connexion Docker, Ansible cherche un conteneur du nom de l'hôte. S'il n'existe
      pas ou s'il est arrêté, la cible est injoignable. SSH n'intervient pas ici.
```
