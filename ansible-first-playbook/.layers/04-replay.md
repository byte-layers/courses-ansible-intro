---
title: "04 - Rejouer le playbook"
description: "Trois expériences : relancer sans rien changer, modifier la page à la main puis relancer, changer le texte dans le playbook ; lire à chaque fois ce que le récap compte."
---

Un playbook ne se lance pas une seule fois : on le rejoue à chaque changement, ou pour remettre une machine d'aplomb. Trois expériences montrent ce qu'Ansible fait alors. Lisez le récap avant de passer à la suivante.

## 04.1 - Relancer sans rien changer

<!-- goal: run, observe -->

🧪 La cible est déjà dans l'état voulu. Relancez le même playbook :

```exec
cd ~/byte-layers/ansible/web && ansible-playbook site.yml
```

Le récap affiche `changed=0`, aucune tâche n'a modifié la cible :

```text
PLAY RECAP *********************************************************************
layers-web1                : ok=5    changed=0    unreachable=0    failed=0    skipped=1
```

Chaque module a comparé l'état voulu à la cible, l'a trouvé conforme, et n'a rien fait. C'est l'**idempotence** : rejouer un playbook ne change rien si tout est déjà en place. On peut donc le relancer sans crainte, autant de fois qu'on veut.

## 04.2 - Modifier la page à la main, puis relancer

<!-- goal: run, observe -->

🧪 Quelqu'un modifie le serveur sans passer par Ansible : c'est une **dérive**. Écrasez la page depuis le conteneur :

```exec
docker exec layers-web1 sh -c 'echo "modifié à la main" > /var/www/html/index.html'
```

`docker exec` lance une commande dans le conteneur ; `sh -c '…'` lui fait interpréter la redirection `>` à l'intérieur du conteneur, pas sur votre poste. La page a changé :

```exec
curl http://127.0.0.1:28081
```

Relancez le playbook, sans rien y changer :

```exec
cd ~/byte-layers/ansible/web && ansible-playbook site.yml
```

Une seule tâche passe en `changed`, celle de la page : `copy` a vu un contenu différent et a remis le bon. `curl http://127.0.0.1:28081` affiche de nouveau `<h1>Configuré par Ansible</h1>`. Ansible a corrigé la dérive, mais **seulement sur ce que le playbook décrit** : un fichier ajouté à côté, un paquet installé à la main, il les ignore.

```verify
curl -s --max-time 5 http://127.0.0.1:28081/ | grep -q 'Configuré par Ansible' || { echo "La page ne dit pas « Configuré par Ansible » : relancez ansible-playbook site.yml."; exit 1; }
echo "La page dit de nouveau « Configuré par Ansible »."
```

## 04.3 - Changer le texte de la page dans le playbook

<!-- goal: run, observe -->

🧪 Cette fois, c'est l'état voulu qui change. Ouvrez `~/byte-layers/ansible/web/site.yml` dans votre éditeur et remplacez le texte de la tâche « Déposer la page d'accueil » :

```yaml
        content: "<meta charset=\"utf-8\">\n<h1>Mon premier serveur Ansible</h1>\n"
```

Avant de relancer, prédisez le récap : combien de tâches `changed` ? Puis lancez :

```exec
cd ~/byte-layers/ansible/web && ansible-playbook site.yml
```

`changed=1` : seule la page diffère, Apache n'est ni réinstallé ni redémarré. Vérifiez :

```exec
curl http://127.0.0.1:28081
```

⚖️ Ansible n'a pas de mémoire de ses passages : à chaque lancement, il relit la cible, tâche par tâche. Il ne garde aucune liste de ce qu'il a fait, aucun « state » comme Terraform. C'est ce qui rend l'étape suivante nécessaire.

```verify
curl -s --max-time 5 http://127.0.0.1:28081/ | grep -q 'Mon premier serveur Ansible' || { echo "La page ne dit pas « Mon premier serveur Ansible » : changez le texte dans site.yml, puis relancez ansible-playbook site.yml."; exit 1; }
echo "La page suit le playbook."
```
