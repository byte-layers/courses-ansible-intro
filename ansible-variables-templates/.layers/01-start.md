---
title: "01 - Retrouver le serveur web"
description: "Vérifier que le conteneur layers-web1 tourne et que le playbook du lab précédent est en place, ou le recréer par le rattrapage."
---

Ce lab repart du dossier `~/byte-layers/ansible/web` et du conteneur `layers-web1` du lab précédent. Cette étape est un **support** : elle vérifie qu'ils sont là.

## 01.1 - Vérifier la cible et le dossier

Démarrez le conteneur, au cas où il aurait été arrêté (un redémarrage de Docker les arrête) :

```exec
docker start layers-web1
```

Si Docker répond `No such container`, ou si le dossier `~/byte-layers/ansible/web` n'existe pas, suivez la section « Lab 2 » de la [page de rattrapage](https://github.com/byte-layers/courses-ansible-intro/blob/main/stacks/ansible-essentials/RATTRAPAGE.md), puis revenez ici.

Relancez le playbook du lab précédent, pour partir d'un serveur à jour :

```exec
cd ~/byte-layers/ansible/web && ansible-playbook site.yml
```

```verify
[ "$(docker container inspect -f '{{.State.Running}}' layers-web1 2>/dev/null)" = "true" ] || { echo "Le conteneur layers-web1 ne tourne pas : docker start layers-web1, ou suivez le rattrapage."; exit 1; }
for f in inventory.ini ansible.cfg bootstrap.yml site.yml; do [ -f ~/byte-layers/ansible/web/$f ] || { echo "Il manque ~/byte-layers/ansible/web/$f : suivez le rattrapage du lab 2."; exit 1; }; done
curl -s --max-time 5 http://127.0.0.1:28081/ | grep -q '<h1>' || { echo "Apache ne répond pas sur 127.0.0.1:28081 : relancez ansible-playbook site.yml."; exit 1; }
echo "Le serveur web du lab précédent est en place."
```
