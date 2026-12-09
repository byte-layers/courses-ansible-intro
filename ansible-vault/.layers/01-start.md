---
title: "01 - Retrouver le serveur web et en faire un dépôt Git"
description: "Vérifier le serveur du lab précédent, puis faire du dossier un dépôt Git, pour voir ce qui serait versionné."
---

Cette étape est un **support** : elle remet le serveur du lab précédent en route, et fait du dossier un dépôt Git. Un dépôt permet de vérifier, plus loin, que la passphrase du coffre n'y entre jamais.

## 01.1 - Vérifier le serveur web

Démarrez le conteneur au cas où il serait arrêté, puis relancez le playbook :

```exec
docker start layers-web1
```

Si Docker répond `No such container`, ou s'il manque `group_vars/web.yml` ou `templates/` dans `~/byte-layers/ansible/web`, suivez la section « Lab 3 » de la [page de rattrapage](https://github.com/byte-layers/courses-ansible-intro/blob/main/stacks/ansible-essentials/RATTRAPAGE.md), puis revenez ici.

```exec
cd ~/byte-layers/ansible/web && ansible-playbook site.yml
```

```verify
[ "$(docker container inspect -f '{{.State.Running}}' layers-web1 2>/dev/null)" = "true" ] || { echo "Le conteneur layers-web1 ne tourne pas : docker start layers-web1, ou suivez le rattrapage."; exit 1; }
for f in group_vars/web.yml templates/site.conf.j2 templates/index.html.j2 site.yml; do [ -f ~/byte-layers/ansible/web/$f ] || { echo "Il manque ~/byte-layers/ansible/web/$f : suivez le rattrapage du lab 3."; exit 1; }; done
curl -s --max-time 5 http://127.0.0.1:28081/ | grep -q '<h1>' || { echo "Apache ne répond pas sur 127.0.0.1:28081 : relancez ansible-playbook site.yml."; exit 1; }
echo "Le serveur web est en place."
```

## 01.2 - Faire du dossier un dépôt Git

Un projet Ansible vit dans un dépôt Git, comme du code. Initialisez-en un dans le dossier :

```exec
cd ~/byte-layers/ansible/web && git init -q && git status --short
```

`git status --short` liste les fichiers que Git verrait : `ansible.cfg`, `bootstrap.yml`, `group_vars/`, `inventory.ini`, `site.yml`, `templates/`, et `uninstall.yml` si vous l'avez gardé. Rien n'est commité : le dépôt sert à voir ce qui **serait** versionné.

```verify
git -C ~/byte-layers/ansible/web rev-parse --is-inside-work-tree >/dev/null 2>&1 || { echo "~/byte-layers/ansible/web n'est pas un dépôt Git : lancez git init dans ce dossier."; exit 1; }
echo "Le dossier est un dépôt Git."
```
