"""Scènes 2D (kit plan) du bit « La gestion de configuration » (courses-ansible-intro/configuration-management).

Exemple propre au bit : des serveurs web qui doivent avoir nginx installé, un fichier site.conf et le service démarré.

Dessin, une sorte = un dessin :
- ce qui est écrit (l'état voulu) = `v` ; l'outil de configuration = `b` ;
- une machine = un plateau `layer` neutre qui porte ce qui y est installé ;
- un élément conforme = `g` ; un écart (absent, modifié, arrêté) = `r` ; ce qu'on fait remarquer passe en `y`.
Kit plan : x vers la droite, y vers le bas, unités de 28 px ; un enfant (in) est relatif au centre du parent.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from plan import ent
from scene_kit import L, scene, send, wait, write


def machine(p, at, title="serveur", sub=None, tone="r", states=("absent", "absent", "arrêté")):
    """Un serveur et ses trois éléments : le paquet, le fichier, le service."""
    pkg, conf, svc = states
    return [
        ent(f"{p}", "layer", at, (9, 9.5), "n", title=title, sub=sub),
        ent(f"{p}-pkg", "node", (0, -2), (7.5, 2.2), tone, parent=p, title="paquet nginx", sub=pkg),
        ent(f"{p}-conf", "node", (0, 0.6), (7.5, 2.2), tone, parent=p, title="site.conf", sub=conf),
        ent(f"{p}-svc", "node", (0, 3.2), (7.5, 2.2), tone, parent=p, title="service nginx", sub=svc),
    ]


def ok(p):
    return [{"id": f"{p}-pkg", "tone": "g", "sub": "installé"}, {"id": f"{p}-conf", "tone": "g", "sub": "à jour"},
            {"id": f"{p}-svc", "tone": "g", "sub": "démarré"}]


# ---------- 1. l'état voulu
a_ents = [
    ent("a-want", "node", (-10, -2), (8.5, 6), "v", title="état voulu", sub="nginx, site.conf, démarré",
        detail="Un fichier décrit ce que la machine **doit avoir** : un paquet installé, un fichier de configuration à jour, un service démarré."),
    ent("a-tool", "node", (-10, 5), (8.5, 3), "b", title="outil de configuration", sub="compare, puis corrige"),
] + machine("a-srv", (4, 1.5), sub="ce qui existe")
step_a = {
    "id": "desired", "label": "État voulu", "title": "Décrire l'état voulu d'une machine",
    "body": ["Un fichier décrit la machine ; un outil la rend conforme."],
    "show": ["a-want", "a-srv", "a-srv-pkg", "a-srv-conf", "a-srv-svc"],
    "script": [
        wait(700),
        scene(say="Le fichier décrit l'**état voulu** : nginx installé, son fichier à jour, le service démarré.",
              set=[{"id": "a-want", "tone": "y"}]),
        wait(500),
        scene(say="L'outil lit ce fichier, puis se connecte à la machine.", show=["a-tool"],
              link=[L("a-want", "a-tool"), L("a-tool", "a-srv")], set=[{"id": "a-want", "tone": "v"}]),
        send(["a-tool", "a-srv"], label="comparer", reply="3 écarts", explain=[
            "L'outil regarde ce qui existe sur la machine, élément par élément…", "…et trouve trois **écarts**."]),
        send(["a-tool", "a-srv"], label="corriger", explain=["Il corrige chacun, et seulement ce qui diffère."]),
        scene(say="La machine est **conforme** à l'état voulu.", set=ok("a-srv")),
        wait(3000),
    ],
}

# ---------- 2. la dérive de configuration
b_ents = [
    ent("b-want", "node", (-10, 0), (8, 4), "v", title="état voulu", sub="nginx 1.26, site.conf"),
    ent("b-tool", "node", (-10, 6), (8, 2.6), "b", title="outil de configuration"),
    ent("b-hand", "node", (14, -4), (7, 2.6), "r", title="geste à la main", sub="une connexion, une retouche"),
]
for k, y in enumerate((-8.2, 0, 8.2)):
    p = f"b-s{k + 1}"
    b_ents += [
        ent(p, "layer", (4, y), (8.5, 7.8), "n", title="serveur", sub=f"web{k + 1}"),
        ent(f"{p}-pkg", "node", (0, -0.5), (7, 2.2), "g", parent=p, title="nginx", sub="1.26"),
        ent(f"{p}-conf", "node", (0, 2.2), (7, 2.2), "g", parent=p, title="site.conf", sub="à jour"),
    ]
step_b = {
    "id": "drift", "label": "Dérive", "title": "Laisser dériver, puis rattraper",
    "body": ["Trois serveurs identiques au départ."],
    "show": ["b-want"] + [f"b-s{k}{s}" for k in (1, 2, 3) for s in ("", "-pkg", "-conf")],
    "script": [
        wait(700),
        scene(say="Trois serveurs **identiques**, conformes à l'état voulu.", set=[{"id": "b-want", "tone": "y"}]),
        wait(500),
        scene(say="Un jour, quelqu'un se connecte **à la main** au deuxième, pour dépanner.", show=["b-hand"],
              link=[L("b-hand", "b-s2-conf")], set=[{"id": "b-want", "tone": "v"}]),
        send(["b-hand", "b-s2-conf"], label="retoucher site.conf"),
        scene(say="Son fichier ne correspond plus à l'état voulu.", set=[{"id": "b-s2-conf", "tone": "r", "sub": "modifié à la main"}]),
        wait(600),
        scene(say="Plus tard, quelqu'un met à jour nginx **à la main** sur le troisième.",
              unlink=[{"from": "b-hand", "to": "b-s2-conf"}], link=[L("b-hand", "b-s3-pkg")],
              set=[{"id": "b-hand", "sub": "une mise à jour à la main"}]),
        send(["b-hand", "b-s3-pkg"], label="installer nginx 1.24"),
        scene(say="Il n'a plus la version voulue.", set=[{"id": "b-s3-pkg", "tone": "r", "sub": "1.24"}]),
        wait(500),
        scene(unlink=[{"from": "b-hand", "to": "b-s3-pkg"}], hide=["b-hand"]),
        wait(700),
        scene(say="Les serveurs ne sont plus identiques : c'est la **dérive de configuration**.",
              set=[{"id": "b-s2", "tone": "y"}, {"id": "b-s3", "tone": "y"}]),
        wait(700),
        scene(say="L'outil de configuration relit l'état voulu.", show=["b-tool"], link=[L("b-want", "b-tool")]),
        wait(500),
        scene(say="Il se connecte aux trois serveurs.", link=[L("b-tool", f"b-s{k}") for k in (1, 2, 3)]),
        send(["b-tool", "b-s2"], label="appliquer", explain=["Il compare chaque serveur à l'état voulu, et ne corrige que ce qui diffère."]),
        scene(say="Le fichier retouché est remis : un **écart** de moins.",
              set=[{"id": "b-s2", "tone": "n"}, {"id": "b-s2-conf", "tone": "g", "sub": "à jour"}]),
        send(["b-tool", "b-s3"], label="appliquer"),
        scene(say="nginx repasse en 1.26 : les serveurs sont de nouveau **identiques**.",
              set=[{"id": "b-s3", "tone": "n"}, {"id": "b-s3-pkg", "tone": "g", "sub": "1.26"}]),
        wait(3000),
    ],
}

# ---------- 3. provisionner, puis configurer
c_ents = [
    ent("c-prov", "node", (-10, -5), (8.5, 3), "b", title="provisionnement", sub="Terraform, Ansible ou un autre outil",
        detail="Le **provisionnement** crée l'infrastructure : machines, réseaux, disques. C'est historiquement le métier de **Terraform**, qui garde la liste de ce qu'il a créé ; **Ansible** sait aussi le faire, avec ses modules pour chaque cloud."),
    ent("c-conf", "node", (-10, 5), (8.5, 3), "b", title="gestion de configuration", sub="Ansible, Puppet, Salt",
        detail="La **gestion de configuration** règle l'intérieur des machines : paquets, fichiers, services, comptes."),
] + machine("c-srv", (4, 0), sub="une machine neuve", tone="n", states=("—", "—", "—"))
step_c = {
    "id": "provision", "label": "Deux métiers", "title": "Créer la machine, puis la remplir",
    "body": ["Deux métiers qui se suivent."],
    "show": ["c-prov"],
    "script": [
        wait(700),
        scene(say="Le **provisionnement** crée la machine : vide, avec son système.", show=["c-srv"],
              link=[L("c-prov", "c-srv", label="créer")]),
        wait(800),
        scene(say="La **gestion de configuration** la remplit : paquet, fichier, service.", show=["c-conf", "c-srv-pkg", "c-srv-conf", "c-srv-svc"],
              link=[L("c-conf", "c-srv", label="configurer")]),
        wait(400),
        send(["c-conf", "c-srv"], label="appliquer", explain=["Elle met chaque élément dans l'état voulu."]),
        scene(say="La machine est prête à servir.", set=ok("c-srv")),
        wait(800),
        scene(say="Une machine remplacée ? On recrée, puis on **reconfigure** avec le même fichier.",
              set=[{"id": "c-srv", "tone": "y"}]),
        wait(3000),
    ],
}

# ---------- 4. pull avec agent, push sans agent
d_ents = [
    ent("d-pull", "layer", (-8, 0), (15, 12), "n", title="pull", sub="Puppet, Chef : un agent par machine"),
    ent("d-master", "node", (0, -2.5), (11, 2.8), "b", parent="d-pull", title="serveur de configuration", sub="garde l'état voulu"),
    ent("d-m1", "node", (-3.6, 3), (6.6, 2.8), "g", parent="d-pull", title="machine", sub="agent installé",
        detail="Un **agent** est un programme installé et lancé en permanence sur la machine. Puppet et Chef fonctionnent ainsi."),
    ent("d-m2", "node", (3.6, 3), (6.6, 2.8), "g", parent="d-pull", title="machine", sub="agent installé"),
    ent("d-push", "layer", (8, 0), (15, 12), "n", title="push", sub="sans agent"),
    ent("d-ctrl", "node", (0, -2.5), (11, 2.8), "b", parent="d-push", title="poste de contrôle", sub="Ansible, le playbook",
        detail="Le **poste de contrôle** est la machine d'où l'on lance l'outil : un poste, ou un job de CI."),
    ent("d-p1", "node", (-3.6, 3), (6.6, 2.8), "g", parent="d-push", title="machine", sub="SSH, Python"),
    ent("d-p2", "node", (3.6, 3), (6.6, 2.8), "g", parent="d-push", title="machine", sub="SSH, Python"),
]
step_d = {
    "id": "pushpull", "label": "Pull, push", "title": "Tirer la configuration, ou la pousser",
    "body": ["Deux façons d'amener l'état voulu jusqu'aux machines."],
    "show": ["d-pull", "d-master", "d-m1", "d-m2", "d-push", "d-ctrl", "d-p1", "d-p2"],
    "links": [L("d-m1", "d-master"), L("d-m2", "d-master")],
    "script": [
        wait(700),
        send(["d-m1", "d-master"], label="ma config ?", reply="état voulu", explain=[
            "À gauche, l'**agent** de chaque machine demande sa configuration au serveur, à intervalle régulier…",
            "…et l'applique : la machine **tire** sa configuration (*pull*)."]),
        scene(say="À droite, pas d'agent : le **poste de contrôle** se connecte aux machines quand on le lance.",
              link=[L("d-ctrl", "d-p1"), L("d-ctrl", "d-p2", label="SSH")], set=[{"id": "d-ctrl", "tone": "y"}]),
        send(["d-ctrl", "d-p1"], label="tâches", reply="résultat", explain=[
            "Il **pousse** les tâches à faire (*push*), machine par machine…", "…et relit le résultat."]),
        scene(say="Sans agent, rien à installer ni à maintenir sur les cibles : SSH et Python suffisent.",
              set=[{"id": "d-ctrl", "tone": "b"}, {"id": "d-push", "tone": "y"}]),
        wait(3000),
    ],
}

# ---------- 5. idempotence
e_ents = machine("e-srv", (9, 0), sub="la cible")
step_e = {
    "id": "idempotent", "label": "Idempotence", "title": "Relancer sans rien casser",
    "body": ["Le même fichier, lancé deux fois."],
    "show": ["e-srv", "e-srv-pkg", "e-srv-conf", "e-srv-svc"],
    "widgets": [{"kind": "terminal", "title": "terminal", "prompt": "ops@poste", "cwd": "~/infra"}],
    "script": [
        wait(600),
        {"do": "type", "text": "ansible-playbook site.yml"},
        wait(600),
        {"do": "output", "text": "serveur : ok=3  changed=3  failed=0"},
        scene(say="Premier passage : trois éléments à corriger, trois **changements**.", set=ok("e-srv")),
        wait(900),
        {"do": "type", "text": "ansible-playbook site.yml"},
        {"do": "output", "text": "serveur : ok=3  changed=0  failed=0"},
        scene(say="Deuxième passage : tout est déjà conforme, **aucun changement**.", set=[{"id": "e-srv", "tone": "y"}]),
        wait(800),
        scene(say="Relancer est **sûr** : c'est l'**idempotence**.", set=[{"id": "e-srv", "tone": "n"}]),
        wait(3000),
    ],
}

lesson = {
    "format": "bl-scenes/0.3", "id": "configuration-management", "title": "La gestion de configuration", "lang": "fr", "kit": "plan",
    "legend": [{"tone": "v", "label": "état voulu"}, {"tone": "b", "label": "outil"},
               {"tone": "g", "label": "conforme"}, {"tone": "r", "label": "écart"}],
    "entities": a_ents + b_ents + c_ents + d_ents + e_ents,
    "steps": [step_a, step_b, step_c, step_d, step_e],
}
write(lesson, *outputs(HERE, "configuration-management.scene.json", "configuration-management"))
