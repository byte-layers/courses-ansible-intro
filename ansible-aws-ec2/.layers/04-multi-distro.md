---
title: "04 - Rendre le rôle apache multi-distribution"
description: "Ranger les noms propres à chaque famille de système (paquets, service, chemins, groupe) dans vars/Debian.yml et vars/RedHat.yml, trouver ceux d'Amazon Linux dans la documentation d'AWS, puis les charger avec include_vars selon le fact os_family."
---

Le rôle `apache` a été écrit pour Debian : `apt`, le paquet `apache2`, le dossier `/etc/apache2`. Amazon Linux est de la famille **RedHat** : `dnf`, d'autres noms de paquet, de service et de dossier. On ne réécrit pas le rôle : on sort ces noms dans un fichier de variables par famille, chargé selon les facts. Le rôle `apache` est la seule partie reprise du lab précédent qui change.

## 04.1 - Demander sa famille à la machine

<!-- goal: run, observe -->

Ansible range chaque système dans une **famille** (`Debian`, `RedHat`, `Suse`…), qu'il lit dans les facts sous le nom `os_family`. Le conteneur des labs précédents tournait sous Debian 12.

🧪 Prédisez la famille d'Amazon Linux, puis demandez-la à la machine. Le module `setup` collecte les facts ; `filter` n'en garde qu'un :

```exec
cd ~/byte-layers/ansible/ec2 && ansible web -m ansible.builtin.setup -a 'filter=ansible_os_family'
```

```quiz
title: "Qu'avez-vous observé ?"
tracksProgress: true
showNotice: false
questions:
  - prompt: "Que répond la machine pour ansible_os_family ?"
    answers:
      - "Amazon"
      - "Debian"
      - "RedHat"
    correct: 3
    explanation: "La distribution est Amazon (ansible_distribution), mais la famille est RedHat : mêmes outils (dnf, rpm) et mêmes noms de paquets que Fedora et RHEL. C'est la famille qui choisira le fichier de variables."
```

## 04.2 - Écrire les variables de chaque famille

<!-- goal: configure -->

Le rôle a besoin de sept valeurs qui changent d'une famille à l'autre. Celles de Debian sont celles du lab précédent :

```exec
cd ~/byte-layers/ansible/ec2 && mkdir -p roles/apache/vars && cat > roles/apache/vars/Debian.yml <<'EOF'
apache_packages:
  - apache2
  - curl
  - python3-passlib
apache_service: apache2
apache_site_path: /etc/apache2/sites-available/000-default.conf
apache_group: www-data
htpasswd_path: /etc/apache2/.htpasswd
apache_configtest: apache2ctl configtest
apache_pip_packages: []
EOF
```

| Variable | Ce qu'elle nomme |
|---|---|
| `apache_packages` | les paquets à installer ; `python3-passlib` sert au module `htpasswd` |
| `apache_pip_packages` | ce qui s'installe par `pip` faute de paquet de la distribution ; rien sous Debian |
| `apache_service` | le service à démarrer et à recharger |
| `apache_site_path` | le fichier de configuration du site |
| `apache_group` | le groupe sous lequel tourne Apache, qui doit pouvoir lire le fichier des comptes |
| `htpasswd_path` | le fichier des comptes |
| `apache_configtest` | la commande qui fait vérifier sa configuration par Apache |

Pour Amazon Linux, cinq valeurs sont données ; deux sont à trouver dans le tutoriel d'AWS qui installe Apache sur Amazon Linux 2023.

🚧 **À compléter** : écrivez `~/byte-layers/ansible/ec2/roles/apache/vars/RedHat.yml` avec ce contenu, et remplacez chaque `____`.

```yaml
apache_packages:
  - "____" # le paquet Apache : commande dnf install, Step 1 du tutoriel
  - python3-pip
apache_service: httpd
apache_site_path: /etc/httpd/conf.d/site.conf
apache_group: "____" # le groupe d'Apache : commande usermod, Step 1
htpasswd_path: /etc/httpd/.htpasswd
apache_configtest: apachectl configtest
apache_pip_packages:
  - passlib
```

Sur Amazon Linux, `curl` est déjà là, dans une version minimale qu'il vaut mieux ne pas remplacer : il n'est pas dans la liste. Et `passlib` n'y a pas de paquet : on installe `pip`, le gestionnaire de paquets de Python, qui l'installera.

📖 [AWS : installer un serveur LAMP sur Amazon Linux 2023, préparer le serveur](https://docs.aws.amazon.com/linux/al2023/ug/ec2-lamp-amazon-linux-2023.html#prepare-lamp-server-2023) · [les permissions des fichiers](https://docs.aws.amazon.com/linux/al2023/ug/ec2-lamp-amazon-linux-2023.html#setting-file-permissions-2023) · [Les variables d'un rôle : vars/](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_reuse_roles.html#role-directory-structure)

````solution
`roles/apache/vars/RedHat.yml` :

```yaml
apache_packages:
  - httpd
  - python3-pip
apache_service: httpd
apache_site_path: /etc/httpd/conf.d/site.conf
apache_group: apache
htpasswd_path: /etc/httpd/.htpasswd
apache_configtest: apachectl configtest
apache_pip_packages:
  - passlib
```
````

```verify
D=~/byte-layers/ansible/ec2/roles/apache/vars
for f in Debian.yml RedHat.yml; do [ -f "$D/$f" ] || { echo "Il manque $D/$f."; exit 1; }; done
grep -q '____' "$D/RedHat.yml" && { echo "RedHat.yml : il reste une valeur ____ à remplir."; exit 1; }
grep -Eq '^ *- *"?httpd"? *(#.*)?$' "$D/RedHat.yml" || { echo "RedHat.yml : le paquet Apache d'Amazon Linux n'est pas le bon (voyez la commande dnf install du tutoriel)."; exit 1; }
grep -Eq '^apache_group: *"?apache"?' "$D/RedHat.yml" || { echo "RedHat.yml : apache_group n'est pas le bon (voyez la commande usermod du tutoriel)."; exit 1; }
echo "Les variables des deux familles sont écrites."
```

## 04.3 - Faire charger les variables par le rôle

<!-- goal: configure -->

Les tâches du rôle changent en quatre points : elles chargent le bon fichier en premier, avec `include_vars` et le fact `os_family` ; elles installent par `ansible.builtin.package`, qui choisit `apt` ou `dnf` tout seul, après une mise à jour de la liste apt réservée à Debian (`when`, `dnf` n'en a pas besoin) ; une tâche `pip` installe `apache_pip_packages`, seulement si la liste n'est pas vide ; et chaque nom écrit en dur devient sa variable. Remplacez les tâches :

```exec
cd ~/byte-layers/ansible/ec2 && cat > roles/apache/tasks/main.yml <<'EOF'
- name: Charger les noms propres à la famille du système
  ansible.builtin.include_vars: "{{ ansible_facts['os_family'] }}.yml"

- name: Mettre à jour la liste des paquets apt
  ansible.builtin.apt:
    update_cache: true
    cache_valid_time: 3600
  when: ansible_facts['os_family'] == 'Debian'

- name: Installer les paquets
  ansible.builtin.package:
    name: "{{ apache_packages }}"
    state: present

- name: Installer par pip ce que la distribution n'a pas en paquet
  ansible.builtin.pip:
    name: "{{ apache_pip_packages }}"
  when: apache_pip_packages | length > 0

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
EOF
```

`include_vars` cherche un nom relatif dans le dossier `vars/` du rôle : sur la machine EC2, `"{{ ansible_facts['os_family'] }}.yml"` vaut `RedHat.yml`.

Le handler recharge le service par son nom générique :

```exec
cd ~/byte-layers/ansible/ec2 && cat > roles/apache/handlers/main.yml <<'EOF'
- name: Recharger Apache
  ansible.builtin.service:
    name: "{{ apache_service }}"
    state: reloaded
EOF
```

`htpasswd_path` vit maintenant dans `vars/`, propre à chaque famille : il sort des valeurs par défaut du rôle.

```exec
cd ~/byte-layers/ansible/ec2 && cat > roles/apache/defaults/main.yml <<'EOF'
site_title: "Mon site"
admin_email: "ops@example.com"
EOF
```

Le template du site, lui, ne change pas : il utilise déjà `htpasswd_path` depuis le lab précédent.

📖 [Le module include_vars](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/include_vars_module.html) · [Le module package](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/package_module.html) · [Le module pip](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/pip_module.html)

⚖️ Les variables de `vars/` passent avant celles de `group_vars` : un projet ne peut plus changer la liste des paquets. `web_packages`, dans `group_vars/web.yml`, ne sert donc plus ; il peut rester. C'est voulu pour des noms qui décrivent le système ; pour laisser le projet ajouter des paquets, on combinerait deux listes, `apache_packages + web_packages`, la seconde dans `defaults/`.

```verify
D=~/byte-layers/ansible/ec2/roles/apache
grep -q 'include_vars' "$D/tasks/main.yml" || { echo "tasks/main.yml : il manque la tâche include_vars."; exit 1; }
grep -A3 'ansible.builtin.apt:' "$D/tasks/main.yml" | grep -q 'name:' && { echo "tasks/main.yml : une tâche apt installe encore des paquets ; c'est le rôle de package."; exit 1; }
grep -Eq 'apache2|www-data|/etc/apache2' "$D/tasks/main.yml" "$D/handlers/main.yml" && { echo "tasks ou handlers : il reste un nom propre à Debian (apache2, www-data, /etc/apache2)."; exit 1; }
grep -q 'htpasswd_path' "$D/defaults/main.yml" && { echo "defaults/main.yml : htpasswd_path vit maintenant dans vars/."; exit 1; }
grep -q 'AuthUserFile {{ htpasswd_path }}' "$D/templates/site.conf.j2" || { echo "site.conf.j2 : AuthUserFile doit valoir {{ htpasswd_path }}."; exit 1; }
echo "Le rôle apache ne dépend plus de Debian."
```
