"""Scènes 2D (kit plan) du bit « Terraform et Ansible face à la même machine » (terraform-vs-ansible).

Exemple propre au bit : une machine virtuelle chez un fournisseur de cloud, étiquetée role=web.
Chaque étape montre les deux outils côte à côte : Terraform à gauche, Ansible à droite.

Dessin, une sorte = un dessin :
- Terraform = `v` ; Ansible = `b` ; ce que l'outil retient (le state) = `y` ;
- une machine du cloud = `node` neutre ; conforme = `g` ; écart, suppression = `r`.
Kit plan : x vers la droite, y vers le bas, unités de 28 px ; un enfant (in) est relatif au centre du parent.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from plan import ent
from scene_kit import L, scene, send, wait, write


def sides(p, first=False):
    """Deux plateaux côte à côte : Terraform (gauche), Ansible (droite), chacun avec son outil."""
    return [
        ent(f"{p}-tf", "layer", (-8, 0), (14, 14), "n", title="avec Terraform" ),
        ent(f"{p}-tft", "node", (0, -3.6), (11, 2.6), "v", parent=f"{p}-tf", title="Terraform",
            sub="déclaratif, avec state" if first else None),
        ent(f"{p}-an", "layer", (8, 0), (14, 14), "n", title="avec Ansible"),
        ent(f"{p}-ant", "node", (0, -3.6), (11, 2.6), "b", parent=f"{p}-an", title="Ansible",
            sub="tâches dans l'ordre, sans state" if first else None),
    ]


def vm(p, side, y=3.6, sub=None, tone="n", title="machine"):
    return ent(f"{p}-{side}vm", "node", (0, y), (11, 2.6), tone, parent=f"{p}-{side}", title=title, sub=sub)

# ---------- 1. créer
a = sides("a", first=True) + [
    ent("a-state", "node", (0, 0), (11, 2.6), "y", parent="a-tf", title="state", sub="id de la machine : i-0a1…"),
    ent("a-tag", "node", (0, 0), (11, 2.6), "b", parent="a-an", title="recherche par étiquette", sub="role=web, exact_count: 1"),
    vm("a", "tf"), vm("a", "an"),
]
step_a = {
    "id": "create", "label": "Créer", "title": "Créer la même machine",
    "body": ["Une machine role=web, créée par chacun des deux outils."],
    "show": ["a-tf", "a-tft", "a-an", "a-ant"],
    "script": [
        wait(700),
        scene(say="Terraform crée la machine.", show=["a-tfvm"], link=[L("a-tft", "a-tfvm")]),
        send(["a-tft", "a-tfvm"], label="créer", reply="i-0a1…", explain=["Il demande la machine au cloud…", "…qui lui rend son identifiant."]),
        scene(say="Il **note cet identifiant** dans son **state**.", show=["a-state"], link=[L("a-tfvm", "a-state")]),
        wait(700),
        scene(say="Ansible n'a pas de state : il **cherche** d'abord les machines qui portent l'étiquette.",
              show=["a-tag"], link=[L("a-ant", "a-tag")]),
        wait(600),
        scene(say="Aucune trouvée : il en crée une, pour qu'il y en ait **exactement une**.",
              show=["a-anvm"], link=[L("a-tag", "a-anvm")]),
        send(["a-tag", "a-anvm"], label="créer"),
        wait(700),
        scene(say="On relance les deux outils.", set=[{"id": "a-tfvm", "sub": "relance"}, {"id": "a-anvm", "sub": "relance"}]),
        send(["a-tft", "a-tfvm"], label="relancer", reply="déjà là", explain=["Terraform lit son state : la machine existe…", "…rien à créer."]),
        send(["a-ant", "a-tag", "a-anvm"], label="role=web ?", reply="1 trouvée", explain=[
            "Ansible cherche l'étiquette…", "…dans le cloud…", "…en trouve une : `exact_count: 1` est satisfait."]),
        scene(say="**Aucune nouvelle machine**, par deux chemins différents.",
              set=[{"id": "a-tfvm", "tone": "g", "sub": "déjà là"}, {"id": "a-anvm", "tone": "g", "sub": "déjà là"}]),
        wait(3000),
    ],
}

# ---------- 2. prévoir un changement
b = sides("b") + [
    ent("b-plan", "node", (0, 0), (11, 2.6), "v", parent="b-tf", title="terraform plan", sub="1 à modifier : le type"),
    ent("b-check", "node", (0, 0), (11, 2.6), "b", parent="b-an", title="mode check", sub="--check --diff : simule"),
    vm("b", "tf", sub="type : petit"), vm("b", "an", sub="type : petit"),
]
step_b = {
    "id": "change", "label": "Changer", "title": "Voir le changement avant de l'appliquer",
    "body": ["On demande une machine plus grande."],
    "show": ["b-tf", "b-tft", "b-an", "b-ant", "b-tfvm", "b-anvm"],
    "script": [
        wait(700),
        scene(say="Terraform compare code, state et cloud : le **plan** annonce chaque changement.",
              show=["b-plan"], link=[L("b-tft", "b-plan"), L("b-plan", "b-tfvm")]),
        wait(700),
        scene(say="Ansible simule avec `--check --diff`, **tâche par tâche**, quand le module sait le faire.",
              show=["b-check"], link=[L("b-ant", "b-check"), L("b-check", "b-anvm")]),
        wait(700),
        send(["b-plan", "b-tfvm"], label="apply", explain=["On applique le plan."]),
        send(["b-check", "b-anvm"], label="relancer", explain=["On relance le playbook, sans `--check`."]),
        scene(say="Les deux machines changent de taille.",
              set=[{"id": "b-tfvm", "tone": "g", "sub": "type : moyen"}, {"id": "b-anvm", "tone": "g", "sub": "type : moyen"}]),
        wait(3000),
    ],
}

# ---------- 3. la dérive
c = sides("c") + [
    ent("c-hand", "node", (0, 10.5), (9, 2.4), "n", title="geste dans la console", sub="quelqu'un ouvre un port"),
    ent("c-orphan", "node", (0, 10.5), (9, 2.4), "n", title="ressource créée à la main", sub="dans aucun code"),
    ent("c-plan", "node", (0, 0), (11, 2.6), "v", parent="c-tf", title="terraform plan", sub="montre l'écart"),
    ent("c-run", "node", (0, 0), (11, 2.6), "b", parent="c-an", title="relance du playbook", sub="corrige l'écart"),
    vm("c", "tf", sub="port 22 seul", tone="g"), vm("c", "an", sub="port 22 seul", tone="g"),
]
step_c = {
    "id": "drift", "label": "Dérive", "title": "Quand quelqu'un touche à la main",
    "body": ["Un port ouvert dans la console du cloud, hors de tout outil."],
    "show": ["c-tf", "c-tft", "c-an", "c-ant", "c-tfvm", "c-anvm"],
    "script": [
        wait(700),
        scene(say="Un geste à la main ouvre un port sur les deux machines : c'est une **dérive**.", show=["c-hand"],
              link=[L("c-hand", "c-tfvm"), L("c-hand", "c-anvm")],
              set=[{"id": "c-tfvm", "tone": "r", "sub": "port 22 + 8080"}, {"id": "c-anvm", "tone": "r", "sub": "port 22 + 8080"}]),
        wait(700),
        scene(say="Le **plan** de Terraform la montre **avant** d'agir : on décide de la garder ou de l'annuler.",
              show=["c-plan"], link=[L("c-tft", "c-plan"), L("c-plan", "c-tfvm")]),
        wait(700),
        send(["c-plan", "c-tfvm"], label="apply", explain=["On l'annule : `terraform apply` remet la règle décrite dans le code."]),
        scene(say="La machine de Terraform n'a plus que le port 22.", set=[{"id": "c-tfvm", "tone": "g", "sub": "port 22 seul"}]),
        wait(700),
        scene(say="Côté Ansible, on relance simplement le playbook.", show=["c-run"], link=[L("c-ant", "c-run"), L("c-run", "c-anvm")]),
        send(["c-run", "c-anvm"], label="tâches", explain=["Il remet l'état voulu ; le récap dit seulement **changed**, sans dire ce qui avait dérivé."]),
        scene(say="La machine d'Ansible n'a plus que le port 22.", set=[{"id": "c-anvm", "tone": "g", "sub": "port 22 seul"}]),
        wait(700),
        scene(say="Les deux ne voient que ce qu'ils gèrent : une ressource **créée à la main**, dans aucun code, leur échappe.",
              unlink=[{"from": "c-hand", "to": "c-tfvm"}, {"from": "c-hand", "to": "c-anvm"}], hide=["c-hand"], show=["c-orphan"]),
        wait(3000),
    ],
}

# ---------- 4. détruire
d = sides("d") + [
    ent("d-destroy", "node", (0, 0), (11, 2.6), "v", parent="d-tf", title="terraform destroy", sub="lit le state"),
    ent("d-inverse", "node", (0, 0), (11, 2.6), "b", parent="d-an", title="play inverse", sub="state: absent, écrit à la main"),
    vm("d", "tf", tone="g"), vm("d", "an", tone="g"),
]
step_d = {
    "id": "destroy", "label": "Détruire", "title": "Tout enlever",
    "body": ["La machine ne sert plus : on la supprime."],
    "show": ["d-tf", "d-tft", "d-an", "d-ant", "d-tfvm", "d-anvm"],
    "script": [
        wait(700),
        scene(say="Terraform sait ce qu'il a créé : `destroy` lit le **state** et supprime tout.",
              show=["d-destroy"], link=[L("d-tft", "d-destroy"), L("d-destroy", "d-tfvm")]),
        wait(600),
        send(["d-destroy", "d-tfvm"], label="supprimer"),
        scene(say="La machine disparaît.", set=[{"id": "d-tfvm", "tone": "r", "sub": "supprimée"}]),
        wait(700),
        scene(say="Ansible n'a rien noté : on écrit un **play inverse**, ressource par ressource.",
              show=["d-inverse"], link=[L("d-ant", "d-inverse"), L("d-inverse", "d-anvm")]),
        wait(600),
        send(["d-inverse", "d-anvm"], label="state: absent"),
        scene(say="Ce qui manque au play inverse **reste** dans le cloud, et se paie.",
              set=[{"id": "d-anvm", "tone": "r", "sub": "supprimée, si le play est complet"}]),
        wait(3000),
    ],
}

# ---------- 5. l'inventaire
e_ents = [
    ent("e-tf", "node", (-10, -6), (10, 2.6), "v", title="Terraform", sub="crée la machine"),
    ent("e-out", "node", (-14, 0), (10, 2.6), "v", title="inventaire généré", sub="écrit depuis le state"),
    ent("e-cloud", "layer", (0, 8), (14, 4.5), "n", title="cloud"),
    ent("e-vm", "node", (0, 0.6), (10, 2.4), "n", parent="e-cloud", title="machine", sub="role=web, 15.236.…"),
    ent("e-plug", "node", (10, 0), (10, 2.6), "b", title="inventaire dynamique", sub="plugin aws_ec2"),
    ent("e-an", "node", (10, -6), (10, 2.6), "b", title="Ansible", sub="configure la machine"),
]
step_e = {
    "id": "inventory", "label": "Inventaire", "title": "Qui dit à Ansible où est la machine",
    "body": ["Une machine créée dans le cloud n'a pas d'adresse connue d'avance."],
    "show": ["e-tf", "e-an", "e-cloud", "e-vm"],
    "links": [L("e-tf", "e-vm")],
    "script": [
        wait(700),
        scene(say="Première façon : Terraform **écrit l'inventaire** à partir de son state.",
              show=["e-out"], link=[L("e-tf", "e-out"), L("e-out", "e-an")]),
        wait(800),
        scene(say="Seconde façon : un **inventaire dynamique** interroge le cloud à chaque lancement.",
              show=["e-plug"], link=[L("e-plug", "e-vm"), L("e-plug", "e-an")]),
        wait(600),
        send(["e-plug", "e-vm"], label="role=web ?", reply="trouvée", explain=[
            "Il demande au cloud les machines qui portent l'**étiquette**…", "…même créées à la main."]),
        scene(say="La machine est dans l'inventaire.", set=[{"id": "e-vm", "tone": "g"}]),
        wait(600),
        send(["e-plug", "e-an"], label="liste des machines", explain=[
            "L'inventaire rend à Ansible la liste des machines, qu'il joint ensuite en **SSH**."]),
        wait(3000),
    ],
}

lesson = {
    "format": "bl-scenes/0.3", "id": "terraform-vs-ansible", "title": "Terraform et Ansible face à la même machine", "lang": "fr", "kit": "plan",
    "legend": [{"tone": "v", "label": "Terraform"}, {"tone": "b", "label": "Ansible"}, {"tone": "y", "label": "state"},
               {"tone": "g", "label": "conforme"}, {"tone": "r", "label": "écart, supprimé"}],
    "entities": a + b + c + d + e_ents,
    "steps": [step_a, step_b, step_c, step_d, step_e],
}
write(lesson, *outputs(HERE, "terraform-vs-ansible.scene.json", "terraform-vs-ansible"))
