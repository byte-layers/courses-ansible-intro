---
title: "Vers un rôle"
description: "Extraire l'amorçage Python dans un rôle, nettoyer, et le quiz du chapitre"
---

## Pourquoi un rôle ?

Votre bloc d'amorçage Python est **autonome** : il ne dépend ni d'Apache ni de la page
d'accueil, et toute cible minimale en aura besoin. C'est le candidat idéal pour un **rôle**, la
façon dont Ansible range des tâches pour les réutiliser.

Un rôle n'est pas un fichier mais un **dossier** à l'arborescence imposée : `tasks/`,
`handlers/`, `templates/`, `defaults/`… Ansible va chercher chaque type de contenu à un endroit
attendu : pour `tasks/`, `handlers/` ou `defaults/`, dans un fichier `main.yml`. Pour cet aperçu, seul `tasks/` nous concerne :

```text
atelier/apache/
├── inventory.ini
├── bootstrap.yml
├── site.yml
├── site-roles.yml                 <- le playbook qui appelle le rôle (à créer)
└── roles/
    └── bootstrap_python/          <- le nom du rôle = le nom du dossier
        └── tasks/
            └── main.yml           <- les tâches du rôle (à créer)
```

> 📖 [Les rôles](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_reuse_roles.html)

## Extraire les tâches

Créez l'arborescence du rôle :

```exec
label: Créer le dossier du rôle
---
mkdir -p atelier/apache/roles/bootstrap_python/tasks && echo "dossier créé"
```

Créez ensuite le fichier `atelier/apache/roles/bootstrap_python/tasks/main.yml`, et
**copiez-y les deux tâches** de `bootstrap.yml`, c'est-à-dire ce qui se trouve sous `tasks:`.
Dans un rôle, le fichier ne contient **que** la liste des tâches : pas de `hosts:`, pas de
`tasks:`. Les tirets reviennent donc tout à gauche :

🚧 **À compléter** — `atelier/apache/roles/bootstrap_python/tasks/main.yml`

```yaml
- name: Python est-il présent ?
  ansible.builtin.raw: command -v python3
  # TODO : les trois lignes register / changed_when / failed_when de bootstrap.yml

- name: Installer Python (apt) si absent
  # TODO : la commande raw et sa condition when, reprises de bootstrap.yml
```

Le playbook, lui, se contente d'**appeler** le rôle. Créez `atelier/apache/site-roles.yml` :

```yaml
- name: Amorcer Python avec le rôle
  hosts: web
  gather_facts: false
  roles:
    - bootstrap_python    # Ansible le trouve dans le dossier roles/ à côté du playbook
```

Lancez-le :

```exec
label: Lancer site-roles.yml
---
ansible-playbook -i atelier/apache/inventory.ini atelier/apache/site-roles.yml
```

Python étant déjà installé, la première tâche du rôle répond `ok` et la seconde est sautée
(`skipping`) :

```text
layers-web1                : ok=1    changed=0    unreachable=0    failed=0    skipped=1    ...
```

`site-roles.yml` fait exactement ce que faisait `bootstrap.yml`, mais le play se réduit à une
ligne `roles:` au lieu d'une liste de tâches. Surtout, `bootstrap_python` peut désormais servir
dans n'importe quel autre playbook ou projet : il suffit de copier son dossier et de l'appeler.

```verify
f=atelier/apache/roles/bootstrap_python/tasks/main.yml
if [ ! -f "$f" ]; then echo "absent : $f"; exit 1; fi
if grep -qE '^[[:space:]]*(hosts|tasks):' "$f"; then
  echo "$f ne doit contenir que la liste des tâches, sans hosts: ni tasks:"
  exit 1
fi
for cle in register: changed_when: failed_when: 'when: pycheck'; do
  if ! grep -q "$cle" "$f"; then
    echo "il manque « $cle » dans $f (reprenez-le de bootstrap.yml)"
    exit 1
  fi
done
if [ ! -f atelier/apache/site-roles.yml ]; then echo "absent : atelier/apache/site-roles.yml"; exit 1; fi
out=$(ansible-playbook -i atelier/apache/inventory.ini atelier/apache/site-roles.yml 2>&1)
if [ $? -ne 0 ]; then
  echo "site-roles.yml échoue :"
  echo "$out" | grep -E 'ERROR|fatal' | head -5
  exit 1
fi
echo "le rôle bootstrap_python fonctionne"
```

```hint
Copiez les tâches de `bootstrap.yml` puis décalez-les de quatre espaces vers la gauche : le
tiret de `- name:` doit être en première colonne.
```

````solution
Le fichier `atelier/apache/roles/bootstrap_python/tasks/main.yml` complet :

```yaml
- name: Python est-il présent ?
  ansible.builtin.raw: command -v python3
  register: pycheck
  changed_when: false
  failed_when: false

- name: Installer Python (apt) si absent
  ansible.builtin.raw: apt-get update -y && apt-get install -y python3
  when: pycheck.rc != 0
```
````

Ce n'est qu'un aperçu : un rôle complet a aussi des **handlers**, des **templates** et des
**variables par défaut**. Vous les verrez une fois que vous aurez de quoi les remplir.

## Nettoyer

Le chapitre est terminé côté pratique. Supprimez le conteneur ; vos fichiers restent dans
`atelier/apache/`, pour mémoire.

```exec
label: Supprimer layers-web1
---
docker rm -f layers-web1
```

```verify
if docker container inspect layers-web1 >/dev/null 2>&1; then
  echo "layers-web1 existe encore : lancez le bloc ci-dessus"
  exit 1
fi
echo "layers-web1 supprimé"
```

## Quiz du chapitre

Ce quiz valide le chapitre.

```quiz
title: Premier playbook — validation
tracksProgress: true
submitMode: last-only
questions:
  - prompt: Pourquoi le premier ping vers layers-web1 a-t-il échoué ?
    answers:
      - "Le conteneur n'avait pas de serveur SSH"
      - "L'image debian:12 ne contient pas Python, nécessaire pour exécuter le module sur la cible"
      - "Le port 80 n'était pas publié"
      - "Il manquait become: true"
    correct: 2
    explanation: |
      Le message `/usr/bin/python3: not found` le dit : le module `ping` s'exécute en Python
      sur la cible. SSH n'intervient pas avec la connexion Docker.
  - prompt: Quel module permet d'installer Python sur une cible qui n'en a pas ?
    answers:
      - "ansible.builtin.apt"
      - "ansible.builtin.package"
      - "ansible.builtin.raw"
      - "ansible.builtin.service"
    correct: 3
    explanation: |
      `apt` et `package` sont des modules Python : ils ont le même problème que `ping`. Seul
      `raw` envoie une commande shell brute, sans Python.
  - prompt: Pourquoi gather_facts est-il à false dans le play d'amorçage ?
    answers:
      - "Pour accélérer le playbook, sans autre raison"
      - "Parce que la collecte des informations sur la cible exige Python, encore absent"
      - "Parce que les facts sont interdits dans un conteneur"
      - "Pour éviter d'afficher des informations sensibles"
    correct: 2
    explanation: |
      La collecte des facts s'exécute en Python sur la cible : elle échouerait avant même la
      première tâche.
  - prompt: Avec become true, la première tâche échoue sur sudo not found. Quelle est la réponse la plus juste ?
    answers:
      - "Installer sudo dans l'image, c'est indispensable pour Ansible"
      - "La connexion Docker entre déjà en root : become est inutile ici, mais à garder sur un serveur joint en SSH"
      - "Remplacer become par gather_facts"
      - "Passer la connexion en ssh"
    correct: 2
    explanation: |
      `docker exec` exécute en root par défaut. Installer `sudo` marcherait, mais résoudrait un
      problème qui n'existe pas ; sur un vrai serveur avec un utilisateur ordinaire, `become`
      redevient nécessaire.
  - prompt: Quelles affirmations décrivent l'état voulu plutôt qu'une commande ? (plusieurs réponses)
    answers:
      - "state: present sur le module apt"
      - "raw: apt-get install -y apache2"
      - "state: started sur le module service"
      - "raw: service apache2 start"
    correct: [1, 3]
    explanation: |
      `present` et `started` décrivent un résultat, que le module vérifie avant d'agir. Les
      commandes `raw` s'exécutent à chaque passage, sans vérifier : elles ne sont pas
      idempotentes d'elles-mêmes.
  - prompt: Après une suppression manuelle de la page, le playbook affiche changed=1. Que s'est-il passé ?
    answers:
      - "Ansible a tout réinstallé"
      - "Seule la tâche copy a agi, car seul le fichier ne correspondait plus à l'état voulu"
      - "Ansible a détecté la dérive et l'a seulement signalée"
      - "Le handler d'Apache s'est déclenché"
    correct: 2
    explanation: |
      Chaque tâche compare l'état voulu et l'état réel ; seule la page manquait. Ansible corrige
      la dérive en rejouant ; le `changed` la trahit après coup, alors qu'un `terraform plan`
      la montre avant d'agir.
  - prompt: Que doit contenir le fichier tasks/main.yml d'un rôle ?
    answers:
      - "Un play complet, avec hosts: et tasks:"
      - "Uniquement la liste des tâches"
      - "L'inventaire des cibles du rôle"
      - "Le nom du rôle et sa version"
    correct: 2
    explanation: |
      Le play (et donc `hosts:`) reste dans le playbook qui appelle le rôle via `roles:`. Le
      fichier `tasks/main.yml` ne contient que des tâches.
  - prompt: Comment défait-on avec Ansible ce qu'un playbook a installé ?
    answers:
      - "Avec ansible-playbook --destroy"
      - "Avec des tâches inverses explicites, comme state: absent"
      - "Ansible garde un state et sait tout défaire seul"
      - "C'est impossible"
    correct: 2
    explanation: |
      Sans state, Ansible ne sait pas ce qu'il a fait. On écrit donc des tâches inverses,
      souvent dans un playbook dédié.
```
