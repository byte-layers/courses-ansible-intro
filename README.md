# Ansible — premiers pas

Un cours pratique pour découvrir Ansible en configurant des conteneurs Docker : inventaire,
playbooks, idempotence, puis variables, templates, secrets et rôles. Il se suit dans VS Code avec
l'extension [byte_layers](https://marketplace.visualstudio.com/items?itemName=byte-layers.byte-layers)
(le cours est dans `.layers/`).

**Prérequis :** un terminal bash (macOS, Linux, ou WSL 2 sous Windows), Docker, Ansible
(`ansible-core` 2.16 ou plus récent) et la collection `community.docker`. Le premier chapitre
vérifie tout cela pour vous.

Tous les fichiers que vous écrivez vont dans un dossier `atelier/`, ignoré par git. Les
conteneurs créés par le cours portent tous le préfixe `layers-`.

Contenu sous licence [CC BY-NC-SA 4.0](LICENSE).
