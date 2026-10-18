---
title: "Le piège : pas de Python"
description: "Constater l'échec, puis amorcer Python avec le module raw"
---

## Constater le problème

La cible tourne et l'inventaire est prêt. Tentez le même `ping` qu'au chapitre précédent :

```exec
label: ansible ping (doit échouer)
---
ansible -i atelier/apache/inventory.ini web -m ping
```

Cette fois, la commande **échoue**. Le texte exact varie selon votre version d'Ansible ; la ligne
qui compte est `module_stderr`, qui contient `python3: not found` :

```text
layers-web1 | FAILED! => {
    ...
    "module_stderr": "/bin/sh: 1: /usr/bin/python3: not found\n",
    "msg": "The module interpreter '/usr/bin/python3' was not found.",
    "rc": 127
}
```

Le symptôme s'explique par ce que vous avez vu au premier chapitre : Ansible **envoie** le module
`ping` dans la cible et l'y **exécute en Python**. Or l'image `debian:12` est minimale et
ne contient pas Python. Il faut donc l'installer **avant** de pouvoir utiliser les modules
habituels.

```acknowledge
J'ai constaté l'échec du ping : la cible n'a pas Python
```

## Amorcer Python avec le module raw

Pour sortir de ce cercle (il faudrait Python pour installer Python), Ansible fournit le module
**`raw`** : il envoie une commande shell brute à la cible, **sans** passer par Python. C'est
l'outil d'amorçage (*bootstrap*) par excellence, et on ne l'utilise que pour ça.

Créez le fichier `atelier/apache/bootstrap.yml` avec ce contenu. C'est votre premier
**playbook** : un play, qui vise le groupe `web`, et deux tâches.

```yaml
- name: Bootstrap Python sur des cibles minimales
  hosts: web
  gather_facts: false          # pas de collecte d'infos tant que Python n'est pas là
  tasks:
    - name: Python est-il présent ?
      ansible.builtin.raw: command -v python3
      register: pycheck        # garde le résultat de la tâche dans la variable pycheck
      changed_when: false      # une vérification ne change rien sur la cible
      failed_when: false       # un code retour non nul est une réponse, pas une erreur

    - name: Installer Python (apt) si absent
      ansible.builtin.raw: apt-get update -y && apt-get install -y python3
      when: pycheck.rc != 0    # seulement si la commande précédente a échoué
```

Chaque mot-clé a un rôle précis :

| Mot-clé | Rôle |
|---|---|
| `- name: …` (premier niveau) | le nom du **play**, affiché à l'exécution ; un playbook est une liste de plays |
| `hosts: web` | le play s'applique aux hôtes du groupe `web` de l'inventaire |
| `gather_facts: false` | désactive la collecte automatique d'informations sur la cible, qui exige Python |
| `tasks:` | la liste des tâches du play ; chacune a son propre `name:`, affiché dans la sortie |
| `ansible.builtin.raw` | exécute une commande shell telle quelle, sans Python |
| `register: pycheck` | enregistre le résultat de la tâche (dont son code retour `rc`) |
| `changed_when` / `failed_when` | décident quand la tâche compte comme « modifié » ou « en échec » |
| `when: pycheck.rc != 0` | condition : la tâche ne s'exécute que si Python est absent |

> 📖 [Module `raw`](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/raw_module.html) ·
> [Introduction aux playbooks](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_intro.html)

Lancez le playbook avec `ansible-playbook`. L'installation de Python par `apt` prend une à deux
minutes la première fois :

```exec
label: Lancer bootstrap.yml
---
ansible-playbook -i atelier/apache/inventory.ini atelier/apache/bootstrap.yml
```

Le récapitulatif final doit montrer `changed=1` : Python vient d'être installé.

```text
PLAY RECAP *********************************************************************
layers-web1                : ok=2    changed=1    unreachable=0    failed=0    skipped=0    ...
```

Relancez maintenant le `ping` : il répond `pong`.

```exec
label: ansible ping (doit réussir)
---
ansible -i atelier/apache/inventory.ini web -m ping
```

```verify
if ! docker exec layers-web1 python3 --version >/dev/null 2>&1; then
  echo "python3 est absent de layers-web1 : lancez bootstrap.yml"
  exit 1
fi
if ! ansible -i atelier/apache/inventory.ini web -m ping >/dev/null 2>&1; then
  echo "python3 est là, mais le ping échoue : relisez l'erreur du bloc ansible ping"
  exit 1
fi
echo "Python est installé dans layers-web1 et le ping répond"
```

```hint
Une erreur de syntaxe YAML signale presque toujours une indentation incorrecte : le tiret de
chaque tâche est à quatre espaces de la marge, et ses options à six. N'utilisez jamais de
tabulation.
```

```hint
Si `apt-get update` échoue, le conteneur n'a pas accès à Internet : vérifiez votre connexion et
relancez le playbook.
```
