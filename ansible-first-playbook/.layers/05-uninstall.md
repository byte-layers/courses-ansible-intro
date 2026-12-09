---
title: "05 - Défaire avec un playbook inverse"
description: "Écrire uninstall.yml, qui décrit l'état inverse (service arrêté, paquet absent, page supprimée), le lancer, puis remettre le serveur pour la suite."
---

Sans mémoire de ce qu'il a fait, Ansible n'a pas de commande « tout défaire ». Pour retirer le serveur web, on écrit un second playbook qui décrit **l'état inverse**. Cette étape est un **objectif**.

## 05.1 - Créer le playbook inverse

<!-- goal: run -->

Les mêmes modules servent, avec l'état opposé : `stopped` pour le service, `absent` pour le paquet et le fichier.

```exec
cd ~/byte-layers/ansible/web && cat > uninstall.yml <<'EOF'
- name: Retirer le serveur web
  hosts: web
  tasks:
    - name: Arrêter Apache
      ansible.builtin.service:
        name: apache2
        state: stopped

    - name: Désinstaller Apache
      ansible.builtin.apt:
        name: apache2
        state: absent
        purge: true

    - name: Retirer la page d'accueil
      ansible.builtin.file:
        path: /var/www/html/index.html
        state: absent
EOF
```

`purge: true` supprime aussi les fichiers de configuration du paquet. Le module `file` gère fichiers et dossiers ; avec `state: absent`, il les supprime.

📖 [Le module file](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/file_module.html)

## 05.2 - Lancer le playbook inverse

<!-- goal: run, observe -->

```exec
cd ~/byte-layers/ansible/web && ansible-playbook uninstall.yml
```

Trois tâches `changed`. La page ne répond plus :

```exec
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:28081
```

`-o /dev/null` jette la page, `-w '%{http_code}\n'` n'affiche que le code de retour HTTP : `000`, plus rien n'écoute.

🧪 Relancez `ansible-playbook uninstall.yml` : `changed=0`. Le playbook inverse est idempotent, lui aussi.

```verify
code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 5 http://127.0.0.1:28081/ || true)
[ "$code" = "000" ] || { echo "Le port 28081 répond encore (code $code) : lancez ansible-playbook uninstall.yml."; exit 1; }
docker exec layers-web1 sh -c 'dpkg -s apache2 >/dev/null 2>&1' && { echo "apache2 est encore installé dans layers-web1 : lancez ansible-playbook uninstall.yml."; exit 1; }
echo "Le serveur web est retiré."
```

## 05.3 - Remettre le serveur pour le lab suivant

<!-- goal: run -->

Le lab [Paramétrer un playbook Ansible](https://byte-layers.com/fr/labs/ansible-variables-templates) repart d'un serveur web en place. Relancez `site.yml` : il réinstalle tout ce qu'il décrit.

```exec
cd ~/byte-layers/ansible/web && ansible-playbook site.yml
```

```verify
curl -s --max-time 5 http://127.0.0.1:28081/ | grep -q '<h1>' || { echo "La page ne répond pas : relancez ansible-playbook site.yml."; exit 1; }
echo "Le serveur web est de nouveau en place."
```

## Récap

- **Ansible** tourne sur votre poste, le poste de contrôle ; rien ne s'installe sur la cible, sauf Python, dont ses modules ont besoin.
- L'**inventaire** liste les hôtes en groupes ; `ansible_connection` choisit comment les joindre : `community.docker.docker` pour un conteneur, SSH par défaut.
- `ansible web -m ping` lance une tâche **ad-hoc** ; `ansible-playbook` lance un **playbook**, une liste de plays faits de tâches.
- Le module `raw` envoie une commande brute : il **amorce Python** sur une image minimale.
- Chaque tâche décrit un **état voulu** (`present`, `started`, un contenu) ; rejouer ne change que ce qui diffère : `changed=0` quand tout est en place, c'est l'**idempotence**.
- Ansible corrige une **dérive** sur ce que le playbook décrit, sans la signaler.
- Pas de « tout défaire » : on écrit un **playbook inverse** (`stopped`, `absent`).

Le conteneur `layers-web1` et le dossier `~/byte-layers/ansible/web` restent pour les labs suivants. Pour tout retirer plus tard : `docker rm -f layers-web1` et `rm -rf ~/byte-layers/ansible/web`.
