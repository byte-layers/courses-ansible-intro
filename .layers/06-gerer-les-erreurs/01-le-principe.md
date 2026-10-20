---
title: "Le principe"
description: "Trois sections, comme un try / catch / finally"
---

## Trois sections

Un **block** regroupe des tâches. On peut lui adjoindre deux sections, qui rappellent le
`try / catch / finally` de nombreux langages :

| Section | Quand ses tâches s'exécutent | Usage typique |
|---|---|---|
| `block` | toujours, dans l'ordre, jusqu'à la première tâche en échec | le travail lui-même |
| `rescue` | **seulement si** une tâche du `block` a échoué | revenir en arrière, prévenir, nettoyer |
| `always` | **dans tous les cas**, après le `block` ou après le `rescue` | tracer, libérer une ressource |

Voici leur forme, sur un exemple réduit :

```yaml
# Exemple : la forme d'un block, avec ses deux sections
- name: Une opération à risque
  block:
    - name: Première étape
      ansible.builtin.command: /usr/local/bin/etape1
    - name: Seconde étape
      ansible.builtin.command: /usr/local/bin/etape2
  rescue:
    - name: Annuler
      ansible.builtin.command: /usr/local/bin/annuler
  always:
    - name: Tracer
      ansible.builtin.debug:
        msg: "Opération terminée"
```

Trois points de syntaxe : le `block` peut porter un `name`, comme une tâche ; ses tâches sont
indentées sous `block:` ; enfin, `rescue:` et `always:` sont au **même niveau** que `block:`.

> 📖 [Blocks](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_blocks.html)

## Savoir ce qui a échoué

Dans le `rescue`, Ansible fournit deux variables sur l'échec qui l'a déclenché :

| Variable | Contenu |
|---|---|
| `ansible_failed_task` | la tâche en échec ; `ansible_failed_task.name` donne son nom |
| `ansible_failed_result` | le résultat de cette tâche : `rc`, `stderr`, `msg`… |

Un message comme `"La tâche {{ ansible_failed_task.name }} a échoué"` rend un retour arrière
lisible dans un journal.

## Un échec rattrapé n'est plus un échec

C'est le point le plus important du chapitre : quand le `rescue` se termine sans erreur, Ansible
considère que l'échec a été **traité**. Le playbook **continue**, et le récapitulatif compte la
machine dans `rescued`, pas dans `failed`. Voici par exemple le récapitulatif que vous obtiendrez à
l'étape suivante, après un retour arrière réussi :

```text
layers-web6                : ok=6    changed=4    unreachable=0    failed=0    skipped=0    rescued=1    ignored=0
```

C'est exactement ce qu'on veut pour un retour arrière réussi. Mais un `rescue` qui se contente d'un
message, sans rien réparer, **masque** une vraie panne : le playbook se termine « en vert » sur une
machine cassée. Un `rescue` doit donc réparer, ou bien échouer à son tour, avec le module
`ansible.builtin.fail`, pour que la panne reste visible.

## Les autres façons de traiter un échec

Deux autres outils, plus simples, portent sur une seule tâche ; le tableau les compare à `block` :

| Outil | Ce qu'il fait | Quand l'utiliser |
|---|---|---|
| `ignore_errors: true` | la tâche peut échouer, le playbook continue (`ignored=1`) | une tâche vraiment facultative ; à manier avec précaution, car elle ne répare rien |
| `failed_when:` | redéfinit ce qu'est un échec (par exemple, un code retour 2 accepté) | une commande dont le code retour ne suit pas la convention 0 = succès |
| `block` / `rescue` / `always` | plusieurs tâches, avec un plan B et un nettoyage | une opération en plusieurs étapes, à annuler proprement si l'une échoue |

Vous avez déjà croisé `failed_when` au chapitre 2, dans la tâche qui teste la présence de Python.

## Testez-vous

```quiz
title: block, rescue, always — entraînement
tracksProgress: false
showNotice: false
questions:
  - prompt: Quand les tâches de la section rescue s'exécutent-elles ?
    answers:
      - "Toujours, après le block"
      - "Seulement si une tâche du block a échoué"
      - "Seulement si toutes les tâches du block ont réussi"
    correct: 2
    explanation: |
      `rescue` est le plan B : il ne s'exécute que sur un échec dans le `block`. C'est `always`
      qui s'exécute dans tous les cas.
  - prompt: Un block échoue, son rescue réussit. Que montre le PLAY RECAP pour cette machine ?
    answers:
      - "failed=1"
      - "rescued=1 et failed=0, et le playbook continue"
      - "ignored=1"
    correct: 2
    explanation: |
      Un échec rattrapé est considéré comme traité : la machine passe dans `rescued`, et le
      playbook continue.
  - prompt: Quelle variable donne le nom de la tâche qui a déclenché le rescue ?
    answers:
      - "ansible_failed_task.name"
      - "ansible_rescue.name"
      - "item.name"
    correct: 1
    explanation: |
      `ansible_failed_task` décrit la tâche en échec ; `ansible_failed_result`, son résultat.
```
