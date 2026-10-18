---
title: "Un secret qui protège une page"
description: "Chiffrer un mot de passe, protéger la page par HTTP Basic Auth, fournir la passphrase"
---

## Le scénario

Vous allez **protéger la page** de `layers-web1` par un identifiant et un mot de passe (HTTP
Basic Auth, avec un fichier `.htaccess`). Le mot de passe sera un **secret chiffré** dans
`group_vars/web.yml` : il garde réellement l'accès à la page, et il ne figure en clair nulle part
dans vos fichiers.

Pour que ce chapitre reste reproductible, les valeurs sont imposées :

| Valeur | Rôle |
|---|---|
| `admin` | l'identifiant de connexion à la page |
| `S3cr3t-Pwd` | le mot de passe de la page : **le secret** à chiffrer |
| `lab-ansible-vault` | la **passphrase du vault**, qui chiffre et déchiffre le secret |

Sur un vrai projet, ces deux mots de passe seraient longs et aléatoires, et vous ne les écririez
évidemment pas dans un cours.

Vérifiez d'abord que le serveur du chapitre précédent répond toujours :

```verify
if [ "$(docker container inspect -f '{{.State.Running}}' layers-web1 2>/dev/null)" != "true" ]; then
  echo "le conteneur layers-web1 ne tourne pas : relancez la première section du chapitre 3, puis site.yml"
  exit 1
fi
code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 3 http://127.0.0.1:28081/ || true)
case "$code" in
  200|401) echo "layers-web1 répond sur 127.0.0.1:28081 (HTTP $code)" ;;
  *) echo "la page ne répond pas (HTTP $code) : relancez site.yml du chapitre 3"; exit 1 ;;
esac
```

## Chiffrer le mot de passe

La commande ci-dessous chiffre `S3cr3t-Pwd` sous le nom `admin_password`, et **ajoute** le
résultat à la fin de `group_vars/web.yml` (c'est le rôle de `>>`). Elle vous demande la
passphrase **deux fois** : tapez `lab-ansible-vault`, puis Entrée, à chaque fois. Rien ne
s'affiche pendant la saisie, c'est normal.

```exec
label: Chiffrer admin_password
---
ansible-vault encrypt_string 'S3cr3t-Pwd' --name 'admin_password' >> atelier/apache/group_vars/web.yml
```

Le terminal confirme par `Encryption successful`. Ouvrez `group_vars/web.yml` : la nouvelle
variable est à la fin, illisible.

```yaml
admin_password: !vault |
          $ANSIBLE_VAULT;1.1;AES256
          32343730396436643932303663313965303962346635346234626134383534366232353235616332
          ...
```

Si la ligne `admin_password:` est collée à la fin de la ligne précédente, c'est que le fichier
ne se terminait pas par un retour à la ligne : ajoutez-le à la main, juste avant
`admin_password:`.

La vérification déchiffre la variable avec la passphrase imposée et contrôle qu'elle contient
bien `S3cr3t-Pwd`.

```verify
f=atelier/apache/group_vars/web.yml
if ! grep -q '^admin_password: !vault' "$f"; then
  echo "admin_password chiffré absent de $f (ou pas en début de ligne) : lancez le bloc ci-dessus"
  exit 1
fi
pass=$(mktemp); trap 'rm -f "$pass"' EXIT
printf 'lab-ansible-vault\n' > "$pass"
out=$(ansible localhost -i localhost, -c local -m ansible.builtin.debug -a var=admin_password \
  -e "@$f" --vault-password-file "$pass" 2>&1)
if echo "$out" | grep -q '"admin_password": "S3cr3t-Pwd"'; then
  echo "admin_password est chiffré dans $f et se déchiffre avec la passphrase lab-ansible-vault"
else
  echo "admin_password ne se déchiffre pas en S3cr3t-Pwd avec la passphrase lab-ansible-vault"
  echo "(supprimez le bloc admin_password de $f et relancez la commande)"
  exit 1
fi
```

```hint
`ERROR! Vault format unhexlify error` ou `Odd-length string` : le bloc chiffré a été abîmé, souvent
par une indentation retouchée. Supprimez tout le bloc `admin_password` et relancez la commande.
```

## Protéger la page

Trois pièces sont nécessaires pour la Basic Auth d'Apache : un fichier d'utilisateurs
(`.htpasswd`), un fichier `.htaccess` qui exige une connexion, et l'autorisation, dans la
configuration d'Apache, de lire les `.htaccess`.

Créez le template `atelier/apache/templates/htaccess.j2` :

```text
AuthType Basic
AuthName "Zone protégée"
AuthUserFile /etc/apache2/.htpasswd
Require valid-user
```

Ajoutez ensuite ces quatre tâches à `atelier/apache/site.yml`, dans le second play, **juste
avant** la tâche « Démarrer et activer Apache » :

```yaml
    - name: Installer passlib (requis par le module htpasswd)
      ansible.builtin.apt:
        name: python3-passlib
        state: present

    - name: Créer l'utilisateur htpasswd
      community.general.htpasswd:
        path: /etc/apache2/.htpasswd
        name: admin
        password: "{{ admin_password }}"    # déchiffré depuis le vault à l'exécution
        owner: root
        group: www-data
        mode: "0640"

    - name: Déployer le .htaccess
      ansible.builtin.template:
        src: templates/htaccess.j2
        dest: /var/www/html/.htaccess
        mode: "0644"

    - name: Autoriser les .htaccess (AllowOverride)
      ansible.builtin.replace:
        path: /etc/apache2/apache2.conf
        regexp: '(<Directory /var/www/>\n\s+Options.*\n\s+)AllowOverride None'
        replace: '\1AllowOverride All'
      notify: Recharger Apache
```

Ces tâches utilisent deux modules nouveaux :

| Module | Ce qu'il fait ici |
|---|---|
| `community.general.htpasswd` | crée ou met à jour l'utilisateur `admin` dans `.htpasswd`, avec un mot de passe haché |
| `ansible.builtin.replace` | remplace, dans `apache2.conf`, le `AllowOverride None` du bloc `/var/www/` par `AllowOverride All` |

La regex mérite une lecture : elle repère le bloc `<Directory /var/www/>` sur trois lignes (`\n`
est un retour à la ligne, `\s+` des espaces), capture entre parenthèses tout ce qui précède
`AllowOverride None`, puis le réécrit tel quel grâce à `\1`, suivi de `AllowOverride All`. C'est
efficace mais fragile : une mise à jour d'Apache qui change ce bloc la casserait. Sur un vrai
projet, il vaut mieux déposer un fichier de configuration dédié avec `template`, dans
`/etc/apache2/conf-available/`, plutôt que retoucher le fichier du paquet.

La regex de `replace` est entre **apostrophes**, pas entre guillemets doubles : en YAML, `\s`
entre guillemets doubles est une séquence d'échappement invalide, et le playbook refuse de se
charger.

> 📖 [`htpasswd`](https://docs.ansible.com/ansible/latest/collections/community/general/htpasswd_module.html) ·
> [`replace`](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/replace_module.html)

```verify
f=atelier/apache/site.yml
for motif in 'community.general.htpasswd' 'admin_password' 'htaccess.j2' 'AllowOverride All' 'python3-passlib'; do
  if ! grep -qF -- "$motif" "$f"; then echo "« $motif » manque dans $f"; exit 1; fi
done
if [ ! -f atelier/apache/templates/htaccess.j2 ]; then echo "absent : atelier/apache/templates/htaccess.j2"; exit 1; fi
echo "les tâches de protection et le template htaccess.j2 sont en place"
```

## Exécuter : l'échec, puis le succès

Lancez le playbook comme d'habitude, **sans** passphrase :

```exec
label: Lancer site.yml sans passphrase
---
ansible-playbook -i atelier/apache/inventory.ini atelier/apache/site.yml
```

Le playbook s'arrête sur la tâche `htpasswd`, la première qui a besoin du secret :

```text
... Attempting to decrypt but no vault secrets found.
```

La présentation exacte de l'erreur varie selon votre version d'Ansible ; la phrase
`no vault secrets found` est toujours là.

Remarquez que les tâches **précédentes** ont, elles, été exécutées : Ansible ne déchiffre une
variable qu'au moment où une tâche s'en sert. Relancez avec **`--ask-vault-pass`**, et tapez la
passphrase `lab-ansible-vault` quand elle est demandée :

```exec
label: Lancer site.yml avec --ask-vault-pass
---
ansible-playbook -i atelier/apache/inventory.ini atelier/apache/site.yml --ask-vault-pass
```

Le playbook va au bout, et le handler recharge Apache, puisque `apache2.conf` a changé. Testez la
page sans identifiants, puis avec :

```exec
label: Tester la page protégée
---
echo "sans identifiants : HTTP $(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:28081)"
echo "avec admin / S3cr3t-Pwd :"
curl -s -u admin:S3cr3t-Pwd http://127.0.0.1:28081
```

Vous obtenez `401` (accès refusé) sans identifiants, et la page avec. Le secret est **chiffré
dans vos fichiers**, **déchiffré seulement à l'exécution**, et il **protège vraiment** la page.

```verify
code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 3 http://127.0.0.1:28081/ || true)
if [ "$code" != "401" ]; then
  echo "sans identifiants, la page répond HTTP $code au lieu de 401 : relancez site.yml avec --ask-vault-pass"
  exit 1
fi
code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 3 -u admin:S3cr3t-Pwd http://127.0.0.1:28081/ || true)
if [ "$code" != "200" ]; then
  echo "avec admin / S3cr3t-Pwd, la page répond HTTP $code au lieu de 200 : le mot de passe chiffré est-il bien S3cr3t-Pwd ?"
  exit 1
fi
echo "page protégée : 401 sans identifiants, 200 avec admin / S3cr3t-Pwd"
```

```hint
La page répond toujours 200 sans identifiants : Apache n'a pas relu sa configuration. Vérifiez
que la tâche « Autoriser les .htaccess » porte bien `notify: Recharger Apache`.
```

## La passphrase dans un fichier

Taper la passphrase à chaque passage devient vite pénible, et c'est impossible dans un pipeline.
La seconde option est un **fichier** qui contient la passphrase, passé par
`--vault-password-file`. Créez-le :

```exec
label: Créer atelier/apache/.vault-pass
---
printf 'lab-ansible-vault\n' > atelier/apache/.vault-pass && chmod 600 atelier/apache/.vault-pass && echo "fichier créé"
```

Ce fichier contient la clé de tous vos secrets : il ne doit **jamais** être commité. Ici, tout
`atelier/` est déjà ignoré par git ; sur un vrai projet, ajoutez `.vault-pass` à votre
`.gitignore` **avant** de créer le fichier.

```exec
label: Lancer site.yml avec le fichier
---
ansible-playbook -i atelier/apache/inventory.ini atelier/apache/site.yml --vault-password-file atelier/apache/.vault-pass
```

Le playbook passe sans rien demander, avec `changed=0`. C'est cette forme que le chapitre suivant
utilise.

```verify
f=atelier/apache/.vault-pass
if [ ! -f "$f" ]; then echo "absent : $f"; exit 1; fi
if [ "$(head -1 "$f")" != "lab-ansible-vault" ]; then echo "$f ne contient pas la passphrase lab-ansible-vault"; exit 1; fi
echo "$f contient la passphrase"
```

## Le vault dans une CI

Dans un pipeline, personne ne tape de passphrase. On la stocke dans une **variable CI masquée**
(par exemple `ANSIBLE_VAULT_PASSWORD` dans *Settings > CI/CD > Variables* sur GitLab), et le job
recrée le fichier le temps de l'exécution :

```yaml
# Exemple : extrait de .gitlab-ci.yml
ansible:configure:
  script:
    - echo "$ANSIBLE_VAULT_PASSWORD" > .vault-pass
    - ansible-playbook -i inventory.ini site.yml --vault-password-file .vault-pass
  after_script:
    - rm -f .vault-pass        # ne pas laisser traîner le secret
```

Le contenu chiffré vit dans le dépôt, sans danger ; la passphrase vient d'une variable masquée,
jamais de git. C'est la forme la plus simple ; GitLab propose aussi des variables de type
*File*, qui écrivent directement la valeur dans un fichier temporaire et évitent l'`echo`.

## Et après : HashiCorp Vault

Ansible Vault chiffre des secrets **statiques**, dans **votre** dépôt. Quand les secrets se
multiplient, entre plusieurs équipes, avec des besoins de rotation et d'audit, on les centralise
dans un **serveur de secrets**, dont le plus connu est HashiCorp Vault :

| | **Ansible Vault** | **HashiCorp Vault** |
|---|---|---|
| Nature | chiffrement de fichiers et de variables **dans le dépôt** | **serveur** centralisé de secrets |
| Secrets | **statiques** : vous les écrivez | statiques **et dynamiques** : un identifiant de base de données créé à la demande, par exemple |
| Accès | une passphrase | politiques, rôles, audit, **rotation**, durée de vie |
| Portée | un projet | toute l'organisation |

Les deux coexistent : Ansible sait **lire** ses secrets dans HashiCorp Vault au lieu de les
stocker chiffrés localement, avec la collection `community.hashi_vault`. Ansible Vault reste le
bon point de départ ; HashiCorp Vault, l'étape suivante quand l'organisation grandit.

> 📖 [Collection `community.hashi_vault`](https://docs.ansible.com/ansible/latest/collections/community/hashi_vault/)

Gardez le conteneur `layers-web1` allumé : le chapitre suivant le réutilise.

## Quiz du chapitre

Ce quiz valide le chapitre.

```quiz
title: Ansible Vault — validation
tracksProgress: true
submitMode: last-only
questions:
  - prompt: Que produit ansible-vault encrypt_string ?
    answers:
      - "Un fichier chiffré séparé, à référencer dans le playbook"
      - "Une variable YAML marquée !vault, dont la valeur est chiffrée"
      - "Un hash irréversible du mot de passe"
      - "Une variable d'environnement chiffrée"
    correct: 2
    explanation: |
      `encrypt_string` produit un bloc `nom: !vault |` à coller dans un fichier de variables. Le
      chiffrement est réversible avec la passphrase, contrairement à un hash.
  - prompt: Vous lancez le playbook sans passphrase. Que se passe-t-il ?
    answers:
      - "Ansible refuse de démarrer avant la première tâche"
      - "Les tâches s'exécutent jusqu'à la première qui utilise la variable chiffrée, puis le playbook échoue"
      - "Ansible utilise la valeur chiffrée telle quelle"
      - "Ansible ignore les tâches qui utilisent le secret"
    correct: 2
    explanation: |
      Une variable n'est déchiffrée qu'au moment où une tâche s'en sert. Les tâches précédentes
      ont donc déjà été appliquées.
  - prompt: Quelles sont des façons correctes de fournir la passphrase ? (plusieurs réponses)
    answers:
      - "--ask-vault-pass, en la tapant"
      - "--vault-password-file, avec un fichier ignoré par git"
      - "L'écrire en clair dans group_vars, à côté du secret"
      - "Une variable CI masquée, écrite dans un fichier temporaire par le job"
    correct: [1, 2, 4]
    explanation: |
      La passphrase peut être saisie, lue dans un fichier non versionné, ou injectée par la CI.
      L'écrire à côté du secret annulerait tout l'intérêt du chiffrement.
  - prompt: Pourquoi la regex du module replace est-elle entre apostrophes ?
    answers:
      - "Pour qu'Ansible ne la passe pas à Jinja2"
      - "Parce qu'entre guillemets doubles, YAML interprète \\s comme une séquence d'échappement invalide"
      - "Parce que les regex sont interdites entre guillemets doubles dans Ansible"
      - "C'est une simple préférence de style"
    correct: 2
    explanation: |
      En YAML, les guillemets doubles interprètent les antislashs. `\s` n'y est pas une séquence
      valide : le fichier ne se charge pas. Entre apostrophes, l'antislash est gardé tel quel.
  - prompt: Pourquoi la tâche replace sur apache2.conf notifie-t-elle le handler Recharger Apache ?
    answers:
      - "Pour copier le fichier .htaccess"
      - "Parce qu'Apache ne relit apache2.conf, et donc AllowOverride, qu'au rechargement"
      - "Pour déchiffrer le mot de passe"
      - "Parce que replace échoue si Apache n'est pas rechargé avant"
    correct: 2
    explanation: |
      Tant qu'Apache n'a pas relu sa configuration, `AllowOverride None` s'applique et le
      `.htaccess` est ignoré. D'où le `notify` sur la tâche `replace`.
  - prompt: Quel avantage HashiCorp Vault apporte-t-il par rapport à Ansible Vault ?
    answers:
      - "Il chiffre plus fort"
      - "Il centralise les secrets avec politiques d'accès, audit, rotation et secrets dynamiques"
      - "Il évite d'avoir à protéger une passphrase"
      - "Il est intégré à ansible-core"
    correct: 2
    explanation: |
      HashiCorp Vault est un serveur dédié aux secrets à l'échelle d'une organisation. Il faut
      toujours s'y authentifier : la question du premier secret ne disparaît pas.
```
