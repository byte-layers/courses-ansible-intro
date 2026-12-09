---
title: "02 - Ranger les valeurs dans des variables"
description: "Écrire group_vars/web.yml, afficher une variable avec le module debug, lister les facts de la cible avec le module setup, et choisir une tâche selon le système avec when."
---

Une **variable** porte une valeur qu'on écrit à un seul endroit et qu'on utilise partout. Les tâches deviennent génériques ; les valeurs propres à un groupe de serveurs vivent à part. Cette étape est un **objectif**.

## 02.1 - Écrire les variables du groupe web

<!-- goal: run -->

Ansible charge tout seul les fichiers d'un dossier `group_vars/` placé à côté de l'inventaire ou du playbook : `group_vars/web.yml` s'applique aux hôtes du groupe `web`. Créez le dossier :

```exec
mkdir -p ~/byte-layers/ansible/web/group_vars
```

Puis le fichier de variables, en YAML : un nom, deux-points, une valeur.

```exec
cd ~/byte-layers/ansible/web && cat > group_vars/web.yml <<'EOF'
site_title: "Mon site"
admin_email: "ops@example.com"
web_packages:
  - apache2
  - curl
EOF
```

`web_packages` est une **liste** : chaque élément commence par un tiret.

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `cat > group_vars/web.yml` | écrit ce que `cat` reçoit dans le fichier, en l'écrasant s'il existe |
> | `<<'EOF'` … `EOF` | un *heredoc* : les lignes entre les deux marqueurs sont le texte reçu, sans aucun remplacement par le shell |
>
> Tous les fichiers de ce lab s'écrivent ainsi. Vous pouvez aussi les créer dans votre éditeur, avec le même contenu.

| Où | Pour quoi |
|---|---|
| `vars:` dans un play | des valeurs propres à ce play |
| `group_vars/<groupe>.yml` | des valeurs communes à un groupe de l'inventaire |
| `host_vars/<hôte>.yml` | des valeurs propres à un seul hôte, qui l'emportent sur celles du groupe |
| `-e` en ligne de commande | une valeur pour ce lancement, qui l'emporte sur toutes les autres |

📖 [Organiser les variables d'hôte et de groupe](https://docs.ansible.com/ansible/latest/inventory_guide/intro_inventory.html#organizing-host-and-group-variables)

```verify
F=~/byte-layers/ansible/web/group_vars/web.yml
[ -f "$F" ] || { echo "Pas de group_vars/web.yml dans ~/byte-layers/ansible/web."; exit 1; }
cd ~/byte-layers/ansible/web && ansible web -m ansible.builtin.debug -a 'var=site_title' 2>/dev/null | grep -q '"Mon site"' || { echo "Ansible ne lit pas site_title = \"Mon site\" pour layers-web1 : vérifiez le nom et le contenu de group_vars/web.yml."; exit 1; }
echo "Les variables du groupe web sont chargées."
```

## 02.2 - Afficher une variable avec debug

<!-- goal: run, observe -->

🧪 Le module `debug` affiche une valeur : c'est l'outil pour vérifier ce qu'Ansible voit. On l'appelle ici en ad-hoc, avec `-a` pour ses arguments :

```exec
cd ~/byte-layers/ansible/web && ansible web -m ansible.builtin.debug -a 'msg="Titre : {{ site_title }}, paquets : {{ web_packages }}"'
```

`{{ … }}` insère une variable dans un texte : c'est la syntaxe de **Jinja2**, le moteur de modèles d'Ansible. Ansible répond :

```text
layers-web1 | SUCCESS => {
    "msg": "Titre : Mon site, paquets : ['apache2', 'curl']"
}
```

## 02.3 - Lister les facts de la cible

<!-- goal: run, observe -->

🧪 Au début de chaque play, Ansible collecte les **facts** : ce qu'il découvre sur la cible, système, version, processeur, mémoire, adresses. Le module `setup` est celui qui les collecte ; lancé seul, il les affiche. Le filtre réduit la liste à la distribution :

```exec
cd ~/byte-layers/ansible/web && ansible web -m ansible.builtin.setup -a 'filter=ansible_distribution*'
```

Ansible répond par un dictionnaire `ansible_facts` :

```text
layers-web1 | SUCCESS => {
    "ansible_facts": {
        "ansible_distribution": "Debian",
        "ansible_distribution_major_version": "12",
        "ansible_distribution_release": "bookworm",
        ...
    },
```

Dans un playbook, ces valeurs se lisent dans `ansible_facts` : `ansible_facts['distribution']` vaut `Debian`, `ansible_facts['os_family']` vaut `Debian` aussi, et vaudrait `RedHat` sur Fedora, Rocky Linux ou Amazon Linux. Sans le filtre, la commande affiche plusieurs centaines de lignes : essayez.

📖 [Les facts](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_vars_facts.html) · [Le module setup](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/setup_module.html) · [Le module debug](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/debug_module.html)

⚖️ Les facts permettent d'écrire une tâche qui s'adapte à la cible : la condition `when: ansible_facts['os_family'] == "Debian"` ne lance une tâche `apt` que sur une Debian ou une Ubuntu. Le module générique `ansible.builtin.package` choisit lui-même `apt` ou `dnf`, mais les noms des paquets diffèrent encore (`apache2` contre `httpd`) : on range alors ces noms dans un fichier de variables par famille, chargé avec `include_vars`. Vous le ferez sur une machine Amazon Linux dans le lab [Créer et configurer une machine EC2 avec Ansible](https://byte-layers.com/fr/labs/ansible-aws-ec2).
