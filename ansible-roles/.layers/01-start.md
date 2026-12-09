---
title: "01 - Retrouver le projet"
description: "Vérifier le conteneur, la passphrase et le playbook protégé du lab précédent."
---

Cette étape est un **support** : elle vérifie que le projet du lab précédent tourne, passphrase comprise.

## 01.1 - Relancer le playbook protégé

Démarrez le conteneur, au cas où il serait arrêté :

```exec
docker start layers-web1
```

S'il n'existe plus, ou si `~/byte-layers/ansible/web` n'a pas de `.vault-pass` ni de `requirements.yml`, suivez la section « Lab 4 » de la [page de rattrapage](https://github.com/byte-layers/courses-ansible-intro/blob/main/stacks/ansible-essentials/RATTRAPAGE.md), puis revenez ici.

Relancez le playbook du lab précédent, avec la passphrase :

```exec
cd ~/byte-layers/ansible/web && ansible-playbook site.yml --vault-password-file .vault-pass
```

```verify
[ "$(docker container inspect -f '{{.State.Running}}' layers-web1 2>/dev/null)" = "true" ] || { echo "Le conteneur layers-web1 ne tourne pas : docker start layers-web1, ou suivez le rattrapage."; exit 1; }
for f in .vault-pass requirements.yml site.yml group_vars/web.yml templates/site.conf.j2 templates/index.html.j2; do [ -e ~/byte-layers/ansible/web/$f ] || { echo "Il manque ~/byte-layers/ansible/web/$f : suivez le rattrapage du lab 4."; exit 1; }; done
code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 5 http://127.0.0.1:28081/ || true)
[ "$code" = "401" ] || { echo "La page répond $code au lieu de 401 : relancez le playbook avec --vault-password-file .vault-pass."; exit 1; }
echo "Le projet protégé du lab précédent est en place."
```
