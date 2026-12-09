---
title: "07 - Tout détruire par un playbook inverse"
description: "Écrire teardown.yml, qui supprime la machine, le security group et la paire de clés avec state: absent, dans l'ordre inverse de la création, le lancer, et vérifier qu'il ne reste rien."
---

Ansible n'a pas de `destroy` : il n'a pas de state, donc pas de liste de ce qu'il a créé. On écrit l'état voulu inverse, `state: absent`, ressource par ressource. Cette étape est un **objectif**.

## 07.1 - Écrire le playbook de destruction

<!-- goal: configure -->

L'ordre compte, à l'envers de la création : AWS refuse de supprimer un security group tant qu'une machine l'utilise.

🚧 **À écrire** : créez `~/byte-layers/ansible/ec2/teardown.yml` à partir de ce squelette.

```yaml
- name: Détruire la machine web sur AWS
  hosts: localhost
  gather_facts: false
  vars:
    aws_region: eu-west-3
    machine_name: layers-ansible-web
  tasks:
    - name: Supprimer la machine
      amazon.aws.ec2_instance:
        region: "{{ aws_region }}"
        # TODO : retrouver la machine par filters, tag:Name égal à machine_name
        # TODO : state absent, et wait true : le security group attend la fin
        #        de la suppression

    - name: Supprimer le security group
      # TODO : le module ec2_security_group, avec region, name et state absent

    - name: Supprimer la paire de clés
      # TODO : le module ec2_key, avec region, name byte-layers-ansible
      #        et state absent
```

📖 [ec2_instance : state](https://docs.ansible.com/ansible/latest/collections/amazon/aws/ec2_instance_module.html#parameter-state) · [ec2_security_group : state](https://docs.ansible.com/ansible/latest/collections/amazon/aws/ec2_security_group_module.html#parameter-state)

```hint
`filters:` puis `"tag:Name": "{{ machine_name }}"` en dessous (les guillemets sont nécessaires : la clé contient `:`). Les deux tâches suivantes reprennent les modules de `provision.yml`, avec `state: absent` et sans les autres options.
```

````solution
`teardown.yml` :

```yaml
- name: Détruire la machine web sur AWS
  hosts: localhost
  gather_facts: false
  vars:
    aws_region: eu-west-3
    machine_name: layers-ansible-web
  tasks:
    - name: Supprimer la machine
      amazon.aws.ec2_instance:
        region: "{{ aws_region }}"
        filters:
          "tag:Name": "{{ machine_name }}"
        state: absent
        wait: true

    - name: Supprimer le security group
      amazon.aws.ec2_security_group:
        region: "{{ aws_region }}"
        name: "{{ machine_name }}"
        state: absent

    - name: Supprimer la paire de clés
      amazon.aws.ec2_key:
        region: "{{ aws_region }}"
        name: byte-layers-ansible
        state: absent
```
````

```verify
F=~/byte-layers/ansible/ec2/teardown.yml
[ -f "$F" ] || { echo "Pas de teardown.yml dans ~/byte-layers/ansible/ec2."; exit 1; }
grep -q 'TODO' "$F" && { echo "teardown.yml : il reste un TODO."; exit 1; }
[ "$(grep -Ec 'state: *absent' "$F")" -ge 3 ] || { echo "teardown.yml : chacune des trois tâches doit avoir state: absent."; exit 1; }
grep -q 'tag:Name' "$F" || { echo "teardown.yml : retrouvez la machine par filters, tag:Name."; exit 1; }
cd ~/byte-layers/ansible/ec2 && ansible-playbook -i localhost, teardown.yml --syntax-check >/dev/null 2>&1 || { echo "teardown.yml ne passe pas la vérification de syntaxe."; exit 1; }
echo "teardown.yml est écrit."
```

## 07.2 - Détruire et vérifier qu'il ne reste rien

<!-- goal: run, observe -->

```exec
cd ~/byte-layers/ansible/ec2 && ansible-playbook -i localhost, teardown.yml
```

Trois `changed` : la machine part en premier, prend une à deux minutes, puis le security group et la clé. L'inventaire dynamique le confirme, le groupe `web` est vide :

```exec
cd ~/byte-layers/ansible/ec2 && ansible-inventory --graph
```

Relancé, `teardown.yml` donne `changed=0` : l'état « rien » est déjà atteint. Vérifiez aussi dans la console EC2 de la région Paris : l'instance `layers-ansible-web` est *Terminated* (elle reste listée environ une heure, sans rien coûter), et ni le security group ni la paire de clés n'apparaissent plus.

```verify
cd ~/byte-layers/ansible/ec2 2>/dev/null || exit 1
n=$(ansible localhost -m amazon.aws.ec2_instance_info -a 'region=eu-west-3 filters={"tag:Role":"web","instance-state-name":["pending","running","stopping","stopped"]}' 2>/dev/null | grep -c '"instance_id"')
[ "$n" = "0" ] || { echo "Il reste $n machine(s) étiquetée(s) Role=web : relancez teardown.yml (et terraform destroy si vous avez fait l'étape 06)."; exit 1; }
ansible localhost -m amazon.aws.ec2_security_group_info -a 'region=eu-west-3 filters={"group-name":"layers-ansible-web"}' 2>/dev/null | grep -q '"group_id"' && { echo "Le security group layers-ansible-web existe encore : relancez teardown.yml."; exit 1; }
ansible localhost -m amazon.aws.ec2_key_info -a 'region=eu-west-3 names=byte-layers-ansible' 2>/dev/null | grep -q '"key_name"' && { echo "La paire de clés byte-layers-ansible existe encore : relancez teardown.yml."; exit 1; }
echo "Plus rien du lab ne tourne sur AWS."
```

## 07.3 - Retirer la clé SSH du poste

Si vous ne refaites pas le lab, supprimez la clé SSH locale :

```exec
rm ~/.ssh/byte-layers-ansible ~/.ssh/byte-layers-ansible.pub
```

Le dossier `~/byte-layers/ansible/ec2` peut rester : relancer `provision.yml` puis `site.yml` recrée la même machine, configurée, en trois minutes.

## Récap

- La collection **`amazon.aws`** pilote l'API d'AWS depuis `localhost` ; ses modules ont besoin de **boto3** dans le Python d'Ansible.
- `ec2_key`, `ec2_security_group` et `ec2_instance` décrivent un état voulu ; **`exact_count`** et les **étiquettes** rendent la création idempotente, sans state.
- L'inventaire dynamique **`aws_ec2.yml`** demande à AWS les machines à chaque lancement ; **`keyed_groups`** fait des groupes à partir des étiquettes.
- En SSH, **`remote_user`**, **`private_key_file`** et **`become`** remplacent la connexion Docker en root.
- **`include_vars`** sur `os_family` et le module **`package`** rendent un rôle multi-distribution.
- La destruction est un playbook inverse, **`state: absent`**, dans l'ordre inverse de la création.
