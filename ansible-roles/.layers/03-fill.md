---
title: "03 - Ranger le playbook dans les rôles"
description: "Remplir le rôle bootstrap_python avec les tâches d'amorçage, puis le rôle apache : templates, valeurs par défaut, handler et tâches."
---

Le contenu de `bootstrap.yml` et de `site.yml` part dans les rôles, chaque morceau à sa place. Cette étape est un **objectif**.

## 03.1 - Remplir le rôle bootstrap_python

<!-- goal: configure -->

Le fichier `tasks/main.yml` d'un rôle ne contient que la **liste des tâches**, sans `hosts:` ni `tasks:` : c'est le playbook qui dit où appliquer le rôle. Les deux tâches d'amorçage s'y recopient telles quelles. Comme dans les labs précédents, le fichier s'écrit avec `cat` et un *heredoc* ; vous pouvez aussi le créer dans votre éditeur :

```exec
cd ~/byte-layers/ansible/web && cat > roles/bootstrap_python/tasks/main.yml <<'EOF'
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

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `cat > roles/bootstrap_python/tasks/main.yml` | écrit ce que `cat` reçoit dans ce fichier, en l'écrasant |
> | `<<'EOF'` … `EOF` | un *heredoc* : les lignes entre les marqueurs, sans remplacement par le shell |

```verify
F=~/byte-layers/ansible/web/roles/bootstrap_python/tasks/main.yml
grep -q 'ansible.builtin.raw: command -v python3' "$F" || { echo "Le rôle bootstrap_python n'a pas la tâche « Chercher python3 »."; exit 1; }
grep -q '^- name: Installer python3' "$F" || { echo "Le rôle bootstrap_python n'a pas la tâche « Installer python3 s'il manque »."; exit 1; }
echo "Le rôle bootstrap_python contient l'amorçage."
```

## 03.2 - Déplacer les templates et le handler

<!-- goal: configure -->

Les deux templates vont dans le dossier `templates/` du rôle :

```exec
cd ~/byte-layers/ansible/web && mv templates/index.html.j2 templates/site.conf.j2 roles/apache/templates/ && rmdir templates
```

`mv` déplace les deux fichiers ; `rmdir` supprime le dossier `templates/` du projet, désormais vide. Le handler rejoint `handlers/main.yml`, lui aussi en simple liste :

```exec
cd ~/byte-layers/ansible/web && cat > roles/apache/handlers/main.yml <<'EOF'
- name: Recharger Apache
  ansible.builtin.service:
    name: apache2
    state: reloaded
EOF
```

```verify
D=~/byte-layers/ansible/web/roles/apache
for f in templates/index.html.j2 templates/site.conf.j2 handlers/main.yml; do [ -f "$D/$f" ] || { echo "Il manque $D/$f."; exit 1; }; done
grep -q 'name: Recharger Apache' "$D/handlers/main.yml" || { echo "handlers/main.yml : il manque le handler « Recharger Apache »."; exit 1; }
echo "Templates et handler sont dans le rôle apache."
```

## 03.3 - Écrire les valeurs par défaut du rôle

<!-- goal: configure -->

Un rôle réutilisable doit marcher sans qu'on lui donne rien : chaque variable qu'il utilise a une valeur par défaut dans `defaults/main.yml`. Le projet les surcharge ensuite dans `group_vars/web.yml`.

🚧 **À compléter** : écrivez `~/byte-layers/ansible/web/roles/apache/defaults/main.yml` avec ce contenu, et remplacez chaque `____`.

```yaml
site_title: "Mon site"
admin_email: "____" # une adresse de contact générique, en @example.com
web_packages:
  - apache2
  - curl
htpasswd_path: "____" # le fichier AuthUserFile de templates/site.conf.j2
```

`admin_password` n'a pas de valeur par défaut, et c'est voulu : un mot de passe par défaut serait le même partout. Sans `group_vars`, le rôle échouera sur la tâche qui s'en sert, avec un message clair.

📖 [Les variables par défaut d'un rôle](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_reuse_roles.html#using-role-variables)

```hint
`admin_email: "ops@example.com"` et `htpasswd_path: "/etc/apache2/.htpasswd"`.
```

````solution
`roles/apache/defaults/main.yml` :

```yaml
site_title: "Mon site"
admin_email: "ops@example.com"
web_packages:
  - apache2
  - curl
htpasswd_path: "/etc/apache2/.htpasswd"
```
````

```verify
F=~/byte-layers/ansible/web/roles/apache/defaults/main.yml
grep -q '____' "$F" && { echo "defaults/main.yml : il reste une valeur ____ à remplir."; exit 1; }
grep -Eq '^admin_email: *"?[^" @]+@example\.com"?' "$F" || { echo "defaults/main.yml : admin_email doit être une adresse en @example.com, par exemple ops@example.com."; exit 1; }
grep -Eq '^htpasswd_path: *"?/etc/apache2/\.htpasswd"?' "$F" || { echo "defaults/main.yml : htpasswd_path doit valoir /etc/apache2/.htpasswd."; exit 1; }
echo "Les valeurs par défaut du rôle sont écrites."
```

`htpasswd_path` ne sert que si le site Apache s'en sert aussi : dans le template du rôle, le chemin de `AuthUserFile` devient cette variable. Réécrivez le template :

```exec
cd ~/byte-layers/ansible/web && cat > roles/apache/templates/site.conf.j2 <<'EOF'
# Généré par Ansible : ne pas modifier à la main
<VirtualHost *:80>
    ServerName {{ inventory_hostname }}
    ServerAdmin {{ admin_email }}
    DocumentRoot /var/www/html

    <Directory /var/www/html>
        AuthType Basic
        AuthName "Zone protégée"
        AuthUserFile {{ htpasswd_path }}
        Require valid-user
    </Directory>
</VirtualHost>
EOF
```

Le fichier des comptes et le site ne peuvent plus diverger : une seule valeur règle les deux.

## 03.4 - Écrire les tâches du rôle apache

<!-- goal: configure -->

Les tâches de `site.yml` passent dans `tasks/main.yml`, sans `hosts:` et sans `handlers:`. Trois choses changent. Depuis un rôle, `template` cherche `src` dans le dossier `templates/` **du rôle** : on ne donne plus que le nom du fichier. Les paquets viennent de la liste `web_packages`. Et le chemin du fichier des comptes vient de `htpasswd_path`.

🚧 **À compléter** : écrivez `~/byte-layers/ansible/web/roles/apache/tasks/main.yml` avec ce contenu, et remplacez chaque `____`.

```yaml
- name: Installer les paquets
  ansible.builtin.apt:
    name: "{{ web_packages }}"
    state: present
    update_cache: true

- name: Installer passlib, dont htpasswd a besoin
  ansible.builtin.apt:
    name: python3-passlib
    state: present

- name: Créer le compte admin
  community.general.htpasswd:
    path: "____" # la variable de defaults/main.yml qui porte ce chemin, entre {{ }}
    name: admin
    password: "{{ admin_password }}"
    owner: root
    group: www-data
    mode: "0640"

- name: Générer la page d'accueil
  ansible.builtin.template:
    src: "____" # le nom du template de la page, sans dossier
    dest: /var/www/html/index.html
    mode: "0644"

- name: Générer le site Apache
  ansible.builtin.template:
    src: "____" # le nom du template du site, sans dossier
    dest: /etc/apache2/sites-available/000-default.conf
    mode: "0644"
  notify: "____" # le nom du handler de handlers/main.yml

- name: Démarrer Apache
  ansible.builtin.service:
    name: apache2
    state: started
    enabled: true
```

`apt` reçoit ici toute la liste `web_packages` en un appel, sans boucle.

📖 [Les chemins de recherche d'un rôle](https://docs.ansible.com/ansible/latest/playbook_guide/playbook_pathing.html#resolving-local-relative-paths)

```hint
`path: "{{ htpasswd_path }}"`, `src: "index.html.j2"`, `src: "site.conf.j2"`, `notify: "Recharger Apache"`.
```

````solution
`roles/apache/tasks/main.yml` :

```yaml
- name: Installer les paquets
  ansible.builtin.apt:
    name: "{{ web_packages }}"
    state: present
    update_cache: true

- name: Installer passlib, dont htpasswd a besoin
  ansible.builtin.apt:
    name: python3-passlib
    state: present

- name: Créer le compte admin
  community.general.htpasswd:
    path: "{{ htpasswd_path }}"
    name: admin
    password: "{{ admin_password }}"
    owner: root
    group: www-data
    mode: "0640"

- name: Générer la page d'accueil
  ansible.builtin.template:
    src: "index.html.j2"
    dest: /var/www/html/index.html
    mode: "0644"

- name: Générer le site Apache
  ansible.builtin.template:
    src: "site.conf.j2"
    dest: /etc/apache2/sites-available/000-default.conf
    mode: "0644"
  notify: "Recharger Apache"

- name: Démarrer Apache
  ansible.builtin.service:
    name: apache2
    state: started
    enabled: true
```
````

```verify
F=~/byte-layers/ansible/web/roles/apache/tasks/main.yml
grep -q '____' "$F" && { echo "tasks/main.yml : il reste une valeur ____ à remplir."; exit 1; }
grep -Eq "path: *[\"']\{\{ *htpasswd_path *\}\}[\"']" "$F" || { echo "tasks/main.yml : path doit valoir \"{{ htpasswd_path }}\"."; exit 1; }
grep -Eq 'src: *"?index\.html\.j2"?$' "$F" || { echo "tasks/main.yml : la page se génère depuis index.html.j2, sans dossier."; exit 1; }
grep -Eq 'src: *"?site\.conf\.j2"?$' "$F" || { echo "tasks/main.yml : le site se génère depuis site.conf.j2, sans dossier."; exit 1; }
grep -Eq 'notify: *"?Recharger Apache"?' "$F" || { echo "tasks/main.yml : la tâche du site doit notifier « Recharger Apache »."; exit 1; }
echo "Les tâches du rôle apache sont écrites."
```
