---
title: "02 - Chiffrer le mot de passe avec Ansible Vault"
description: "Créer la passphrase du coffre dans un fichier exclu de Git, chiffrer le mot de passe de l'administrateur avec ansible-vault encrypt_string, puis le relire déchiffré."
---

Ansible Vault chiffre une valeur avec une **passphrase**. La valeur chiffrée peut entrer dans Git ; la passphrase, jamais : c'est elle qui protège tout le reste. Cette étape est un **objectif**.

## 02.1 - Créer la passphrase hors de Git

<!-- goal: secure -->

Sur votre poste, la passphrase vit dans un fichier que Git ignore. Écrivez-la :

```exec
cd ~/byte-layers/ansible/web && printf '%s\n' 'une-passphrase-de-lab' > .vault-pass && chmod 600 .vault-pass
```

`printf '%s\n' '…' > .vault-pass` écrit la phrase suivie d'un retour à la ligne dans le fichier ; `chmod 600` le rend lisible par vous seul. Une vraie passphrase est longue et tirée au hasard : celle-ci ne sert qu'au lab.

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `printf '%s\n' 'une-passphrase-de-lab'` | affiche la phrase, puis un retour à la ligne |
> | `> .vault-pass` | écrit cette sortie dans le fichier `.vault-pass`, en l'écrasant s'il existe |
> | `&& chmod 600 .vault-pass` | si l'écriture a réussi, limite les droits du fichier à son propriétaire |

Puis dites à Git de l'ignorer :

```exec
cd ~/byte-layers/ansible/web && printf '.vault-pass\n' >> .gitignore
```

`>>` ajoute la ligne à la fin de `.gitignore`, sans écraser ce qu'il contient. Vérifiez que Git ne voit plus le fichier :

```exec
cd ~/byte-layers/ansible/web && git status --short --ignored
```

`.vault-pass` apparaît précédé de `!!` : il est ignoré, aucun `git add .` ne l'embarquera.

```verify
D=~/byte-layers/ansible/web
[ -s "$D/.vault-pass" ] || { echo "Pas de passphrase dans $D/.vault-pass."; exit 1; }
git -C "$D" check-ignore -q .vault-pass || { echo ".vault-pass n'est pas ignoré par Git : ajoutez la ligne .vault-pass à $D/.gitignore."; exit 1; }
echo "La passphrase existe, et Git l'ignore."
```

## 02.2 - Chiffrer le mot de passe de l'administrateur

<!-- goal: secure, run -->

La commande `ansible-vault encrypt_string` chiffre une seule valeur et l'affiche sous la forme d'une variable YAML, prête à coller. Ajoutez-la directement à la fin des variables du groupe :

```exec
cd ~/byte-layers/ansible/web && ansible-vault encrypt_string --vault-password-file .vault-pass 'S3cr3t-Pwd' --name 'admin_password' >> group_vars/web.yml
```

| Morceau | Rôle |
|---|---|
| `--vault-password-file .vault-pass` | lit la passphrase dans ce fichier ; sans l'option, la commande la demande au clavier |
| `'S3cr3t-Pwd'` | la valeur à chiffrer, le mot de passe de la page |
| `--name 'admin_password'` | le nom de la variable à produire |
| `>> group_vars/web.yml` | ajoute le résultat à la fin du fichier de variables |

Ouvrez `group_vars/web.yml` : la fin ressemble à ceci, avec un autre bloc de chiffres.

```yaml
admin_password: !vault |
          $ANSIBLE_VAULT;1.1;AES256
          35653165333063613738376537366331646161323562333766313934623433363662643938383837
          ...
```

L'étiquette `!vault` dit à Ansible que la valeur est chiffrée ; `$ANSIBLE_VAULT;1.1;AES256` donne le format et l'algorithme. Dans un playbook, on l'utilise comme n'importe quelle variable, `{{ admin_password }}` : Ansible la déchiffre au moment de s'en servir.

⚖️ Le mot de passe en clair est passé dans la ligne de commande : il reste dans l'historique de votre shell. Pour un vrai secret, lancez `ansible-vault encrypt_string --vault-password-file .vault-pass --stdin-name admin_password` et tapez la valeur, puis Ctrl+D : elle ne s'écrit nulle part.

📖 [Chiffrer des variables avec encrypt_string](https://docs.ansible.com/ansible/latest/vault_guide/vault_encrypting_content.html#encrypting-individual-variables-with-ansible-vault)

```verify
F=~/byte-layers/ansible/web/group_vars/web.yml
grep -q '^admin_password: !vault' "$F" || { echo "group_vars/web.yml : il manque la variable admin_password chiffrée (!vault)."; exit 1; }
grep -q 'S3cr3t-Pwd' "$F" && { echo "group_vars/web.yml contient le mot de passe en clair : retirez la ligne."; exit 1; }
echo "Le mot de passe est chiffré dans les variables du groupe."
```

## 02.3 - Relire la valeur déchiffrée

<!-- goal: run, observe -->

🧪 Le module `debug` affiche la valeur telle qu'Ansible la voit à l'exécution, une fois déchiffrée :

```exec
cd ~/byte-layers/ansible/web && ansible web -m ansible.builtin.debug -a 'var=admin_password' --vault-password-file .vault-pass
```

`"admin_password": "S3cr3t-Pwd"` : avec la passphrase, Ansible lit le secret. Relancez sans `--vault-password-file` : Ansible refuse, `Attempting to decrypt but no vault secrets found`.
