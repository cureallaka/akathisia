"""SYNTHETIC fixtures for tools/selftest_p3e.py (HANDOFF-2026-10-08d T1). Every name, id, PMID and verdict here is
invented (fix- prefixes, UBERON:9…/CL:9… ids, PMIDs as small numbers); nothing is read from the corpus or the
literature. tests/p3a's, tests/p3b's and tests/p3d's synthetic fixtures supply the resolver and the table-v4 document."""

H, D, A = "construct:fix-hyperactivity", "construct:fix-dyskinesia", "construct:fix-aversion"


# ---------------------------------------------------------------- selection
def esearch_body(n=400, count=506):
    """An esearch answer listing PMIDs '1'..'n' in relevance order."""
    import json
    return json.dumps({"esearchresult": {"count": str(count), "idlist": [str(i) for i in range(1, n + 1)]}})


P3A_SEL = {"order": ["QX"], "queries": {"QX": {"pmids": ["130", "200", "9"]}}, "selected_for_extraction": ["131", "130"]}
P3C_SEL = {"order": ["QD_persistence", "QF_cell_to_circuit"],
           "queries": {"QD_persistence": {"pmids": ["140"], "p3a_dropped": []},
                       "QF_cell_to_circuit": {"pmids": ["5", "6", "150", "376"], "p3a_dropped": ["7"]}},
           "selected_for_extraction": ["140", "150", "5"]}
# in ranks 126-375: P3a read 130, 131, 200 (3); P3c read 140, 150 (2); 376 is rank 376 (outside); 5, 6, 7 are ranks 1-125
NO_RECORD = "300"
NO_ABSTRACT = "301"
C_ROUTED = "302"


# ---------------------------------------------------------------- table v4 with an OPPOSITE_DIRECTION row
def ns_doc():
    return {"table": [{"phrase": "fix crawling", "construct": H, "direction": "SAME_DIRECTION", "source": "v2"},
                      {"phrase": "fix freezing", "construct": D, "direction": "OPPOSITE_DIRECTION", "source": "v3"}],
            "multi": [{"phrase": "fix twitching", "constructs": [
                {"copy": "c1", "construct": A, "direction": "SAME_DIRECTION", "source": "v3"},
                {"copy": "c2", "construct": D, "direction": "OPPOSITE_DIRECTION", "source": "v2"}]}],
            "own_name": [], "own_name_unused": []}


# ---------------------------------------------------------------- store r3d rows and gate rows for the re-render
def proj(sid, sub, rel, obj, claim="FINDING", flags=None, state="GENERIC"):
    r = {"stmt_id": sid, "subject": {"id": sub}, "relation": rel, "object": {"id": obj}, "labels": {"claim_type": claim},
         "system_state": {"state": state, "regimen": None}, "timescale": {"onset": "UNKNOWN", "reversal": "UNKNOWN"},
         "evidence": {"pmid": "90001"}, "polarity": "SUPPORTS", "context": {}, "sign": "+1"}
    if flags:
        r["flags"] = flags
    return r


R3D = [
    proj("S-rr-text", "CL:9000002", "CONTRIBUTES_TO", A),                               # bare subject, NOT_IN_TEXT: re-rendered
    proj("S-rr-sign", "chembl:CHEMBL9", "INCREASES_AMOUNT", "UBERON:9000001"),           # bare object, WRONG_SIGN: re-rendered
    proj("S-rr-state", "CL:9000002", "CONTRIBUTES_TO", H),                               # WRONG_STATE only: not
    proj("S-rr-cleared", "UBERON:9000001", "CONTRIBUTES_TO", H),                         # CLEARED: not
    proj("S-rr-expr", "uniprot:P9FIX1", "EXPRESSED_IN", "CL:9000002"),                   # context relation: rendering unchanged, not
    proj("S-rr-var", "var:CL:9000002|UBERON:9000001|activity", "CONTRIBUTES_TO", H),     # a variable, not bare: not
    proj("S-rr-prop", "CL:9000002", "CONTRIBUTES_TO", A, claim="PROPOSAL"),              # PROPOSAL: not
]
R3D_GATE = [
    {"stmt_id": "S-rr-text", "source": "P3C", "outcome": "NOT_CLEARED", "reason": None, "problems": ["NOT_IN_TEXT", "NONE"],
     "verdicts": ["NOT_SUPPORTED", "FILTERED", "SUPPORTED"]},
    {"stmt_id": "S-rr-sign", "source": "P3D", "outcome": "NOT_CLEARED", "reason": None, "problems": ["NONE", "WRONG_SIGN"],
     "verdicts": ["SUPPORTED", "NOT_SUPPORTED", None]},
    {"stmt_id": "S-rr-state", "source": "P3D", "outcome": "NOT_CLEARED", "reason": None, "problems": ["WRONG_STATE", "WRONG_STATE"],
     "verdicts": ["NOT_SUPPORTED", "NOT_SUPPORTED", None]},
    {"stmt_id": "S-rr-cleared", "source": "P3D", "outcome": "CLEARED", "reason": None, "problems": ["NONE", "NONE"],
     "verdicts": ["SUPPORTED", "SUPPORTED", None]},
    {"stmt_id": "S-rr-expr", "source": "P3B", "outcome": "NOT_CLEARED", "reason": None, "problems": ["NOT_IN_TEXT", "NOT_IN_TEXT"],
     "verdicts": ["NOT_SUPPORTED", "NOT_SUPPORTED", None]},
    {"stmt_id": "S-rr-var", "source": "P3D", "outcome": "NOT_CLEARED", "reason": None, "problems": ["NOT_IN_TEXT", "NOT_IN_TEXT"],
     "verdicts": ["NOT_SUPPORTED", "NOT_SUPPORTED", None]},
    {"stmt_id": "S-rr-prop", "source": "P3D", "outcome": "NOT_JUDGED", "reason": "PROPOSAL", "problems": None},
]
# new statements in store r3e (P3e or the readout-relation rule)
R3E_NEW = [
    proj("S-n-drug", "chembl:CHEMBL9", "INCREASES_AMOUNT", "uniprot:P9FIX1"),                  # group 3
    proj("S-n-nodrug", "uniprot:P9FIX1", "ACTIVATES", "uniprot:P9FIX2"),                       # group 2
    proj("S-n-pop", "chembl:CHEMBL9", "INCREASES_AMOUNT", "var:CL:9000002|CL:9000002|activity"),  # group 1 (population variable)
    proj("S-n-ns", "chembl:CHEMBL9", "CONTRIBUTES_TO", H, flags=["NECESSITY"]),                # group 1 (flag)
    proj("S-n-prop", "CL:9000002", "CONTRIBUTES_TO", H, claim="PROPOSAL"),
]


# ---------------------------------------------------------------- readout review v5
def review(prefix, rows):
    """(tracked, verdicts) of an earlier review: rows [(phrase, construct, entered direction or None, judged)]."""
    tracked, verdicts = [], []
    for i, (ph, c, d, judged) in enumerate(rows):
        iid = f"{prefix}-{i:03d}"
        tracked.append({"item_id": iid, "phrase": ph, "construct": c, "group": 3})
        if judged:
            raw = d or "UNRELATED"
            verdicts.append({"item_id": iid, "j1": {"raw": raw}, "j2": ({"raw": raw} if d else None), "s": None})
    return tracked, verdicts
