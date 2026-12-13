---
title: "01 - Préparer le poste pour AWS"
description: "Installer boto3 dans le Python d'Ansible et la collection amazon.aws, vérifier l'accès AWS, créer le dossier du projet à partir des rôles du lab précédent, et générer une clé SSH."
---

Ansible parle à AWS par son API, depuis votre poste. Cette étape installe ce qu'il faut, vérifie l'accès, et prépare le projet.

## 01.1 - Installer boto3 et la collection amazon.aws

<!-- goal: install -->

**boto3** est le SDK d'AWS pour Python : la bibliothèque qui appelle l'API d'AWS (créer une machine, lister des images, ouvrir un pare-feu). Il s'appuie sur **botocore**, qui signe les requêtes avec vos identifiants. Les modules de la collection `amazon.aws` sont écrits en Python et importent boto3 ; ils tournent **sur votre poste**, puisque leur cible est l'API d'AWS et pas une machine. boto3 doit donc être installé dans le Python qui fait tourner Ansible. `ansible --version` dit lequel, à la ligne `python version`. Selon la façon dont vous avez installé Ansible :

| Installation | Commande |
|---|---|
| pipx (lab 1) | `pipx inject ansible boto3 botocore` |
| Homebrew | `$(brew --prefix ansible)/libexec/bin/pip install boto3 botocore` |
| un environnement virtuel Python | `pip install boto3 botocore`, environnement activé |

Avec pipx, `inject` ajoute des bibliothèques dans l'environnement isolé d'un programme déjà installé :

```exec
pipx inject ansible boto3 botocore
```

Installez ensuite la collection qui contient les modules et l'inventaire AWS :

```exec
ansible-galaxy collection install 'amazon.aws>=11.2.0'
```

La version 11.2 est la première à exposer les étiquettes d'une machine sous le nom `ec2_tags`, dont l'inventaire de l'étape 03 se sert. Si votre Ansible embarque déjà une version plus ancienne, comme le paquet Homebrew, celle que vous installez ici, dans `~/.ansible/collections`, passe devant.

📖 [boto3](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html) · [La collection amazon.aws : prérequis](https://docs.ansible.com/ansible/latest/collections/amazon/aws/docsite/guide_aws.html) · [pipx inject](https://pipx.pypa.io/stable/docs/#pipx-inject)

## 01.2 - Vérifier l'accès AWS

<!-- goal: install, run -->

Comme Terraform et la commande `aws`, boto3 lit vos identifiants dans `~/.aws/credentials`, profil `default`, ou dans les variables `AWS_ACCESS_KEY_ID` et `AWS_SECRET_ACCESS_KEY`. Le module `aws_caller_info` demande à AWS qui vous êtes, sans rien créer :

```exec
ansible localhost -m amazon.aws.aws_caller_info
```

`localhost` est votre poste : Ansible le connaît sans inventaire, et y exécute le module directement. La réponse donne votre compte et votre utilisateur :

```text
localhost | SUCCESS => {
    "account": "123456789012",
    "arn": "arn:aws:iam::123456789012:user/votre-nom",
    "changed": false,
    ...
}
```

`Failed to import the required Python library (botocore or boto3)` : boto3 n'est pas dans le Python d'Ansible, revoyez 01.1. `Unable to locate credentials` ou `InvalidClientTokenId` : la clé d'accès manque ou a été supprimée ; créez-en une dans la console IAM et rangez-la dans `~/.aws/credentials`.

📖 [Le module aws_caller_info](https://docs.ansible.com/ansible/latest/collections/amazon/aws/aws_caller_info_module.html)

```verify
ansible localhost -m amazon.aws.aws_caller_info 2>/dev/null | grep -q '"account"' || { echo "Ansible ne joint pas AWS : lancez ansible localhost -m amazon.aws.aws_caller_info et lisez l'erreur (boto3, identifiants)."; exit 1; }
echo "Ansible joint AWS avec vos identifiants."
```

🧪 Un profil, dans `~/.aws/credentials`, est un jeu d'identifiants nommé ; la variable `AWS_PROFILE` choisit lequel utiliser. Prédisez ce que répond la même commande avec un profil qui n'existe pas, puis lancez-la :

```exec
AWS_PROFILE=inexistant ansible localhost -m amazon.aws.aws_caller_info
```

```quiz
title: "Qu'avez-vous observé ?"
tracksProgress: true
showNotice: false
questions:
  - prompt: "Qui a refusé la commande avec AWS_PROFILE=inexistant ?"
    answers:
      - "boto3, sur votre poste, avant tout appel à AWS : le profil n'est pas dans ~/.aws/credentials"
      - "AWS, qui ne connaît pas l'utilisateur inexistant"
      - "Ansible, qui ne connaît pas l'hôte localhost"
    correct: 1
    explanation: "Le message parle du profil (could not be found) : boto3 cherche les identifiants avant d'appeler l'API, et s'arrête là. Une clé supprimée chez AWS donnerait au contraire une réponse d'AWS, InvalidClientTokenId."
```

## 01.3 - Créer le projet à partir des rôles du lab précédent

Le projet reprend les rôles, les variables chiffrées et la passphrase du lab précédent. S'il n'y a pas de dossier `~/byte-layers/ansible/web/roles`, suivez la section « Lab 5 » de la [page de rattrapage](https://github.com/byte-layers/courses-ansible-intro/blob/main/stacks/ansible-essentials/RATTRAPAGE.md), puis revenez ici.

```exec
mkdir -p ~/byte-layers/ansible/ec2 && cd ~/byte-layers/ansible/ec2 && cp -R ../web/roles ../web/group_vars ../web/.vault-pass ../web/requirements.yml .
```

`cp -R` copie les dossiers avec leur contenu. Les rôles de Galaxy copiés ne servent pas ici, mais ne gênent pas.

Le réglage d'Ansible pour ce projet change : l'inventaire sera un fichier `aws_ec2.yml`, la connexion se fait en SSH avec l'utilisateur `ec2-user` et la clé du lab.

```exec
cd ~/byte-layers/ansible/ec2 && cat > ansible.cfg <<'EOF'
[defaults]
inventory = aws_ec2.yml
interpreter_python = auto_silent
roles_path = roles
remote_user = ec2-user
private_key_file = ~/.ssh/byte-layers-ansible

[ssh_connection]
ssh_args = -o StrictHostKeyChecking=accept-new
EOF
```

> 🔍 **Comprendre la commande** : `cat > ansible.cfg <<'EOF'` écrit dans `ansible.cfg`, en l'écrasant, les lignes qui suivent jusqu'à `EOF` ; vous pouvez aussi créer le fichier dans votre éditeur.

| Réglage | Rôle |
|---|---|
| `remote_user = ec2-user` | l'utilisateur SSH ; c'est celui des images Amazon Linux |
| `private_key_file` | la clé privée à présenter, générée à la section suivante |
| `StrictHostKeyChecking=accept-new` | accepte l'empreinte d'une machine **jamais vue** et l'enregistre, mais refuse une empreinte qui aurait changé : une machine neuve ne bloque pas le premier passage |

```verify
D=~/byte-layers/ansible/ec2
for f in ansible.cfg .vault-pass group_vars/web.yml roles/apache/tasks/main.yml roles/bootstrap_python/tasks/main.yml; do [ -e "$D/$f" ] || { echo "Il manque $D/$f."; exit 1; }; done
grep -q '^remote_user = ec2-user' "$D/ansible.cfg" || { echo "ansible.cfg : il manque remote_user = ec2-user."; exit 1; }
echo "Le projet ec2 est prêt."
```

## 01.4 - Générer la clé SSH du lab

Ansible enverra à AWS la partie **publique** d'une clé SSH ; la partie privée reste sur votre poste et sert à se connecter. Générez une clé dédiée au lab :

```exec
mkdir -p ~/.ssh && chmod 700 ~/.ssh && ssh-keygen -t ed25519 -f ~/.ssh/byte-layers-ansible -N "" -C byte-layers-ansible
```

`mkdir -p ~/.ssh` crée le dossier des clés s'il n'existe pas encore, et `chmod 700` le réserve à vous seul, comme SSH l'attend. `-t ed25519` choisit l'algorithme, `-f` le fichier (la clé publique est le même nom, suivi de `.pub`), `-N ""` une clé sans phrase de passe, `-C` un commentaire qui la repère. Si le fichier existe déjà, `ssh-keygen` demande s'il doit l'écraser : répondez `n` et gardez-le.

```verify
[ -f ~/.ssh/byte-layers-ansible ] && [ -f ~/.ssh/byte-layers-ansible.pub ] || { echo "La clé ~/.ssh/byte-layers-ansible (et .pub) n'existe pas : lancez ssh-keygen."; exit 1; }
echo "La clé SSH du lab existe."
```
