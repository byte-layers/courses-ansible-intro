---
title: "07 - Tout détruire par un playbook inverse"
description: "Lancer teardown.yml, qui supprime les machines, le security group et la paire de clés avec state: absent, dans l'ordre inverse de la création, le relancer pour voir l'état « rien » atteint, et vérifier qu'il ne reste rien."
---

Ansible n'a pas de `destroy` : il n'a pas de fichier d'état, donc pas de liste de ce qu'il a créé. On écrit l'état voulu inverse, `state: absent`, ressource par ressource.

## 07.1 - Créer le playbook de destruction

L'ordre compte, à l'envers de la création : AWS refuse de supprimer un security group tant qu'une machine l'utilise. Créez le playbook :

```exec
cd ~/byte-layers/ansible/ec2 && cat > teardown.yml <<'EOF'
- name: Détruire les machines web sur AWS
  hosts: localhost
  connection: local
  gather_facts: false
  vars:
    ansible_python_interpreter: "{{ ansible_playbook_python }}"
  vars_files:
    - aws.yml
  tasks:
    - name: Supprimer les machines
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
        name: "{{ key_name }}"
        state: absent
EOF
```

| Tâche | Ce qu'elle fait |
|---|---|
| `connection: local`, `ansible_python_interpreter` | comme dans `provision.yml` : les tâches tournent sur votre poste, sans SSH, avec le Python qui a boto3 |
| `filters` sur `tag:Name` | retrouve **toutes** les machines de ce nom, une ou deux ; les guillemets sont nécessaires, la clé contient `:` |
| `state: absent` | l'état voulu inverse : la ressource ne doit plus exister |
| `wait: true` | attend que les machines soient détruites, sans quoi le security group serait encore utilisé |

📖 [ec2_instance : state](https://docs.ansible.com/ansible/latest/collections/amazon/aws/ec2_instance_module.html#parameter-state) · [ec2_security_group : state](https://docs.ansible.com/ansible/latest/collections/amazon/aws/ec2_security_group_module.html#parameter-state)

```verify
cd ~/byte-layers/ansible/ec2 2>/dev/null || exit 1
[ -f teardown.yml ] || { echo "Pas de teardown.yml : lancez la commande qui l'écrit."; exit 1; }
ansible-playbook -i localhost, teardown.yml --syntax-check >/dev/null 2>&1 || { echo "teardown.yml ne passe pas la vérification de syntaxe."; exit 1; }
echo "teardown.yml est en place."
```

## 07.2 - Détruire et vérifier qu'il ne reste rien

<!-- goal: run, observe -->

```exec
cd ~/byte-layers/ansible/ec2 && ansible-playbook -i localhost, teardown.yml
```

Trois `changed` : les machines partent en premier, en une à deux minutes, puis le security group et la clé. L'inventaire dynamique le confirme, le groupe `web` a disparu :

```exec
cd ~/byte-layers/ansible/ec2 && ansible-inventory --graph
```

🧪 Prédisez le récap d'un second lancement, puis relancez :

```exec
cd ~/byte-layers/ansible/ec2 && ansible-playbook -i localhost, teardown.yml
```

```quiz
title: "Qu'avez-vous observé ?"
tracksProgress: true
showNotice: false
questions:
  - prompt: "Le second lancement dit changed=0, sans erreur. Pourquoi ?"
    answers:
      - "Ansible se souvient d'avoir déjà détruit ces ressources"
      - "L'état voulu, « rien », est déjà atteint : il n'y a rien à supprimer"
      - "AWS a refusé la suppression"
    correct: 2
    explanation: "state: absent est un état comme un autre, et il est idempotent. Ansible n'a pas de state, donc pas de destroy : seul ce qui est écrit dans teardown.yml part. Une ressource créée sous un autre nom resterait."
```

Vérifiez aussi dans la console EC2 de la région Paris : les instances `<votre nom>-ansible-web` sont *Terminated* (elles restent listées environ une heure, sans rien coûter), et ni le security group ni la paire de clés n'apparaissent plus.

```verify
cd ~/byte-layers/ansible/ec2 2>/dev/null || exit 1
L=$(sed -nE 's/^learner: *"?([a-z0-9._-]+)"?.*/\1/p' aws.yml)
n=$(ansible localhost -m amazon.aws.ec2_instance_info -a "region=eu-west-3 filters={\"tag:Owner\":\"$L\",\"instance-state-name\":[\"pending\",\"running\",\"stopping\",\"stopped\"]}" 2>/dev/null | grep -c '"instance_id"')
[ "$n" = "0" ] || { echo "Il reste $n machine(s) étiquetée(s) Owner=$L : relancez teardown.yml."; exit 1; }
ansible localhost -m amazon.aws.ec2_security_group_info -a "region=eu-west-3 filters={\"group-name\":\"$L-ansible-web\"}" 2>/dev/null | grep -q '"group_id"' && { echo "Le security group $L-ansible-web existe encore : relancez teardown.yml."; exit 1; }
ansible localhost -m amazon.aws.ec2_key_info -a "region=eu-west-3 names=$L-ansible" 2>/dev/null | grep -q '"key_name"' && { echo "La paire de clés $L-ansible existe encore : relancez teardown.yml."; exit 1; }
echo "Plus rien du lab ne tourne sur AWS."
```

## 07.3 - Retirer la clé SSH du poste

Si vous ne refaites pas le lab, supprimez la clé SSH locale :

```exec
rm ~/.ssh/byte-layers-ansible ~/.ssh/byte-layers-ansible.pub
```

Le dossier `~/byte-layers/ansible/ec2` peut rester : recréer la clé (01.4), puis relancer `provision.yml` et `site.yml`, redonne les mêmes machines, configurées, en quelques minutes.

## Récap

- La collection **`amazon.aws`** pilote l'API d'AWS depuis `localhost` ; ses modules ont besoin de **boto3** dans le Python d'Ansible.
- `ec2_key`, `ec2_security_group` et `ec2_instance` décrivent un état voulu ; **`exact_count`** et les **étiquettes** rendent la création idempotente, sans fichier d'état, et passer à deux machines ne change qu'une valeur.
- L'inventaire dynamique **`aws_ec2.yml`** demande à AWS les machines à chaque lancement ; **`keyed_groups`** fait des groupes à partir des étiquettes, quel que soit l'outil qui a créé la machine.
- En SSH, **`remote_user`**, **`private_key_file`** et **`become`** remplacent la connexion Docker en root.
- **`include_vars`** sur `os_family` et le module **`package`** rendent un rôle multi-distribution.
- La destruction est un playbook inverse, **`state: absent`**, dans l'ordre inverse de la création.
