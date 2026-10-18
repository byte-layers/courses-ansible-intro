---
title: "L'idempotence en action"
description: "Rejouer sans rien changer, corriger une dérive, et l'absence de destroy"
---

## Rejouer le playbook

Le serveur est configuré. Que se passe-t-il si vous relancez **exactement** le même playbook ?

```exec
label: Relancer site.yml
---
ansible-playbook -i atelier/apache/inventory.ini atelier/apache/site.yml
```

Le récapitulatif affiche cette fois **`changed=0`** :

```text
layers-web1                : ok=4    changed=0    unreachable=0    failed=0    skipped=0    ...
```

Chaque module a comparé l'état voulu à l'état réel, les a trouvés identiques, et n'a rien fait.
C'est l'**idempotence** : rejouer un playbook est **sûr**, on peut le relancer autant de fois
qu'on veut, il ne fait que le nécessaire. C'est la propriété qui rend Ansible fiable.

```acknowledge
J'obtiens changed=0 au second passage
```

## Corriger une dérive

En production, quelqu'un modifie parfois un serveur à la main : on parle de **dérive**
(*drift*). Simulez-en une en supprimant la page d'accueil directement dans le conteneur :

```exec
label: Supprimer la page à la main
---
docker exec layers-web1 rm -f /var/www/html/index.html && echo "page supprimée"
```

Relancez le playbook :

```exec
label: Relancer site.yml après la dérive
---
ansible-playbook -i atelier/apache/inventory.ini atelier/apache/site.yml
```

Seule la tâche « Page d'accueil » est marquée `changed`, et le récapitulatif affiche
`changed=1` : Ansible a **remis** le fichier manquant, sans toucher au reste.

```verify
body=$(curl -s --max-time 3 http://127.0.0.1:28081/ || true)
# Cette vérification constate l'état final (la page est là), pas le passage par la dérive
case "$body" in
  *"Configuré par Ansible"*) echo "la page est en place sur 127.0.0.1:28081" ;;
  *) echo "la page n'est pas revenue : relancez site.yml"; exit 1 ;;
esac
```

## Idempotence ou state : deux modèles

Si vous connaissez Terraform, la comparaison est éclairante, car les deux outils évitent de
refaire le travail par des mécanismes opposés :

| | **Terraform** | **Ansible** |
|---|---|---|
| Mémoire | un **state** : la liste de ce qu'il a créé | **aucun state** |
| Avant d'agir | compare le code, le state et la réalité, puis **montre** l'écart (`plan`) | vérifie la réalité **tâche par tâche**, et corrige |
| Face à une dérive | la **montre** dans le plan, avant d'agir | la **corrige** en rejouant ; seul un `changed` la trahit après coup |
| Périmètre | tout ce qu'il gère, car il en connaît la liste | **seulement** ce que le playbook déclare |
| Pour tout défaire | `terraform destroy` | **pas d'équivalent** |

Aucun des deux n'est « meilleur » : ce sont deux modèles. Terraform excelle à **voir** la dérive
sur un périmètre maîtrisé ; Ansible à la **corriger** par ré-affirmation. Pour voir une dérive
sans la corriger, Ansible propose un mode à blanc : `ansible-playbook --check --diff` annonce ce
qu'il changerait, sans rien toucher. Mais un paquet installé
à la main hors du playbook, Ansible l'ignore complètement.

L'absence de `destroy` a une conséquence pratique : pour retirer quelque chose avec Ansible, on
écrit des **tâches inverses explicites** (`state: absent`, un service `stopped`), souvent dans un
playbook dédié comme `uninstall.yml`. Dans ce cours, les cibles sont des conteneurs jetables :
on les supprimera simplement avec `docker rm -f`.

## Testez-vous

```quiz
title: Idempotence — entraînement
tracksProgress: false
showNotice: false
questions:
  - prompt: Au second passage du playbook, le récapitulatif affiche changed=0. Qu'est-ce que cela prouve ?
    answers:
      - "Que le playbook n'a pas été exécuté"
      - "Que toutes les tâches ont trouvé la cible déjà dans l'état voulu"
      - "Qu'une erreur a été ignorée"
    correct: 2
    explanation: |
      Les tâches ont bien tourné (`ok=4`), mais aucune n'a eu besoin d'agir. C'est l'idempotence.
  - prompt: Quelqu'un installe le paquet vim à la main sur la cible. Que fait le prochain passage de site.yml ?
    answers:
      - "Il désinstalle vim, qui n'est pas dans le playbook"
      - "Il signale la dérive sans rien corriger"
      - "Rien : Ansible ne regarde que ce que le playbook déclare"
    correct: 3
    explanation: |
      Sans state, Ansible ne connaît que les tâches écrites. Ce qui n'y figure pas lui est
      invisible ; seul un `state: absent` explicite retirerait vim.
```
