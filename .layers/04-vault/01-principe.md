---
title: "Le principe d'Ansible Vault"
description: "Chiffré dans git, déchiffré à l'exécution ; les commandes ansible-vault"
---

## Chiffré dans git, déchiffré à l'exécution

**Ansible Vault** chiffre des données, une variable ou un fichier entier, avec une
**passphrase** (le « mot de passe du vault »). Le résultat chiffré peut être commité sans risque.
Au moment de l'exécution, Ansible le déchiffre en mémoire, à condition qu'on lui fournisse la
passphrase. Le schéma ci-dessous suit le trajet d'un secret :

```text
  secret en clair            blob chiffré                       valeur en mémoire
  "S3cr3t-Pwd"   ──────►   $ANSIBLE_VAULT;1.1;AES256   ──────►   pendant l'exécution
                 ansible-vault   (commitable dans git)   ansible-playbook
                 + passphrase                            --ask-vault-pass
                                                         ou --vault-password-file
```

La règle à retenir tient en une phrase : ce qui est dans git est **chiffré** ; la
**passphrase**, elle, n'est **jamais** commitée. Elle est saisie à la main, rangée dans un
fichier ignoré par git, ou fournie par une variable masquée de la CI.

> 📖 [Ansible Vault](https://docs.ansible.com/ansible/latest/vault_guide/index.html)

## Chiffrer une valeur ou un fichier

Ansible Vault s'utilise de deux façons. Pour **une seule variable**, `encrypt_string` produit un
bloc à coller dans un fichier de variables :

```bash
# Exemple, à ne pas lancer : la section suivante le fait pour de vrai
ansible-vault encrypt_string 'S3cr3t-DB-Pwd' --name 'db_password'
```

Le résultat est une variable YAML dont la valeur est chiffrée :

```yaml
db_password: !vault |
          $ANSIBLE_VAULT;1.1;AES256
          66386439653236336462626566653063336164663966303231363934653561363964363833313662
          ...
```

Le tag **`!vault`** indique à Ansible que la valeur est chiffrée. On l'utilise ensuite
exactement comme une autre variable, `{{ db_password }}`, et Ansible la déchiffre au moment
voulu.

Pour un **fichier entier** qui ne contient que des secrets, la commande `ansible-vault` propose
un jeu de sous-commandes :

| Commande | Effet |
|---|---|
| `ansible-vault create secrets.yml` | crée le fichier, l'ouvre dans votre éditeur, l'enregistre chiffré |
| `ansible-vault edit secrets.yml` | le rouvre en clair dans l'éditeur, le réenregistre chiffré |
| `ansible-vault view secrets.yml` | l'affiche en clair, sans rien modifier |
| `ansible-vault encrypt fichier.yml` | chiffre un fichier déjà écrit |
| `ansible-vault decrypt secrets.yml` | le remet **en clair** sur le disque : à éviter |
| `ansible-vault rekey secrets.yml` | change la passphrase |

Une convention répandue range les secrets d'un groupe dans un fichier dédié,
`group_vars/web/vault.yml`, chiffré en entier, et les autres variables à côté, dans
`group_vars/web/vars.yml`. On voit ainsi du chiffré **uniquement** là où il y en a besoin. Ce
cours garde un seul fichier `group_vars/web.yml`, avec une variable chiffrée au milieu des
autres, pour rester court.

> 📖 [La commande `ansible-vault`](https://docs.ansible.com/ansible/latest/cli/ansible-vault.html) ·
> [Chiffrer du contenu](https://docs.ansible.com/ansible/latest/vault_guide/vault_encrypting_content.html)

## La collection community.general

L'étape suivante protège la page web avec le module `community.general.htpasswd`. Comme le
plugin de connexion Docker, ce module vient d'une collection : **`community.general`**. Le bloc
ci-dessous l'installe seulement si elle manque.

```exec
label: Installer community.general si besoin
---
# Déjà présente ? Alors on ne fait rien.
if ansible-galaxy collection list community.general 2>/dev/null | grep -q '^community.general '; then
  echo "community.general est déjà installée :"
  ansible-galaxy collection list community.general 2>/dev/null | grep '^community.general ' | head -1
  exit 0
fi

# Sinon, téléchargement depuis Ansible Galaxy (il faut du réseau)
ansible-galaxy collection install community.general || { echo "Installation impossible : vérifiez votre connexion"; exit 0; }
```

```verify
if ansible-galaxy collection list community.general 2>/dev/null | grep -q '^community.general '; then
  echo "trouvée : $(ansible-galaxy collection list community.general 2>/dev/null | grep '^community.general ' | head -1)"
else
  echo "la collection community.general n'est pas installée : lancez le bloc ci-dessus"
  exit 1
fi
```

## Testez-vous

```quiz
title: Ansible Vault — entraînement
tracksProgress: false
showNotice: false
questions:
  - prompt: Qu'est-ce qui peut être commité dans git sans risque ?
    answers:
      - "Le contenu chiffré par ansible-vault"
      - "La passphrase du vault, si le dépôt est privé"
      - "Les deux, si le dépôt est privé"
    correct: 1
    explanation: |
      Le contenu chiffré est fait pour être versionné. La passphrase ne l'est jamais : un dépôt
      privé finit toujours par être cloné, partagé ou fuité.
  - prompt: Quelle commande remet un fichier chiffré en clair sur le disque, et est donc à éviter ?
    answers:
      - "ansible-vault view"
      - "ansible-vault decrypt"
      - "ansible-vault edit"
    correct: 2
    explanation: |
      `view` affiche sans écrire ; `edit` réenregistre chiffré. `decrypt` laisse le secret en
      clair dans le fichier, prêt à être commité par erreur.
```
