"""Petits outils communs aux scènes 2D (kit plan) du dépôt courses-devops."""


def ent(id, kind, at, size=None, tone=None, parent=None, **kw):
    """Une entité : at = (x, y) en unités de 28 px ; size = (l, p) ; parent = id du conteneur (coordonnées relatives)."""
    d = {"id": id, "kind": kind, "at": list(at)}
    if tone:
        d["tone"] = tone
    if size:
        d["size"] = list(size) + [1]
    if parent:
        d["in"] = parent
    d.update({k: v for k, v in kw.items() if v is not None})
    return d
