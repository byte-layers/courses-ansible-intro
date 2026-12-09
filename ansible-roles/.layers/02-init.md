---
title: "02 - Créer les squelettes des rôles"
description: "Générer les rôles bootstrap_python et apache avec ansible-galaxy role init, lire leur arborescence, et dire à Ansible où les trouver."
---

Un rôle est un dossier dont les sous-dossiers ont des noms imposés : Ansible sait où chercher chaque sorte de fichier, toujours dans un `main.yml`. La commande `ansible-galaxy role init` crée cette arborescence. Cette étape est un **objectif**.

## 02.1 - Générer les deux rôles

<!-- goal: create -->

`--init-path` dit où créer le rôle ; le dernier argument est son nom. Créez le rôle d'amorçage :

```exec
cd ~/byte-layers/ansible/web && ansible-galaxy role init --init-path roles bootstrap_python
```

Puis le rôle du serveur web, avec la même commande et un autre nom :

```exec
cd ~/byte-layers/ansible/web && ansible-galaxy role init --init-path roles apache
```

Chaque commande répond `Role … was created successfully`. Voici l'arborescence d'un rôle :

```text
roles/apache/
├── defaults/main.yml    les valeurs par défaut, faites pour être surchargées
├── files/               les fichiers à copier tels quels
├── handlers/main.yml    les handlers
├── meta/main.yml        la description du rôle et ses dépendances
├── tasks/main.yml       les tâches : le cœur du rôle
├── templates/           les templates .j2
├── tests/               un inventaire et un playbook de test
├── vars/main.yml        les valeurs internes au rôle, qu'on ne surcharge pas
└── README.md
```

`defaults/` et `vars/` portent tous deux des variables, mais pas avec la même priorité. Celles de `defaults/` ont la **plus faible** de toutes : une valeur de l'inventaire, de `group_vars/` ou de `-e` les remplace. Celles de `vars/` passent avant l'inventaire. Ce qu'on veut rendre réglable va donc dans `defaults/`.

📖 [La structure d'un rôle](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_reuse_roles.html#role-directory-structure) · [ansible-galaxy role init](https://docs.ansible.com/ansible/latest/cli/ansible-galaxy.html#role-init)

```verify
D=~/byte-layers/ansible/web/roles
for r in bootstrap_python apache; do for f in tasks/main.yml handlers/main.yml defaults/main.yml; do [ -f "$D/$r/$f" ] || { echo "Il manque $D/$r/$f : lancez ansible-galaxy role init --init-path roles $r."; exit 1; }; done; done
echo "Les squelettes des deux rôles sont créés."
```

## 02.2 - Dire à Ansible où sont les rôles

<!-- goal: configure -->

Ansible cherche les rôles dans un dossier `roles/` à côté du playbook, puis dans les dossiers de `roles_path`. Le déclarer dans `ansible.cfg` rend le projet explicite, et c'est là que la commande d'installation de l'étape 06 posera les rôles de Galaxy.

🚧 **À compléter** : ajoutez cette ligne à la fin de `~/byte-layers/ansible/web/ansible.cfg`, dans la section `[defaults]`, et remplacez le `____`.

```ini
roles_path = ____ ; le dossier passé à --init-path en 02.1
```

Dans `ansible.cfg`, un commentaire en fin de ligne commence par `;` : Ansible l'ignore. Un `#` n'est un commentaire qu'en début de ligne ; en fin de ligne, il ferait partie de la valeur.

📖 [Le réglage roles_path](https://docs.ansible.com/ansible/latest/reference_appendices/config.html#default-roles-path)

```hint
`roles_path = roles` : un chemin relatif au dossier du projet.
```

````solution
`ansible.cfg` :

```ini
[defaults]
inventory = inventory.ini
interpreter_python = auto_silent
roles_path = roles
```
````

```verify
F=~/byte-layers/ansible/web/ansible.cfg
grep -q '____' "$F" && { echo "ansible.cfg : il reste une valeur ____ à remplir."; exit 1; }
grep -Eq '^roles_path *= *(\./)?roles' "$F" || { echo "ansible.cfg : il manque roles_path = roles."; exit 1; }
echo "Ansible cherche les rôles dans roles/."
```
