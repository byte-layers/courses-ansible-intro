---
title: "Templates et handlers"
description: "Générer la configuration d'Apache, et ne le recharger que lorsqu'elle change"
---

## Un template Jinja2

Jusqu'ici, le module `copy` déposait des fichiers **tels quels**. Pour un fichier de
configuration qui dépend des variables, on utilise le module **`template`** : il prend un
fichier `.j2`, y remplace les expressions Jinja2 par leurs valeurs, puis dépose le résultat sur
la cible.

Vous allez générer le **vhost** d'Apache, le fichier qui décrit le site servi. Créez le dossier
`atelier/apache/templates/`, puis, dedans, le fichier `site.conf.j2` :

```text
# Généré par Ansible — ne pas éditer à la main
<VirtualHost *:80>
    ServerAdmin {{ admin_email }}
    ServerName {{ site_title | lower | replace(' ', '-') }}
    DocumentRoot /var/www/html
</VirtualHost>
```

Ce template utilise deux formes de Jinja2 :

| Expression | Résultat avec les valeurs de `group_vars/web.yml` |
|---|---|
| `{{ admin_email }}` | la valeur telle quelle : `ops@example.com` |
| `{{ site_title \| lower \| replace(' ', '-') }}` | la valeur passée dans des **filtres** : `Mon site` devient `mon site`, puis `mon-site` |

La première ligne, un commentaire, est une convention utile : quiconque ouvre le fichier sur le
serveur sait qu'il ne faut pas le modifier à la main, puisque le prochain passage d'Ansible
écraserait la modification.

> 📖 [Module `template`](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/template_module.html) ·
> [Templating Jinja2](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_templating.html) ·
> [Filtres Jinja2](https://jinja.palletsprojects.com/en/stable/templates/#filters)

```verify
f=atelier/apache/templates/site.conf.j2
if [ ! -f "$f" ]; then echo "absent : $f"; exit 1; fi
for motif in '{{ admin_email }}' 'site_title' '<VirtualHost'; do
  if ! grep -qF -- "$motif" "$f"; then echo "« $motif » manque dans $f"; exit 1; fi
done
echo "template présent : $f"
```

## Les handlers

Quand le vhost change, Apache doit **recharger** sa configuration. Mais le recharger à chaque
passage serait inutile, et parfois perturbant pour un service en production. La réponse
d'Ansible est le **handler** : une tâche qui ne s'exécute **que si une autre tâche la
notifie**, et **une seule fois**, à la fin du play (plus précisément : à la fin de chaque section
`roles:` ou `tasks:` du play, ce qui revient au même dans ce cours).

Le mécanisme tient en deux mots-clés :

```yaml
# Exemple : la tâche notifie le handler par son nom…
- name: Déployer le vhost
  ansible.builtin.template:
    src: templates/site.conf.j2
    dest: /etc/apache2/sites-available/000-default.conf
  notify: Recharger Apache

# …et le handler, déclaré dans la section handlers: du play, porte exactement ce nom
handlers:
  - name: Recharger Apache
    ansible.builtin.service:
      name: apache2
      state: reloaded
```

La notification n'est envoyée que si la tâche est `changed`. Un template identique au fichier
déjà en place ne notifie donc rien : c'est l'idempotence, appliquée aux services.

> 📖 [Handlers](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_handlers.html)

## Le playbook assemblé

Il est temps de tout réunir. Ajoutez d'abord la liste des paquets à `group_vars/web.yml`, à la
suite des deux variables existantes :

```yaml
web_packages:
  - apache2
  - php
  - libapache2-mod-php
```

Puis **remplacez tout le contenu** de `atelier/apache/site.yml` par le playbook ci-dessous. Il
contient **deux plays** : le premier amorce Python avec votre rôle, sans collecter de facts ; le
second peut alors collecter les facts et configurer le serveur. C'est la façon propre de remplacer
la tâche d'amorçage en une ligne du `site.yml` du chapitre 2, dont le `changed_when: false`
masquait une éventuelle installation.

🚧 **À compléter** — `atelier/apache/site.yml`

```yaml
- name: Amorcer Python
  hosts: web
  gather_facts: false
  roles:
    - bootstrap_python

- name: Serveur web paramétré
  hosts: web
  gather_facts: true            # Python est là : on peut collecter les facts
  tasks:
    - name: Afficher la cible
      ansible.builtin.debug:
        msg: "{{ inventory_hostname }} : {{ ansible_distribution }} {{ ansible_distribution_version }}"

    - name: Installer les paquets web
      ansible.builtin.apt:
        name: "{{ item }}"
        state: present
        update_cache: true
      loop:                     # TODO : la liste des paquets, lue dans group_vars
      when: ansible_os_family == "Debian"

    - name: Déployer le vhost
      ansible.builtin.template:
        src: templates/site.conf.j2
        dest: /etc/apache2/sites-available/000-default.conf
        mode: "0644"
      notify:                   # TODO : le nom exact du handler ci-dessous

    - name: Page d'accueil
      ansible.builtin.copy:
        content: "<h1>{{ site_title }}</h1>\n"
        dest: /var/www/html/index.html
        mode: "0644"

    - name: Démarrer et activer Apache
      ansible.builtin.service:
        name: apache2
        state: started
        enabled: true

  handlers:
    - name: Recharger Apache
      ansible.builtin.service:
        name: apache2
        state:                  # TODO : l'état qui recharge la configuration sans arrêter le service
```

Dans la tâche « Afficher la cible », `inventory_hostname` est une **variable magique**, fournie
par Ansible sans qu'on la définisse : le nom de l'hôte tel qu'écrit dans l'inventaire.

Lancez-le. L'installation de PHP rallonge ce premier passage d'une à deux minutes :

```exec
label: Lancer site.yml
---
ansible-playbook -i atelier/apache/inventory.ini atelier/apache/site.yml
```

Au premier passage, le vhost est créé : il notifie le handler, qui s'exécute à la fin.

```text
RUNNING HANDLER [Recharger Apache] *********************************************
changed: [layers-web1]

PLAY RECAP *********************************************************************
layers-web1                : ok=8    changed=5    unreachable=0    failed=0    skipped=1    ...
```

Le `skipped=1` vient du rôle `bootstrap_python` : Python étant déjà là, sa tâche d'installation est
sautée.

```exec
label: Interroger la page
---
curl -s http://127.0.0.1:28081
```

La page affiche désormais la valeur de `site_title` : `<h1>Mon site</h1>`.

```verify
gv=atelier/apache/group_vars/web.yml
titre=$(grep '^site_title:' "$gv" | sed "s/^site_title: *//; s/^[\"']//; s/[\"']\$//")
mail=$(grep '^admin_email:' "$gv" | sed "s/^admin_email: *//; s/^[\"']//; s/[\"']\$//")
for motif in 'notify: Recharger Apache' 'state: reloaded' 'web_packages'; do
  if ! grep -qF -- "$motif" atelier/apache/site.yml; then echo "« $motif » manque dans atelier/apache/site.yml (un TODO non complété ?)"; exit 1; fi
done
if ! ansible-playbook -i atelier/apache/inventory.ini atelier/apache/site.yml --syntax-check >/dev/null 2>&1; then
  echo "site.yml ne passe pas la vérification de syntaxe : ansible-playbook … --syntax-check affiche l'erreur"
  exit 1
fi
vhost=$(docker exec layers-web1 cat /etc/apache2/sites-available/000-default.conf 2>/dev/null)
case "$vhost" in
  *"Généré par Ansible"*) ;;
  *) echo "le vhost de layers-web1 n'est pas celui du template : lancez site.yml"; exit 1 ;;
esac
if ! echo "$vhost" | grep -qF -- "ServerAdmin $mail"; then
  echo "le vhost ne contient pas « ServerAdmin $mail » (valeur de group_vars) : relancez site.yml"
  exit 1
fi
body=$(curl -s --max-time 3 http://127.0.0.1:28081/ || true)
if ! echo "$body" | grep -qF -- "$titre"; then
  echo "la page ne contient pas « $titre » (valeur de site_title) : relancez site.yml"
  exit 1
fi
echo "vhost généré (ServerAdmin $mail) et page à jour (« $titre »)"
```

```hint
`'web_packages' is undefined` : la liste n'est pas dans `group_vars/web.yml`, ou elle est mal
indentée (les tirets sont décalés de deux espaces sous `web_packages:`).
```

```hint
`The requested handler 'xxx' was not found` : le texte de `notify:` doit être **exactement** le
`name:` du handler, majuscules et espaces compris.
```

````solution
Le fichier `atelier/apache/site.yml` complet :

```yaml
- name: Amorcer Python
  hosts: web
  gather_facts: false
  roles:
    - bootstrap_python

- name: Serveur web paramétré
  hosts: web
  gather_facts: true
  tasks:
    - name: Afficher la cible
      ansible.builtin.debug:
        msg: "{{ inventory_hostname }} : {{ ansible_distribution }} {{ ansible_distribution_version }}"

    - name: Installer les paquets web
      ansible.builtin.apt:
        name: "{{ item }}"
        state: present
        update_cache: true
      loop: "{{ web_packages }}"
      when: ansible_os_family == "Debian"

    - name: Déployer le vhost
      ansible.builtin.template:
        src: templates/site.conf.j2
        dest: /etc/apache2/sites-available/000-default.conf
        mode: "0644"
      notify: Recharger Apache

    - name: Page d'accueil
      ansible.builtin.copy:
        content: "<h1>{{ site_title }}</h1>\n"
        dest: /var/www/html/index.html
        mode: "0644"

    - name: Démarrer et activer Apache
      ansible.builtin.service:
        name: apache2
        state: started
        enabled: true

  handlers:
    - name: Recharger Apache
      ansible.builtin.service:
        name: apache2
        state: reloaded
```
````

Une remarque sur la boucle : `apt` accepte aussi directement une liste, `name: "{{ web_packages }}"`,
et installe alors tout en une seule transaction, plus rapidement. La boucle est gardée ici parce
qu'elle illustre `loop` ; sur un vrai projet, il vaut mieux passer la liste.

## Le handler en action

Relancez le playbook **sans rien changer** :

```exec
label: Relancer site.yml
---
ansible-playbook -i atelier/apache/inventory.ini atelier/apache/site.yml
```

Le récapitulatif affiche `changed=0`, et aucune ligne `RUNNING HANDLER` : le vhost est
identique, rien n'a été notifié.

Modifiez maintenant `admin_email` dans `group_vars/web.yml`, par exemple en
`web@example.com`, puis relancez avec le même bloc. Cette fois, la tâche « Déployer le vhost »
est `changed`, et le handler `Recharger Apache` s'exécute à la fin du play. Apache n'est rechargé
**que** lorsque sa configuration change : c'est exactement le comportement attendu en
production.

```acknowledge
J'ai vu le handler s'exécuter seulement quand le vhost a changé
```

Gardez le conteneur `layers-web1` allumé : le chapitre suivant le réutilise.

## Quiz du chapitre

Ce quiz valide le chapitre.

```quiz
title: Variables, templates et handlers — validation
tracksProgress: true
submitMode: last-only
questions:
  - prompt: Où placer le fichier de variables du groupe web pour qu'Ansible le lise sans le déclarer ?
    answers:
      - "group_vars/web.yml, à côté de l'inventaire ou du playbook"
      - "vars/web.yml, dans le dossier du rôle"
      - "web_vars.yml, à n'importe quel endroit"
      - "Dans /etc/ansible/web.yml sur la cible"
    correct: 1
    explanation: |
      Ansible cherche `group_vars/<groupe>.yml` (et `host_vars/<hôte>.yml`) à côté de
      l'inventaire et du playbook. Le nom du fichier doit être celui du groupe.
  - prompt: Une variable vaut « Mon site » dans group_vars et « Autre » passée par -e. Quelle valeur s'applique ?
    answers:
      - "Mon site, car group_vars est versionné"
      - "Autre, car -e a la priorité la plus haute"
      - "Ansible s'arrête sur un conflit de variables"
      - "La première trouvée dans l'ordre alphabétique des fichiers"
    correct: 2
    explanation: |
      Les extra vars (`-e`) écrasent toutes les autres sources. C'est pratique pour un
      passage ponctuel, à éviter comme mécanisme de configuration durable.
  - prompt: Avec -e site_title="Mon beau site" tapé tel quel, le titre affiché est « Mon ». Pourquoi ?
    answers:
      - "site_title n'accepte pas d'espaces"
      - "Le shell retire les guillemets, et Ansible coupe la valeur au premier espace"
      - "-e ne lit que le premier mot de chaque variable, par conception"
      - "Il faut échapper l'espace avec un antislash dans group_vars"
    correct: 2
    explanation: |
      Ansible reçoit `site_title=Mon beau site` et lit des paires `clé=valeur` séparées par des
      espaces. On protège l'ensemble : `-e 'site_title="Mon beau site"'`, ou du JSON.
  - prompt: Quelle est la différence entre les modules copy et template ?
    answers:
      - "copy dépose le fichier tel quel ; template remplace d'abord les expressions Jinja2"
      - "template ne fonctionne que pour Apache"
      - "copy ne peut pas utiliser de variables, même dans content"
      - "Aucune, ce sont deux noms du même module"
    correct: 1
    explanation: |
      `template` rend le fichier `.j2` avec les variables avant de le déposer. `copy` accepte
      des variables dans `content`, mais un fichier source est copié sans transformation.
  - prompt: Que vaut {{ site_title | lower | replace(' ', '-') }} quand site_title vaut « Mon Site » ?
    answers:
      - "Mon-Site"
      - "mon-site"
      - "mon site"
      - "MON-SITE"
    correct: 2
    explanation: |
      Les filtres s'appliquent de gauche à droite : `lower` donne « mon site », puis `replace`
      remplace l'espace par un tiret.
  - prompt: Vous relancez le playbook sans rien changer. Que fait le handler Recharger Apache ?
    answers:
      - "Il s'exécute, comme à chaque passage"
      - "Il ne s'exécute pas, car aucune tâche notifiante n'a été changed"
      - "Il s'exécute, mais sans effet"
      - "Il échoue, car Apache tourne déjà"
    correct: 2
    explanation: |
      Une tâche ne notifie que si elle est `changed`. Template identique : pas de notification,
      pas de handler.
  - prompt: Quelles affirmations sur les handlers sont exactes ? (plusieurs réponses)
    answers:
      - "Un handler notifié plusieurs fois ne s'exécute qu'une fois"
      - "Un handler s'exécute immédiatement après la tâche qui le notifie"
      - "notify doit reprendre exactement le name du handler"
      - "Un handler s'exécute à chaque passage du playbook"
    correct: [1, 3]
    explanation: |
      Les handlers s'exécutent une seule fois, à la fin du play, et sont retrouvés par leur nom
      exact.
  - prompt: Pourquoi le playbook assemblé a-t-il deux plays ?
    answers:
      - "Parce qu'un play ne peut pas contenir plus de cinq tâches"
      - "Pour amorcer Python sans facts, puis collecter les facts dans le second play"
      - "Pour viser deux groupes différents de l'inventaire"
      - "Parce que les rôles et les tâches ne peuvent jamais être dans le même play"
    correct: 2
    explanation: |
      La collecte des facts a lieu au début d'un play et exige Python. Le premier play amorce
      Python avec `gather_facts: false` ; le second peut alors collecter les facts.
```
