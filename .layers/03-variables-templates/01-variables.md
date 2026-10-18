---
title: "Les variables"
description: "Préparer la cible, ranger les valeurs dans group_vars, les afficher, les surcharger"
---

## Préparer la cible

Ce chapitre repart du dossier `atelier/apache/` du chapitre précédent : il y faut l'inventaire
`inventory.ini` et le rôle `roles/bootstrap_python/`. Le conteneur `layers-web1`, lui, a été
supprimé à la fin du chapitre 2 : recréez-le. Le bloc est le même qu'au chapitre précédent, il ne
recrée rien si le conteneur existe déjà.

```exec
label: Démarrer le conteneur layers-web1
---
# Télécharger l'image une seule fois, avec un message clair hors ligne
if ! docker image inspect debian:12 >/dev/null 2>&1; then
  echo "Téléchargement de debian:12 (première fois seulement)…"
  docker pull -q debian:12 || { echo "Téléchargement impossible : vérifiez votre connexion"; exit 0; }
fi

# Ne pas recréer le conteneur s'il existe déjà
if docker container inspect layers-web1 >/dev/null 2>&1; then
  docker start layers-web1 >/dev/null
  echo "layers-web1 existait déjà : il est démarré"
elif docker run -d --name layers-web1 -p 127.0.0.1:28081:80 debian:12 sleep infinity >/dev/null; then
  echo "layers-web1 démarré, port 80 publié sur 127.0.0.1:28081"
else
  # Docker a pu laisser un conteneur créé mais jamais démarré : on le retire
  docker rm -f layers-web1 >/dev/null 2>&1
  echo "Échec du démarrage : lisez l'erreur de Docker ci-dessus"
fi
```

Le conteneur est neuf : il n'a pas Python. Amorcez-le avec le rôle `bootstrap_python` que vous
avez écrit à la fin du chapitre précédent, par le playbook `site-roles.yml` :

```exec
label: Amorcer Python avec le rôle
---
ansible-playbook -i atelier/apache/inventory.ini atelier/apache/site-roles.yml
```

La vérification contrôle les fichiers repris du chapitre précédent et la présence de Python
dans le conteneur.

```verify
for f in atelier/apache/inventory.ini atelier/apache/site-roles.yml atelier/apache/roles/bootstrap_python/tasks/main.yml; do
  if [ ! -f "$f" ]; then echo "absent : $f (il vient du chapitre précédent ; voir la solution)"; exit 1; fi
done
if [ "$(docker container inspect -f '{{.State.Running}}' layers-web1 2>/dev/null)" != "true" ]; then
  echo "le conteneur layers-web1 ne tourne pas : lancez le premier bloc"
  exit 1
fi
if ! docker exec layers-web1 python3 --version >/dev/null 2>&1; then
  echo "python3 est absent de layers-web1 : lancez site-roles.yml"
  exit 1
fi
echo "fichiers du chapitre précédent présents, layers-web1 prêt avec Python"
```

````solution
Si vous n'avez pas suivi le chapitre précédent, ce script recrée les trois fichiers dont ce
chapitre a besoin, depuis la racine du dépôt :

```bash
mkdir -p atelier/apache/roles/bootstrap_python/tasks
printf '[web]\nlayers-web1 ansible_connection=community.docker.docker\n' > atelier/apache/inventory.ini
cat > atelier/apache/roles/bootstrap_python/tasks/main.yml <<'EOF'
- name: Python est-il présent ?
  ansible.builtin.raw: command -v python3
  register: pycheck
  changed_when: false
  failed_when: false

- name: Installer Python (apt) si absent
  ansible.builtin.raw: apt-get update -y && apt-get install -y python3
  when: pycheck.rc != 0
EOF
cat > atelier/apache/site-roles.yml <<'EOF'
- name: Amorcer Python avec le rôle
  hosts: web
  gather_facts: false
  roles:
    - bootstrap_python
EOF
```
````

## Où ranger des variables ?

Une variable se définit à plusieurs endroits. Voici les plus courants, du moins prioritaire au
plus prioritaire :

| Où | Pour quoi |
|---|---|
| `group_vars/<groupe>.yml` | les valeurs communes à un **groupe** de l'inventaire, par exemple `web` |
| `host_vars/<hôte>.yml` | les valeurs propres à **un seul hôte** |
| `vars:` dans le play | des valeurs locales au play |
| `-e` (ou `--extra-vars`) | en ligne de commande, pour un passage ; c'est la priorité **la plus haute** |

Les dossiers `group_vars/` et `host_vars/` se placent **à côté de l'inventaire** (ou du
playbook) : Ansible les lit tout seul, sans qu'on les déclare nulle part.

> 📖 [Variables](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_variables.html) ·
> [group_vars et host_vars](https://docs.ansible.com/ansible/latest/inventory_guide/intro_inventory.html#organizing-host-and-group-variables)

## Un fichier group_vars

Créez le dossier `atelier/apache/group_vars/`, puis, dedans, le fichier `web.yml`. Son nom n'est
pas libre : il doit être celui du groupe de l'inventaire, `web`, pour que ses variables
s'appliquent aux hôtes de ce groupe.

```yaml
site_title: "Mon site"
admin_email: "ops@example.com"
```

```verify
f=atelier/apache/group_vars/web.yml
if [ ! -f "$f" ]; then echo "absent : $f (le nom du fichier doit être celui du groupe : web)"; exit 1; fi
for cle in site_title admin_email; do
  if ! grep -q "^$cle:" "$f"; then echo "la variable $cle manque dans $f"; exit 1; fi
done
echo "group_vars/web.yml définit site_title et admin_email"
```

## Afficher une variable avec debug

Pour voir une variable, Ansible fournit le module **`ansible.builtin.debug`**, qui affiche un
message. Dans un message, une variable s'écrit entre doubles accolades : `{{ site_title }}`.
C'est la syntaxe **Jinja2**, le moteur de gabarits d'Ansible, que vous retrouverez dans les
templates.

Créez le playbook `atelier/apache/vars-demo.yml` :

```yaml
- name: Afficher des variables
  hosts: web
  gather_facts: false
  tasks:
    - name: Afficher le titre et l'adresse de contact
      ansible.builtin.debug:
        msg: "Titre = {{ site_title }}, contact = {{ admin_email }}"
```

Lancez-le :

```exec
label: Lancer vars-demo.yml
---
ansible-playbook -i atelier/apache/inventory.ini atelier/apache/vars-demo.yml
```

La sortie affiche les valeurs lues dans `group_vars/web.yml` :

```text
TASK [Afficher le titre et l'adresse de contact] *******************************
ok: [layers-web1] => {
    "msg": "Titre = Mon site, contact = ops@example.com"
}
```

Changez la valeur de `site_title` dans `group_vars/web.yml`, relancez : le message suit. Le
« quoi » (les valeurs) est désormais séparé du « comment » (les tâches). **Remettez ensuite
`"Mon site"`** : la suite du cours s'appuie sur cette valeur dans ses exemples.

```verify
out=$(ansible-playbook -i atelier/apache/inventory.ini atelier/apache/vars-demo.yml 2>&1)
if [ $? -ne 0 ]; then
  echo "vars-demo.yml échoue :"
  echo "$out" | grep -E 'ERROR|fatal|undefined' | head -3
  exit 1
fi
if echo "$out" | grep -q 'Titre = '; then
  echo "vars-demo.yml affiche : $(echo "$out" | grep -o '"Titre = [^"]*"')"
else
  echo "vars-demo.yml tourne, mais n'affiche pas « Titre = … » : vérifiez le msg de la tâche debug"
  exit 1
fi
```

```hint
`'site_title' is undefined` signifie qu'Ansible ne trouve pas `group_vars/web.yml` : il doit être
dans `atelier/apache/group_vars/`, à côté de `inventory.ini`, et s'appeler exactement `web.yml`.
```

## Surcharger en ligne de commande

L'option `-e` passe une variable pour un seul lancement, avec la priorité la plus haute. Elle
l'emporte donc sur `group_vars` :

```exec
label: Surcharger site_title avec -e
---
ansible-playbook -i atelier/apache/inventory.ini atelier/apache/vars-demo.yml -e 'site_title="Titre en ligne de commande"'
```

Le message affiche `Titre = Titre en ligne de commande`, et `group_vars/web.yml` n'a pas changé.

> **⚠️ Piège — la valeur coupée à l'espace**
>
> **Symptôme** : avec `-e site_title="Titre en ligne de commande"`, le message n'affiche que
> `Titre = Titre`.
>
> **Cause** : le shell retire les guillemets **avant** de passer l'argument à Ansible, qui reçoit
> `site_title=Titre en ligne de commande` et coupe la valeur au premier espace.
>
> **Correctif** : protégez l'ensemble par des apostrophes, `-e 'site_title="…"'`, ou passez du
> JSON : `-e '{"site_title": "…"}'`.

```acknowledge
J'ai vu -e l'emporter sur group_vars
```
