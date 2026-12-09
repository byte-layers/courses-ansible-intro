---
title: "01 - Installer Ansible et la collection Docker"
description: "Installer Ansible avec pipx, vérifier sa version, puis installer la collection community.docker qui permet de joindre des conteneurs."
---

Ansible est un programme Python qui tourne sur **votre poste**, le **poste de contrôle** : c'est de là qu'il joint les machines à configurer. Rien ne s'installe sur ces machines. Cette étape est un **objectif**.

## 01.1 - Installer Ansible avec pipx

<!-- goal: install -->

La documentation d'Ansible conseille **pipx** : il installe un programme Python dans son propre environnement, sans toucher au Python de votre système. Vérifiez qu'il est là :

```exec
pipx --version
```

S'il manque, installez-le : `brew install pipx` sur macOS, `sudo apt install pipx` sous Ubuntu ou WSL, puis `pipx ensurepath` et un nouveau terminal.

Installez Ansible. Le paquet `ansible` contient le moteur, **ansible-core**, et une sélection de collections ; `--include-deps` rend aussi disponibles les commandes de `ansible-core` :

```exec
pipx install --include-deps ansible
```

Si vous avez déjà Ansible par un autre moyen (Homebrew, paquet de votre distribution), gardez-le : ce lab demande `ansible-core` 2.16 ou plus récent. Vérifiez la version :

```exec
ansible --version
```

La première ligne donne la version du moteur, par exemple `ansible [core 2.19.3]`. Les lignes suivantes disent quel Python l'exécute et où il cherche ses collections.

📖 [Installer Ansible avec pipx](https://docs.ansible.com/ansible/latest/installation_guide/intro_installation.html#installing-and-upgrading-ansible-with-pipx)

```verify
command -v ansible >/dev/null || { echo "La commande ansible est introuvable : relancez pipx install, puis ouvrez un nouveau terminal."; exit 1; }
v=$(ansible --version | sed -n '1s/.*core \([0-9]*\.[0-9]*\).*/\1/p')
[ -n "$v" ] || { echo "Impossible de lire la version d'ansible-core."; exit 1; }
maj=${v%%.*}; min=${v#*.}
if [ "$maj" -lt 2 ] || { [ "$maj" -eq 2 ] && [ "$min" -lt 16 ]; }; then echo "ansible-core $v : il faut 2.16 ou plus récent."; exit 1; fi
echo "ansible-core $v est installé."
```

## 01.2 - Installer la collection community.docker

<!-- goal: install -->

Le moteur sait joindre une machine en SSH. Pour entrer dans un **conteneur**, il lui faut un **plugin de connexion** qui passe par Docker : il est livré dans la **collection** `community.docker`. Une collection est un paquet de modules et de plugins, publié sur **Ansible Galaxy**, le registre d'Ansible ; la commande `ansible-galaxy` les installe.

```exec
ansible-galaxy collection install community.docker
```

Si le paquet `ansible` l'a déjà apportée, la commande répond `Nothing to do`. Listez-la pour voir sa version :

```exec
ansible-galaxy collection list community.docker
```

📖 [Installer des collections](https://docs.ansible.com/ansible/latest/collections_guide/collections_installing.html) · [Le plugin de connexion community.docker.docker](https://docs.ansible.com/ansible/latest/collections/community/docker/docker_connection.html)

```verify
ansible-galaxy collection list community.docker 2>/dev/null | grep -q '^community\.docker ' || { echo "La collection community.docker n'est pas installée : lancez ansible-galaxy collection install community.docker."; exit 1; }
echo "La collection community.docker est installée."
```
