"""SYNTHETIC fixtures for tools/selftest_p2b.py (HANDOFF-2026-10-05b T1 s2). Every id, name, PMID, PMCID and
sentence here is invented for the tests and says FIX/FIXTURE (ChEBI water and hydron keep their real ids because
vocab-v3 names them); no number in them is data."""
import json

# ---------------- mappings-v2 rows the tests need (the T2 file holds the same rows) ----------------
SIGNOR_ACTIVE_FORM = [
    {"effect": "up-regulates activity", "mechanism": "phosphorylation", "relation": "ACTIVE_FORM", "sign": "+1", "requires_site": True},
    {"effect": "down-regulates activity", "mechanism": "phosphorylation", "relation": "ACTIVE_FORM", "sign": "-1", "requires_site": True},
    {"effect": "up-regulates activity", "mechanism": "dephosphorylation", "relation": "ACTIVE_FORM", "sign": "-1", "requires_site": True},
    {"effect": "down-regulates activity", "mechanism": "dephosphorylation", "relation": "ACTIVE_FORM", "sign": "+1", "requires_site": True},
]
INDRA_V2_TYPES = {"ActiveForm": {"relation": "ACTIVE_FORM"},
                  "Conversion": {"obj_from": "CATALYZES_CONVERSION", "obj_to": "INCREASES_AMOUNT"}}


# ---------------- INDRA ----------------
def agent(name, up=None, mods=None):
    a = {"name": name, "db_refs": {"TEXT": name, **({"UP": up} if up else {})}}
    if mods is not None:
        a["mods"] = mods
    return a


def mod(mt="phosphorylation", res="T", pos="34", on=True):
    return {"mod_type": mt, "residue": res, "position": pos, "is_modified": on}


def ev(pmid, text="FIXTURE: synthetic evidence sentence.", api="reach", cs="pubmed", sh=None, negated=False):
    return {"source_api": api, "pmid": pmid, "text": text, "source_hash": sh or ("SH" + pmid),
            "annotations": {"content_source": cs}, "epistemics": {"negated": negated}, "text_refs": {"PMID": pmid}}


def stmt(t, h, evs, **kw):
    s = {"type": t, "matches_hash": h, "evidence": evs}
    s.update(kw)
    return s


def page(statements, counts, next_offset):
    """statements: {hash: stmt}; counts: {hash: evidence_counts value}."""
    return {"statements": statements, "evidence_counts": counts, "next_offset": next_offset}


def full_page(prefix, ev_count, next_offset, n=200):
    st = {f"{prefix}{i}": stmt("Activation", f"{prefix}{i}", [ev(str(900000 + i))], subj=agent("GENEA"), obj=agent("GENEB"))
          for i in range(n)}
    return page(st, {h: ev_count for h in st}, next_offset)


# ---------------- ChEBI (OLS4 v1 term and v2 entity records) ----------------
OBO = "http://purl.obolibrary.org/obo/"


def v1_term(label, charge, conj=False):
    links = {"self": {}, "parents": {}}
    if conj:
        links["is_deprotonated_form_of"] = {}
    return json.dumps({"_embedded": {"terms": [{"label": label, "annotation": {"charge": [str(charge)]} if charge is not None else {},
                                                "_links": links}]}})


def v2_entity(label, charge, parents=(), conj_base_of=None, synonyms=()):
    sub = [OBO + "CHEBI_" + p for p in parents]
    if conj_base_of:
        sub.append({"http://www.w3.org/2002/07/owl#onProperty": OBO + "RO_0018033",
                    "http://www.w3.org/2002/07/owl#someValuesFrom": OBO + "CHEBI_" + conj_base_of})
    return json.dumps({"label": [label], "https://w3id.org/chemrof/charge": charge,
                       "http://www.w3.org/2000/01/rdf-schema#subClassOf": sub,
                       "synonym": [{"type": ["reification"], "value": s} for s in synonyms]})


# ---------------- UniProt catalytic activity ----------------
def ca_entry(acc, reactions):
    """reactions: [(equation, [chebi numbers], [pmids], [directionTypes])]."""
    comments = []
    for eq, chebis, pmids, dirs in reactions:
        r = {"name": eq, "reactionCrossReferences": [{"database": "Rhea", "id": "RHEA:FIX" + str(len(comments))}]
             + [{"database": "ChEBI", "id": "CHEBI:" + c} for c in sorted(chebis, key=int)],
             "evidences": [{"evidenceCode": "ECO:0000269", "source": "PubMed", "id": p} for p in pmids]}
        c = {"commentType": "CATALYTIC ACTIVITY", "reaction": r}
        if dirs:
            c["physiologicalReactions"] = [{"directionType": d, "reactionCrossReference": {"database": "Rhea", "id": "RHEA:FIXD"}} for d in dirs]
        comments.append(c)
    return json.dumps({"primaryAccession": acc, "comments": comments})


# ---------------- SIGNOR candidates (r1_signor.candidates shape) ----------------
def signor_cand(sid, effect, mechanism, site, direct="t"):
    rel = {"phosphorylation": "PHOSPHORYLATES", "dephosphorylation": "DEPHOSPHORYLATES"}.get(mechanism)
    reason = None if site else "NO_SITE"
    if reason is None and direct == "f":
        reason = "INDIRECT_EFFECT"
    return {"route": "R1", "source": "SIGNOR", "ref": f"signor:{sid}",
            "subj": {"src": "signor", "name": "GENEA", "type": "protein", "id": "PFIX01", "db": "UNIPROT"},
            "obj": {"src": "signor", "name": "GENEB", "type": "protein", "id": "PFIX02", "db": "UNIPROT"},
            "relation": rel if site else None, "map_reason": reason, "site": site if rel and site else None,
            "effect": effect, "mechanism": mechanism, "pmid_candidates": ["00000001"], "pmid": None,
            "db_record": f"signor:{sid}", "quote_raw": "FIXTURE sentence", "quote_parts": ["FIXTURE sentence"],
            "locus": "DATABASE", "verification": "V3", "source_class": "CURATED_DATABASE", "species_fixed": "HUMAN",
            "tax_id": "9606", "system": "NOT_STATED", "scope": "NOT_ASSESSED", "preparation": None, "claim_type": "FINDING",
            "extraction": {"route": "R1", "tool": "signor_getdata", "tool_version": "getData.php", "run_id": "fixture"}}
