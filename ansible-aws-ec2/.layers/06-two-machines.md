---
title: "06 - À vous : deux machines"
description: "Partie moins guidée : passer de une à deux machines web en changeant une seule valeur, les retrouver dans l'inventaire dynamique, les configurer avec le même playbook et vérifier que les deux servent la page."
---

Les étapes précédentes ont tout montré : créer, retrouver, configurer. Ici, seule la consigne est donnée. C'est l'étape la moins guidée du lab.

## 06.1 - Passer à deux serveurs web

<!-- goal: configure, run, observe, deploy -->

🎯 **Consigne** : faites tourner **deux** machines web au lieu d'une, configurées toutes les deux, chacune servant la page protégée.

- Une seule valeur change, dans `provision.yml`.
- Rien d'autre ne se réécrit : ni l'inventaire, ni `site.yml`, ni le rôle.
- La page de chaque machine dit qui la sert : vérifiez que les deux adresses répondent, chacune avec la sienne.

Avant de lancer quoi que ce soit, notez votre prédiction : combien de `changed` au récap de la création, et combien d'hôtes au récap de la configuration ?

```hint
`exact_count` décide du nombre de machines de ce nom. Relancez ensuite les trois commandes que vous connaissez : `provision.yml` avec `-i localhost,`, `ansible-inventory --graph`, puis `site.yml` avec la passphrase. Pour tester chaque page, `curl -u admin:S3cr3t-Pwd http://<IP>` sur chacune des deux adresses du groupe `web`.
```

````solution
Dans `provision.yml`, la tâche « Créer la machine » demande deux machines : `exact_count: 2`.

`provision.yml` :

```yaml
- name: Créer la machine web sur AWS
  hosts: localhost
  connection: local
  gather_facts: false
  vars:
    ansible_python_interpreter: "{{ ansible_playbook_python }}"
  vars_files:
    - aws.yml
  tasks:
    - name: Trouver mon adresse IP publique
      ansible.builtin.uri:
        url: https://checkip.amazonaws.com
        return_content: true
      register: my_ip

    - name: Envoyer la clé SSH publique à AWS
      amazon.aws.ec2_key:
        region: "{{ aws_region }}"
        name: "{{ key_name }}"
        key_material: "{{ lookup('ansible.builtin.file', '~/.ssh/byte-layers-ansible.pub') }}"

    - name: Ouvrir SSH et HTTP à mon IP seulement
      amazon.aws.ec2_security_group:
        region: "{{ aws_region }}"
        name: "{{ machine_name }}"
        description: SSH et HTTP depuis une seule IP
        rules:
          - proto: tcp
            ports: [22, 80]
            cidr_ip: "{{ my_ip.content | trim }}/32"

    - name: Trouver la dernière image Amazon Linux 2023
      amazon.aws.ec2_ami_info:
        region: "{{ aws_region }}"
        owners: [amazon]
        filters:
          name: "al2023-ami-2023.*-kernel-*-x86_64"
      register: amis

    - name: Créer la machine
      amazon.aws.ec2_instance:
        region: "{{ aws_region }}"
        name: "{{ machine_name }}"
        image_id: "{{ (amis.images | sort(attribute='creation_date') | last).image_id }}"
        instance_type: t3.micro
        key_name: "{{ key_name }}"
        network_interfaces:
          - assign_public_ip: true
            groups: ["{{ machine_name }}"]
        exact_count: 2
        tags:
          Role: web
          Owner: "{{ learner }}"
        wait: true
      register: ec2

    - name: Afficher les adresses des machines
      ansible.builtin.debug:
        msg: "{{ ec2.instances | map(attribute='public_ip_address') | list }}"
```

Puis, depuis `~/byte-layers/ansible/ec2` :

```bash
ansible-playbook -i localhost, provision.yml
ansible-inventory --graph
ansible-playbook site.yml --vault-password-file .vault-pass
for IP in $(ansible-inventory --list | python3 -c 'import json,sys; print(" ".join(json.load(sys.stdin)["web"]["hosts"]))'); do curl -s -u admin:S3cr3t-Pwd http://$IP; done
```

La création compte `changed=1` : la paire de clés et le pare-feu existent déjà, seule la seconde machine est nouvelle. La configuration ne change rien sur la première machine et configure la seconde : le récap a deux lignes, `changed=0` pour l'une, une poignée pour l'autre.
````

```verify
cd ~/byte-layers/ansible/ec2 2>/dev/null || exit 1
L=$(sed -nE 's/^learner: *"?([a-z0-9._-]+)"?.*/\1/p' aws.yml)
n=$(ansible localhost -m amazon.aws.ec2_instance_info -a "region=eu-west-3 filters={\"tag:Name\":\"$L-ansible-web\",\"instance-state-name\":\"running\"}" 2>/dev/null | grep -c '"instance_id"')
[ "$n" = "2" ] || { echo "Il y a $n machine(s) $L-ansible-web en marche au lieu de deux : quelle valeur de provision.yml fixe leur nombre ?"; exit 1; }
IPS=$(ansible-inventory --list 2>/dev/null | python3 -c 'import json,sys; print(" ".join(json.load(sys.stdin)["web"]["hosts"]))' 2>/dev/null)
[ "$(echo $IPS | wc -w | tr -d ' ')" = "2" ] || { echo "Le groupe web n'a pas deux hôtes : attendez que la seconde machine démarre, puis relancez ansible-inventory --graph."; exit 1; }
for IP in $IPS; do
  curl -s --max-time 10 -u admin:S3cr3t-Pwd "http://$IP/" | grep -q "$IP" || { echo "http://$IP ne sert pas la page qui le nomme : relancez site.yml avec la passphrase."; exit 1; }
done
echo "Deux machines, configurées par le même playbook, servent chacune la page."
```

⚖️ Le passage de une à deux machines n'a demandé ni nouvel inventaire ni nouvelle configuration : l'étiquette fait entrer la machine dans le groupe, le groupe lui donne son rôle. À l'inverse, revenir à une seule machine en **détruit** une des deux, sans dire laquelle avant de le faire : l'état voulu s'applique dans les deux sens.
