---
title: "04 - Réduire le playbook aux rôles"
description: "Réécrire site.yml en deux plays qui appellent les rôles, le lancer pour retrouver le même serveur, puis voir quelle valeur l'emporte entre defaults, group_vars et -e."
---

Le playbook ne dit plus comment faire, seulement quels rôles appliquer à quels hôtes. Cette étape est un **objectif**, suivi de deux expériences sur la priorité des variables.

## 04.1 - Écrire le playbook des rôles

<!-- goal: configure, run -->

Deux plays, comme avant : le premier amorce Python **sans** collecter les facts, impossible sans Python ; le second, qui les collecte, applique le rôle du serveur web.

🚧 **À compléter** : remplacez le contenu de `~/byte-layers/ansible/web/site.yml` par ce playbook, et remplacez chaque `____`.

```yaml
- name: Amorcer Python
  hosts: web
  gather_facts: ____ # comme dans bootstrap.yml : pas de facts sans Python
  roles:
    - "____" # le rôle d'amorçage

- name: Configurer le serveur web
  hosts: web
  roles:
    - "____" # le rôle du serveur web
```

`roles:` liste les rôles à appliquer, dans l'ordre. `bootstrap.yml` ne sert plus : vous pouvez le supprimer.

📖 [Utiliser des rôles dans un play](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_reuse_roles.html#using-roles-at-the-play-level)

```hint
`gather_facts: false`, puis `- "bootstrap_python"` et `- "apache"`.
```

````solution
`site.yml` :

```yaml
- name: Amorcer Python
  hosts: web
  gather_facts: false
  roles:
    - "bootstrap_python"

- name: Configurer le serveur web
  hosts: web
  roles:
    - "apache"
```
````

Lancez-le, avec la passphrase, comme au lab précédent :

```exec
cd ~/byte-layers/ansible/web && ansible-playbook site.yml --vault-password-file .vault-pass
```

Chaque tâche est maintenant préfixée par son rôle, `TASK [apache : Générer le site Apache]`. Le récap ne compte aucun `changed` : le serveur est déjà dans l'état que décrivent les rôles, puisque ce sont les mêmes tâches, rangées autrement.

```verify
cd ~/byte-layers/ansible/web 2>/dev/null || exit 1
grep -q '____' site.yml && { echo "site.yml : il reste une valeur ____ à remplir."; exit 1; }
grep -Eq '^ *- *"?bootstrap_python"?' site.yml || { echo "site.yml : le premier play doit appliquer le rôle bootstrap_python."; exit 1; }
grep -Eq '^ *- *"?apache"?' site.yml || { echo "site.yml : le second play doit appliquer le rôle apache."; exit 1; }
ansible-playbook site.yml --syntax-check >/dev/null 2>&1 || { echo "site.yml ne passe pas la vérification de syntaxe : ansible-playbook site.yml --syntax-check."; exit 1; }
code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 5 http://127.0.0.1:28081/ || true)
[ "$code" = "401" ] || { echo "La page répond $code au lieu de 401 : relancez le playbook avec la passphrase."; exit 1; }
echo "Le playbook applique les deux rôles, et le serveur est inchangé."
```

## 04.2 - Laisser la valeur par défaut du rôle s'appliquer

<!-- goal: run, observe -->

🧪 `group_vars/web.yml` donne `site_title: "Mon beau site"`, qui l'emporte sur `"Mon site"` de `defaults/main.yml`. Supprimez la ligne `site_title` de `group_vars/web.yml`, puis relancez :

```exec
cd ~/byte-layers/ansible/web && ansible-playbook site.yml --vault-password-file .vault-pass
```

Demandez la page, avec le compte du lab précédent :

```exec
curl -u admin:S3cr3t-Pwd http://127.0.0.1:28081
```

La page dit « Mon site » : sans valeur dans le projet, c'est celle du rôle qui joue.

```verify
curl -s --max-time 5 -u admin:S3cr3t-Pwd http://127.0.0.1:28081/ | grep -q '<h1>Mon site</h1>' || { echo "La page ne dit pas « Mon site » : supprimez site_title de group_vars/web.yml, puis relancez le playbook."; exit 1; }
echo "La valeur par défaut du rôle s'applique."
```

## 04.3 - Surcharger la valeur en ligne de commande

<!-- goal: run, observe -->

🧪 `-e` passe avant toutes les autres sources :

```exec
cd ~/byte-layers/ansible/web && ansible-playbook site.yml --vault-password-file .vault-pass -e 'site_title="Titre surchargé"'
```

Demandez de nouveau la page, pour lire le titre qui a gagné :

```exec
curl -u admin:S3cr3t-Pwd http://127.0.0.1:28081
```

La page dit « Titre surchargé ». Dans l'ordre, du plus faible au plus fort, pour les sources vues ici : `defaults/` du rôle, `group_vars/`, `vars/` du rôle, `-e`.

```verify
curl -s --max-time 5 -u admin:S3cr3t-Pwd http://127.0.0.1:28081/ | grep -q '<h1>Titre surchargé</h1>' || { echo "La page ne dit pas « Titre surchargé » : relancez le playbook avec -e 'site_title=\"Titre surchargé\"'."; exit 1; }
echo "-e l'emporte sur les valeurs du rôle et du groupe."
```

📖 [La priorité des variables](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_variables.html#understanding-variable-precedence)
