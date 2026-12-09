---
title: "04 - Faire varier les valeurs et observer le handler"
description: "Quatre expériences : relancer sans changement, changer le titre, changer l'adresse de l'administrateur, surcharger le titre en ligne de commande ; prédire puis lire quand le handler tourne."
---

Quatre expériences, chacune avec la même question : **le handler va-t-il tourner ?** Prédisez avant de lancer, puis lisez la sortie. Dans chacune, cherchez la ligne `RUNNING HANDLER [Recharger Apache]`.

## 04.1 - Relancer sans rien changer

<!-- goal: run, observe -->

🧪 Rien n'a bougé depuis le dernier passage :

```exec
cd ~/byte-layers/ansible/web && ansible-playbook site.yml
```

`changed=0`, et aucune ligne `RUNNING HANDLER` : les deux templates ont rendu exactement les fichiers déjà en place, personne n'a prévenu le handler. Apache n'est pas rechargé.

## 04.2 - Changer le titre du site

<!-- goal: run, observe -->

🧪 Dans `~/byte-layers/ansible/web/group_vars/web.yml`, remplacez la valeur du titre :

```yaml
site_title: "Mon beau site"
```

Le titre n'apparaît que dans la page d'accueil. Prédisez, puis lancez :

```exec
cd ~/byte-layers/ansible/web && ansible-playbook site.yml
```

`changed=1`, la page, et toujours pas de handler : la configuration d'Apache n'a pas bougé, Apache n'a rien à relire. La page, elle, a changé :

```exec
curl http://127.0.0.1:28081
```

```verify
curl -s --max-time 5 http://127.0.0.1:28081/ | grep -q '<h1>Mon beau site</h1>' || { echo "La page ne dit pas « Mon beau site » : changez site_title dans group_vars/web.yml, puis relancez ansible-playbook site.yml."; exit 1; }
echo "Le titre vient de la variable."
```

## 04.3 - Changer l'adresse de l'administrateur

<!-- goal: run, observe -->

🧪 Toujours dans `group_vars/web.yml`, changez l'adresse :

```yaml
admin_email: "web@example.com"
```

Cette variable n'est que dans `site.conf.j2`. Prédisez, puis lancez :

```exec
cd ~/byte-layers/ansible/web && ansible-playbook site.yml
```

Cette fois, la tâche « Générer le site Apache » passe en `changed`, et le handler tourne en fin de play :

```text
TASK [Générer le site Apache] **************************************************
changed: [layers-web1]
...
RUNNING HANDLER [Recharger Apache] *********************************************
changed: [layers-web1]
```

C'est le comportement voulu en production : Apache n'est rechargé que quand sa configuration change, jamais pour un simple contenu.

```verify
docker exec layers-web1 grep -q 'ServerAdmin web@example.com' /etc/apache2/sites-available/000-default.conf || { echo "Le site Apache ne contient pas ServerAdmin web@example.com : changez admin_email dans group_vars/web.yml, puis relancez ansible-playbook site.yml."; exit 1; }
echo "La configuration Apache suit la variable admin_email."
```

## 04.4 - Surcharger le titre en ligne de commande

<!-- goal: run, observe -->

🧪 L'option `-e` (ou `--extra-vars`) donne une valeur pour ce seul lancement. Elle l'emporte sur toutes les autres, `group_vars` compris :

```exec
cd ~/byte-layers/ansible/web && ansible-playbook site.yml -e 'site_title="Titre du jour"'
```

Les deux niveaux de guillemets comptent : les apostrophes protègent l'ensemble du shell, les guillemets doubles disent à Ansible que la valeur contient des espaces. Sans eux, `-e site_title=Titre du jour` échouerait : `ansible-playbook` prendrait `du` et `jour` pour deux autres playbooks à lancer.

```exec
curl http://127.0.0.1:28081
```

La page dit « Titre du jour ». Relancez sans `-e` : elle revient à « Mon beau site », la valeur de `group_vars/web.yml`.

```exec
cd ~/byte-layers/ansible/web && ansible-playbook site.yml
```

```verify
curl -s --max-time 5 http://127.0.0.1:28081/ | grep -q '<h1>Mon beau site</h1>' || { echo "La page ne dit pas « Mon beau site » : relancez ansible-playbook site.yml, sans -e."; exit 1; }
echo "La page dit « Mon beau site », la valeur de group_vars/web.yml."
```

📖 [La priorité des variables](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_variables.html#understanding-variable-precedence)

## Récap

- Les **variables** séparent les valeurs des tâches ; `group_vars/<groupe>.yml` s'applique à un groupe, `host_vars/<hôte>.yml` à un hôte, `-e` à un lancement, et l'emporte sur tout.
- Le module `debug` affiche une valeur ; `{{ … }}` insère une variable, avec **Jinja2**.
- Les **facts**, collectés en début de play (module `setup`), décrivent la cible : `ansible_facts['os_family']` permet une condition `when`.
- `loop` répète une tâche sur une liste, `{{ item }}` en est l'élément.
- Le module `template` rend un modèle `.j2` et le dépose sur la cible : on génère la configuration au lieu de la copier.
- Un **handler**, prévenu par `notify`, ne tourne que si la tâche a changé quelque chose, une fois, en fin de play.

Le conteneur `layers-web1` et le dossier `~/byte-layers/ansible/web` restent pour le lab [Protéger un secret avec Ansible Vault](https://byte-layers.com/fr/labs/ansible-vault).
