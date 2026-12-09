---
title: "04 - Lancer le playbook avec la passphrase"
description: "Trois expériences : lancer sans passphrase, puis avec ; tester la page sans et avec identifiant ; voir ce que Git versionnerait. Puis où ranger la passphrase en CI."
---

Le playbook a besoin de la passphrase pour déchiffrer `admin_password`. Trois expériences montrent ce qui se passe sans elle, avec elle, et ce qui entrerait dans Git.

## 04.1 - Lancer sans passphrase, puis avec

<!-- goal: run, observe -->

🧪 Lancez le playbook comme d'habitude, sans rien de plus :

```exec
cd ~/byte-layers/ansible/web && ansible-playbook site.yml
```

Il échoue sur la tâche qui utilise le secret, et sur elle seulement : Ansible ne déchiffre une valeur qu'au moment de s'en servir.

```text
TASK [Créer le compte admin] ***************************************************
[ERROR]: Task failed: Finalization of task args for 'community.general.htpasswd' failed: Error while resolving value for 'password': Error rendering template: Attempt to use undecryptable variable: Attempting to decrypt but no vault secrets found.
```

Relancez en donnant la passphrase par son fichier :

```exec
cd ~/byte-layers/ansible/web && ansible-playbook site.yml --vault-password-file .vault-pass
```

Le récap n'a plus d'échec : passlib est installé, le compte est créé, le site Apache a changé et le handler le recharge. L'autre façon, `--ask-vault-pass`, demande la passphrase au clavier : pratique à la main, impossible dans un pipeline.

```verify
docker exec layers-web1 test -f /etc/apache2/.htpasswd || { echo "Le fichier /etc/apache2/.htpasswd n'existe pas dans layers-web1 : lancez ansible-playbook site.yml --vault-password-file .vault-pass."; exit 1; }
docker exec layers-web1 grep -q '^admin:' /etc/apache2/.htpasswd || { echo "Le compte admin n'est pas dans /etc/apache2/.htpasswd : relancez le playbook avec la passphrase."; exit 1; }
echo "Le compte admin est créé sur la cible."
```

## 04.2 - Tester la page sans et avec identifiant

<!-- goal: observe -->

🧪 Demandez la page sans identifiant, en n'affichant que le code HTTP :

```exec
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:28081
```

`401` : Apache refuse, il faut s'authentifier. Avec le compte et le mot de passe :

```exec
curl -u admin:S3cr3t-Pwd http://127.0.0.1:28081
```

`-u` envoie l'identifiant et le mot de passe ; la page s'affiche. Ouvrez http://127.0.0.1:28081 dans votre navigateur : il demande l'identifiant avant d'afficher la page.

```verify
code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 5 http://127.0.0.1:28081/ || true)
[ "$code" = "401" ] || { echo "Sans identifiant, la page répond $code au lieu de 401 : relancez le playbook avec la passphrase."; exit 1; }
curl -s --max-time 5 -u admin:S3cr3t-Pwd http://127.0.0.1:28081/ | grep -q '<h1>' || { echo "Avec admin:S3cr3t-Pwd, la page ne s'affiche pas : vérifiez le mot de passe chiffré en 02.2."; exit 1; }
echo "La page est protégée par le mot de passe du coffre."
```

## 04.3 - Voir ce que Git versionnerait

<!-- goal: secure, observe -->

🧪 Ajoutez tout le dossier à l'index de Git, puis listez ce qui serait commité :

```exec
cd ~/byte-layers/ansible/web && git add . && git status --short
```

`.vault-pass` n'y est pas ; `group_vars/web.yml` y est, mais il ne contient que la valeur chiffrée. Cherchez le mot de passe en clair dans tout ce que Git suivrait :

```exec
cd ~/byte-layers/ansible/web && git grep -c 'S3cr3t-Pwd' || echo "absent"
```

`git grep` cherche dans les fichiers suivis par Git ; `|| echo "absent"` affiche « absent » quand il ne trouve rien. Vous pourriez pousser ce dépôt : le secret n'en sortirait que chiffré.

```verify
cd ~/byte-layers/ansible/web 2>/dev/null || exit 1
git ls-files --error-unmatch .vault-pass >/dev/null 2>&1 && { echo ".vault-pass est suivi par Git : git rm --cached .vault-pass, et vérifiez .gitignore."; exit 1; }
git ls-files --error-unmatch group_vars/web.yml >/dev/null 2>&1 || { echo "group_vars/web.yml n'est pas dans l'index : lancez git add ."; exit 1; }
git grep -q 'S3cr3t-Pwd' && { echo "Le mot de passe en clair est dans un fichier suivi par Git : retirez-le."; exit 1; }
echo "Git ne verrait que le secret chiffré."
```

⚖️ Dans un pipeline, personne ne tape de passphrase. On la range dans une **variable CI/CD masquée**, et de préférence de **type File** : GitLab écrit alors la valeur dans un fichier temporaire, et la variable contient le chemin de ce fichier, exactement ce qu'attend `--vault-password-file`. Avec une variable `ANSIBLE_VAULT_PASSWORD_FILE` de type File :

```yaml
configurer:
  script:
    - ansible-playbook site.yml --vault-password-file "$ANSIBLE_VAULT_PASSWORD_FILE"
```

Aucun `echo` de la passphrase dans un fichier du job, rien à effacer après. Ansible lit aussi la variable d'environnement `ANSIBLE_VAULT_PASSWORD_FILE` seule, sans l'option.

📖 [GitLab : variables de type File](https://docs.gitlab.com/ci/variables/#use-file-type-cicd-variables) · [Fournir la passphrase](https://docs.ansible.com/ansible/latest/vault_guide/vault_using_encrypted_content.html#passing-a-single-password)

## Récap

- **Ansible Vault** chiffre une valeur (`ansible-vault encrypt_string`) ou un fichier entier ; l'étiquette `!vault` marque une valeur chiffrée, qu'on utilise comme toute variable.
- La valeur chiffrée peut entrer dans Git ; la **passphrase** jamais : un fichier ignoré par `.gitignore`, `--ask-vault-pass` au clavier, ou une variable CI de type File.
- Ansible ne déchiffre qu'au moment de s'en servir : sans passphrase, seule la tâche qui utilise le secret échoue.
- `--vault-password-file` lit la passphrase dans un fichier.
- `requirements.yml` déclare les collections d'un projet ; `ansible-galaxy collection install -r requirements.yml` les installe.
- Le module `community.general.htpasswd` crée un compte d'authentification Basic ; il demande passlib sur la cible.

Le dossier et le conteneur `layers-web1` restent pour le lab [Structurer un projet Ansible en rôles](https://byte-layers.com/fr/labs/ansible-roles).
