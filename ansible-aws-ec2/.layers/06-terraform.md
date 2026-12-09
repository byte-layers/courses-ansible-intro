---
title: "06 - En option : la même machine créée par Terraform"
description: "Créer une seconde machine avec la configuration du lab Terraform, étiquetée Role=web, la voir apparaître dans l'inventaire dynamique, la configurer avec le même site.yml, puis la détruire avec terraform destroy."
---

Cette étape est **facultative** : elle demande Terraform et le projet du lab [Créer une machine EC2 gratuite avec Terraform](https://byte-layers.com/fr/labs/terraform-aws-ec2), dans `~/byte-layers/terraform/aws-ec2`. Elle montre la répartition la plus courante en équipe : **Terraform crée, Ansible configure**, et l'étiquette fait le lien. C'est une **expérience** ; passez à l'étape 07 si vous n'avez pas Terraform.

## 06.1 - Étiqueter la machine Terraform pour Ansible

<!-- goal: configure -->

🧪 Dans `~/byte-layers/terraform/aws-ec2/main.tf`, deux changements. Le security group ouvre aussi le port 80 : ajoutez un second bloc `ingress`, copie du premier avec `description = "HTTP"` et les ports `80`. La machine reçoit l'étiquette que cherche l'inventaire : ajoutez `Role = "web"` dans ses `tags`.

````solution
`main.tf`, les deux ressources modifiées :

```hcl
resource "aws_security_group" "ssh" {
  name        = "byte-layers-ssh"
  description = "SSH depuis une seule IP"
  ingress {
    description = "SSH"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["${var.my_ip}/32"]
  }
  ingress {
    description = "HTTP"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["${var.my_ip}/32"]
  }
}

resource "aws_instance" "web" {
  ami                    = data.aws_ami.al2023.id
  instance_type          = sort(data.aws_ec2_instance_types.free.instance_types)[0]
  key_name               = var.key_name
  vpc_security_group_ids = [aws_security_group.ssh.id]
  tags = {
    Name = "byte-layers-lab"
    Role = "web"
  }
}
```
````

Créez-la avec la clé SSH du lab Ansible, déjà envoyée à AWS, pour qu'Ansible s'y connecte comme à la première :

```exec
cd ~/byte-layers/terraform/aws-ec2 && terraform apply -var my_ip=$(curl -s https://checkip.amazonaws.com) -var key_name=byte-layers-ansible
```

Terraform affiche son plan, deux ressources à créer ou modifier selon ce qui existe encore ; répondez `yes`.

## 06.2 - Configurer les deux machines avec le même playbook

<!-- goal: run, observe -->

🧪 L'inventaire dynamique ne sait pas qui a créé quoi : il cherche l'étiquette `Role=web`.

```exec
cd ~/byte-layers/ansible/ec2 && ansible-inventory --graph web
```

Deux IP dans le groupe `web`. Lancez le même playbook :

```exec
cd ~/byte-layers/ansible/ec2 && ansible-playbook site.yml --vault-password-file .vault-pass
```

La machine d'Ansible répond `ok` partout ; celle de Terraform reçoit Apache, le compte et la page. Le récap a deux lignes, une par machine.

⚖️ Qui fait quoi ? Terraform garde un **state** : il sait ce qu'il a créé, montre un plan avant d'agir, et détruit tout d'une commande. Ansible n'a pas de state : il retrouve ce qu'il gère par les étiquettes, et sa destruction est un playbook qu'on écrit. Pour configurer l'intérieur d'une machine, c'est l'inverse : Terraform n'a pas de rôles ni de handlers. La comparaison complète est dans le bit [Terraform et Ansible, face à face](https://byte-layers.com/fr/bits/terraform-vs-ansible).

## 06.3 - Détruire la machine Terraform

Ce que Terraform a créé, Terraform le détruit :

```exec
cd ~/byte-layers/terraform/aws-ec2 && terraform destroy -var my_ip=$(curl -s https://checkip.amazonaws.com) -var key_name=byte-layers-ansible
```

Répondez `yes`. La paire de clés `byte-layers-ansible` n'appartient pas à Terraform : elle reste, et l'étape suivante la supprime avec le reste.
