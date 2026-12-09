---
title: "03 - Générer la page et la configuration avec des templates"
description: "Écrire deux templates Jinja2, la page d'accueil et le site Apache, puis un playbook qui installe les paquets en boucle, rend les templates et notifie un handler."
---

Un **template** est un fichier modèle, avec des trous `{{ variable }}`. Le module `template` le **rend** (il remplace chaque trou par sa valeur) puis dépose le résultat sur la cible. C'est ainsi qu'Ansible produit des fichiers de configuration propres à chaque serveur. Cette étape est un **objectif**.

## 03.1 - Écrire les deux templates

<!-- goal: run -->

Par convention, les templates vivent dans `templates/` et finissent par `.j2`. Créez le dossier :

```exec
mkdir -p ~/byte-layers/ansible/web/templates
```

Le premier template est la page d'accueil. Il utilise une variable du groupe et deux facts :

```exec
cd ~/byte-layers/ansible/web && cat > templates/index.html.j2 <<'EOF'
<meta charset="utf-8">
<h1>{{ site_title }}</h1>
<p>Servi par {{ inventory_hostname }}, sous {{ ansible_facts['distribution'] }} {{ ansible_facts['distribution_version'] }}.</p>
EOF
```

`inventory_hostname` est le nom de l'hôte dans l'inventaire, ici `layers-web1`. Le second template est la configuration du site Apache, un *virtual host* :

```exec
cd ~/byte-layers/ansible/web && cat > templates/site.conf.j2 <<'EOF'
# Généré par Ansible : ne pas modifier à la main
<VirtualHost *:80>
    ServerName {{ inventory_hostname }}
    ServerAdmin {{ admin_email }}
    DocumentRoot /var/www/html
</VirtualHost>
EOF
```

La première ligne prévient qui ouvrirait le fichier sur le serveur : une modification à la main serait écrasée au prochain passage d'Ansible.

📖 [Le module template](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/template_module.html) · [Templating avec Jinja2](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_templating.html)

## 03.2 - Réécrire le playbook avec boucle, templates et handler

<!-- goal: run -->

Le nouveau `site.yml` remplace celui du lab précédent. Ses tâches ne contiennent plus aucune valeur : tout vient des variables, des facts et des templates.

```exec
cd ~/byte-layers/ansible/web && cat > site.yml <<'EOF'
- name: Amorcer Python
  ansible.builtin.import_playbook: bootstrap.yml

- name: Installer le serveur web
  hosts: web
  tasks:
    - name: Afficher la cible
      ansible.builtin.debug:
        msg: "{{ inventory_hostname }} : {{ ansible_facts['os_family'] }}, titre {{ site_title }}"

    - name: Installer les paquets
      ansible.builtin.apt:
        name: "{{ item }}"
        state: present
        update_cache: true
      loop: "{{ web_packages }}"
      when: ansible_facts['os_family'] == "Debian"

    - name: Générer la page d'accueil
      ansible.builtin.template:
        src: templates/index.html.j2
        dest: /var/www/html/index.html
        mode: "0644"

    - name: Générer le site Apache
      ansible.builtin.template:
        src: templates/site.conf.j2
        dest: /etc/apache2/sites-available/000-default.conf
        mode: "0644"
      notify: Recharger Apache

    - name: Démarrer Apache
      ansible.builtin.service:
        name: apache2
        state: started
        enabled: true

  handlers:
    - name: Recharger Apache
      ansible.builtin.service:
        name: apache2
        state: reloaded
EOF
```

| Élément | Rôle |
|---|---|
| `loop: "{{ web_packages }}"` | répète la tâche pour chaque élément de la liste ; `{{ item }}` est l'élément en cours |
| `when: …` | ne lance la tâche que si la condition est vraie, ici sur une famille Debian |
| `template:` avec `src` et `dest` | rend le modèle de `templates/` et le dépose à l'endroit voulu sur la cible |
| `notify: Recharger Apache` | si **et seulement si** cette tâche change quelque chose, elle prévient le handler de ce nom |
| `handlers:` | des tâches qui ne tournent que si on les a prévenues, une seule fois, en fin de play |

```mermaid
flowchart LR
  T["tâche template site.conf"] -->|"changed"| N["notify : Recharger Apache"]
  T -->|"ok, rien changé"| X["pas de notify"]
  N --> E["fin du play : le handler tourne une fois"]
```

Recharger Apache (`reloaded`) lui fait relire sa configuration sans couper les connexions en cours. Le faire à chaque passage serait inutile, voire gênant en production : le handler ne le fait que quand la configuration a changé.

⚖️ `apt` accepte aussi une liste dans `name`, et installe alors tous les paquets en un seul appel, plus vite. La boucle est là pour montrer `loop`, qui sert à tous les modules.

📖 [Les boucles](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_loops.html) · [Les conditions](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_conditionals.html) · [Les handlers](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_handlers.html)

```verify
cd ~/byte-layers/ansible/web 2>/dev/null || { echo "Le dossier ~/byte-layers/ansible/web manque."; exit 1; }
for f in templates/index.html.j2 templates/site.conf.j2 site.yml; do [ -f "$f" ] || { echo "Il manque $f dans ~/byte-layers/ansible/web."; exit 1; }; done
grep -q 'notify: Recharger Apache' site.yml || { echo "site.yml : la tâche du site Apache doit notifier « Recharger Apache »."; exit 1; }
ansible-playbook site.yml --syntax-check >/dev/null 2>&1 || { echo "site.yml ne passe pas la vérification de syntaxe : ansible-playbook site.yml --syntax-check."; exit 1; }
echo "Les templates et le playbook sont écrits."
```

## 03.3 - Lancer le playbook et lire la page générée

<!-- goal: run, observe -->

```exec
cd ~/byte-layers/ansible/web && ansible-playbook site.yml
```

Dans la sortie, cherchez trois choses : la ligne `msg` de la tâche « Afficher la cible », une ligne par paquet de la boucle, `ok` pour apache2 déjà là, `changed` pour curl, nouveau, et le handler, qui tourne après toutes les tâches puisque le site Apache a changé :

```text
TASK [Installer les paquets] ***************************************************
ok: [layers-web1] => (item=apache2)
changed: [layers-web1] => (item=curl)
...
RUNNING HANDLER [Recharger Apache] *********************************************
changed: [layers-web1]
```

Demandez la page, maintenant générée à partir du template :

```exec
curl http://127.0.0.1:28081
```

Elle contient trois lignes : l'encodage, le titre et la phrase sur le serveur.

```text
<meta charset="utf-8">
<h1>Mon site</h1>
<p>Servi par layers-web1, sous Debian 12.15.</p>
```

Le titre vient de `group_vars/web.yml`, le nom d'hôte de l'inventaire, la version de Debian des facts (la vôtre peut différer).

```verify
body=$(curl -s --max-time 5 http://127.0.0.1:28081/ || true)
echo "$body" | grep -q '<h1>Mon site</h1>' || { echo "La page ne contient pas <h1>Mon site</h1> : relancez ansible-playbook site.yml."; exit 1; }
echo "$body" | grep -q 'Servi par layers-web1, sous Debian' || { echo "La page ne contient pas la ligne « Servi par layers-web1, sous Debian… » : vérifiez templates/index.html.j2."; exit 1; }
docker exec layers-web1 grep -q 'ServerAdmin ops@example.com' /etc/apache2/sites-available/000-default.conf || { echo "Le site Apache n'a pas été généré : relancez ansible-playbook site.yml."; exit 1; }
echo "La page et le site Apache sont générés."
```
