"""Scènes 2D (kit plan) du bit « Où ranger un secret d'infrastructure » (courses-ansible-intro/secrets-management).

Exemple propre au bit : le mot de passe d'une base de données, dont une configuration a besoin pour déployer.

Dessin, une sorte = un dessin :
- un secret lisible en clair = `r` ; un secret chiffré ou protégé = `g` ;
- la clé qui ouvre les secrets chiffrés = `y` (jaune : partout la clé, rien d'autre) ;
- les outils (chiffrement, coffre, CI) = `b` ; le dépôt et ses commits = `v` ; le reste = `n`.
Kit plan : x vers la droite, y vers le bas, unités de 28 px ; un enfant (in) est relatif au centre du parent.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from plan import ent
from scene_kit import L, scene, send, wait, write

# ---------- 1. un secret commité est publié pour toujours
a_ents = [
    ent("a-repo", "layer", (-7, 0), (12, 15), "n", title="dépôt Git", sub="l'historique"),
    ent("a-c1", "node", (0, -3.8), (10, 2.6), "v", parent="a-repo", title="commit 1", sub="ajoute config.yml"),
    ent("a-c2", "node", (0, 0.2), (10, 2.6), "v", parent="a-repo", title="commit 2", sub="retire le mot de passe"),
    ent("a-c3", "node", (0, 4.2), (10, 2.6), "v", parent="a-repo", title="commit 3", sub="la suite du travail"),
    ent("a-pwd", "node", (9, -3.8), (8.5, 2.6), "r", title="db_password", sub="en clair dans le commit 1"),
    ent("a-db", "node", (9, -9), (8.5, 2.6), "n", title="base de données", sub="où sert le mot de passe"),
    ent("a-clone", "node", (9, 2.5), (8.5, 2.6), "n", title="clone, fork, sauvegarde", sub="une copie de tout l'historique"),
]
step_a = {
    "id": "history", "label": "Historique", "title": "Un secret commité reste dans l'historique",
    "body": ["Un mot de passe de base de données, poussé par erreur."],
    "show": ["a-repo", "a-c1"],
    "script": [
        wait(700),
        scene(say="Le commit 1 ajoute un fichier qui contient le mot de passe **en clair**.", show=["a-pwd"],
              link=[L("a-c1", "a-pwd")]),
        wait(600),
        scene(say="Le commit 2 le retire du fichier : le fichier est propre.", show=["a-c2"], link=[L("a-c1", "a-c2")]),
        wait(500),
        scene(say="Mais le commit 1 **reste dans l'historique** : `git log -p` le montre toujours.",
              show=["a-c3"], link=[L("a-c2", "a-c3")], set=[{"id": "a-c1", "tone": "r"}]),
        wait(700),
        scene(say="Chaque clone, chaque fork, chaque sauvegarde en a une **copie**.", show=["a-clone"],
              link=[L("a-repo", "a-clone")]),
        wait(800),
        scene(say="Ces copies échappent à tout nettoyage. Le seul remède sûr : **changer le mot de passe** dans la base.",
              show=["a-db"], link=[L("a-db", "a-pwd")]),
        send(["a-db", "a-pwd"], label="nouveau mot de passe", explain=["On change le mot de passe dans la base : c'est la **rotation**."]),
        scene(say="L'ancien mot de passe, celui de l'historique, **ne vaut plus rien**.",
              set=[{"id": "a-pwd", "tone": "n", "sub": "l'ancien : ne vaut plus rien"}]),
        wait(3000),
    ],
}

# ---------- 2. chiffrer dans le dépôt
b_ents = [
    ent("b-clear", "node", (-12, -4), (8, 2.6), "r", title="db_password", sub="en clair"),
    ent("b-tool", "node", (-2, -4), (8, 2.6), "b", title="ansible-vault, sops", sub="chiffrent"),
    ent("b-key", "node", (-2, 2), (8, 2.6), "y", title="clé", sub="passphrase ou clé"),
    ent("b-repo", "layer", (10, -4), (9.5, 6), "n", title="dépôt Git"),
    ent("b-enc", "node", (0, 0.8), (8, 2.4), "g", parent="b-repo", title="secrets.yml", sub="chiffré"),
    ent("b-run", "node", (10, 5), (9.5, 2.6), "b", title="l'outil", sub="déchiffre au déploiement"),
]
step_b = {
    "id": "encrypt", "label": "Chiffrer", "title": "Chiffrer le secret dans le dépôt",
    "body": ["Le secret voyage avec le code, mais illisible."],
    "show": ["b-clear", "b-tool", "b-key"],
    "links": [L("b-key", "b-tool"), L("b-clear", "b-tool")],
    "script": [
        wait(700),
        send(["b-clear", "b-tool"], label="chiffrer", explain=["Un outil **chiffre** le secret avec une **clé**."]),
        scene(say="Le fichier chiffré peut être **versionné** : sans la clé, il est illisible.",
              show=["b-repo", "b-enc"], link=[L("b-tool", "b-enc")], hide=["b-clear"]),
        wait(700),
        scene(say="Au déploiement, l'outil le **déchiffre en mémoire**, avec la même clé.", show=["b-run"],
              link=[L("b-enc", "b-run"), L("b-key", "b-run")]),
        wait(800),
        scene(say="Le secret est à l'abri. Reste une question : **où vit la clé ?**",
              set=[{"id": "b-key", "sub": "où la ranger ?"}]),
        wait(3000),
    ],
}

# ---------- 3. le secret zéro
c_ents = [
    ent("c-key", "node", (-11, 0), (8, 3), "y", title="la clé", sub="ouvre tous les secrets"),
    ent("c-head", "node", (5, -7), (14, 2.6), "n", title="tapée au clavier", sub="demandée à chaque lancement"),
    ent("c-file", "node", (5, -2.4), (14, 2.6), "n", title="dans un fichier hors du dépôt", sub="listé dans .gitignore"),
    ent("c-ci", "node", (5, 2.2), (14, 2.6), "b", title="dans une variable de la CI", sub="masquée, protégée, de type File"),
    ent("c-vault", "node", (5, 6.8), (14, 2.6), "b", title="dans un coffre de secrets", sub="lui aussi demande une identité"),
]
step_c = {
    "id": "zero", "label": "Secret zéro", "title": "La clé qui ouvre les autres",
    "body": ["Chiffrer déplace la question : il reste une clé à ranger."],
    "show": ["c-key"],
    "script": [
        wait(700),
        scene(say="Une personne peut ne l'écrire **nulle part** : l'outil la demande à chaque lancement, elle la tape.", show=["c-head"],
              link=[L("c-key", "c-head")]),
        wait(500),
        scene(say="Sur un poste, dans un **fichier hors du dépôt**, jamais commité.", show=["c-file"], link=[L("c-key", "c-file")]),
        wait(500),
        scene(say="Pour un pipeline, dans une **variable de la CI**, masquée dans les journaux.", show=["c-ci"],
              link=[L("c-key", "c-ci")]),
        wait(600),
        scene(say="Ou dans un **coffre**, qui demande à son tour qu'on prouve qui on est.", show=["c-vault"],
              link=[L("c-key", "c-vault")]),
        wait(700),
        scene(say="Il y a toujours une **première clé** à protéger autrement : c'est le **secret zéro**.",
              set=[{"id": "c-key", "sub": "le secret zéro"}]),
        wait(3000),
    ],
}

# ---------- 4. le coffre central
d_ents = [
    ent("d-job", "node", (-12, -3), (8, 2.6), "n", title="job de déploiement", sub="prouve son identité"),
    ent("d-vault", "layer", (0, 0), (10, 13), "n", title="coffre de secrets", sub="HashiCorp Vault, OpenBao…"),
    ent("d-policy", "node", (0, -2.6), (8, 2.4), "b", parent="d-vault", title="politique", sub="qui a droit à quoi"),
    ent("d-audit", "node", (0, 1), (8, 2.4), "b", parent="d-vault", title="journal d'audit", sub="qui a lu quoi, quand"),
    ent("d-db", "node", (12, -3), (8, 2.6), "n", title="base de données"),
    ent("d-cred", "node", (-12, 4), (8, 2.6), "g", title="identifiant temporaire", sub="valable une heure"),
]
step_d = {
    "id": "vault", "label": "Coffre", "title": "Un coffre central de secrets",
    "body": ["Le secret ne vit plus dans le dépôt : on le demande au moment d'en avoir besoin."],
    "show": ["d-job", "d-vault", "d-policy", "d-audit", "d-db"],
    "links": [L("d-vault", "d-db"), L("d-job", "d-vault")],
    "script": [
        wait(700),
        send(["d-job", "d-vault"], label="identité", explain=[
            "Le job prouve **qui il est** au coffre : un jeton d'identité fourni par la CI, par exemple."]),
        scene(say="La **politique** dit à quoi ce job a droit : un accès à cette base, rien d'autre.",
              set=[{"id": "d-policy", "sub": "ce job : la base, en lecture"}]),
        wait(500),
        send(["d-vault", "d-db"], label="créer un compte", reply="créé", explain=[
            "Le coffre crée **pour ce job** un compte dans la base…", "…qui n'existait pas une seconde plus tôt."]),
        send(["d-vault", "d-job"], label="identifiant", explain=["Il le remet au job : un secret **dynamique**."]),
        scene(say="Le job reçoit un **identifiant temporaire**, valable une heure.", show=["d-cred"], link=[L("d-job", "d-cred")]),
        wait(500),
        scene(say="Le coffre note cette lecture au **journal d'audit**.", set=[{"id": "d-audit", "sub": "job 4812 : lu à 10 h 02"}]),
        wait(800),
        send(["d-vault", "d-db"], label="supprimer le compte", explain=["Une heure plus tard, le coffre supprime le compte."]),
        scene(say="L'identifiant **a expiré** : volé, il ne sert déjà plus.", set=[{"id": "d-cred", "tone": "n", "sub": "expiré"}]),
        wait(3000),
    ],
}

lesson = {
    "format": "bl-scenes/0.3", "id": "secrets-management", "title": "Où ranger un secret d'infrastructure", "lang": "fr", "kit": "plan",
    "legend": [{"tone": "r", "label": "en clair"}, {"tone": "g", "label": "protégé"},
               {"tone": "y", "label": "la clé"}, {"tone": "b", "label": "outil"}, {"tone": "v", "label": "dépôt"}],
    "entities": a_ents + b_ents + c_ents + d_ents,
    "steps": [step_a, step_b, step_c, step_d],
}
write(lesson, *outputs(HERE, "secrets-management.scene.json", "secrets-management"))
