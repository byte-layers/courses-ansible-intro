---
title: "Du playbook au rôle"
description: "Ranger tâches, handler, templates et valeurs par défaut dans le rôle apache"
---

## Ce qui va où

Le refactor consiste à **déplacer** le contenu du second play de `site.yml` dans le rôle, chaque
morceau à sa place. Le comportement du serveur ne doit pas changer ; seule la **structure**
change. Voici la correspondance :

| Aujourd'hui | Demain, dans `roles/apache/` |
|---|---|
| les tâches du second play de `site.yml` | `tasks/main.yml` |
| le handler `Recharger Apache` | `handlers/main.yml` |
| `templates/site.conf.j2` et `templates/htaccess.j2` | `templates/` du rôle |
| `web_packages` dans `group_vars/web.yml` | `apache_packages`, dans `defaults/main.yml` |
| `site_title` et `admin_email` | des valeurs par défaut dans `defaults/main.yml`, que `group_vars/web.yml` continue de surcharger |
| `admin_password` | **reste** dans `group_vars/web.yml`, chiffré : un secret n'a pas de valeur par défaut |

On renomme `web_packages` en `apache_packages` au passage : une bonne pratique veut que les
variables d'un rôle soient **préfixées par son nom**, pour qu'elles ne se télescopent pas avec
celles d'un autre rôle. Ce cours garde `site_title` et `admin_email` sans préfixe pour rester
lisible ; un rôle publié les appellerait plutôt `apache_site_title` et `apache_admin_email`.

Aux chapitres précédents, vous avez été guidé pas à pas. Ici, vous connaissez déjà chaque
morceau : l'étape vous dit quoi déplacer, et vous laisse l'écrire.

## Les valeurs par défaut et le handler

Remplacez tout le contenu de `atelier/apache/roles/apache/defaults/main.yml` par :

```yaml
---
apache_packages:
  - apache2
  - php
  - libapache2-mod-php
site_title: "Site par défaut"
admin_email: "ops@example.com"
```

Remplacez tout le contenu de `atelier/apache/roles/apache/handlers/main.yml` par le handler,
**sans** la ligne `handlers:` : dans un rôle, le fichier ne contient que la liste.

```yaml
---
- name: Recharger Apache
  ansible.builtin.service:
    name: apache2
    state: reloaded
```

Déplacez enfin les deux templates dans le rôle. Le dossier `atelier/apache/templates/`, vide,
est supprimé au passage : désormais, les templates vivent dans le rôle.

```exec
label: Déplacer les templates dans le rôle
---
mv atelier/apache/templates/site.conf.j2 atelier/apache/templates/htaccess.j2 atelier/apache/roles/apache/templates/ && rmdir atelier/apache/templates && ls atelier/apache/roles/apache/templates/
```

```verify
r=atelier/apache/roles/apache
if ! grep -q '^apache_packages:' "$r/defaults/main.yml" 2>/dev/null; then echo "apache_packages manque dans $r/defaults/main.yml"; exit 1; fi
if ! grep -q '^site_title:' "$r/defaults/main.yml"; then echo "site_title manque dans $r/defaults/main.yml"; exit 1; fi
if ! grep -q 'name: Recharger Apache' "$r/handlers/main.yml" 2>/dev/null; then echo "le handler Recharger Apache manque dans $r/handlers/main.yml"; exit 1; fi
if grep -q '^handlers:' "$r/handlers/main.yml"; then echo "$r/handlers/main.yml ne doit pas contenir la ligne handlers: (seulement la liste)"; exit 1; fi
for t in site.conf.j2 htaccess.j2; do
  if [ ! -f "$r/templates/$t" ]; then echo "absent : $r/templates/$t"; exit 1; fi
done
echo "defaults, handler et templates du rôle en place"
```

## Les tâches

À vous : **déplacez** dans `atelier/apache/roles/apache/tasks/main.yml` toutes les tâches du
second play de `site.yml`, de « Afficher la cible » à « Démarrer et activer Apache ». Remplacez
le contenu généré du fichier (gardez la ligne `---` si vous voulez). Trois retouches sont
nécessaires :

| Retouche | Pourquoi |
|---|---|
| décaler les tâches de quatre espaces vers la gauche : le tiret de `- name:` en première colonne | le fichier ne contient que la liste des tâches, comme au chapitre 2 |
| `src: templates/site.conf.j2` devient `src: site.conf.j2` (idem pour `htaccess.j2`) | depuis un rôle, `template` cherche directement dans le `templates/` **du rôle** |
| `loop: "{{ web_packages }}"` devient `loop: "{{ apache_packages }}"` | la variable a été renommée dans `defaults/` |

> 📖 [Rechercher des fichiers dans un rôle](https://docs.ansible.com/ansible/latest/playbook_guide/playbook_pathing.html)

```verify
f=atelier/apache/roles/apache/tasks/main.yml
for motif in 'apache_packages' 'src: site.conf.j2' 'src: htaccess.j2' 'community.general.htpasswd' 'notify: Recharger Apache' 'name: apache2'; do
  if ! grep -qF -- "$motif" "$f"; then echo "« $motif » manque dans $f"; exit 1; fi
done
if grep -qE 'src: templates/|web_packages|^[[:space:]]*(hosts|tasks|handlers):' "$f"; then
  echo "$f contient encore templates/, web_packages, ou une ligne hosts:/tasks:/handlers: ; relisez le tableau des retouches"
  exit 1
fi
if grep -qE '^    - name:' "$f"; then echo "les tâches de $f sont encore indentées : le tiret de - name: doit être en première colonne"; exit 1; fi
echo "tâches du rôle apache en place"
```

````solution
Le fichier `atelier/apache/roles/apache/tasks/main.yml` complet :

```yaml
---
- name: Afficher la cible
  ansible.builtin.debug:
    msg: "{{ inventory_hostname }} : {{ ansible_distribution }} {{ ansible_distribution_version }}"

- name: Installer les paquets web
  ansible.builtin.apt:
    name: "{{ item }}"
    state: present
    update_cache: true
  loop: "{{ apache_packages }}"
  when: ansible_os_family == "Debian"

- name: Déployer le vhost
  ansible.builtin.template:
    src: site.conf.j2
    dest: /etc/apache2/sites-available/000-default.conf
    mode: "0644"
  notify: Recharger Apache

- name: Page d'accueil
  ansible.builtin.copy:
    content: "<h1>{{ site_title }}</h1>\n"
    dest: /var/www/html/index.html
    mode: "0644"

- name: Installer passlib (requis par le module htpasswd)
  ansible.builtin.apt:
    name: python3-passlib
    state: present

- name: Créer l'utilisateur htpasswd
  community.general.htpasswd:
    path: /etc/apache2/.htpasswd
    name: admin
    password: "{{ admin_password }}"
    owner: root
    group: www-data
    mode: "0640"

- name: Déployer le .htaccess
  ansible.builtin.template:
    src: htaccess.j2
    dest: /var/www/html/.htaccess
    mode: "0644"

- name: Autoriser les .htaccess (AllowOverride)
  ansible.builtin.replace:
    path: /etc/apache2/apache2.conf
    regexp: '(<Directory /var/www/>\n\s+Options.*\n\s+)AllowOverride None'
    replace: '\1AllowOverride All'
  notify: Recharger Apache

- name: Démarrer et activer Apache
  ansible.builtin.service:
    name: apache2
    state: started
    enabled: true
```
````

## Le playbook devient minuscule

Retirez `web_packages` et sa liste de `group_vars/web.yml` : la valeur vit désormais dans les
`defaults/` du rôle. Gardez `site_title`, `admin_email` et le bloc chiffré `admin_password`.

Puis **remplacez tout le contenu** de `atelier/apache/site.yml` par ces deux plays. Le second ne
contient plus aucune tâche : il applique le rôle.

```yaml
- name: Amorcer Python
  hosts: web
  gather_facts: false
  roles:
    - bootstrap_python

- name: Serveur web
  hosts: web
  roles:
    - apache
```

Lancez-le, avec le fichier de passphrase du chapitre précédent :

```exec
label: Lancer site.yml (rôles)
---
ansible-playbook -i atelier/apache/inventory.ini atelier/apache/site.yml --vault-password-file atelier/apache/.vault-pass
```

Le résultat est le **même** qu'avant le refactor : `changed=0`, puisque le serveur était déjà dans
l'état voulu. Les noms des tâches sont maintenant préfixés par celui du rôle :
`TASK [apache : Déployer le vhost]`. Le comportement n'a pas changé ; la structure, si :
réutilisable, lisible, testable.

```verify
f=atelier/apache/site.yml
if grep -qF 'ansible.builtin.' "$f"; then echo "$f contient encore des tâches : il ne doit plus qu'appeler les rôles"; exit 1; fi
if ! grep -qE '^[[:space:]]+- apache[[:space:]]*$' "$f"; then echo "$f n'appelle pas le rôle apache"; exit 1; fi
if grep -q '^web_packages:' atelier/apache/group_vars/web.yml; then echo "web_packages est encore dans group_vars/web.yml : retirez-le"; exit 1; fi
tasks=$(ansible-playbook -i atelier/apache/inventory.ini "$f" --list-tasks 2>&1)
if ! echo "$tasks" | grep -q 'apache : Déployer le vhost'; then
  echo "site.yml ne charge pas les tâches du rôle apache :"
  echo "$tasks" | grep -E 'ERROR' | head -3
  exit 1
fi
code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 3 http://127.0.0.1:28081/ || true)
if [ "$code" != "401" ]; then echo "la page répond HTTP $code au lieu de 401 : relancez site.yml"; exit 1; fi
echo "site.yml n'appelle plus que des rôles, et le serveur est toujours protégé"
```

```hint
`the role 'apache' was not found` : le rôle doit être dans `atelier/apache/roles/apache/`, à côté
de `site.yml`. Vérifiez que `ansible-galaxy role init` l'a bien créé à cet endroit.
```

## Qui gagne : defaults, group_vars ou -e ?

Le titre du site est maintenant défini à **deux** endroits : `"Site par défaut"` dans les
`defaults/` du rôle, `"Mon site"` dans `group_vars/web.yml`. Vérifiez lequel s'applique :

```exec
label: Lire la page
---
curl -s -u admin:S3cr3t-Pwd http://127.0.0.1:28081
```

C'est `group_vars` qui gagne : `defaults/` a la priorité la plus basse, il ne sert que si
personne d'autre ne donne de valeur. Surchargez maintenant en ligne de commande :

```exec
label: Surcharger site_title avec -e
---
ansible-playbook -i atelier/apache/inventory.ini atelier/apache/site.yml --vault-password-file atelier/apache/.vault-pass -e 'site_title="Titre surchargé"' && curl -s -u admin:S3cr3t-Pwd http://127.0.0.1:28081
```

La page affiche `Titre surchargé` : `-e` l'emporte sur tout. Pour voir enfin la valeur par
défaut, mettez la ligne `site_title` de `group_vars/web.yml` en commentaire (un `#` devant),
relancez `site.yml` avec le bloc de la section précédente, puis relisez la page : elle affiche
`Site par défaut`. Retirez ensuite le `#` et relancez, pour revenir à `Mon site`.

L'ordre à retenir, du plus faible au plus fort : `defaults/` du rôle, puis `group_vars`, puis
`-e`.

```acknowledge
J'ai vu la valeur changer selon defaults, group_vars et -e
```
