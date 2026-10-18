---
title: "Facts, conditions et boucles"
description: "Ce qu'Ansible découvre sur la cible, et des tâches qui s'y adaptent"
---

## Les facts

Les **facts** sont des informations qu'Ansible **collecte sur la cible** au début d'un play :
système, version, adresses IP, mémoire… Il les expose ensuite comme des variables, nommées
`ansible_*`, utilisables partout dans le play. C'est le rôle de `gather_facts: true`, la valeur
par défaut d'un play. Vous l'aviez désactivé jusqu'ici, car la collecte s'exécute en Python sur
la cible.

Le module **`setup`** fait cette collecte à la demande. Lancez-le en ad hoc, avec un filtre pour
ne garder que les informations sur la distribution et la **famille** de système, `ansible_os_family`, dont la section suivante se sert :

```exec
label: Les facts de distribution
---
ansible -i atelier/apache/inventory.ini web -m setup -a 'filter=ansible_*distribution*,ansible_os_family'
```

Vous obtenez, entre autres lignes :

```text
layers-web1 | SUCCESS => {
    "ansible_facts": {
        "ansible_distribution": "Debian",
        "ansible_distribution_major_version": "12",
        "ansible_distribution_release": "bookworm",
        ...
        "ansible_os_family": "Debian",
        ...
```

Sans le filtre, `-m setup` affiche **tous** les facts : plusieurs centaines de lignes. C'est un
bon moyen de découvrir ce qui est disponible.

> 📖 [Facts](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_vars_facts.html)

Une autre source de variables vous est déjà connue : **`register`**, qui enregistre le résultat
d'une tâche. Vous l'avez utilisé au chapitre 2 (`register: pycheck`, puis
`when: pycheck.rc != 0`). Facts et `register` ont le même usage : prendre une décision selon ce
qui se passe réellement sur la cible.

```verify
if ansible -i atelier/apache/inventory.ini web -m setup -a 'filter=ansible_distribution' 2>/dev/null | grep -q '"ansible_distribution": "Debian"'; then
  echo "les facts de layers-web1 sont lisibles : Debian"
else
  echo "impossible de lire les facts de layers-web1 : le conteneur tourne-t-il, avec Python ?"
  exit 1
fi
```

## Conditions et boucles

Grâce aux facts, une tâche peut ne s'exécuter que sur certaines cibles : c'est le rôle de
**`when`**. Et une tâche peut se répéter sur une liste : c'est le rôle de **`loop`**. Voici un
exemple qui installe Apache selon la famille de la distribution, puis plusieurs paquets en
boucle :

```yaml
# Exemple : condition sur un fact
- name: Installer Apache (famille Debian)
  ansible.builtin.apt:
    name: apache2
    state: present
  when: ansible_os_family == "Debian"

# Exemple : sous RedHat / Fedora, le paquet s'appelle httpd et le gestionnaire dnf
- name: Installer Apache (famille RedHat)
  ansible.builtin.dnf:
    name: httpd
    state: present
  when: ansible_os_family == "RedHat"

# Exemple : boucle, la tâche est répétée pour chaque élément ; item vaut l'élément courant
- name: Installer les paquets web
  ansible.builtin.apt:
    name: "{{ item }}"
    state: present
  loop:
    - apache2
    - php
    - libapache2-mod-php
```

Trois points à retenir de cet exemple :

| Élément | Ce qu'il faut savoir |
|---|---|
| `when:` | s'écrit **sans** accolades : c'est déjà une expression Jinja2 |
| `loop:` | la tâche tourne une fois par élément ; l'élément courant s'appelle `item` |
| `"{{ item }}"` | entre guillemets, car une valeur YAML qui commence par `{` serait lue comme un dictionnaire |

> 📖 [Conditions](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_conditionals.html) ·
> [Boucles](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_loops.html)

## Le module package : une alternative

Gérer `apt`, `dnf`, `yum`… à coups de `when` devient vite lourd. Ansible fournit
**`ansible.builtin.package`**, qui choisit tout seul le gestionnaire de paquets de la cible. Il
n'abstrait pourtant pas le **nom** des paquets (`apache2` sous Debian, `httpd` sous RedHat) : on
range donc souvent ce nom dans un fichier de variables **par famille de système**, chargé selon
un fact.

```yaml
# Exemple : vars/Debian.yml contient   apache_pkg: apache2
#           vars/RedHat.yml contient   apache_pkg: httpd
- name: Charger les variables propres au système
  ansible.builtin.include_vars: "vars/{{ ansible_os_family }}.yml"

- name: Installer Apache, quel que soit le gestionnaire de paquets
  ansible.builtin.package:
    name: "{{ apache_pkg }}"
    state: present
```

Il vaut mieux préférer `package` dès que vous visez plusieurs familles de systèmes ; avec une
seule famille, comme dans ce cours, `apt` reste plus explicite et donne accès à ses options
propres (`update_cache`).

> 📖 [Module `package`](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/package_module.html) ·
> [Module `include_vars`](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/include_vars_module.html)

## Testez-vous

```quiz
title: Facts, conditions et boucles — entraînement
tracksProgress: false
showNotice: false
questions:
  - prompt: Pourquoi gather_facts était-il à false dans les playbooks du chapitre 2 ?
    answers:
      - "Parce que les facts n'existent pas pour un conteneur"
      - "Parce que la collecte s'exécute en Python sur la cible, absent au départ"
      - "Parce que les facts ralentissent toujours trop les playbooks"
    correct: 2
    explanation: |
      La collecte des facts est un module Python comme les autres. Sur une cible sans Python,
      elle échoue avant la première tâche.
  - prompt: Dans une tâche avec loop, comment s'appelle l'élément courant ?
    answers:
      - "loop"
      - "item"
      - "element"
    correct: 2
    explanation: |
      Ansible expose l'élément courant sous le nom `item`, qu'on écrit `"{{ item }}"` dans les
      paramètres du module.
  - prompt: Que fait ansible.builtin.package que ne fait pas ansible.builtin.apt ?
    answers:
      - "Il traduit automatiquement le nom des paquets d'une distribution à l'autre"
      - "Il choisit le gestionnaire de paquets de la cible (apt, dnf…)"
      - "Il installe les paquets plus vite"
    correct: 2
    explanation: |
      `package` abstrait le gestionnaire, pas le nom du paquet : `apache2` et `httpd` restent à
      gérer, souvent par une variable par famille de système.
```
