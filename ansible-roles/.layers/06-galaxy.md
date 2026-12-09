---
title: "06 - Installer un rôle de Galaxy"
description: "Ajouter un rôle publié sur Ansible Galaxy à requirements.yml, l'installer avec les collections, regarder ce qu'il règle par défaut, puis ranger le conteneur."
---

Vos rôles vivent dans le projet ; d'autres sont publiés sur **Ansible Galaxy**, comme les collections. `requirements.yml` déclare les deux, et une commande les installe. Cette étape est un **objectif**.

## 06.1 - Déclarer et installer un rôle de Galaxy

<!-- goal: configure, run -->

Le rôle `geerlingguy.apache`, l'un des plus utilisés, installe et règle Apache sur Debian, Ubuntu et les distributions RedHat. Vous ne l'appliquez pas : vous l'installez pour voir comment un rôle publié se déclare et se lit.

🚧 **À compléter** : ajoutez cette section à la fin de `~/byte-layers/ansible/web/requirements.yml`, et remplacez chaque `____`.

```yaml
roles:
  - name: "____" # l'auteur, un point, puis le nom du rôle
    version: "____" # la dernière version, en tête de sa page Galaxy
```

Épingler la version garantit que chacun installe le même rôle, comme le lock file d'un gestionnaire de paquets.

📖 [Le fichier requirements.yml : rôles et collections](https://docs.ansible.com/ansible/latest/galaxy/user_guide.html#installing-roles-and-collections-from-the-same-requirements-yml-file) · [geerlingguy.apache sur Galaxy](https://galaxy.ansible.com/ui/standalone/roles/geerlingguy/apache/)

```hint
`name: "geerlingguy.apache"` et `version: "4.2.1"`, au même niveau d'indentation.
```

````solution
`requirements.yml` :

```yaml
collections:
  - name: "community.docker"
  - name: "community.general"
roles:
  - name: "geerlingguy.apache"
    version: "4.2.1"
```
````

`ansible-galaxy install -r` installe les rôles **et** les collections du fichier. Les rôles vont dans le premier dossier de `roles_path`, votre `roles/` :

```exec
cd ~/byte-layers/ansible/web && ansible-galaxy install -r requirements.yml
```

La commande télécharge le rôle depuis GitHub, où Galaxy le référence, puis le décompresse :

```text
- downloading role from https://github.com/geerlingguy/ansible-role-apache/archive/4.2.1.tar.gz
- extracting geerlingguy.apache to /home/vous/byte-layers/ansible/web/roles/geerlingguy.apache
- geerlingguy.apache (4.2.1) was installed successfully
```

Listez les rôles que voit le projet, les vôtres et celui de Galaxy :

```exec
cd ~/byte-layers/ansible/web && ansible-galaxy role list
```

```verify
cd ~/byte-layers/ansible/web 2>/dev/null || exit 1
grep -q '____' requirements.yml && { echo "requirements.yml : il reste une valeur ____ à remplir."; exit 1; }
grep -q 'geerlingguy.apache' requirements.yml || { echo "requirements.yml : il manque le rôle geerlingguy.apache."; exit 1; }
[ -f roles/geerlingguy.apache/defaults/main.yml ] || { echo "Le rôle n'est pas dans roles/ : lancez ansible-galaxy install -r requirements.yml depuis le dossier du projet."; exit 1; }
echo "Le rôle de Galaxy est installé dans roles/."
```

## 06.2 - Lire les valeurs par défaut d'un rôle publié

<!-- goal: observe -->

🧪 Un rôle publié se règle par ses valeurs par défaut : c'est son mode d'emploi. Affichez le début des siennes :

```exec
cd ~/byte-layers/ansible/web && head -20 roles/geerlingguy.apache/defaults/main.yml
```

Vous y trouvez la même idée que dans votre rôle, en plus complet : `apache_listen_port`, `apache_vhosts`… On l'adopterait en surchargeant ces variables dans `group_vars/`, sans toucher à son code. Ouvrez aussi `roles/geerlingguy.apache/tasks/main.yml` : il charge un fichier de variables par famille de système, avec `include_vars`, la technique qui rend un rôle multi-distribution.

Les rôles téléchargés ne se versionnent pas : `requirements.yml` suffit à les réinstaller. Ajoutez le dossier du rôle à `.gitignore`, comme on ignore `node_modules/` ; vos propres rôles, eux, restent dans Git :

```exec
cd ~/byte-layers/ansible/web && printf 'roles/geerlingguy.apache/\n' >> .gitignore
```

⚖️ Un rôle publié seul, comme celui-ci, s'installe avec `roles:` dans `requirements.yml`. De plus en plus de rôles sont livrés **dans une collection**, avec ses modules : on installe alors la collection, et le rôle s'appelle par son nom complet, `auteur.collection.role`.

## 06.3 - Ranger le conteneur

Le lab suivant configure une machine dans le cloud et reprend les rôles de `~/byte-layers/ansible/web`, pas le conteneur. Supprimez-le :

```exec
docker rm -f layers-web1
```

Gardez le dossier `~/byte-layers/ansible/web` : ses rôles et sa passphrase resservent.

## Récap

- Un **rôle** est un dossier à structure imposée (`tasks/`, `handlers/`, `templates/`, `defaults/`, `vars/`, `meta/`), chaque sorte de fichier dans un `main.yml` ; `ansible-galaxy role init --init-path roles <nom>` le crée.
- `roles_path` dit où chercher les rôles ; depuis un rôle, `template` cherche `src` dans son propre `templates/`.
- Le playbook se réduit à des plays qui listent leurs **`roles:`**.
- `defaults/` a la priorité la plus faible, faite pour être surchargée par `group_vars/` ou `-e` ; `vars/` passe avant l'inventaire.
- **`block`** / **`rescue`** / **`always`** rattrapent l'échec d'une tâche ; `backup: true` et `apache2ctl configtest` permettent de remettre l'ancienne configuration.
- `requirements.yml` déclare rôles et collections de Galaxy, `ansible-galaxy install -r requirements.yml` les installe ; on versionne le fichier, pas ce qu'il télécharge.
