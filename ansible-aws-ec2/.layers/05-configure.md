---
title: "05 - Configurer la machine en SSH"
description: "Écrire site.yml, qui applique les rôles bootstrap_python et apache au groupe web avec become, le lancer sur la machine EC2, tester la page protégée, puis le relancer sans rien changer."
---

La machine existe, Ansible la trouve et la joint. Il reste à lui appliquer les rôles, comme au conteneur, avec une différence : en SSH, on est `ec2-user`, pas `root`. Cette étape est un **objectif**, suivi d'une expérience.

## 05.1 - Écrire le playbook de configuration

<!-- goal: configure -->

Avec Docker, Ansible entrait dans le conteneur en `root`. Sur la machine EC2, il se connecte en `ec2-user`, qui ne peut pas installer de paquet. **`become: true`** fait passer les tâches en `root` par `sudo`, qu'Amazon Linux autorise sans mot de passe à `ec2-user`.

🚧 **À écrire** : créez `~/byte-layers/ansible/ec2/site.yml`, avec les deux plays du lab précédent.

```yaml
- name: Amorcer Python
  hosts: web
  gather_facts: false
  # TODO : become, pour exécuter les tâches en root
  roles:
    - bootstrap_python

- name: Configurer le serveur web
  hosts: web
  # TODO : become, ici aussi
  roles:
    - apache
```

📖 [become : changer d'utilisateur](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_privilege_escalation.html#using-become)

```hint
`become: true`, au niveau du play, sous `hosts:`, dans chacun des deux plays.
```

````solution
`site.yml` :

```yaml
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
```
````

```verify
F=~/byte-layers/ansible/ec2/site.yml
[ -f "$F" ] || { echo "Pas de site.yml dans ~/byte-layers/ansible/ec2."; exit 1; }
grep -q 'TODO' "$F" && { echo "site.yml : il reste un TODO."; exit 1; }
[ "$(grep -Ec '^ *become: *true' "$F")" -ge 2 ] || { echo "site.yml : chacun des deux plays doit avoir become: true."; exit 1; }
cd ~/byte-layers/ansible/ec2 && ansible-playbook site.yml --syntax-check >/dev/null 2>&1 || { echo "site.yml ne passe pas la vérification de syntaxe : ansible-playbook site.yml --syntax-check."; exit 1; }
echo "site.yml est écrit."
```

## 05.2 - Configurer la machine et tester la page

<!-- goal: run, connect, observe -->

Lancez le playbook, avec la passphrase du lab précédent : `group_vars/web.yml` contient toujours le mot de passe chiffré.

```exec
cd ~/byte-layers/ansible/ec2 && ansible-playbook site.yml --vault-password-file .vault-pass
```

Lisez la première tâche du second play : `include_vars` charge `RedHat.yml`. Puis `package` installe `httpd` par `dnf`. Le récap compte une poignée de `changed` et aucun échec.

Demandez la page, sans puis avec le compte. L'adresse de la machine est le nom de l'hôte dans l'inventaire ; `ansible-inventory` la donne :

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
> | `curl -u admin:S3cr3t-Pwd` | la page, avec le compte : le titre du projet |

Ouvrez aussi `http://<IP>` dans votre navigateur : il demande le compte, puis affiche la page.

<!-- capture: le navigateur sur http://<IP de la machine EC2>, la page du site après connexion avec le compte admin -->

```verify
cd ~/byte-layers/ansible/ec2 2>/dev/null || exit 1
IP=$(ansible-inventory --list 2>/dev/null | python3 -c 'import json,sys; print(json.load(sys.stdin)["web"]["hosts"][0])' 2>/dev/null)
[ -n "$IP" ] || { echo "Le groupe web est vide : la machine tourne-t-elle ? (étape 02)"; exit 1; }
code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 10 "http://$IP/" || true)
[ "$code" = "401" ] || { echo "http://$IP répond $code au lieu de 401 : relancez le playbook et lisez l'erreur."; exit 1; }
curl -s --max-time 10 -u admin:S3cr3t-Pwd "http://$IP/" | grep -q '<h1>' || { echo "La page ne s'affiche pas avec le compte admin."; exit 1; }
echo "La machine EC2 sert la page protégée."
```

## 05.3 - Relancer la configuration sans rien changer

<!-- goal: run, observe -->

🧪 Prédisez le récap, puis relancez :

```exec
cd ~/byte-layers/ansible/ec2 && ansible-playbook site.yml --vault-password-file .vault-pass
```

`changed=0`. Le rôle écrit pour un conteneur Debian configure une machine Amazon Linux dans le cloud, et reste idempotent : seuls l'inventaire, la connexion et un fichier de variables par famille ont changé.
