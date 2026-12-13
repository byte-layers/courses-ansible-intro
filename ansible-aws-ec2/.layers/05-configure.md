---
title: "05 - Configurer la machine en SSH"
description: "Lancer site.yml, qui applique les rôles bootstrap_python et apache au groupe web avec become, tester la page protégée de la machine EC2, voir ce que become change, puis changer le titre du site par une variable de ligne de commande."
---

La machine existe, Ansible la trouve et la joint. Il reste à lui appliquer les rôles, comme au conteneur, avec une différence : en SSH, on est `ec2-user`, pas `root`.

## 05.1 - Créer le playbook de configuration

Avec Docker, Ansible entrait dans le conteneur en `root`. Sur la machine EC2, il se connecte en `ec2-user`, qui ne peut pas installer de paquet. **`become: true`** fait passer les tâches en `root` par `sudo`, qu'Amazon Linux autorise sans mot de passe à `ec2-user`. Ce sont les deux plays du lab précédent, avec `become` :

```exec
cd ~/byte-layers/ansible/ec2 && cat > site.yml <<'EOF'
- name: Amorcer Python
  hosts: web
  gather_facts: false
  become: true
  roles:
    - bootstrap_python

- name: Configurer le serveur web
  hosts: web
  become: true
  roles:
    - apache
EOF
```

📖 [become : changer d'utilisateur](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_privilege_escalation.html#using-become)

```verify
cd ~/byte-layers/ansible/ec2 2>/dev/null || exit 1
[ -f site.yml ] || { echo "Pas de site.yml : lancez la commande qui l'écrit."; exit 1; }
ansible-playbook site.yml --syntax-check >/dev/null 2>&1 || { echo "site.yml ne passe pas la vérification de syntaxe : ansible-playbook site.yml --syntax-check"; exit 1; }
echo "site.yml est en place."
```

## 05.2 - Configurer la machine et tester la page

<!-- goal: run, connect, observe, deploy -->

Lancez le playbook, avec la passphrase du lab précédent : `group_vars/web.yml` contient toujours le mot de passe chiffré.

```exec
cd ~/byte-layers/ansible/ec2 && ansible-playbook site.yml --vault-password-file .vault-pass
```

Lisez la première tâche du second play : `include_vars` charge `RedHat.yml`. Puis `package` installe `httpd` et `pip` par `dnf`, et `pip` installe `passlib`. Amazon Linux a déjà Python : le rôle `bootstrap_python` n'a rien à faire. Le récap compte sept `changed` et aucun échec.

Demandez la page, sans puis avec le compte `admin` du lab précédent, dont `group_vars/web.yml` garde le mot de passe d'exemple chiffré, `S3cr3t-Pwd`. L'adresse de la machine est le nom de l'hôte dans l'inventaire ; `ansible-inventory` la donne :

```exec
cd ~/byte-layers/ansible/ec2 && IP=$(ansible-inventory --list | python3 -c 'import json,sys; print(json.load(sys.stdin)["web"]["hosts"][0])') && curl -s -o /dev/null -w '%{http_code}\n' http://$IP && curl -u admin:S3cr3t-Pwd http://$IP
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `ansible-inventory --list` | l'inventaire en JSON : groupes, hôtes, variables |
> | `python3 -c '…["web"]["hosts"][0]'` | lit le premier hôte du groupe `web`, son IP |
> | `IP=$(…)` | garde cette IP dans la variable `IP` |
> | `curl -s -o /dev/null -w '%{http_code}\n'` | affiche le seul code HTTP : `401` sans compte |
> | `curl -u admin:S3cr3t-Pwd` | la page, avec le compte |

La page dit qui la sert, et sous quel système :

```text
401
<meta charset="utf-8">
<h1>Mon site</h1>
<p>Servi par 15.237.xx.xx, sous Amazon 2023.</p>
```

Ouvrez aussi `http://<IP>` dans votre navigateur : il demande le compte, puis affiche la page.

![La page du site servie par la machine EC2 après connexion avec le compte admin : « Mon site », servi par son IP, sous Amazon 2023](assets/page-ec2.png)

```verify
cd ~/byte-layers/ansible/ec2 2>/dev/null || exit 1
IP=$(ansible-inventory --list 2>/dev/null | python3 -c 'import json,sys; print(json.load(sys.stdin)["web"]["hosts"][0])' 2>/dev/null)
[ -n "$IP" ] || { echo "Le groupe web est vide : la machine tourne-t-elle ? (étape 02)"; exit 1; }
code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 10 "http://$IP/" || true)
[ "$code" = "401" ] || { echo "http://$IP répond $code au lieu de 401 : relancez le playbook et lisez l'erreur."; exit 1; }
curl -s --max-time 10 -u admin:S3cr3t-Pwd "http://$IP/" | grep -q '<h1>' || { echo "La page ne s'affiche pas avec le compte admin."; exit 1; }
echo "La machine EC2 sert la page protégée."
```

## 05.3 - Voir ce que fait become

<!-- goal: run, observe -->

🧪 La commande `ansible` lance un seul module, sans playbook ; `-b` y joue le rôle de `become`. Demandez à `dnf`, par le module `package`, d'installer `tree`, une petite commande qui affiche un dossier en arbre, d'abord **sans** `-b` :

```exec
cd ~/byte-layers/ansible/ec2 && ansible web -m ansible.builtin.package -a 'name=tree state=present'
```

Relancez la même commande avec `-b`, qui fait passer le module par `sudo`, puis une seconde fois :

```exec
cd ~/byte-layers/ansible/ec2 && ansible web -b -m ansible.builtin.package -a 'name=tree state=present' && ansible web -b -m ansible.builtin.package -a 'name=tree state=present'
```

```quiz
title: "Qu'avez-vous observé ?"
tracksProgress: true
showNotice: false
questions:
  - prompt: "Pourquoi le lancement sans -b échoue-t-il ?"
    answers:
      - "ec2-user ne peut pas se connecter en SSH sans -b"
      - "Le module tourne en ec2-user, qui n'a pas le droit d'écrire dans la base de dnf : installer demande root"
      - "Le paquet tree n'existe pas sur Amazon Linux"
    correct: 2
    explanation: "La connexion marche (ec2-user), c'est dnf qui refuse : attempt to write a readonly database. Avec -b, Ansible passe par sudo : CHANGED, puis SUCCESS au second lancement, tree étant déjà là."
```

## 05.4 - Changer le titre sans toucher aux fichiers

<!-- goal: run, observe -->

🧪 Une variable passée avec `-e` sur la ligne de commande l'emporte sur toutes les autres. Prédisez combien de tâches changent si vous ne modifiez que le titre du site, puis lancez :

```exec
cd ~/byte-layers/ansible/ec2 && ansible-playbook site.yml --vault-password-file .vault-pass -e site_title=Depuis-le-cloud
```

```quiz
title: "Qu'avez-vous observé ?"
tracksProgress: true
showNotice: false
questions:
  - prompt: "Quelle tâche est la seule à changer ?"
    answers:
      - "Installer les paquets"
      - "Toutes, puisque la variable a changé"
      - "Générer la page d'accueil : le titre n'est utilisé que dans index.html.j2"
    correct: 3
    explanation: "Chaque tâche compare l'état voulu à l'état réel : seul le fichier qui contient le titre diffère. Le site Apache ne change pas, donc le handler ne se déclenche pas."
```

Relancez sans `-e` : la page reprend le titre par défaut du rôle, « Mon site », et le récap compte de nouveau un `changed`.

```exec
cd ~/byte-layers/ansible/ec2 && ansible-playbook site.yml --vault-password-file .vault-pass
```

Le rôle écrit pour un conteneur Debian configure une machine Amazon Linux dans le cloud, et reste idempotent : seuls l'inventaire, la connexion et un fichier de variables par famille ont changé.
