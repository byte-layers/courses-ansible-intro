# Ansible

Les contenus Ansible de [byte_layers](https://byte-layers.com). Ils se suivent sur le site ou dans VS Code avec
l'extension [byte_layers](https://marketplace.visualstudio.com/items?itemName=byte-layers.byte-layers).

## La stack « Introduction à Ansible »

Décrit dans [`stacks/ansible-essentials/stack.yml`](stacks/ansible-essentials/stack.yml) : quatre bits et quatre labs,
du premier playbook sur un conteneur Docker à un projet rangé en rôles, avec un secret chiffré. Un cinquième lab,
`ansible-aws-ec2`, l'emmènera sur une machine EC2 : il n'est pas encore publié.

| Dossier | Type | Sujet |
|---|---|---|
| `configuration-management` | bit | ce qu'est la gestion de configuration |
| `ansible-execution-model` | bit | comment Ansible exécute une tâche, sans agent |
| `ansible-first-playbook` | lab 1 | inventaire, connexion, premier playbook idempotent, désinstallation |
| `ansible-variables-templates` | lab 2 | variables, facts, boucles, conditions, templates, handlers |
| `secrets-management` | bit | garder un secret hors de Git |
| `ansible-vault` | lab 3 | chiffrer un secret avec Ansible Vault, protéger une page |
| `ansible-roles` | lab 4 | rôles, priorité des variables, block/rescue, Galaxy |
| `terraform-vs-ansible` | bit | Terraform et Ansible, face à face |
| `ansible-aws-ec2` | lab 5, à venir | créer, configurer et détruire une machine EC2 avec Ansible |

Chaque contenu est dans son dossier `.layers/` ; les solutions des labs sont dans `kit/solutions/<étape>`. Pour
reprendre un lab sans avoir fait le précédent : [`RATTRAPAGE.md`](stacks/ansible-essentials/RATTRAPAGE.md).
Les fichiers de l'apprenant vivent dans `~/byte-layers/ansible/`, et les conteneurs portent le préfixe `layers-`.

## Le cours « Ansible — premiers pas »

Le premier cours, à la racine (`.layers/`) : découvrir Ansible en configurant des conteneurs Docker, en six
chapitres. Ses fichiers vont dans un dossier `atelier/`, ignoré par git. La stack ci-dessus le remplace ; il reste en
place jusqu'à la décision de le retirer.

Contenu sous licence [CC BY-NC-SA 4.0](LICENSE).
