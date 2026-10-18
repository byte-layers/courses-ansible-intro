---
title: "La structure d'un rôle"
description: "Les dossiers imposés, defaults face à vars, et le squelette généré"
---

## Des dossiers aux noms imposés

Un rôle est un dossier rangé sous `roles/`, avec des **sous-dossiers aux noms imposés**. Ansible
y cherche chaque type de contenu tout seul : les tâches dans `tasks/main.yml`, les handlers dans
`handlers/main.yml`, et ainsi de suite. Voici l'arborescence complète, et le rôle de chaque
partie :

```text
roles/apache/
├── tasks/main.yml        # les tâches : le cœur du rôle
├── handlers/main.yml     # les handlers, notifiés par les tâches
├── templates/            # les fichiers .j2, cherchés ici par le module template
├── files/                # les fichiers à copier tels quels
├── defaults/main.yml     # les valeurs par défaut, priorité BASSE : faites pour être surchargées
├── vars/main.yml         # les valeurs internes, priorité haute : pas faites pour être surchargées
└── meta/main.yml         # les métadonnées : auteur, licence, dépendances vers d'autres rôles
```

Ce chapitre ne remplit pas `meta/main.yml`. Sachez seulement qu'on peut y déclarer qu'un rôle
**dépend** d'un autre (`dependencies:`) : le rôle `apache` pourrait ainsi exiger
`bootstrap_python`, qui s'exécuterait alors automatiquement avant lui.

Seul `tasks/` est indispensable : les autres dossiers ne servent que s'ils ont un contenu. Le
rôle `bootstrap_python` du chapitre 2 n'avait d'ailleurs que celui-là.

> 📖 [Les rôles](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_reuse_roles.html)

## defaults/ ou vars/ ?

Les deux dossiers contiennent des variables, mais avec des priorités opposées, et c'est ce qui
décide où ranger une valeur :

| | `defaults/main.yml` | `vars/main.yml` |
|---|---|---|
| Priorité | la **plus basse** de toutes | haute, au-dessus de `group_vars` |
| Intention | une valeur raisonnable, que l'utilisateur du rôle **peut changer** | une constante interne au rôle, qu'on **ne doit pas** changer |
| Exemple | le titre du site, l'adresse de l'administrateur | le chemin d'un fichier de configuration propre à Debian |

La règle simple : **ce qui est configurable va dans `defaults/`**. Les valeurs de `defaults/`
forment le **contrat public** du rôle, la liste de ce qu'on peut régler en l'utilisant.

> 📖 [Priorité des variables](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_variables.html#understanding-variable-precedence)

## Générer le squelette

`ansible-galaxy role init` crée toute l'arborescence d'un coup. L'option `--init-path` indique
le dossier où créer le rôle ; le dernier argument est son nom :

```exec
label: Créer le squelette du rôle apache
---
ansible-galaxy role init --init-path atelier/apache/roles apache
```

Le terminal confirme par `Role apache was created successfully`. Ouvrez
`atelier/apache/roles/apache/` : vous y trouvez les dossiers du schéma ci-dessus, chacun avec un
`main.yml` presque vide (une ligne `---` et un commentaire), plus un `README.md` et un dossier
`tests/` que ce cours n'utilise pas.

```verify
r=atelier/apache/roles/apache
for d in tasks handlers templates defaults vars meta; do
  if [ ! -d "$r/$d" ]; then echo "absent : $r/$d (lancez le bloc ci-dessus)"; exit 1; fi
done
echo "squelette du rôle apache présent dans $r"
```

```hint
`the path ... already exists` : le rôle a déjà été créé. Rien à refaire, passez à la suite.
```
