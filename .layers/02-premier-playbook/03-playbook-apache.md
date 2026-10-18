---
title: "Le playbook Apache"
description: "Un paquet, un fichier, un service : décrire l'état voulu"
---

## Trois modules pour un serveur web

Python est en place : tous les modules d'Ansible sont désormais disponibles. Pour faire de
`layers-web1` un serveur web, il faut trois choses, et chacune correspond à un module :

| Besoin | Module | L'état que vous décrivez |
|---|---|---|
| le paquet `apache2` installé | `ansible.builtin.apt` | `state: present` |
| une page d'accueil en place | `ansible.builtin.copy` | un fichier `dest`, avec un contenu et des droits |
| le service Apache qui tourne | `ansible.builtin.service` | `state: started`, `enabled: true` |

Remarquez la forme des tâches : on n'écrit jamais « lance `apt-get install` », on écrit « le
paquet doit être **présent** ». Chaque module compare cet état voulu à l'état réel, et n'agit
**que si** ce n'est pas déjà le cas. Vous le constaterez à l'étape suivante.

Voici par exemple la tâche qui dépose la page d'accueil, avec le module `copy` :

```yaml
- name: Page d'accueil
  ansible.builtin.copy:
    content: "<h1>Configuré par Ansible</h1>\n"   # le contenu du fichier, écrit tel quel
    dest: /var/www/html/index.html                # où le déposer sur la cible
    mode: "0644"                                  # ses droits
```

> 📖 [`apt`](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/apt_module.html) ·
> [`copy`](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/copy_module.html) ·
> [`service`](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/service_module.html)

## Écrire site.yml

Rassemblez maintenant tout dans un seul playbook, `atelier/apache/site.yml`, dans l'ordre
logique d'exécution : s'assurer que Python est là, **installer** Apache, déposer la **page**,
puis **démarrer** le service. La première tâche reprend l'amorçage de l'étape précédente en une
seule ligne, pour que ce playbook fonctionne aussi sur un conteneur neuf.

Cette ligne porte `changed_when: false` : sur un conteneur neuf, elle installerait Python sans
le signaler comme un changement. C'est un raccourci assumé pour garder le playbook court ; la
version propre, en deux tâches, est celle de `bootstrap.yml`, et vous en ferez un rôle à la fin
du chapitre.

Créez le fichier et complétez les `# TODO` à l'aide du tableau et des liens de documentation
ci-dessus :

🚧 **À compléter** — `atelier/apache/site.yml`

```yaml
- name: Configurer le serveur web
  hosts: web
  gather_facts: false
  tasks:
    - name: Bootstrap Python
      ansible.builtin.raw: command -v python3 || (apt-get update -y && apt-get install -y python3)
      changed_when: false

    - name: Installer Apache
      ansible.builtin.apt:
        name: apache2
        state:                 # TODO : l'état « le paquet est installé »
        update_cache: true     # équivalent d'un apt-get update avant l'installation

    - name: Page d'accueil
      ansible.builtin.copy:
        content: "<h1>Configuré par Ansible</h1>\n"
        dest:                  # TODO : la page servie par défaut par Apache sous Debian
        mode: "0644"

    - name: Démarrer et activer Apache
      ansible.builtin.service:
        name: apache2
        state:                 # TODO : l'état « le service tourne »
        enabled:               # TODO : démarrer aussi au boot de la machine
```

Lancez-le :

```exec
label: Lancer site.yml
---
ansible-playbook -i atelier/apache/inventory.ini atelier/apache/site.yml
```

Au premier passage, trois tâches sont marquées `changed` : Apache, la page et le service.
La tâche d'amorçage reste `ok`, puisque Python est déjà là.

```text
PLAY RECAP *********************************************************************
layers-web1                : ok=4    changed=3    unreachable=0    failed=0    skipped=0    ...
```

Une remarque sur `enabled: true` : dans un conteneur qui ne fait que `sleep infinity`, il n'y a
pas de « démarrage de la machine », donc cette option n'a pas d'effet visible ici. On la garde
parce qu'elle est indispensable sur un vrai serveur.

Le conteneur publie son port 80 sur `127.0.0.1:28081` : interrogez la page depuis votre poste.

```exec
label: Interroger la page
---
curl -s http://127.0.0.1:28081
```

Vous devez obtenir `<h1>Configuré par Ansible</h1>`. Un conteneur nu est devenu un serveur web
configuré, sans une seule commande d'installation tapée à la main.

```verify
if ! docker exec layers-web1 dpkg -s apache2 >/dev/null 2>&1; then
  echo "apache2 n'est pas installé dans layers-web1 : vérifiez la tâche « Installer Apache »"
  exit 1
fi
body=$(curl -s --max-time 3 http://127.0.0.1:28081/ || true)
case "$body" in
  *"Configuré par Ansible"*) echo "la page répond sur 127.0.0.1:28081 avec le bon contenu" ;;
  "") echo "aucune réponse sur 127.0.0.1:28081 : Apache est-il démarré ? (tâche « Démarrer et activer Apache »)"; exit 1 ;;
  *) echo "une page répond, mais pas la vôtre : vérifiez le dest de la tâche « Page d'accueil »"; exit 1 ;;
esac
```

```hint
Les valeurs d'état se trouvent dans le tableau en haut de cette étape : `present` pour un
paquet, `started` pour un service. `enabled` attend un booléen.
```

```hint
Sous Debian, Apache sert par défaut le fichier `/var/www/html/index.html`. Si `curl` affiche
une longue page « Apache2 Debian Default Page », votre fichier n'est pas à cet endroit.
```

````solution
Le fichier `atelier/apache/site.yml` complet :

```yaml
- name: Configurer le serveur web
  hosts: web
  gather_facts: false
  tasks:
    - name: Bootstrap Python
      ansible.builtin.raw: command -v python3 || (apt-get update -y && apt-get install -y python3)
      changed_when: false

    - name: Installer Apache
      ansible.builtin.apt:
        name: apache2
        state: present
        update_cache: true

    - name: Page d'accueil
      ansible.builtin.copy:
        content: "<h1>Configuré par Ansible</h1>\n"
        dest: /var/www/html/index.html
        mode: "0644"

    - name: Démarrer et activer Apache
      ansible.builtin.service:
        name: apache2
        state: started
        enabled: true
```
````

## Et become, dans tout ça ?

Sur un vrai serveur, vous vous connectez avec un utilisateur ordinaire, et installer un paquet
demande les droits root. On ajoute alors `become: true` au play : c'est l'équivalent de `sudo`
pour Ansible. Pourtant, notre playbook n'en a pas. Voici pourquoi.

> **⚠️ Piège — `sudo: not found`**
>
> **Symptôme** : avec `become: true` dans le play, la toute première tâche échoue avec
> `/bin/sh: 1: sudo: not found`.
>
> **Cause** : la connexion Docker entre dans le conteneur en **root** (`docker exec` le fait par
> défaut), et l'image `debian:12` ne contient pas `sudo`. Demander une élévation de privilèges
> n'a ici aucun sens, et la méthode par défaut (`sudo`) n'existe pas.
>
> **Correctif** : ne pas mettre `become: true` pour cette cible. Sur un serveur joint en SSH avec
> un utilisateur ordinaire, en revanche, gardez-le.

Ce cas illustre bien que le plugin de connexion ne change pas que le transport : il change aussi
**qui** exécute les tâches sur la cible.

> 📖 [Élévation de privilèges (`become`)](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_privilege_escalation.html)

```acknowledge
J'ai compris pourquoi ce playbook se passe de become
```
