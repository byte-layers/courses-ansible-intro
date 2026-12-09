# Rattrapage : reprendre un lab du stack « Les essentiels d'Ansible »

Les labs 2 à 5 repartent du projet que le lab précédent a laissé dans `~/byte-layers/ansible/web`, et les labs 2 à 4
du conteneur `layers-web1`. Si vous arrivez sans avoir fait le lab précédent, recréez cet état ici, puis revenez au
lab. Chaque rattrapage copie la solution du lab précédent depuis ce dépôt : il se suffit à lui-même.

Les labs, dans l'ordre : 1 [Écrire son premier playbook Ansible](https://byte-layers.com/fr/labs/ansible-first-playbook), 2 [Paramétrer un playbook avec variables et templates](https://byte-layers.com/fr/labs/ansible-variables-templates), 3 [Protéger un secret avec Ansible Vault](https://byte-layers.com/fr/labs/ansible-vault), 4 [Structurer un projet Ansible en rôles](https://byte-layers.com/fr/labs/ansible-roles), 5 [Créer et configurer une machine EC2 avec Ansible](https://byte-layers.com/fr/labs/ansible-aws-ec2).

Il vous faut Ansible (`ansible-core` 2.16 ou plus récent), Docker qui tourne, Git et `curl`. Chaque section écrase
`~/byte-layers/ansible/web` : mettez de côté ce que vous voulez garder.

## Le conteneur, pour les labs 2 à 4

Recréez le conteneur cible, tel que le lab 1 le crée :

```bash
docker rm -f layers-web1 2>/dev/null; docker run -d --init --name layers-web1 -p 127.0.0.1:28081:80 debian:12 sleep infinity
```

`docker rm -f` supprime l'ancien conteneur s'il existe ; `--init` donne au conteneur un vrai processus 1, sans lequel
Apache ne s'arrête pas proprement.

## Lab 2

Pour [Paramétrer un playbook avec variables et templates](https://byte-layers.com/fr/labs/ansible-variables-templates),
sans le lab 1. Recréez d'abord le conteneur (section précédente), puis copiez la solution du lab 1 :

```bash
T=$(mktemp -d) && git clone -q --depth 1 https://github.com/byte-layers/courses-ansible-intro "$T" && rm -rf ~/byte-layers/ansible/web && mkdir -p ~/byte-layers/ansible/web && cp -R "$T/ansible-first-playbook/kit/solutions/05/." ~/byte-layers/ansible/web/ && rm -rf "$T"
```

`git clone --depth 1` télécharge le dépôt sans son historique dans un dossier temporaire (`mktemp -d`) ; `cp -R …/.`
copie le contenu du dossier de solution, fichiers cachés compris.

Installez la collection Docker et lancez le playbook :

```bash
cd ~/byte-layers/ansible/web && ansible-galaxy collection install community.docker && ansible-playbook site.yml
```

`curl -s http://127.0.0.1:28081` affiche « Mon premier serveur Ansible ». Revenez au lab, étape 01.

## Lab 3

Pour [Protéger un secret avec Ansible Vault](https://byte-layers.com/fr/labs/ansible-vault), sans le lab 2. Recréez le
conteneur, puis copiez la solution du lab 2 :

```bash
T=$(mktemp -d) && git clone -q --depth 1 https://github.com/byte-layers/courses-ansible-intro "$T" && rm -rf ~/byte-layers/ansible/web && mkdir -p ~/byte-layers/ansible/web && cp -R "$T/ansible-variables-templates/kit/solutions/04/." ~/byte-layers/ansible/web/ && rm -rf "$T"
```

Lancez le playbook :

```bash
cd ~/byte-layers/ansible/web && ansible-galaxy collection install community.docker && ansible-playbook site.yml
```

La page affiche « Mon beau site ». Revenez au lab, étape 01.

## Lab 4

Pour [Structurer un projet Ansible en rôles](https://byte-layers.com/fr/labs/ansible-roles), sans le lab 3. Recréez le
conteneur, puis copiez la solution du lab 3 :

```bash
T=$(mktemp -d) && git clone -q --depth 1 https://github.com/byte-layers/courses-ansible-intro "$T" && rm -rf ~/byte-layers/ansible/web && mkdir -p ~/byte-layers/ansible/web && cp -R "$T/ansible-vault/kit/solutions/03/." ~/byte-layers/ansible/web/ && rm -rf "$T"
```

Le mot de passe `admin_password` de `group_vars/web.yml` est chiffré avec la passphrase du lab 3. Écrivez-la dans
`.vault-pass`, lisible par vous seul :

```bash
cd ~/byte-layers/ansible/web && printf '%s\n' 'une-passphrase-de-lab' > .vault-pass && chmod 600 .vault-pass
```

Installez les collections et lancez le playbook :

```bash
cd ~/byte-layers/ansible/web && ansible-galaxy collection install -r requirements.yml && ansible-playbook site.yml --vault-password-file .vault-pass
```

`curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:28081` répond `401` : la page demande le compte `admin`,
mot de passe `S3cr3t-Pwd`. Revenez au lab, étape 01.

## Lab 5

Pour [Créer et configurer une machine EC2 avec Ansible](https://byte-layers.com/fr/labs/ansible-aws-ec2), sans le lab 4.
Le lab 5 n'a pas besoin du conteneur : il reprend seulement les rôles et les variables. Copiez la solution du lab 4 :

```bash
T=$(mktemp -d) && git clone -q --depth 1 https://github.com/byte-layers/courses-ansible-intro "$T" && rm -rf ~/byte-layers/ansible/web && mkdir -p ~/byte-layers/ansible/web && cp -R "$T/ansible-roles/kit/solutions/06/." ~/byte-layers/ansible/web/ && rm -rf "$T"
```

Écrivez la passphrase du lab 3 :

```bash
cd ~/byte-layers/ansible/web && printf '%s\n' 'une-passphrase-de-lab' > .vault-pass && chmod 600 .vault-pass
```

Le dossier contient les rôles `bootstrap_python` et `apache`, `group_vars/web.yml` et `requirements.yml`. Revenez au
lab, étape 01.
