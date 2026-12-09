"""Scènes 2D (kit plan) du bit « Comment Ansible exécute une tâche » (courses-ansible-intro/ansible-execution-model).

Exemple propre au bit : un inventaire avec un groupe web (deux serveurs) et un groupe db (un serveur), et un playbook
qui installe nginx, dépose son fichier de configuration et démarre le service.

Dessin, une sorte = un dessin :
- ce qui est écrit (playbook, inventaire) = `v` ; Ansible et ses plugins = `b` ;
- une cible = un `node` neutre (ou un plateau quand on voit ce qui tourne dessus) ;
- résultat ok = `g`, changed = `y`, failed = `r`.
Kit plan : x vers la droite, y vers le bas, unités de 28 px ; un enfant (in) est relatif au centre du parent.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from plan import ent
from scene_kit import L, scene, send, wait, write

# ---------- 1. poste de contrôle et inventaire
a_ents = [
    ent("a-ctrl", "layer", (-9, 0), (11, 14), "n", title="poste de contrôle", sub="là où l'on lance Ansible"),
    ent("a-play", "node", (0, 0.4), (9, 2.8), "v", parent="a-ctrl", title="site.yml", sub="le playbook : quoi faire",
        detail="Le **playbook** liste des **plays** ; chaque play vise un groupe de l'inventaire et enchaîne des **tâches**."),
    ent("a-inv", "node", (0, 4.2), (9, 2.8), "v", parent="a-ctrl", title="inventory.ini", sub="l'inventaire : où",
        detail="L'**inventaire** liste les cibles (**hôtes**), rangées en **groupes**, avec leurs variables de connexion."),
    ent("a-core", "node", (0, -3.2), (9, 2.4), "b", parent="a-ctrl", title="ansible-core", sub="le moteur"),
    ent("a-web", "layer", (8, -4.5), (10, 8), "n", title="groupe web"),
    ent("a-w1", "node", (0, -0.6), (8, 2.2), "n", parent="a-web", title="hôte", sub="web1"),
    ent("a-w2", "node", (0, 2.2), (8, 2.2), "n", parent="a-web", title="hôte", sub="web2"),
    ent("a-db", "layer", (8, 5), (10, 5.5), "n", title="groupe db"),
    ent("a-d1", "node", (0, 0.8), (8, 2.2), "n", parent="a-db", title="hôte", sub="db1"),
]
step_a = {
    "id": "inventory", "label": "Inventaire", "title": "Le playbook dit quoi, l'inventaire dit où",
    "body": ["Tout part du poste de contrôle."],
    "show": ["a-ctrl", "a-play", "a-inv", "a-core"],
    "script": [
        wait(700),
        scene(say="L'**inventaire** liste les cibles, rangées en **groupes** : web et db.",
              show=["a-web", "a-w1", "a-w2", "a-db", "a-d1"]),
        wait(600),
        scene(say="Le **playbook** vise un groupe : `hosts: web`.", set=[{"id": "a-play", "sub": "hosts: web"}]),
        wait(500),
        scene(say="Le moteur croise les deux : seuls web1 et web2 recevront les tâches.",
              link=[L("a-core", "a-w1"), L("a-core", "a-w2")], set=[{"id": "a-d1", "dim": True}]),
        wait(3000),
    ],
}

# ---------- 2. le plugin de connexion
T = [("b-srv", "serveur Linux", "ssh", "Un serveur ou une machine virtuelle : la connexion par défaut, **SSH**."),
     ("b-ctn", "conteneur Docker", "community.docker.docker", "Un conteneur joint par l'API de Docker, **sans SSH** : la collection `community.docker` fournit ce plugin."),
     ("b-win", "Windows", "winrm", "Un poste ou un serveur Windows, joint par **WinRM**."),
     ("b-loc", "le poste lui-même", "local", "Les tâches tournent sur le poste de contrôle : utile pour appeler l'API d'un cloud.")]
b_ents = [ent("b-play", "node", (-12, 0), (8, 3), "v", title="site.yml", sub="le même playbook"),
          ent("b-core", "node", (-3, 0), (6.5, 3), "b", title="ansible-core")]
for k, (i, t, c, d) in enumerate(T):
    y = -6.3 + 4.2 * k
    b_ents.append(ent(i + "-plug", "node", (6, y), (8.5, 2.6), "b", title=c, sub="plugin de connexion" if k == 0 else None))
    b_ents.append(ent(i, "node", (15, y), (7.5, 2.6), "n", title=t, detail=d))
step_b = {
    "id": "connection", "label": "Connexion", "title": "Un plugin de connexion par sorte de cible",
    "body": ["Le playbook ne change pas ; la façon de joindre la cible, si."],
    "show": ["b-play", "b-core"],
    "links": [L("b-play", "b-core")],
    "script": [
        wait(700),
        scene(say="Ansible joint chaque cible par un **plugin de connexion**, choisi dans l'inventaire.",
              show=["b-srv-plug", "b-srv"], link=[L("b-core", "b-srv-plug"), L("b-srv-plug", "b-srv")]),
        wait(600),
        scene(say="Un conteneur ? Le plugin `community.docker.docker` passe par Docker, **sans SSH**.",
              show=["b-ctn-plug", "b-ctn"], link=[L("b-core", "b-ctn-plug"), L("b-ctn-plug", "b-ctn")]),
        wait(600),
        scene(say="Le poste lui-même ou Windows : d'autres plugins. Windows a aussi ses propres modules, `win_*`.",
              show=["b-win-plug", "b-win", "b-loc-plug", "b-loc"],
              link=[L("b-core", "b-win-plug"), L("b-win-plug", "b-win"), L("b-core", "b-loc-plug"), L("b-loc-plug", "b-loc")]),
        wait(600),
        scene(say="C'est la ligne `ansible_connection` de l'inventaire qui décide, cible par cible.",
              set=[{"id": "b-srv", "sub": "ansible_connection=ssh"}]),
        wait(3000),
    ],
}

# ---------- 3. le trajet d'une tâche
c_ents = [
    ent("c-ctrl", "layer", (-9, 0), (10, 10), "n", title="poste de contrôle"),
    ent("c-task", "node", (0, -1.5), (8, 2.6), "v", parent="c-ctrl", title="tâche", sub="nginx doit être installé"),
    ent("c-mod", "node", (0, 2.2), (8, 2.6), "b", parent="c-ctrl", title="module apt", sub="un petit programme Python",
        detail="Chaque tâche appelle un **module** : `apt`, `copy`, `service`… C'est lui qui sait vérifier et corriger."),
    ent("c-tgt", "layer", (9, 0), (10, 10), "n", title="cible", sub="web1"),
    ent("c-py", "node", (0, -1.5), (8, 2.6), "n", parent="c-tgt", title="Python", sub="sur la cible"),
    ent("c-copy", "node", (0, 2.2), (8, 2.6), "b", parent="c-tgt", title="copie du module", sub="dossier temporaire"),
]
step_c = {
    "id": "task", "label": "Une tâche", "title": "Le trajet d'une tâche",
    "body": ["Ce que fait Ansible pour chaque tâche, sur chaque cible."],
    "show": ["c-ctrl", "c-task", "c-mod", "c-tgt", "c-py"],
    "links": [L("c-task", "c-mod")],
    "script": [
        wait(700),
        scene(say="La tâche appelle un **module** : ici `apt`, qui gère les paquets.", set=[{"id": "c-mod", "label": "gère les paquets"}]),
        scene(say="Il se connecte à la cible.", link=[L("c-mod", "c-tgt")]),
        send(["c-mod", "c-tgt"], label="connexion + copie", explain=[
            "Ansible se connecte à la cible et y **copie** le module."]),
        scene(say="Le module arrive dans un dossier temporaire de la cible.", show=["c-copy"],
              link=[L("c-mod", "c-copy")]),
        scene(say="Python, **sur la cible**, l'exécute : le module vérifie, puis corrige si besoin.",
              link=[L("c-py", "c-copy")]),
        scene(link=[L("c-copy", "c-task")]),
        send(["c-copy", "c-task"], label="résultat JSON", explain=[
            "Le module renvoie son résultat en **JSON** : ok, changed ou failed, et des détails."]),
        scene(say="Le module copié est effacé : **rien ne reste** sur la cible, pas d'agent.", hide=["c-copy"],
              set=[{"id": "c-task", "tone": "y", "sub": "changed"}]),
        wait(3000),
    ],
}

# ---------- 4. ok, changed, failed
d_ents = [
    ent("d-play", "layer", (-7, 0.5), (12.5, 16), "n", title="site.yml", sub="le playbook : ses tâches, dans l'ordre",
        detail="Le **playbook** englobe les tâches : `ansible-playbook` les joue dans l'ordre du fichier, sur chaque cible."),
    ent("d-t1", "node", (0, -4), (10, 2.6), "n", parent="d-play", title="installer nginx", sub="tâche 1"),
    ent("d-t2", "node", (0, 0.5), (10, 2.6), "n", parent="d-play", title="déposer site.conf", sub="tâche 2"),
    ent("d-t3", "node", (0, 5), (10, 2.6), "n", parent="d-play", title="démarrer nginx", sub="tâche 3"),
]
step_d = {
    "id": "recap", "label": "Le récap", "title": "ok, changed, failed",
    "body": ["Trois tâches sur une cible, et le récap qui les résume."],
    "show": ["d-play", "d-t1", "d-t2", "d-t3"],
    "widgets": [{"kind": "terminal", "title": "terminal", "prompt": "ops@poste", "cwd": "~/infra"}],
    "script": [
        wait(600),
        {"do": "type", "text": "ansible-playbook -i inventory.ini site.yml"},
        {"do": "output", "text": "changed: [web1]"},
        scene(say="nginx était absent : le module l'installe, la tâche est **changed**.",
              set=[{"id": "d-t1", "tone": "y", "sub": "changed"}]),
        {"do": "output", "text": "ok: [web1]"},
        scene(say="Le fichier était déjà le bon : rien à faire, la tâche est **ok**.",
              set=[{"id": "d-t2", "tone": "g", "sub": "ok"}]),
        {"do": "output", "text": "fatal: [web1]: FAILED!", "as": "error"},
        scene(say="Le service refuse de démarrer : **failed**, et Ansible s'arrête pour cette cible.",
              set=[{"id": "d-t3", "tone": "r", "sub": "failed"}]),
        scene(say="Le **récap** compte les tâches de chaque cible : `ok=2`, car **ok compte aussi les changed**.", hud=[{"label": "récap web1", "value": "ok=2 changed=1 failed=1"}]),
        {"do": "output", "text": "web1 : ok=2 changed=1 unreachable=0 failed=1"},
        wait(3000),
    ],
}

# ---------- 5. ni state ni destroy
e_ents = [
    ent("e-book", "layer", (-9, -3), (11.5, 6.5), "n", title="site.yml", sub="le playbook"),
    ent("e-tng", "node", (0, 0.9), (9.5, 2.6), "v", parent="e-book", title="tâche", sub="nginx : présent"),
    ent("e-tab", "node", (0, 0.9), (9.5, 2.6), "v", parent="e-book", title="tâche", sub="nginx : absent"),
    ent("e-core", "node", (-9, 4.5), (11.5, 2.6), "b", title="Ansible", sub="aucune mémoire",
        detail="Ansible ne garde **aucun fichier** de ce qu'il a fait : pas de state. Il ne connaît que les tâches du playbook en cours."),
    ent("e-tgt", "layer", (8, 0.5), (10, 9), "n", title="cible"),
    ent("e-ng", "node", (0, -1.2), (8, 2.4), "n", parent="e-tgt", title="nginx", sub="absent"),
    ent("e-cur", "node", (0, 2), (8, 2.4), "n", parent="e-tgt", title="curl", sub="installé à la main"),
]
step_e = {
    "id": "nostate", "label": "Sans state", "title": "Pas de mémoire, pas de destroy",
    "body": ["Ansible ne garde aucune trace de ce qu'il a fait."],
    "show": ["e-book", "e-tng", "e-core", "e-tgt", "e-ng", "e-cur"],
    "links": [L("e-book", "e-core"), L("e-core", "e-tgt")],
    "script": [
        wait(700),
        scene(say="Premier passage : Ansible lit la tâche, puis va voir la cible.", set=[{"id": "e-core", "sub": "lit la tâche"}]),
        send(["e-core", "e-ng"], label="nginx présent ?", reply="non", explain=[
            "Il demande à la cible si nginx est là…", "…il n'y est pas."]),
        send(["e-core", "e-ng"], label="installer nginx", explain=["Il l'installe : la tâche est **changed**."]),
        scene(say="nginx est installé.", set=[{"id": "e-ng", "tone": "g", "sub": "installé"}]),
        wait(600),
        scene(say="Ansible ne **note rien** de ce qu'il a fait : il n'a **pas de state**.", set=[{"id": "e-core", "sub": "aucune mémoire"}]),
        wait(900),
        scene(say="On **retire** la tâche nginx du playbook.", set=[{"id": "e-tng", "tone": "r", "sub": "retirée"}]),
        wait(700),
        scene(say="Le playbook est vide : relancé, Ansible n'a **rien à demander**.", hide=["e-tng"],
              set=[{"id": "e-book", "sub": "aucune tâche"}, {"id": "e-core", "sub": "rien à faire"}]),
        wait(700),
        scene(say="Il ne sait pas qu'il avait installé nginx : nginx **reste** installé.", set=[{"id": "e-ng", "sub": "toujours installé"}]),
        wait(1100),
        scene(say="Pour l'enlever, on **écrit** l'état voulu inverse : une tâche `state: absent`.", show=["e-tab"],
              set=[{"id": "e-book", "sub": "le playbook"}, {"id": "e-core", "sub": "aucune mémoire"}]),
        send(["e-core", "e-ng"], label="supprimer nginx", explain=["Ansible applique la nouvelle tâche : il supprime le paquet."]),
        scene(say="nginx est supprimé : la tâche est **changed**.",
              set=[{"id": "e-ng", "tone": "g", "sub": "absent, comme voulu"}, {"id": "e-tab", "tone": "y", "sub": "nginx : absent, changed"}]),
        wait(900),
        scene(say="curl, installé à la main, n'est dans **aucune tâche** : Ansible ne le regarde jamais.",
              set=[{"id": "e-cur", "sub": "invisible pour Ansible"}]),
        wait(3000),
    ],
}

lesson = {
    "format": "bl-scenes/0.3", "id": "ansible-execution-model", "title": "Comment Ansible exécute une tâche", "lang": "fr", "kit": "plan",
    "legend": [{"tone": "v", "label": "fichiers écrits"}, {"tone": "b", "label": "Ansible"},
               {"tone": "g", "label": "ok"}, {"tone": "y", "label": "changed"}, {"tone": "r", "label": "failed, retiré"}],
    "entities": a_ents + b_ents + c_ents + d_ents + e_ents,
    "steps": [step_a, step_b, step_c, step_d, step_e],
}
write(lesson, *outputs(HERE, "ansible-execution-model.scene.json", "ansible-execution-model"))
