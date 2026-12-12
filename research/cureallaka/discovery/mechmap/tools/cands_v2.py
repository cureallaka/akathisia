"""Store v2 candidates beyond P2's (HANDOFF-2026-10-05b P3, P5; registry/mappings-v2.json).

INDRA (r2_candidates): P2's candidates (tools/r2_indra.py `make`, unchanged) over the pages
r2_complete.walk_v2 yields, plus the two statement types mappings-v2 `indra_v2_types` maps:
  ActiveForm   exactly one modification with mod_type phosphorylation, a residue and a position ->
               ACTIVE_FORM(agent with that modification -> agent without it), sign +1 when is_active is true,
               -1 when false. No modification, or a phosphorylation without residue or position -> NO_SITE
               (an ACTIVE_FORM is never made from a statement that names no site); more than one -> MULTI_MOD;
               one modification of another type, or no is_active -> UNMAPPED.
  Conversion   CATALYZES_CONVERSION(subj -> each obj_from) and INCREASES_AMOUNT(subj -> each obj_to); no subj
               -> NO_SUBJECT; neither list -> UNMAPPED. Water and hydron are dropped after resolution (store_v2).
Every R2 candidate carries extraction.indra_hash (the statement's matches_hash). P2's reader-evidence rule,
locus rule and NEGATED / NO_TEXT / PROPOSAL rules apply to the new types exactly as r2_indra.make applies them.

SIGNOR (signor_active_form): for every P2 SIGNOR candidate whose (EFFECT, MECHANISM) pair is in mappings-v2
`signor_active_form` and that has a site, ACTIVE_FORM(<substrate>@<site>:p -> <substrate>) with the row's sign
and the row's evidence. It inherits the row's INDIRECT_EFFECT (DIRECT f); a row without a site gives nothing.
"""
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r2_complete  # noqa: E402
import r2_indra  # noqa: E402
from resolve import site_code  # noqa: E402


def _evidence_fields(ev):
    """r2_indra.make's evidence-derived fields, computed the same way."""
    epi = ev.get("epistemics") or {}
    ann = ev.get("annotations") or {}
    cs = ann.get("content_source")
    text = ev.get("text") or ""
    locus = "ABSTRACT" if cs in r2_indra.ABSTRACT_SOURCES else ("OA_FULLTEXT" if cs in r2_indra.OA_SOURCES else "V4")
    tr = ev.get("text_refs") or {}
    pmid = str(ev.get("pmid") or tr.get("PMID") or "").strip()
    return {"negated": bool(epi.get("negated")), "no_text": not text.strip(), "hypothesis": bool(epi.get("hypothesis")),
            "text": text, "locus": locus, "cs": cs, "pmid": pmid, "doi": tr.get("DOI"), "pmcid": tr.get("PMCID")}


def _cand(t, h, ev, run_id, suffix, subj, obj, rel, reason, sign=None):
    f = _evidence_fields(ev)
    if reason is None and subj is None:
        reason = "NO_SUBJECT"
    if reason is None and f["negated"]:
        reason = "NEGATED"
    if reason is None and f["no_text"]:
        reason = "NO_TEXT"
    c = {
        "route": "R2", "source": "INDRA", "ref": f"indra:{h}:{ev.get('source_hash', '')}{suffix}",
        "subj": {"src": "indra", "agent": subj} if subj is not None else None,
        "obj": {"src": "indra", "agent": obj} if obj is not None else None,
        "relation": rel, "map_reason": reason, "site": None, "indra_type": t,
        "pmid_candidates": [f["pmid"]] if f["pmid"].isdigit() else [], "pmid": None, "db_record": None,
        "doi": f["doi"], "pmcid": f["pmcid"],
        "quote_raw": f["text"], "locus": f["locus"], "content_source": f["cs"], "source_api": ev.get("source_api"),
        "verification": None, "source_class": None, "claim_type": "PROPOSAL" if f["hypothesis"] else "FINDING",
        "extraction": {"route": "R2", "tool": "indra_db_rest", "tool_version": ev.get("source_api"), "run_id": run_id},
    }
    if sign is not None:
        c["sign"] = sign
    return c


def make_active_form(s, h, ev, run_id):
    ag = s.get("agent")
    mods = (ag or {}).get("mods") or []
    reason, sign = None, None
    if not mods:
        reason = "NO_SITE"
    elif len(mods) > 1:
        reason = "MULTI_MOD"
    else:
        m = mods[0]
        if m.get("mod_type") != "phosphorylation":
            reason = "UNMAPPED"
        elif not site_code(m.get("residue"), m.get("position")):
            reason = "NO_SITE"
    if reason is None:
        if s.get("is_active") is True:
            sign = "+1"
        elif s.get("is_active") is False:
            sign = "-1"
        else:
            reason = "UNMAPPED"
    base = None
    if ag is not None:
        base = copy.deepcopy(ag)
        base.pop("mods", None)
    # as r2_indra.make: a mapping-level reason leaves the relation empty
    return [_cand("ActiveForm", h, ev, run_id, "", ag, base, None if reason else "ACTIVE_FORM", reason, sign)]


def make_conversion(s, h, ev, run_id):
    subj = s.get("subj")
    out = []
    for role, rel in (("obj_from", "CATALYZES_CONVERSION"), ("obj_to", "INCREASES_AMOUNT")):
        for i, a in enumerate(s.get(role) or []):
            out.append(_cand("Conversion", h, ev, run_id, f":{role}:{i}", subj, a, rel, None))
    if not out:
        out.append(_cand("Conversion", h, ev, run_id, ":none", subj, None, None, "UNMAPPED"))
    return out


def make_v2(s, h, ev, run_id, tmap, v2types):
    t = s.get("type")
    if t == "ActiveForm" and v2types.get("ActiveForm"):
        out = make_active_form(s, h, ev, run_id)
    elif t == "Conversion" and v2types.get("Conversion"):
        out = make_conversion(s, h, ev, run_id)
    else:
        out = [r2_indra.make(s, h, ev, run_id, tmap)]
    ih = str(s.get("matches_hash") if s.get("matches_hash") is not None else h)
    for c in out:
        c["extraction"]["indra_hash"] = ih
    return out


def r2_candidates(seeds, maps, run_id, counters):
    """(P2-page candidates, continuation-page candidates): r2_indra.candidates' loop with the v2 types and
    indra_hash. The first pass walks exactly the pages P2 read, in P2's query order with P2's deduplication,
    so its P2-type candidates equal P2's list; the second walks the continuation pages (deduplicated against
    the first). Each candidate carries `page_part` "p2" or "cont"."""
    readers = set(maps["indra"]["reader_source_apis"])
    dbs = set(maps["indra"]["database_source_apis"])
    tmap = maps["indra"]["types"]
    v2types = maps.get("indra_v2_types") or {}
    p2 = r2_complete.p2_records()
    cr = r2_complete.completion_records()
    seen = set()
    parts = []
    for part in ("p2", "cont"):
        out = []
        for q in r2_indra.queries(seeds):
            for _off, page in r2_complete.walk_v2(q, p2[q], cr.get(q), part):
                for h, s in sorted((page.get("statements") or {}).items()):
                    for i, ev in enumerate(s.get("evidence") or []):
                        key = (str(h), str(ev.get("source_hash", i)))
                        if key in seen:
                            continue
                        seen.add(key)
                        api = ev.get("source_api")
                        if api in dbs:
                            counters.setdefault("dropped_database", {}).setdefault(api, 0)
                            counters["dropped_database"][api] += 1
                            continue
                        for c in make_v2(s, h, ev, run_id, tmap, v2types):
                            if api not in readers:
                                c["map_reason"] = c["map_reason"] or "UNKNOWN_SOURCE"
                                c["unknown_source"] = True
                            c["page_part"] = part
                            out.append(c)
        parts.append(out)
    return parts[0], parts[1]


def signor_active_form(signor_cands, maps):
    """ACTIVE_FORM candidates from P2 SIGNOR candidates (see the module docstring)."""
    rows = {(r["effect"], r["mechanism"]): r for r in maps.get("signor_active_form") or []}
    out = []
    for c in signor_cands:
        row = rows.get((c.get("effect"), c.get("mechanism")))
        if row is None or not c.get("site"):
            continue
        a = copy.deepcopy(c)
        a["ref"] = c["ref"] + ":ACTIVE_FORM"
        a["relation"] = "ACTIVE_FORM"
        a["sign"] = row["sign"]
        a["subj"] = {"src": "signor_state", "base": copy.deepcopy(c["obj"]), "site": c["site"]}
        a["obj"] = copy.deepcopy(c["obj"])
        a["site"] = None
        a["map_reason"] = c["map_reason"] if c.get("map_reason") == "INDIRECT_EFFECT" else None
        out.append(a)
    return out
