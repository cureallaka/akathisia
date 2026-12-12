"""SYNTHETIC fixtures for tools/selftest_p3c.py (HANDOFF-2026-10-07b T1 s2): invented names ("fix..."), PMIDs 93xxxx.
Nothing here comes from the literature, the corpus or a model."""
import json

# ---------------------------------------------------------------- selection (P2)
QUERIES = {"QD_persistence": {"cap": 4, "term": "fixpersist[tiab]"},
           "QE_signal_to_cell": {"cap": 4, "term": "fixsignal[tiab]"},
           "QF_cell_to_circuit": {"cap": 3, "term": "fixcircuit[tiab]"}}
SLICE = {"selection": {"queries": QUERIES}}
ESEARCH = {   # term -> PMIDs in relevance order (more than the cap where the cap must cut)
    "fixpersist[tiab]": ["930001", "930002", "930003", "930004", "930005"],
    "fixsignal[tiab]": ["930002", "930011", "930012", "930013"],
    "fixcircuit[tiab]": ["930011", "930021", "930022"],
}
P3A_SELECTION = {"order": ["QA_fix"], "queries": {"QA_fix": {"pmids": ["930003", "930099"]}},
                 "selected_for_extraction": ["930003", "930099", "930012"]}


def esearch_body(term):
    ids = ESEARCH[term]
    return json.dumps({"esearchresult": {"count": str(len(ids) * 10), "idlist": ids}})


def record(pmid, abstract="Fixadol raised fixamine in the fixal striatum."):
    return {"pmid": pmid, "title": f"Fix title {pmid}", "abstract": abstract, "mesh": [], "pubtypes": ["Journal Article"]}


RECORDS = {p: record(p) for t in ESEARCH.values() for p in t}
RECORDS["930013"] = record("930013", abstract="")       # NO_ABSTRACT
del RECORDS["930022"]                                    # NO_RECORD
C_ROUTED = {"930021"}                                    # routed C by the stand-in for passb.side

# ---------------------------------------------------------------- readout review v3 (P5)
CONSTRUCTS = ["construct:fix-hyperactivity", "construct:fix-dyskinesia", "construct:fix-aversion"]
R1 = {"readouts": [{"construct": c, "phrases": []} for c in CONSTRUCTS] + [], "excluded_on_purpose": ["fix excluded"]}
R1["readouts"][0]["phrases"] = ["fixomotion"]
BRIDGE = {"c_terms": [{"mappings": {"m": {"construct": c, "definition": f"definition of {c}"}}} for c in CONSTRUCTS],
          "separability_endpoints": []}


def v2_items():
    """P3b-style tracked items: phrases in sorted order, each with the three constructs."""
    out = []
    for ph in ("fix alpha", "fix beta", "fix gamma", "fix delta", "fix eps"):
        for c in CONSTRUCTS:
            out.append({"item_id": f"RR2-{ph}-{c[-5:]}", "construct": c, "phrase": ph, "judged": True})
    return out


def vrow(item_id, j1, j2=None, s=None, filtered=False):
    return {"item_id": item_id, "j1": {"raw": j1}, "j2": None if j2 is None and not filtered else {"raw": j2, "filtered": filtered},
            "s": None if s is None else {"raw": s}}


def v2_verdicts():
    """fix alpha: judged on all three, entered hyperactivity (SAME); fix beta: judged on all three, nothing entered;
    fix gamma: entered dyskinesia, aversion unjudged (the boundary phrase); fix delta: one judged, nothing entered (judged
    in part); fix eps: never reached."""
    it = {(x["phrase"], x["construct"]): x["item_id"] for x in v2_items()}
    H, D, A = CONSTRUCTS
    return [vrow(it[("fix alpha", H)], "SAME_DIRECTION", "SAME_DIRECTION"), vrow(it[("fix alpha", D)], "NOT_A_MEASURE"),
            vrow(it[("fix alpha", A)], "NOT_A_MEASURE"),
            vrow(it[("fix beta", H)], "NOT_A_MEASURE"), vrow(it[("fix beta", D)], "SAME_DIRECTION", "OPPOSITE_DIRECTION"),
            vrow(it[("fix beta", A)], "NOT_A_MEASURE"),
            vrow(it[("fix gamma", H)], "NOT_A_MEASURE"), vrow(it[("fix gamma", D)], "OPPOSITE_DIRECTION", None, "OPPOSITE_DIRECTION", filtered=True),
            vrow(it[("fix delta", H)], "NOT_A_MEASURE")]


V1_CLEARED = {"construct:fix-hyperactivity": ["fixomotion"]}


def v2_cleared():
    return {"table": [{"phrase": "fixomotion", "construct": "construct:fix-hyperactivity", "direction": "SAME_DIRECTION", "source": "v1"},
                      {"phrase": "fix alpha", "construct": "construct:fix-hyperactivity", "direction": "SAME_DIRECTION", "source": "v2"},
                      {"phrase": "fix gamma", "construct": "construct:fix-dyskinesia", "direction": "OPPOSITE_DIRECTION", "source": "v2"}],
            "ambiguous": []}


P3B_CANDIDATES = {"candidates": [{"phrase": p, "statements": n, "pmids": 1} for p, n in
                                 (("fix alpha", 2), ("fix beta", 1), ("fix gamma", 1), ("fix delta", 1), ("fix eps", 3))]}


def pre_quarantine():
    q = lambda pm, ph, run="P3C", cand=True: {"pmid": pm, "run": run, "reason": "UNMAPPED_READOUT", "cause": "NO_PHRASE",  # noqa: E731
                                             "candidate": ph if cand else None, "phrase": ph}
    return [q("930101", "fix new one"), q("930102", "fix new one"), q("930103", "fix new two"), q("930104", "fix new three"),
            q("930105", "fixomotion"), q("930106", "fix excluded"), q("930107", "fix alpha"), q("930108", "fix beta"),
            q("930109", "fix delta"), q("930110", "fix eps"), q("930111", "fixforbidden phrase"), q("930112", "fix probe fail", cand=False),
            q("930113", "fix a3 phrase", run="P3A"), q("930114", "fix new four"), q("930115", "fix new five")]
