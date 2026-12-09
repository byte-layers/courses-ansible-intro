---
title: "03 - Installer et démarrer Apache avec un playbook"
description: "Écrire le playbook site.yml qui amorce Python, installe Apache, dépose une page et démarre le service, le lancer, puis ouvrir la page."
---

La cible est joignable. Le playbook `site.yml` en fait un serveur web : il installe Apache, dépose une page d'accueil et démarre le service. Cette étape est un **objectif**.

## 03.1 - Créer le playbook du serveur web

<!-- goal: run -->

Chaque tâche décrit un **état voulu**, pas une commande : le paquet `apache2` est **présent**, le fichier a **ce contenu**, le service est **démarré**. Le module compare cet état à la cible et n'agit que si elle en diffère.

```exec
cd ~/byte-layers/ansible/web && cat > site.yml <<'EOF'
- name: Amorcer Python
  ansible.builtin.import_playbook: bootstrap.yml

- name: Installer le serveur web
  hosts: web
  tasks:
    - name: Installer Apache
      ansible.builtin.apt:
        name: apache2
        state: present
        update_cache: true

    - name: Déposer la page d'accueil
      ansible.builtin.copy:
        content: "<meta charset=\"utf-8\">\n<h1>Configuré par Ansible</h1>\n"
        dest: /var/www/html/index.html
        mode: "0644"

    - name: Démarrer Apache
      ansible.builtin.service:
        name: apache2
        state: started
        enabled: true
EOF
```

Le playbook a deux plays. Le premier, `import_playbook`, rejoue `bootstrap.yml` : une seule commande suffit ainsi pour une cible neuve. Le second, sans `gather_facts: false`, collecte d'abord les **facts**, ce qu'Ansible découvre sur la cible (système, version, adresses), puisque Python y est maintenant.

| Tâche | Module | État voulu |
|---|---|---|
| Installer Apache | `apt` | le paquet `apache2` est installé (`state: present`), après mise à jour de la liste des paquets (`update_cache: true`) |
| Déposer la page d'accueil | `copy` | `/var/www/html/index.html` a exactement ce contenu, avec les droits `0644` ; la ligne `<meta charset="utf-8">` dit au navigateur que le texte est en UTF-8, pour afficher le « é » |
| Démarrer Apache | `service` | le service `apache2` tourne (`state: started`) et redémarre avec la machine (`enabled: true`) |

Vous êtes `root` dans le conteneur : pas besoin de `become`, l'équivalent de `sudo` pour Ansible. Sur un vrai serveur joint en SSH par un utilisateur ordinaire, chaque play qui installe un paquet le demanderait.

📖 [Le module apt](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/apt_module.html) · [Le module copy](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/copy_module.html) · [Le module service](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/service_module.html) · [import_playbook](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/import_playbook_module.html)

```verify
F=~/byte-layers/ansible/web/site.yml
[ -f "$F" ] || { echo "Pas de site.yml dans ~/byte-layers/ansible/web."; exit 1; }
cd ~/byte-layers/ansible/web && ansible-playbook site.yml --syntax-check >/dev/null 2>&1 || { echo "site.yml ne passe pas la vérification de syntaxe : lancez ansible-playbook site.yml --syntax-check et lisez l'erreur."; exit 1; }
for m in ansible.builtin.apt ansible.builtin.copy ansible.builtin.service; do grep -q "$m" "$F" || { echo "site.yml : il manque la tâche du module $m."; exit 1; }; done
echo "site.yml est écrit et valide."
```

## 03.2 - Lancer le playbook et ouvrir la page

<!-- goal: run, observe -->

```exec
cd ~/byte-layers/ansible/web && ansible-playbook site.yml
```

L'installation d'Apache prend une minute. Le récap compte trois tâches `changed`, les trois de votre play :

```text
TASK [Installer Apache] ********************************************************
changed: [layers-web1]

TASK [Déposer la page d'accueil] ***********************************************
changed: [layers-web1]

TASK [Démarrer Apache] *********************************************************
changed: [layers-web1]

PLAY RECAP *********************************************************************
layers-web1                : ok=5    changed=3    unreachable=0    failed=0    skipped=1
```

`skipped=1` : l'installation de Python a été sautée, il est déjà là. Demandez la page au port publié :

```exec
curl http://127.0.0.1:28081
```

Les deux lignes de la page s'affichent, dont `<h1>Configuré par Ansible</h1>`. Ouvrez aussi http://127.0.0.1:28081 dans votre navigateur :

![La page « Configuré par Ansible », servie par Apache dans le conteneur, sur http://127.0.0.1:28081](assets/page-configuree.png)

Un conteneur nu est devenu un serveur web, sans une commande d'installation tapée à la main.

```verify
body=$(curl -s --max-time 5 http://127.0.0.1:28081/ || true)
echo "$body" | grep -q 'Configuré par Ansible' || { echo "La page de http://127.0.0.1:28081 ne contient pas « Configuré par Ansible » : relancez ansible-playbook site.yml et lisez le récap."; exit 1; }
echo "Apache sert la page déposée par Ansible."
```
