---
title: "Un changement sans casse"
description: "Déployer une configuration Apache, revenir en arrière si elle est invalide, tracer chaque tentative"
---

## Le scénario

Un serveur Apache tourne, et vous changez sa configuration. Si la nouvelle est invalide, le
playbook doit **remettre l'ancienne** tout seul, pour que le site ne tombe pas ; et dans tous les
cas, il doit **noter la tentative** dans un journal. Chaque section a ainsi un rôle précis :

| Section | Son rôle ici |
|---|---|
| `block` | sauvegarder la configuration actuelle, déployer la nouvelle, la faire tester par Apache, recharger |
| `rescue` | remettre la sauvegarde, et dire quelle tâche a échoué |
| `always` | ajouter une ligne au journal `/var/log/deploiements.log` : succès, retour arrière ou échec |

## Préparer la cible

Ce chapitre a son propre conteneur, `layers-web6`, dont le port 80 est publié sur `127.0.0.1:28086`.
Le bloc ci-dessous le démarre, puis crée le dossier `atelier/erreurs/` avec trois fichiers prêts à
l'emploi : l'inventaire ; `socle.yml`, qui installe Python et Apache ; et le template du vhost,
`templates/site.conf.j2`, avec une directive facultative, `directive_extra`, qui servira à
provoquer une panne.

```exec
label: Préparer layers-web6 et atelier/erreurs
---
# Le conteneur cible, s'il n'existe pas déjà
if ! docker container inspect layers-web6 >/dev/null 2>&1; then
  docker run -d --name layers-web6 -p 127.0.0.1:28086:80 debian:12 sleep infinity >/dev/null \
    && echo "layers-web6 démarré" || { docker rm -f layers-web6 >/dev/null 2>&1; echo "Échec du démarrage : lisez l'erreur ci-dessus"; exit 1; }
else
  docker start layers-web6 >/dev/null && echo "layers-web6 existait déjà : il est démarré"
fi

mkdir -p atelier/erreurs/templates
printf '[web]\nlayers-web6 ansible_connection=community.docker.docker\n' > atelier/erreurs/inventory.ini

cat > atelier/erreurs/socle.yml <<'EOF'
- name: Socle du chapitre 6 — Python, Apache, une page
  hosts: web
  gather_facts: false
  tasks:
    - name: Python (amorçage)
      ansible.builtin.raw: command -v python3 || (apt-get update -y && apt-get install -y python3)
      changed_when: false

    - name: Apache installé
      ansible.builtin.apt: { name: apache2, state: present, update_cache: true }

    - name: Page d'accueil
      ansible.builtin.copy: { content: "<h1>Chapitre 6</h1>\n", dest: /var/www/html/index.html, mode: "0644" }

    - name: Apache démarré
      ansible.builtin.service: { name: apache2, state: started }
EOF

cat > atelier/erreurs/templates/site.conf.j2 <<'EOF'
# Généré par Ansible — ne pas éditer à la main
<VirtualHost *:80>
    ServerAdmin {{ admin_email }}
    DocumentRoot /var/www/html
{% if directive_extra is defined %}
    {{ directive_extra }}
{% endif %}
</VirtualHost>
EOF
ls atelier/erreurs atelier/erreurs/templates
```

Installez le socle (une à deux minutes, le temps d'installer Python et Apache) :

```exec
label: Installer le socle
---
ansible-playbook -i atelier/erreurs/inventory.ini atelier/erreurs/socle.yml
```

Vérifiez qu'Apache répond sur le port publié :

```verify
if [ "$(curl -s --max-time 3 http://127.0.0.1:28086/)" = "<h1>Chapitre 6</h1>" ]; then
  echo "Apache répond sur 127.0.0.1:28086"
else
  echo "pas de réponse sur 127.0.0.1:28086 : lancez les deux blocs ci-dessus"; exit 1
fi
```

## Écrire le playbook

Dans l'explorateur de VS Code, faites un clic droit sur le dossier `atelier/erreurs`, puis
**Nouveau fichier**, et nommez-le `deploy.yml`. Collez-y le modèle ci-dessous, puis remplacez chaque
`TODO` : les noms des trois sections, la variable qui nomme la tâche en échec (entre les accolades
`{{ }}`, qui restent), et la valeur par défaut du résultat, qui est le mot `échec`.

🚧 **À compléter** — `atelier/erreurs/deploy.yml`

```yaml
- name: Déployer une configuration Apache, sans casse
  hosts: web
  gather_facts: false
  vars:
    admin_email: ops@example.com
    vhost: /etc/apache2/sites-available/000-default.conf
  tasks:
    - name: Changement de configuration, avec retour arrière
      TODO:                          # la section du travail lui-même
        - name: Sauvegarder la configuration actuelle
          ansible.builtin.copy:
            src: "{{ vhost }}"
            dest: /root/vhost.bak
            remote_src: true         # copier d'un endroit à l'autre SUR la cible
            mode: "0644"

        - name: Déployer la nouvelle configuration
          ansible.builtin.template:
            src: templates/site.conf.j2
            dest: "{{ vhost }}"
            mode: "0644"

        - name: Faire tester la configuration par Apache
          ansible.builtin.command: apache2ctl configtest
          changed_when: false

        - name: Recharger Apache
          ansible.builtin.service: { name: apache2, state: reloaded }

        - name: Retenir le succès
          ansible.builtin.set_fact:
            resultat: succès

      TODO:                          # la section du plan B
        - name: Remettre l'ancienne configuration
          ansible.builtin.copy:
            src: /root/vhost.bak
            dest: "{{ vhost }}"
            remote_src: true
            mode: "0644"

        - name: Dire ce qui a échoué
          ansible.builtin.debug:
            msg: "Retour arrière : la tâche « {{ TODO }} » a échoué"   # le nom de la tâche en échec

        - name: Retenir le retour arrière
          ansible.builtin.set_fact:
            resultat: retour arrière

      TODO:                          # la section exécutée dans tous les cas
        - name: Tracer la tentative
          ansible.builtin.lineinfile:
            path: /var/log/deploiements.log
            line: "{{ now(utc=true, fmt='%Y-%m-%dT%H:%M:%SZ') }} {{ admin_email }} {{ resultat | default('TODO') }}"
            create: true
            mode: "0644"
```

Deux choix méritent une explication. `apache2ctl configtest` fait vérifier la configuration par
Apache lui-même, **avant** de la recharger : une configuration invalide n'est jamais appliquée. Et le
résultat n'est noté « succès » qu'à la **dernière** tâche du `block` : si quoi que ce soit échoue
avant, `resultat` reste indéfini, et la valeur par défaut du journal doit donc dire l'inverse.

Le playbook utilise aussi quelques outils que vous n'avez pas encore croisés :

| Élément | Son rôle |
|---|---|
| `ansible.builtin.set_fact` | crée une variable pendant l'exécution, ici `resultat` |
| `ansible.builtin.lineinfile` avec `create: true` | ajoute la ligne au fichier si elle n'y est pas, et crée le fichier s'il manque |
| `now(utc=true, fmt=…)` | donne la date et l'heure courantes, au format choisi |
| `\| default('…')` | fournit une valeur quand la variable est indéfinie |
| `{% if directive_extra is defined %}`, dans le template | n'écrit la ligne que si la variable a été passée |

> 📖 [set_fact](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/set_fact_module.html), [lineinfile](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/lineinfile_module.html)

Vérifiez que le fichier est complet et que sa syntaxe est valide :

```verify
f=atelier/erreurs/deploy.yml
if [ ! -f "$f" ]; then echo "absent : $f"; exit 1; fi
if grep -q 'TODO' "$f"; then echo "il reste des TODO dans $f"; exit 1; fi
for motif in 'block:' 'rescue:' 'always:' 'ansible_failed_task.name'; do
  grep -qF -- "$motif" "$f" || { echo "« $motif » manque dans $f"; exit 1; }
done
grep -qF "default('échec')" "$f" || { echo "la valeur par défaut doit s'écrire default('échec'), avec des apostrophes : la ligne est déjà entre guillemets"; exit 1; }
if ! ansible-playbook -i atelier/erreurs/inventory.ini "$f" --syntax-check >/dev/null 2>&1; then
  echo "$f ne passe pas la vérification de syntaxe : rescue: et always: sont-ils au même niveau que block: ?"; exit 1
fi
echo "deploy.yml complet et syntaxiquement correct"
```

Si vous bloquez, voici un indice, puis la solution complète :

```hint
Les trois sections s'appellent `block`, `rescue` et `always`. La variable est
`ansible_failed_task.name`. Et la valeur par défaut est celle qui reste si le `block` n'est pas
allé au bout : `échec`.
```

````solution
Le fichier `atelier/erreurs/deploy.yml` complet :

```yaml
- name: Déployer une configuration Apache, sans casse
  hosts: web
  gather_facts: false
  vars:
    admin_email: ops@example.com
    vhost: /etc/apache2/sites-available/000-default.conf
  tasks:
    - name: Changement de configuration, avec retour arrière
      block:
        - name: Sauvegarder la configuration actuelle
          ansible.builtin.copy:
            src: "{{ vhost }}"
            dest: /root/vhost.bak
            remote_src: true         # copier d'un endroit à l'autre SUR la cible
            mode: "0644"

        - name: Déployer la nouvelle configuration
          ansible.builtin.template:
            src: templates/site.conf.j2
            dest: "{{ vhost }}"
            mode: "0644"

        - name: Faire tester la configuration par Apache
          ansible.builtin.command: apache2ctl configtest
          changed_when: false

        - name: Recharger Apache
          ansible.builtin.service: { name: apache2, state: reloaded }

        - name: Retenir le succès
          ansible.builtin.set_fact:
            resultat: succès

      rescue:
        - name: Remettre l'ancienne configuration
          ansible.builtin.copy:
            src: /root/vhost.bak
            dest: "{{ vhost }}"
            remote_src: true
            mode: "0644"

        - name: Dire ce qui a échoué
          ansible.builtin.debug:
            msg: "Retour arrière : la tâche « {{ ansible_failed_task.name }} » a échoué"

        - name: Retenir le retour arrière
          ansible.builtin.set_fact:
            resultat: retour arrière

      always:
        - name: Tracer la tentative
          ansible.builtin.lineinfile:
            path: /var/log/deploiements.log
            line: "{{ now(utc=true, fmt='%Y-%m-%dT%H:%M:%SZ') }} {{ admin_email }} {{ resultat | default('échec') }}"
            create: true
            mode: "0644"
```
````

## Premier essai : un déploiement normal

Lancez le playbook avec une nouvelle adresse d'administrateur :

```exec
label: Déploiement normal
---
ansible-playbook -i atelier/erreurs/inventory.ini atelier/erreurs/deploy.yml -e admin_email=web@example.com
```

Toutes les tâches du `block` passent, le `rescue` n'est pas exécuté, et le journal reçoit une ligne
« succès ». Vérifiez la configuration et le journal :

```verify
c=$(docker exec layers-web6 grep ServerAdmin /etc/apache2/sites-available/000-default.conf 2>/dev/null)
case "$c" in *web@example.com*) ;; *) echo "la configuration ne contient pas web@example.com : lancez le déploiement normal"; exit 1 ;; esac
if docker exec layers-web6 tail -1 /var/log/deploiements.log 2>/dev/null | grep -q 'web@example.com succès'; then
  echo "configuration déployée, journal : $(docker exec layers-web6 tail -1 /var/log/deploiements.log)"
else
  echo "le journal ne contient pas de ligne « web@example.com succès »"; exit 1
fi
```

## Deuxième essai : une configuration invalide

Provoquez maintenant une panne : la variable `directive_extra` ajoute au vhost une directive
qu'Apache ne connaît pas.

```exec
label: Déploiement d'une configuration invalide
---
ansible-playbook -i atelier/erreurs/inventory.ini atelier/erreurs/deploy.yml -e admin_email=panne@example.com -e 'directive_extra="DirectiveInconnue on"'
```

Lisez la sortie dans l'ordre. Ansible affiche d'abord un `fatal:` en rouge : `apache2ctl configtest`
a échoué (`Invalid command 'DirectiveInconnue'`). Pas d'inquiétude : c'est le déclencheur du
`rescue`, qui remet la sauvegarde et affiche votre message. Puis le récapitulatif :

```text
layers-web6                : ok=6    changed=4    unreachable=0    failed=0    skipped=0    rescued=1    ignored=0
```

`failed=0` et `rescued=1` : l'échec a été traité. La configuration est l'ancienne (`web@example.com`),
et le site n'a jamais cessé de répondre. Vérifiez-le :

```verify
c=$(docker exec layers-web6 cat /etc/apache2/sites-available/000-default.conf 2>/dev/null)
if echo "$c" | grep -q DirectiveInconnue; then echo "la directive invalide est toujours dans la configuration : le rescue a-t-il bien remis la sauvegarde ?"; exit 1; fi
if [ "$(curl -s -o /dev/null -w '%{http_code}' --max-time 3 http://127.0.0.1:28086/)" != "200" ]; then echo "le site ne répond plus"; exit 1; fi
if ! docker exec layers-web6 tail -1 /var/log/deploiements.log 2>/dev/null | grep -q 'panne@example.com retour arrière'; then
  echo "le journal ne contient pas de ligne « panne@example.com retour arrière » : lancez le déploiement invalide"; exit 1
fi
echo "retour arrière réussi : ancienne configuration en place, site en ligne"
```

## Troisième essai : la même panne, sans filet

Pour mesurer ce que le `rescue` apporte, retirez-le, sur une copie du playbook. Commencez par la
copie :

```exec
label: Copier deploy.yml en sans-filet.yml
---
cp atelier/erreurs/deploy.yml atelier/erreurs/sans-filet.yml
```

Ouvrez ensuite `atelier/erreurs/sans-filet.yml` dans l'éditeur, et **supprimez** toute la section
`rescue:` : de la ligne `rescue:` incluse jusqu'à la ligne qui précède `always:`, soit ses trois
tâches. Enregistrez, puis lancez la même panne :

```exec
label: Panne sans rescue
---
ansible-playbook -i atelier/erreurs/inventory.ini atelier/erreurs/sans-filet.yml -e admin_email=panne2@example.com -e 'directive_extra="DirectiveInconnue on"'
```

Cette fois, le récapitulatif affiche `failed=1`, et le playbook s'est arrêté. La section `always` s'est
pourtant exécutée : le journal reçoit une ligne « échec », grâce à la valeur par défaut. Regardez maintenant la
configuration et le site :

```exec
label: État après la panne
---
docker exec layers-web6 grep -E 'ServerAdmin|DirectiveInconnue' /etc/apache2/sites-available/000-default.conf
echo "site : HTTP $(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:28086/)"
```

Le site répond toujours, puisqu'Apache n'a pas été rechargé. Mais la configuration invalide est
**restée en place** : c'est une bombe à retardement. Au prochain redémarrage d'Apache, ou de la
machine, le site tombera, peut-être des semaines plus tard, sans lien apparent avec ce déploiement.
Vérifiez ce constat :

```verify
f=atelier/erreurs/sans-filet.yml
if [ ! -f "$f" ]; then echo "absent : $f"; exit 1; fi
if grep -q 'rescue:' "$f"; then echo "$f contient encore la section rescue:"; exit 1; fi
if ! ansible-playbook -i atelier/erreurs/inventory.ini "$f" --syntax-check >/dev/null 2>&1; then
  echo "$f ne passe pas la vérification de syntaxe : avez-vous supprimé exactement la section rescue: ?"; exit 1
fi
if ! docker exec layers-web6 tail -1 /var/log/deploiements.log 2>/dev/null | grep -q 'panne2@example.com échec'; then
  echo "le journal ne contient pas de ligne « panne2@example.com échec » : lancez la panne sans rescue"; exit 1
fi
if ! docker exec layers-web6 grep -q DirectiveInconnue /etc/apache2/sites-available/000-default.conf; then
  echo "la directive invalide n'est pas dans la configuration : la panne sans rescue a-t-elle été lancée ?"; exit 1
fi
echo "panne sans rescue constatée : failed, et configuration invalide laissée en place"
```

## Réparer et nettoyer

Rejouez le déploiement normal : il remet une configuration valide.

```exec
label: Réparer
---
ansible-playbook -i atelier/erreurs/inventory.ini atelier/erreurs/deploy.yml -e admin_email=web@example.com && docker exec layers-web6 cat /var/log/deploiements.log
```

Le journal raconte toute l'histoire, une ligne par tentative : succès, retour arrière, échec, succès
(si vous avez relancé une commande, vous verrez des lignes en plus).
Supprimez ensuite le conteneur ; vos fichiers restent dans `atelier/erreurs/`.

```exec
label: Supprimer layers-web6
---
docker rm -f layers-web6
```

Vérifiez la suppression :

```verify
if docker container inspect layers-web6 >/dev/null 2>&1; then echo "layers-web6 existe encore : lancez le bloc ci-dessus"; exit 1; fi
echo "layers-web6 supprimé"
```

## Quiz du chapitre

Ce quiz valide le chapitre.

```quiz
title: Gérer les erreurs — validation
tracksProgress: true
submitMode: last-only
questions:
  - prompt: Pourquoi faire tester la configuration par apache2ctl configtest avant de recharger Apache ?
    answers:
      - "Pour qu'une configuration invalide ne soit jamais appliquée : l'échec arrive avant le rechargement"
      - "Pour accélérer le rechargement"
      - "Parce que le module service l'exige"
      - "Pour créer la sauvegarde"
    correct: 1
    explanation: |
      Le test échoue avant le rechargement : Apache continue de tourner sur l'ancienne
      configuration, et le rescue n'a plus qu'à remettre le fichier.
  - prompt: Le rescue a remis la sauvegarde. Que vaut failed dans le PLAY RECAP, et pourquoi ?
    answers:
      - "1, car une tâche a échoué"
      - "0, car un échec rattrapé par un rescue réussi est considéré comme traité ; la machine est comptée dans rescued"
      - "0, car Ansible ignore toujours les erreurs dans un block"
      - "Le PLAY RECAP n'apparaît pas"
    correct: 2
    explanation: |
      `rescued=1`, `failed=0`. Le `fatal:` affiché en rouge correspond à la tâche en échec, avant
      son traitement par le rescue.
  - prompt: Sans rescue, la panne laisse failed=1. Quelle est la conséquence la plus grave ?
    answers:
      - "Le site tombe immédiatement"
      - "La configuration invalide reste en place, et fera tomber le site au prochain redémarrage d'Apache"
      - "Le journal n'est pas écrit"
      - "Ansible supprime la configuration"
    correct: 2
    explanation: |
      Apache n'a pas été rechargé, donc le site répond encore : la panne est différée, et donc
      plus difficile à relier au déploiement fautif.
  - prompt: Pourquoi la valeur par défaut de resultat, dans always, est-elle « échec » et non « succès » ?
    answers:
      - "Par pessimisme"
      - "Parce que « succès » n'est enregistré qu'à la dernière tâche du block : si resultat est indéfini, le block n'est pas allé au bout"
      - "Parce que set_fact ne fonctionne pas dans always"
      - "C'est une convention d'Ansible"
    correct: 2
    explanation: |
      `always` s'exécute même après un échec non rattrapé. Une valeur par défaut « succès »
      écrirait un journal mensonger dans ce cas.
  - prompt: Quelles affirmations sont exactes ? (plusieurs réponses)
    answers:
      - "always s'exécute même si le block a échoué et qu'il n'y a pas de rescue"
      - "rescue s'exécute même si le block a réussi"
      - "Un rescue qui ne fait qu'afficher un message peut masquer une vraie panne"
      - "ignore_errors permet de revenir en arrière sur plusieurs tâches"
    correct: [1, 3]
    explanation: |
      `rescue` ne s'exécute que sur échec ; `ignore_errors` porte sur une seule tâche et ne
      répare rien. Un rescue doit réparer, ou échouer à son tour avec `ansible.builtin.fail`.
```
