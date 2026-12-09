---
title: "03 - Protéger la page par un mot de passe"
description: "Déclarer les collections dans requirements.yml, ajouter l'authentification Basic au site Apache, puis remplir les tâches qui créent le compte admin avec le mot de passe chiffré."
---

Apache sait demander un identifiant et un mot de passe avant de servir une page : c'est l'**authentification Basic**. Il lit les comptes dans un fichier, le **htpasswd**, où chaque mot de passe est haché. Ansible crée ce fichier avec le mot de passe chiffré de l'étape 02. Cette étape est un **objectif**.

## 03.1 - Déclarer les collections dans requirements.yml

<!-- goal: configure -->

Le module qui écrit un fichier htpasswd, `htpasswd`, n'est pas livré avec le moteur : il vient de la collection **`community.general`**. Un projet déclare ses collections dans un fichier `requirements.yml`, versionné, que chacun installe d'une commande, comme un `package.json` ou un `requirements.txt`.

🚧 **À compléter** : créez `~/byte-layers/ansible/web/requirements.yml` avec ce contenu, et remplacez chaque `____`.

```yaml
collections:
  - name: "____" # la collection du plugin de connexion utilisé dans inventory.ini
  - name: "____" # la collection du module htpasswd : en tête de sa page de doc
```

📖 [Le fichier requirements.yml](https://docs.ansible.com/ansible/latest/collections_guide/collections_installing.html#install-multiple-collections-with-a-requirements-file) · [Le module community.general.htpasswd](https://docs.ansible.com/ansible/latest/collections/community/general/htpasswd_module.html)

```hint
La première est le début du nom complet `community.docker.docker` ; la seconde, celui de `community.general.htpasswd`.
```

````solution
`requirements.yml` :

```yaml
collections:
  - name: "community.docker"
  - name: "community.general"
```
````

Installez les collections qu'il déclare, d'une seule commande :

```exec
cd ~/byte-layers/ansible/web && ansible-galaxy collection install -r requirements.yml
```

Si les deux collections sont déjà là, la commande répond `Nothing to do`.

```verify
F=~/byte-layers/ansible/web/requirements.yml
[ -f "$F" ] || { echo "Pas de requirements.yml dans ~/byte-layers/ansible/web."; exit 1; }
grep -q '____' "$F" && { echo "requirements.yml : il reste une valeur ____ à remplir."; exit 1; }
grep -q 'community\.docker' "$F" || { echo "requirements.yml : il manque la collection community.docker."; exit 1; }
grep -q 'community\.general' "$F" || { echo "requirements.yml : il manque la collection community.general."; exit 1; }
ansible-galaxy collection list community.general 2>/dev/null | grep -q '^community\.general ' || { echo "community.general n'est pas installée : lancez ansible-galaxy collection install -r requirements.yml."; exit 1; }
echo "Les collections sont déclarées et installées."
```

## 03.2 - Ajouter l'authentification au site Apache

<!-- goal: secure -->

Le template du site reçoit un bloc `<Directory>` : pour le dossier des pages, il exige un compte valide du fichier `/etc/apache2/.htpasswd`. Ce fichier est donné en entier : Apache n'accepte pas de commentaire en fin de ligne, il n'a donc pas de `____`.

```exec
cd ~/byte-layers/ansible/web && cat > templates/site.conf.j2 <<'EOF'
# Généré par Ansible : ne pas modifier à la main
<VirtualHost *:80>
    ServerName {{ inventory_hostname }}
    ServerAdmin {{ admin_email }}
    DocumentRoot /var/www/html

    <Directory /var/www/html>
        AuthType Basic
        AuthName "Zone protégée"
        AuthUserFile /etc/apache2/.htpasswd
        Require valid-user
    </Directory>
</VirtualHost>
EOF
```

| Directive | Rôle |
|---|---|
| `AuthType Basic` | l'authentification Basic : le navigateur demande identifiant et mot de passe |
| `AuthName` | le texte affiché dans la fenêtre de connexion |
| `AuthUserFile` | le fichier des comptes, que la tâche suivante crée |
| `Require valid-user` | n'importe quel compte du fichier, avec le bon mot de passe |

⚖️ Une autre façon courante passe par un fichier `.htaccess` dans le dossier des pages, ce qui oblige à autoriser `AllowOverride` dans la configuration générale d'Apache. Mettre les directives dans le site, généré par Ansible, évite de modifier un fichier du paquet, et Apache ne relit pas un `.htaccess` à chaque requête.

📖 [Apache : authentification et autorisation](https://httpd.apache.org/docs/2.4/howto/auth.html)

## 03.3 - Créer le compte avec le mot de passe chiffré

<!-- goal: secure, configure -->

Deux tâches s'ajoutent à `site.yml`, avant « Générer la page d'accueil ». La première installe **passlib**, une bibliothèque Python dont le module `htpasswd` a besoin **sur la cible** ; la seconde crée le compte `admin`.

🚧 **À compléter** : ouvrez `~/byte-layers/ansible/web/site.yml`, ajoutez ces deux tâches juste avant la tâche « Générer la page d'accueil », et remplacez chaque `____`.

```yaml
    - name: Installer passlib, dont htpasswd a besoin
      ansible.builtin.apt:
        name: "____" # le paquet Debian de passlib : section Requirements du module
        state: present

    - name: Créer le compte admin
      community.general.htpasswd:
        path: "____" # le fichier AuthUserFile de templates/site.conf.j2
        name: admin
        password: "____" # la variable chiffrée de 02.2, entre {{ }}
        owner: root
        group: "____" # APACHE_RUN_GROUP dans /etc/apache2/envvars
        mode: "0640"
```

📖 [Le module community.general.htpasswd : paramètres](https://docs.ansible.com/ansible/latest/collections/community/general/htpasswd_module.html#parameters) · [Utiliser une variable chiffrée](https://docs.ansible.com/ansible/latest/vault_guide/vault_using_encrypted_content.html)

```hint
`python3-passlib`, `/etc/apache2/.htpasswd`, `"{{ admin_password }}"` (les accolades entre les guillemets), `www-data` (la variable `APACHE_RUN_GROUP` de `/etc/apache2/envvars` sur la cible). Le mode `0640` laisse le groupe d'Apache lire le fichier, et personne d'autre.
```

````solution
`site.yml`, les deux tâches ajoutées :

```yaml
    - name: Installer passlib, dont htpasswd a besoin
      ansible.builtin.apt:
        name: "python3-passlib"
        state: present

    - name: Créer le compte admin
      community.general.htpasswd:
        path: "/etc/apache2/.htpasswd"
        name: admin
        password: "{{ admin_password }}"
        owner: root
        group: "www-data"
        mode: "0640"
```
````

Le mot de passe passe par le module, déchiffré en mémoire : Ansible ne l'écrit jamais en clair, ni sur votre poste ni sur la cible, où seul son haché est stocké.

```verify
F=~/byte-layers/ansible/web/site.yml
grep -q '____' "$F" && { echo "site.yml : il reste une valeur ____ à remplir."; exit 1; }
grep -q 'community.general.htpasswd' "$F" || { echo "site.yml : il manque la tâche community.general.htpasswd."; exit 1; }
grep -Eq "password: *[\"']\{\{ *admin_password *\}\}[\"']" "$F" || { echo "site.yml : password doit valoir \"{{ admin_password }}\"."; exit 1; }
grep -Eq 'path: *"?/etc/apache2/\.htpasswd"?' "$F" || { echo "site.yml : path doit valoir /etc/apache2/.htpasswd, le fichier AuthUserFile du site."; exit 1; }
grep -q 'python3-passlib' "$F" || { echo "site.yml : il manque l'installation de python3-passlib."; exit 1; }
cd ~/byte-layers/ansible/web && ansible-playbook site.yml --syntax-check >/dev/null 2>&1 || { echo "site.yml ne passe pas la vérification de syntaxe : ansible-playbook site.yml --syntax-check (vérifiez l'indentation des deux tâches)."; exit 1; }
echo "Le playbook crée le compte avec le mot de passe chiffré."
```
