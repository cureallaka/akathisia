"""Engine v7: the transmitter classes of the cell populations on PROJECTS_TO subjects (engine-x-v7.json
bridges_added.TRANSMITTER_SIGN; HANDOFF-2026-10-08g P3).

The Cell Ontology ancestors of each CL id are read once from OLS4 (hierarchicalAncestors in the cl ontology) under
network profile P5R (tools/panel/net_p5r.py: cached under work/cache/ols-p5r/, at most 50 requests, >= 1 s apart).
class: GABAERGIC when GABAergic neuron CL:0000617 is among the ancestors and glutamatergic neuron CL:0000679 is not;
GLUTAMATERGIC the reverse; BOTH or NEITHER otherwise (the step then stays UNKNOWN). The population's own id counts as
one of its ancestors (a population that is CL:0000617 is GABAergic). Nothing here prints a body.
"""
import json
import os
import sys
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, "..", ".."))

GABAERGIC_ID = "CL:0000617"
GLUTAMATERGIC_ID = "CL:0000679"
SIGN = {"GABAERGIC": -1, "GLUTAMATERGIC": 1}
OLS_ONTOLOGY = "https://www.ebi.ac.uk/ols4/api/ontologies/cl"
OLS_ANCESTORS = "https://www.ebi.ac.uk/ols4/api/ontologies/cl/terms/{iri}/hierarchicalAncestors?size=1000"
SCHEMA = "mechmap/transmitter-classes/v1"


def iri(cl_id):
    return "http://purl.obolibrary.org/obo/" + cl_id.replace(":", "_")


def classify(cl_id, ancestor_ids):
    """GABAERGIC / GLUTAMATERGIC / BOTH / NEITHER from a population's id and its ancestor ids."""
    a = set(ancestor_ids) | {cl_id}
    g, e = GABAERGIC_ID in a, GLUTAMATERGIC_ID in a
    if g and e:
        return "BOTH"
    if g:
        return "GABAERGIC"
    if e:
        return "GLUTAMATERGIC"
    return "NEITHER"


def sign_of(cls):
    """The step sign a class gives (-1, +1), or None (UNKNOWN)."""
    return SIGN.get(cls)


def _net():
    """net.py under profile P5R (tools/ and tools/panel/ appended to the path only here, so no engine module is shadowed)."""
    for p in (os.path.join(MM, "tools"), os.path.join(MM, "tools", "panel")):
        if p not in sys.path:
            sys.path.append(p)
    import net  # noqa: E402
    import net_p5r  # noqa: E402
    net_p5r.install()
    return net


def fetch_ancestors(cl_id):
    """(status, [(obo_id, label)], label of the term or None) from OLS4; status 'OK' or 'FAILED:<http status>'."""
    net = _net()
    e = urllib.parse.quote(urllib.parse.quote(iri(cl_id), safe=""), safe="")
    rec = net.request("GET", OLS_ANCESTORS.format(iri=e))
    if rec.get("status") != 200:
        return "FAILED:%s" % rec.get("status"), [], None
    j = json.loads(rec["body"])
    terms = ((j or {}).get("_embedded") or {}).get("terms") or []
    return "OK", sorted({(t.get("obo_id"), t.get("label")) for t in terms if t.get("obo_id")}), None


def fetch_release():
    """(version, versionIri) of the cl ontology OLS4 reports."""
    net = _net()
    rec = net.request("GET", OLS_ONTOLOGY)
    if rec.get("status") != 200:
        return None, None
    j = json.loads(rec["body"])
    cfg = j.get("config") or {}
    return cfg.get("version") or j.get("version"), cfg.get("versionIri")


def fetch_label(cl_id):
    """The term's own label (one OLS4 term read), or None."""
    net = _net()
    rec = net.request("GET", "https://www.ebi.ac.uk/ols4/api/ontologies/cl/terms?obo_id=" + cl_id)
    if rec.get("status") != 200:
        return None
    terms = (json.loads(rec["body"]).get("_embedded") or {}).get("terms") or []
    terms = [t for t in terms if t.get("obo_id") == cl_id]
    return terms[0].get("label") if len(terms) == 1 else None


def build(cl_ids, labels=None):
    """The transmitter-classes document for these CL ids (labels: id -> label from the store, else read from OLS4)."""
    labels = labels or {}
    version, version_iri = fetch_release()
    rows = []
    for cid in sorted(set(cl_ids)):
        status, anc, _ = fetch_ancestors(cid)
        ids = [a for a, _ in anc]
        cls = classify(cid, ids) if status == "OK" else "NEITHER"
        rows.append({"cl_id": cid, "label": labels.get(cid) or fetch_label(cid), "class": cls,
                     "sign": sign_of(cls), "ancestors_status": status, "n_ancestors": len(ids),
                     "lists_gabaergic": GABAERGIC_ID in set(ids) | {cid},
                     "lists_glutamatergic": GLUTAMATERGIC_ID in set(ids) | {cid}})
    return {"schema": SCHEMA, "label": "EXPLORATORY", "source": "OLS4 hierarchicalAncestors, cl ontology",
            "cl_release": {"version": version, "versionIri": version_iri},
            "rule": "engine-x-v7.json bridges_added.TRANSMITTER_SIGN", "classes": rows}


def load(path):
    """cl_id -> class from a transmitter-classes document."""
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    return {r["cl_id"]: r["class"] for r in d["classes"]}


def store_subjects(r3="store/r3e"):
    """(CL id -> PROJECTS_TO statements in the store with that subject, CL id -> usable PROJECTS_TO edges from that
    population in pass 1's graph): offline, through engine v7's inputs."""
    import collections
    import v7path  # noqa: F401
    from graph7 import Graph7, load_inputs7, population_of
    from starts3 import load_gtopdb
    inp = load_inputs7(r3=r3, run="P5R", with_verdicts=False, gtopdb=load_gtopdb())
    stmts = collections.Counter(r["subject"]["id"] for r in inp.records
                                if r.get("relation") == "PROJECTS_TO" and str((r.get("subject") or {}).get("id", "")).startswith("CL:"))
    g = Graph7(inp, 1, {})
    usable = collections.Counter(population_of(e.src) for lst in g.out.values() for e in lst
                                 if e.relation == "PROJECTS_TO" and population_of(e.src))
    return dict(sorted(stmts.items())), dict(sorted(usable.items()))


def main(argv):
    """build: write runs/P5R/transmitter-classes.json (OLS4 under profile P5R, cached); --check: regenerate offline from
    the cache and compare byte for byte."""
    if argv[:1] == ["probe"]:
        for cid in argv[1:]:
            st, anc, _ = fetch_ancestors(cid)
            ids = [a for a, _ in anc]
            print(cid, st, len(ids), classify(cid, ids))
        print("release", *fetch_release())
        return 0
    if argv[:1] not in (["build"], ["--check"]):
        print(__doc__)
        return 2
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    import v7path  # noqa: F401  (the engine's import path)
    from graph import dumps_doc
    if argv[0] == "--check":
        _net().set_offline(True)
    stmts, usable = store_subjects()
    doc = build(sorted(stmts))
    for r in doc["classes"]:
        r["projects_to_statements"] = stmts.get(r["cl_id"], 0)
        r["usable_projects_to_edges_pass1"] = usable.get(r["cl_id"], 0)
    doc["rows"] = "every CL id that is the subject of a PROJECTS_TO statement in store v3 plus store/r3e; usable_projects_to_edges_pass1 counts the edges engine v7's pass-1 graph takes from it"
    text = dumps_doc(doc)
    out = os.path.join(MM, "runs", "P5R", "transmitter-classes.json")
    if argv[0] == "--check":
        same = os.path.exists(out) and open(out, encoding="utf-8").read() == text
        print("transmitter-classes --check: " + ("identical" if same else "STALE"))
        return 0 if same else 1
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("classes", {r["cl_id"]: r["class"] for r in doc["classes"]})
    print("release", doc["cl_release"]["version"], "requests", _net().counts())
    return 0


if __name__ == "__main__":
    # py -B engine/v7/transmitter.py build | --check | probe <CL id> ...
    sys.exit(main(sys.argv[1:]))
