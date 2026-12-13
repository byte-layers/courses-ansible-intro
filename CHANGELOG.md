# Changelog

Un tag = une version publiée sur byte-layers.com.

## 2026-12-13 — stack « Introduction à Ansible » v3 : niveau débutant

- `level: beginner` au lieu de `intermediate` (décision de Boris) : la stack s'ouvre par des bits et des labs débutants ; les contenus gardent leur propre niveau (labs Vault, rôles et EC2 en intermédiaire).
- Forme seule : `layers-check --strict`, pas de rejeu.

## 2026-12-13 — `ansible-aws-ec2` v2 : verbe `deploy` au contrat

- `deploy` ajouté aux `goal_verbs` (décision de Boris : créer une machine sur AWS et y livrer Apache n'avaient pas de verbe).
- Marqueurs `goal` : 02.3 (création), 05.2 (configuration et page servie), 06.1 (deux serveurs). La destruction (07.2) reste `run, observe` : `deploy` veut dire livrer, pas retirer.
- Forme seule (contrat et marqueurs, rien de visible pour l'apprenant) : `layers-check --strict`, relecture des parties modifiées par un agent neuf, pas de rejeu.

## 2026-12-13 — `ansible-aws-ec2` v1 et stack « Introduction à Ansible » v2

`ansible-aws-ec2` réécrit en `exercise: given` (contrat validé par Boris le 2026-12-13) : fichiers donnés, quatre
blancs `____`, une 🧪 par partie, étape 06 « deux machines » sur une consigne seule ; étape Terraform retirée (renvoi au
lab Terraform). Refonte : relecture notée double (grille v9, 84,2 et 91,2), corrections appliquées, rejeu entier sur
AWS à la suite des labs 1-4 (utilisateur jetable de 4.aws-intro, détruit après), 0 échec, registre complet ; rôle
refait rejoué aussi sur un conteneur `debian:12` neuf. Défauts réels trouvés au rejeu et corrigés : `connection: local`
et `ansible_python_interpreter` pour `-i localhost,`, `~/.ssh` absent, `ec2_tags` (amazon.aws ≥ 11.2), pas de paquet
`python3-passlib` sur Amazon Linux 2023 (pip), cache apt pour Debian, `network` déprécié (`network_interfaces`).

Stack v2 : le lab revient dans la couche 5, « Dans le cloud » ; tag `aws` et prérequis AWS remis ; rattrapage « Lab 5 »
vérifié (la passphrase déchiffre la solution publiée du lab 4).

## 2026-12-09 — stack « Introduction à Ansible », v1

`stacks/ansible-essentials` publiée sous le titre « Introduction à Ansible » (demande de Boris) : les quatre bits et
les labs 1 à 4 déjà en ligne. `ansible-aws-ec2` en est retiré tant qu'il n'est pas rejoué sur AWS ; la couche 5
devient « Et Terraform ? » avec le seul bit `terraform-vs-ansible`, et le rattrapage perd sa section « Lab 5 » (à
remettre avec le lab, en v2). Forme seule : aucun geste ni contenu changé, pas de rejeu.

## 2026-12-09 — huit contenus du stack ansible-essentials, v1

Tags `configuration-management/v1`, `ansible-execution-model/v1`, `secrets-management/v1`, `terraform-vs-ansible/v1`,
`ansible-first-playbook/v1`, `ansible-variables-templates/v1`, `ansible-vault/v1`, `ansible-roles/v1`. Nouveaux contenus :
relecture notée complète par un agent indépendant (grille v6) puis corrections, rejeu entier des labs 1 à 4 enchaînés
depuis un dossier vide (0 échec hors échecs voulus, registres de gestes complets), scènes validées et capturées image
par image. Notes avant corrections : bits 75 / 73,3 / 81,7 / 85 ; labs 80 / 76,7 / 73,7 / 77,2.

Non publiés : `ansible-aws-ec2` (jamais rejoué sur AWS, clé absente ; deux captures à prendre) et le stack, qui
l'inclut.

## Stack ansible-essentials v1 — à venir

Nouveau stack, tiré du J3-ANSIBLE de la formation GitOps (aelion-gitops-2606), plan et contrats validés par Boris le
2026-12-09 (`lake/silver/2026-12-08-ansible-j3`). Quatre bits (`configuration-management`, `ansible-execution-model`,
`secrets-management`, `terraform-vs-ansible`) et cinq labs (`ansible-first-playbook`, `ansible-variables-templates`,
`ansible-vault`, `ansible-roles`, `ansible-aws-ec2`), au format « lab clé en main » : labs 1-2 donnés, 3-4 à
compléter, 5 à écrire.
