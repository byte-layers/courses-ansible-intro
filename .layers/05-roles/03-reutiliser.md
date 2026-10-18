---
title: "Réutiliser et tester des rôles"
description: "requirements.yml, Ansible Galaxy, un mot sur Molecule, le nettoyage et le quiz"
---

## Déclarer ses dépendances : requirements.yml

On n'écrit pas tout soi-même : la communauté publie des **rôles** et des **collections** sur
**Ansible Galaxy**. Depuis le début du cours, vous en utilisez deux, installées à la main :
`community.docker` et `community.general`. Un projet sérieux les **déclare** dans un fichier
`requirements.yml`, que tout le monde peut rejouer, comme un `package.json` ou les `required_providers`
de Terraform.

Créez `atelier/apache/requirements.yml` :

```yaml
collections:
  - name: community.docker
  - name: community.general

roles:
  - name: geerlingguy.apache     # un rôle Apache tout fait, très utilisé
    version: 4.2.1               # épinglé : la même version pour tout le monde, à chaque installation
```

Le rôle `geerlingguy.apache` n'est là que pour l'exemple : vous ne l'utiliserez pas, votre propre
rôle `apache` fait le travail. Il montre la forme d'une dépendance de rôle, avec sa **version
épinglée** ; sans `version`, chaque installation prendrait la dernière publiée, et deux membres de
l'équipe pourraient obtenir des rôles différents.

> 📖 [Installer des rôles et des collections](https://docs.ansible.com/ansible/latest/galaxy/user_guide.html)

## Installer les dépendances

Les collections et les rôles s'installent par deux commandes distinctes. Les collections vont dans
le dossier partagé d'Ansible ; le rôle, grâce à `-p`, dans un dossier `galaxy_roles/` du projet,
**séparé** de `roles/` où vivent les vôtres :

```exec
label: Installer collections et rôle
---
# Les collections : ne fait rien si elles sont déjà là
ansible-galaxy collection install -r atelier/apache/requirements.yml || { echo "Installation impossible : vérifiez votre connexion"; exit 0; }

# Le rôle, dans le dossier galaxy_roles/ du projet
ansible-galaxy role install -r atelier/apache/requirements.yml -p atelier/apache/galaxy_roles || { echo "Installation impossible : vérifiez votre connexion"; exit 0; }
```

La seconde commande affiche `geerlingguy.apache (4.2.1) was installed successfully`, et le rôle
arrive dans `atelier/apache/galaxy_roles/`. Pourquoi un dossier séparé ? Parce que ce qui est
téléchargé ne se versionne pas : on ajoute `galaxy_roles/` au `.gitignore`, sans risquer d'y
mettre vos propres rôles. Pour qu'un playbook trouve les rôles des deux dossiers, on les déclare
dans un fichier `ansible.cfg`, à la racine du projet : `roles_path = roles:galaxy_roles`.

Pourquoi deux commandes ? `ansible-galaxy install -r` sait installer les deux d'un coup, mais pas
avec `-p` : il ignore alors les collections, avec un avertissement.

Retenez la règle : on **versionne `requirements.yml`**, jamais les rôles et collections
téléchargés. En CI, un `ansible-galaxy install` précède le
`ansible-playbook`, comme un `npm install` précède un build.

```verify
f=atelier/apache/requirements.yml
if [ ! -f "$f" ]; then echo "absent : $f"; exit 1; fi
for motif in community.docker community.general geerlingguy.apache 'version:'; do
  if ! grep -qF -- "$motif" "$f"; then echo "« $motif » manque dans $f"; exit 1; fi
done
if [ ! -f atelier/apache/galaxy_roles/geerlingguy.apache/tasks/main.yml ]; then
  echo "le rôle geerlingguy.apache n'est pas dans atelier/apache/galaxy_roles/ : lancez le bloc ci-dessus"
  exit 1
fi
echo "requirements.yml déclaré, rôle geerlingguy.apache installé dans le projet"
```

## Bonus : tester un rôle avec Molecule

**Molecule** est le framework de test des rôles Ansible. Pour un scénario, il **crée** une
instance (souvent un conteneur Docker), y **applique** le rôle (*converge*), **vérifie** le
résultat (*verify*), puis **détruit** l'instance. Un rôle modifié déclenche alors `molecule test`
en CI, et l'on sait **avant** de déployer s'il fonctionne encore.

```bash
# Pour aller plus loin, hors du parcours : Molecule s'installe avec pip
pip install molecule "molecule-plugins[docker]"
cd atelier/apache/roles/apache
molecule init scenario     # crée molecule/default/
molecule test              # create, converge, verify, destroy
```

Ce cours ne l'installe pas : c'est une piste pour la suite, une fois les rôles devenus un livrable
à part entière.

> 📖 [Molecule](https://ansible.readthedocs.io/projects/molecule/)

## Nettoyer

Le parcours pratique est terminé. Supprimez le conteneur ; vos fichiers restent dans
`atelier/apache/`, pour mémoire.

```exec
label: Supprimer layers-web1
---
docker rm -f layers-web1
```

```verify
if docker container inspect layers-web1 >/dev/null 2>&1; then
  echo "layers-web1 existe encore : lancez le bloc ci-dessus"
  exit 1
fi
echo "layers-web1 supprimé"
```

## Quiz du chapitre

Ce quiz valide le chapitre.

```quiz
title: Les rôles — validation
tracksProgress: true
submitMode: last-only
questions:
  - prompt: Quel est le seul dossier indispensable dans un rôle ?
    answers:
      - "meta/"
      - "defaults/"
      - "tasks/"
      - "templates/"
    correct: 3
    explanation: |
      Un rôle sans tâches ne fait rien. Les autres dossiers ne servent que s'ils ont un
      contenu, comme le montrait `bootstrap_python`, qui n'avait que `tasks/`.
  - prompt: Où ranger le titre du site, que les utilisateurs du rôle doivent pouvoir changer ?
    answers:
      - "vars/main.yml"
      - "defaults/main.yml"
      - "meta/main.yml"
      - "Directement dans les tâches"
    correct: 2
    explanation: |
      `defaults/` a la priorité la plus basse : n'importe quelle autre source (group_vars,
      `-e`…) l'écrase. C'est le contrat public du rôle. `vars/` est pour les constantes.
  - prompt: Le titre vaut « Site par défaut » dans defaults, « Mon site » dans group_vars, « Autre » par -e. Que montre la page ?
    answers:
      - "Site par défaut"
      - "Mon site"
      - "Autre"
      - "Ansible signale un conflit"
    correct: 3
    explanation: |
      Du plus faible au plus fort : `defaults/` du rôle, `group_vars`, puis `-e`, qui l'emporte
      sur tout.
  - prompt: Dans une tâche du rôle apache, pourquoi écrire src site.conf.j2 et non src templates/site.conf.j2 ?
    answers:
      - "Parce que les rôles interdisent les sous-dossiers"
      - "Parce que template cherche directement dans le dossier templates/ du rôle"
      - "Parce que le fichier a été renommé"
      - "Les deux écritures sont strictement équivalentes partout"
    correct: 2
    explanation: |
      Depuis un rôle, chaque module cherche ses fichiers dans le dossier attendu du rôle :
      `templates/` pour `template`, `files/` pour `copy`.
  - prompt: Pourquoi admin_password n'a-t-il pas de valeur dans defaults/ ?
    answers:
      - "Parce que defaults/ ne peut pas contenir de chaînes"
      - "Parce qu'un secret n'a pas de valeur par défaut sensée : il doit venir du vault de chaque projet"
      - "Parce que les variables chiffrées sont interdites dans un rôle"
      - "Par oubli"
    correct: 2
    explanation: |
      Un mot de passe par défaut finirait en production. Le rôle attend la valeur de l'extérieur,
      ici depuis `group_vars`, chiffrée.
  - prompt: Que versionne-t-on dans git ? (plusieurs réponses)
    answers:
      - "requirements.yml"
      - "Les rôles téléchargés depuis Galaxy"
      - "Vos propres rôles, sous roles/ (pas ceux de galaxy_roles/)"
      - "Le fichier .vault-pass"
    correct: [1, 3]
    explanation: |
      On versionne la **déclaration** des dépendances et son propre code. Les rôles téléchargés
      se réinstallent avec `ansible-galaxy install` ; la passphrase ne se commite jamais.
  - prompt: Pourquoi épingler version 4.2.1 pour geerlingguy.apache ?
    answers:
      - "Parce que Galaxy refuse les rôles sans version"
      - "Pour que chaque installation, sur chaque poste et en CI, obtienne exactement le même rôle"
      - "Parce que la version 4.2.1 est la seule compatible avec Debian"
      - "Pour accélérer le téléchargement"
    correct: 2
    explanation: |
      Sans version, chaque installation prend la dernière publiée : le comportement du projet
      changerait sans que personne n'ait rien modifié.
  - prompt: Que fait molecule test sur un rôle ?
    answers:
      - "Il vérifie seulement la syntaxe YAML"
      - "Il crée une instance, y applique le rôle, vérifie le résultat, puis détruit l'instance"
      - "Il publie le rôle sur Galaxy"
      - "Il exécute le rôle sur la production en mode simulation"
    correct: 2
    explanation: |
      Molecule teste le rôle pour de vrai sur une instance jetable : create, converge, verify,
      destroy.
```
