---
title: "05 - Rattraper une configuration refusée"
description: "Entourer la génération du site Apache d'un block qui fait tester la configuration, et d'un rescue qui remet la sauvegarde si Apache la refuse ; provoquer l'erreur pour le voir."
---

Une faute de frappe dans un template, et Apache refuse de redémarrer : le site tombe au prochain redémarrage. Le rôle peut s'en protéger : générer la configuration, la faire tester par Apache, et remettre l'ancienne si le test échoue. Cette étape est un **objectif**, suivi d'une expérience.

## 05.1 - Entourer la génération du site d'un block et d'un rescue

<!-- goal: configure -->

Un **`block`** regroupe des tâches. Si l'une d'elles échoue, Ansible saute le reste du bloc et lance les tâches de **`rescue`** ; une section **`always`**, facultative, tourne dans tous les cas. C'est le `try` / `catch` / `finally` d'autres langages.

Deux outils servent ici. L'option `backup: true` du module `template` garde une copie horodatée du fichier qu'il remplace, et donne son chemin dans `backup_file`. La commande `apache2ctl configtest` fait vérifier la configuration par Apache sans le recharger.

> ℹ️ **Rappel : `register`.** Il garde le résultat d'une tâche dans une variable, comme `pycheck` pour l'amorçage de Python. Ici, `site_conf.backup_file` est le chemin de la sauvegarde ; il n'existe que si le template a changé le fichier.

🚧 **À compléter** : dans `~/byte-layers/ansible/web/roles/apache/tasks/main.yml`, remplacez la tâche « Générer le site Apache » par ce bloc, et remplacez chaque `____`.

```yaml
- name: Changer le site Apache, avec retour arrière
  block:
    - name: Générer le site Apache
      ansible.builtin.template:
        src: site.conf.j2
        dest: /etc/apache2/sites-available/000-default.conf
        mode: "0644"
        backup: ____ # garder une copie du fichier remplacé
      register: site_conf
      notify: Recharger Apache

    - name: Faire tester la configuration par Apache
      ansible.builtin.command: "____" # la commande de test d'Apache, sans rechargement
      changed_when: false
  rescue:
    - name: Remettre le site sauvegardé
      ansible.builtin.copy:
        src: "____" # le chemin de la sauvegarde, dans le résultat enregistré, entre {{ }}
        dest: /etc/apache2/sites-available/000-default.conf
        remote_src: true
        mode: "0644"
      when: site_conf.backup_file is defined

    - name: Signaler l'échec
      ansible.builtin.fail:
        msg: "Apache refuse le nouveau site, l'ancien est remis."
```

`remote_src: true` dit à `copy` que la source est **sur la cible**, pas sur votre poste. Le `fail` final garde l'échec visible : sans lui, le récap compterait la tâche comme rattrapée et le playbook réussirait en silence.

📖 [Les blocs : rescue et always](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_blocks.html#handling-errors-with-blocks) · [Le module template : backup](https://docs.ansible.com/ansible/latest/collections/ansible/builtin/template_module.html#parameter-backup)

```hint
`backup: true`, `"apache2ctl configtest"`, `"{{ site_conf.backup_file }}"`.
```

````solution
`roles/apache/tasks/main.yml`, le bloc qui remplace la tâche « Générer le site Apache » :

```yaml
- name: Changer le site Apache, avec retour arrière
  block:
    - name: Générer le site Apache
      ansible.builtin.template:
        src: site.conf.j2
        dest: /etc/apache2/sites-available/000-default.conf
        mode: "0644"
        backup: true
      register: site_conf
      notify: Recharger Apache

    - name: Faire tester la configuration par Apache
      ansible.builtin.command: "apache2ctl configtest"
      changed_when: false
  rescue:
    - name: Remettre le site sauvegardé
      ansible.builtin.copy:
        src: "{{ site_conf.backup_file }}"
        dest: /etc/apache2/sites-available/000-default.conf
        remote_src: true
        mode: "0644"
      when: site_conf.backup_file is defined

    - name: Signaler l'échec
      ansible.builtin.fail:
        msg: "Apache refuse le nouveau site, l'ancien est remis."
```
````

Relancez pour vérifier que tout passe quand la configuration est bonne :

```exec
cd ~/byte-layers/ansible/web && ansible-playbook site.yml --vault-password-file .vault-pass
```

Aucun échec, aucun `rescued` : le test d'Apache a réussi, le `rescue` n'a pas tourné.

```verify
F=~/byte-layers/ansible/web/roles/apache/tasks/main.yml
grep -q '____' "$F" && { echo "tasks/main.yml : il reste une valeur ____ à remplir."; exit 1; }
grep -Eq '^ *block:' "$F" && grep -Eq '^ *rescue:' "$F" || { echo "tasks/main.yml : il manque block: ou rescue:."; exit 1; }
grep -Eq 'backup: *true' "$F" || { echo "tasks/main.yml : le template du site doit avoir backup: true."; exit 1; }
grep -q 'apache2ctl configtest' "$F" || { echo "tasks/main.yml : il manque la commande apache2ctl configtest."; exit 1; }
grep -Eq "src: *[\"']\{\{ *site_conf\.backup_file *\}\}[\"']" "$F" || { echo "tasks/main.yml : la remise en place copie \"{{ site_conf.backup_file }}\"."; exit 1; }
cd ~/byte-layers/ansible/web && ansible-playbook site.yml --syntax-check >/dev/null 2>&1 || { echo "site.yml ne passe plus la vérification de syntaxe : vérifiez l'indentation du bloc (block: et rescue: au même niveau que name:)."; exit 1; }
echo "Le site Apache se change avec retour arrière."
```

## 05.2 - Provoquer une configuration refusée

<!-- goal: run, observe -->

🧪 Glissez une faute de frappe dans le template : remplacez `ServerAdmin` par `ServerAdmn` dans `~/byte-layers/ansible/web/roles/apache/templates/site.conf.j2`. Puis relancez :

```exec
cd ~/byte-layers/ansible/web && ansible-playbook site.yml --vault-password-file .vault-pass
```

Lisez la sortie dans l'ordre : le template change le fichier, Apache le refuse, le `rescue` remet la sauvegarde, puis le `fail` arrête le playbook.

```text
fatal: [layers-web1]: FAILED! => {"changed": false, "cmd": ["apache2ctl", "configtest"], ... "stderr": "AH00526: Syntax error on line 4 of /etc/apache2/sites-enabled/000-default.conf:\nInvalid command 'ServerAdmn', ...

TASK [apache : Remettre le site sauvegardé] ************************************
changed: [layers-web1]

TASK [apache : Signaler l'échec] ***********************************************
[ERROR]: Task failed: Action failed: Apache refuse le nouveau site, l'ancien est remis.

PLAY RECAP *********************************************************************
layers-web1                : ok=7    changed=2    unreachable=0    failed=1    skipped=1    rescued=1    ignored=0
```

Le handler ne tourne pas : quand un hôte échoue, Ansible ne lance pas ses handlers, et c'est tant mieux, Apache aurait relu la mauvaise configuration. Le site, lui, répond toujours :

```exec
curl -u admin:S3cr3t-Pwd http://127.0.0.1:28081
```

Corrigez la faute (`ServerAdmin`), puis relancez : le récap revient sans échec, et sans `changed` puisque la configuration en place est déjà la bonne.

```exec
cd ~/byte-layers/ansible/web && ansible-playbook site.yml --vault-password-file .vault-pass
```

```verify
grep -q 'ServerAdmn' ~/byte-layers/ansible/web/roles/apache/templates/site.conf.j2 && { echo "La faute ServerAdmn est encore dans site.conf.j2 : remettez ServerAdmin, puis relancez le playbook."; exit 1; }
docker exec layers-web1 apache2ctl configtest >/dev/null 2>&1 || { echo "La configuration d'Apache dans layers-web1 est refusée : relancez le playbook."; exit 1; }
curl -s --max-time 5 -u admin:S3cr3t-Pwd http://127.0.0.1:28081/ | grep -q '<h1>' || { echo "La page ne répond pas : relancez le playbook."; exit 1; }
echo "Le site a survécu à une configuration refusée."
```
