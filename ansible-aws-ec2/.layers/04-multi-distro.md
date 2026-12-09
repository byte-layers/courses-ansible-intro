---
title: "04 - Rendre le rôle apache multi-distribution"
description: "Ranger les noms propres à chaque famille de système (paquets, service, chemins, groupe) dans vars/Debian.yml et vars/RedHat.yml, les charger avec include_vars selon les facts, et remplacer apt par package."
---

Le rôle `apache` a été écrit pour Debian : `apt`, le paquet `apache2`, le dossier `/etc/apache2`. Amazon Linux est de la famille **RedHat** : `dnf`, le paquet `httpd`, le dossier `/etc/httpd`. On ne réécrit pas le rôle : on sort ces noms dans un fichier de variables par famille, chargé selon les facts. Cette étape est un **objectif**, et la moins guidée du lab.

## 04.1 - Écrire les variables de chaque famille

<!-- goal: configure -->

Voici ce qui diffère entre les deux familles, vérifié sur Debian 12 et Amazon Linux 2023 :

| Variable | Debian | RedHat (Amazon Linux) |
|---|---|---|
| `apache_packages` | `apache2`, `curl`, `python3-passlib` | `httpd`, `python3-passlib` |
| `apache_service` | `apache2` | `httpd` |
| `apache_site_path` | `/etc/apache2/sites-available/000-default.conf` | `/etc/httpd/conf.d/site.conf` |
| `apache_group` | `www-data` | `apache` |
| `htpasswd_path` | `/etc/apache2/.htpasswd` | `/etc/httpd/.htpasswd` |
| `apache_configtest` | `apache2ctl configtest` | `apachectl configtest` |

Sur Amazon Linux, `curl` est déjà là, dans une version minimale qu'il vaut mieux ne pas remplacer.

🚧 **À écrire** : créez `roles/apache/vars/Debian.yml` et `roles/apache/vars/RedHat.yml` dans `~/byte-layers/ansible/ec2`, chacun avec les six variables de sa colonne. `apache_packages` est une liste ; les autres sont des chaînes.

📖 [Les variables d'un rôle : vars/](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_reuse_roles.html#role-directory-structure)

```hint
Même forme que `defaults/main.yml` : `apache_service: httpd`, `apache_packages:` suivi de lignes `  - httpd`. Les deux fichiers ont les mêmes six noms, seules les valeurs changent.
```

````solution
`roles/apache/vars/Debian.yml` :

```yaml
apache_packages:
  - apache2
  - curl
  - python3-passlib
apache_service: apache2
apache_site_path: /etc/apache2/sites-available/000-default.conf
apache_group: www-data
htpasswd_path: /etc/apache2/.htpasswd
apache_configtest: apache2ctl configtest
```

`roles/apache/vars/RedHat.yml` :

```yaml
apache_packages:
  - httpd
  - python3-passlib
apache_service: httpd
apache_site_path: /etc/httpd/conf.d/site.conf
apache_group: apache
htpasswd_path: /etc/httpd/.htpasswd
apache_configtest: apachectl configtest
```
````

```verify
D=~/byte-layers/ansible/ec2/roles/apache/vars
for f in Debian.yml RedHat.yml; do
  [ -f "$D/$f" ] || { echo "Il manque $D/$f."; exit 1; }
  for v in apache_packages apache_service apache_site_path apache_group htpasswd_path apache_configtest; do grep -q "^$v:" "$D/$f" || { echo "$f : il manque la variable $v."; exit 1; }; done
done
grep -Eq '^apache_service: *"?httpd"?' "$D/RedHat.yml" || { echo "RedHat.yml : le service s'appelle httpd."; exit 1; }
grep -Eq '^htpasswd_path: *"?/etc/httpd/\.htpasswd"?' "$D/RedHat.yml" || { echo "RedHat.yml : htpasswd_path vaut /etc/httpd/.htpasswd."; exit 1; }
echo "Les variables des deux familles sont écrites."
```

## 04.2 - Charger les variables et utiliser les noms génériques

<!-- goal: configure -->

Les tâches du rôle doivent maintenant : charger le bon fichier en premier, avec `include_vars` et le fact `os_family` ; installer par `ansible.builtin.package`, qui choisit `apt` ou `dnf` tout seul ; et remplacer chaque nom écrit en dur par sa variable. Le handler change aussi ; le template du site, lui, utilise déjà `htpasswd_path` depuis le lab précédent.

🚧 **À écrire**, dans `~/byte-layers/ansible/ec2/roles/apache/` :

1. En tête de `tasks/main.yml`, une tâche `ansible.builtin.include_vars` dont l'argument est `"{{ ansible_facts['os_family'] }}.yml"`.
2. Les deux tâches `apt` remplacées par une seule tâche `ansible.builtin.package` qui installe `apache_packages`.
3. Dans `tasks/main.yml` et `handlers/main.yml`, chaque `apache2`, chemin, groupe et commande de test remplacé par sa variable.
4. Dans `defaults/main.yml`, la ligne `htpasswd_path` retirée : elle vit maintenant dans `vars/`.

📖 [Le module include_vars](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/include_vars_module.html) · [Le module package](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/package_module.html)

```hint
`include_vars` cherche un nom relatif dans le dossier `vars/` du rôle : `"{{ ansible_facts['os_family'] }}.yml"` suffit. Pour le reste, cherchez `apache2`, `www-data`, `/etc/apache2` et `apache2ctl` dans le rôle : chaque occurrence devient `{{ apache_service }}`, `{{ apache_group }}`, `{{ apache_site_path }}` ou `{{ htpasswd_path }}`, et `"{{ apache_configtest }}"`.
```

````solution
`roles/apache/tasks/main.yml` :

```yaml
- name: Charger les noms propres à la famille du système
  ansible.builtin.include_vars: "{{ ansible_facts['os_family'] }}.yml"

- name: Installer les paquets
  ansible.builtin.package:
    name: "{{ apache_packages }}"
    state: present

- name: Créer le compte admin
  community.general.htpasswd:
    path: "{{ htpasswd_path }}"
    name: admin
    password: "{{ admin_password }}"
    owner: root
    group: "{{ apache_group }}"
    mode: "0640"

- name: Générer la page d'accueil
  ansible.builtin.template:
    src: "index.html.j2"
    dest: /var/www/html/index.html
    mode: "0644"

- name: Changer le site Apache, avec retour arrière
  block:
    - name: Générer le site Apache
      ansible.builtin.template:
        src: site.conf.j2
        dest: "{{ apache_site_path }}"
        mode: "0644"
        backup: true
      register: site_conf
      notify: Recharger Apache

    - name: Faire tester la configuration par Apache
      ansible.builtin.command: "{{ apache_configtest }}"
      changed_when: false
  rescue:
    - name: Remettre le site sauvegardé
      ansible.builtin.copy:
        src: "{{ site_conf.backup_file }}"
        dest: "{{ apache_site_path }}"
        remote_src: true
        mode: "0644"
      when: site_conf.backup_file is defined

    - name: Signaler l'échec
      ansible.builtin.fail:
        msg: "Apache refuse le nouveau site, l'ancien est remis."

- name: Démarrer Apache
  ansible.builtin.service:
    name: "{{ apache_service }}"
    state: started
    enabled: true
```

`roles/apache/handlers/main.yml` :

```yaml
- name: Recharger Apache
  ansible.builtin.service:
    name: "{{ apache_service }}"
    state: reloaded
```

`roles/apache/defaults/main.yml` :

```yaml
site_title: "Mon site"
admin_email: "ops@example.com"
web_packages:
  - apache2
  - curl
```
````

⚖️ `web_packages`, dans `defaults/`, ne sert plus : les paquets viennent de `vars/`, qui ne se surcharge pas. Pour laisser le projet ajouter des paquets, on combinerait les deux listes, `apache_packages + web_packages`, en vidant celle de `defaults/`.

```verify
D=~/byte-layers/ansible/ec2/roles/apache
grep -q 'include_vars' "$D/tasks/main.yml" || { echo "tasks/main.yml : il manque la tâche include_vars."; exit 1; }
grep -q "os_family" "$D/tasks/main.yml" || { echo "tasks/main.yml : include_vars doit charger le fichier de ansible_facts['os_family']."; exit 1; }
grep -q 'ansible.builtin.package' "$D/tasks/main.yml" || { echo "tasks/main.yml : installez avec ansible.builtin.package."; exit 1; }
grep -q 'ansible.builtin.apt' "$D/tasks/main.yml" && { echo "tasks/main.yml : il reste une tâche apt, propre à Debian."; exit 1; }
grep -Eq 'apache2|www-data|/etc/apache2' "$D/tasks/main.yml" "$D/handlers/main.yml" && { echo "tasks ou handlers : il reste un nom propre à Debian (apache2, www-data, /etc/apache2)."; exit 1; }
grep -q 'AuthUserFile {{ htpasswd_path }}' "$D/templates/site.conf.j2" || { echo "site.conf.j2 : AuthUserFile doit valoir {{ htpasswd_path }}."; exit 1; }
echo "Le rôle apache ne dépend plus de Debian."
```
