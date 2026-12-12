"""V-B: the ten textbook links against the built store (HANDOFF-2026-10-05 P14; registry/vb-v1.json).
No model call; never adds or edits a statement.

    py -B discovery/mechmap/tools/vb.py            # -> runs/P2/vb-v1-result.json
    py -B discovery/mechmap/tools/vb.py --check    # exit 1 when the result file is stale

A link is FOUND when at least one admitted statement that templates-v2 lets a path traverse
(verification V1/V2/V3, claim_type FINDING, state GENERIC, OUT_OF_SCOPE only for a context-generic
relation) has one of the link's relations (and its site, when the link names one) and both endpoints.
An endpoint matches itself (EXACT), or a member or part of it, or a family or complex containing it
(FAMILY): by member sets from store/entities.jsonl (a protein is its own one-member set; a family
matches a family when one member set contains the other; siblings never match). A protein state
matches only itself; VB6's unmodified subject is PARTIAL. NOISE: traversable statements with matching
endpoints and the opposite sign (also counted over all admitted statements).
"""
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mmlib import load_registry  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(MM, "runs", "P2", "vb-v1-result.json")
VOCAB = load_registry("vocab-v2.json")
TEMPL = load_registry("templates-v2.json")


def read_jsonl(p):
    with open(p, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def traversable(s):
    if s["evidence"].get("verification") not in VOCAB["verification_traversed_default"]:
        return False
    if s["labels"].get("claim_type") != "FINDING" or s["system_state"].get("state") != "GENERIC":
        return False
    if s["context"].get("scope") == "OUT_OF_SCOPE" and s["relation"] not in VOCAB["context_generic_relations"]:
        return False
    return s.get("side") == "B"


def members_of(eid, ents):
    if "@" in eid:
        return None  # a state: matches only itself
    e = ents.get(eid)
    if e and e.get("members"):
        return set(e["members"])
    return {eid}


def end_match(stmt_end, link_end, ents):
    """'EXACT' | 'FAMILY' | None."""
    if stmt_end == link_end:
        return "EXACT"
    ms, ml = members_of(stmt_end, ents), members_of(link_end, ents)
    if ms is None or ml is None:
        return None
    if ms <= ml or ml <= ms:
        return "FAMILY"
    return None


def sign_of(rel):
    return VOCAB["relations"].get(rel, {}).get("sign")


def link_sign(link):
    signs = {sign_of(r) for r in link["relations"]}
    return signs.pop() if len(signs) == 1 else None


def evaluate(stmts, ents, vb):
    out = []
    for link in vb["links"]:
        rels = set(link["relations"])
        ls = link_sign(link)
        opp = {"+1": "-1", "-1": "+1"}.get(ls)
        found, partial, noise_t, noise_all = [], [], 0, 0
        for s in stmts:
            sid, oid = s["subject"]["id"], s["object"]["id"]
            ms, mo = end_match(sid, link["subject"], ents), end_match(oid, link["object"], ents)
            if s["relation"] == "FORMS_COMPLEX" and not (ms and mo):
                ms2, mo2 = end_match(oid, link["subject"], ents), end_match(sid, link["object"], ents)
                if ms2 and mo2:
                    ms, mo = ms2, mo2
            tr = traversable(s)
            if opp and ms and mo and sign_of(s["relation"]) == opp:
                noise_all += 1
                noise_t += 1 if tr else 0
            if not tr or s["relation"] not in rels:
                continue
            if link.get("site") and (s.get("mechanism") or {}).get("site") != link["site"]:
                continue
            if ms and mo:
                found.append((s, "EXACT" if ms == mo == "EXACT" else "FAMILY"))
            elif link.get("partial") and "@" in link["subject"] and sid == link["subject"].split("@")[0] and mo:
                partial.append(s)
        if found:
            status = "FOUND"
            level = "EXACT" if any(l == "EXACT" for _, l in found) else "FAMILY"
            used = [s for s, _ in found]
        elif partial:
            status, level, used = "PARTIAL", "PARTIAL", partial
        else:
            status, level, used = "MISSING", None, []
        out.append({
            "id": link["id"], "subject": link["subject"], "object": link["object"], "relations": sorted(rels),
            "site": link.get("site"), "status": status, "match_level": level,
            "matching_statements": sorted(s["stmt_id"] for s in used),
            "matching_by_route_verification": dict(sorted(collections.Counter(
                s["extraction"]["route"] + "|" + s["evidence"]["verification"] for s in used).items())),
            "matching_by_level": dict(sorted(collections.Counter(l for _, l in found).items())),
            "noise_traversable": noise_t, "noise_all_admitted": noise_all,
        })
    return out


def result(store_dir=os.path.join(MM, "store")):
    vb = load_registry("vb-v1.json")
    import store  # the projection may be tracked as statements-b.jsonl or, when large, statements-b.jsonl.gz
    stmts = store.read_projection(store_dir)
    ents = {e["id"]: e for e in read_jsonl(os.path.join(store_dir, "entities.jsonl"))}
    links = evaluate(stmts, ents, vb)
    return {
        "schema": "mechmap/p2/vb-result/v1", "registry": "vb-v1.json",
        "statements_considered": len(stmts), "traversable": sum(1 for s in stmts if traversable(s)),
        "links": links, "found": sum(1 for l in links if l["status"] == "FOUND"),
        "partial": sum(1 for l in links if l["status"] == "PARTIAL"),
        "missing": [l["id"] for l in links if l["status"] == "MISSING"],
        "pass": all(l["status"] == "FOUND" for l in links),
    }


def text(obj):
    return json.dumps(obj, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


# ---------------------------------------------------------------- V-B v2 (HANDOFF-2026-10-05b P9; vb-v2.json)
# `--version 2`: store v2 (store/v2), only statements admitted for use (admission.admitted_for_use: R1, or R2
# ADMITTED under r2-admission-v1) that templates-v3 lets a path traverse (the same test as v1; vocab-v3 tables).
# A composition link (VB6) is FOUND when every part is found (a part with a sign needs a statement of that
# sign: ACTIVE_FORM +1), or when the single statement its also_found_if names exists (subject, object and
# relation parsed from vb-v2's own composition: its first subject, its last object, its last relation);
# PARTIAL when some part is found; else MISSING. A link whose endpoint is chebi: matches that endpoint only
# EXACTly (store v2 has ChEBI-normalised every chebi: endpoint, so VB10 is met only by chebi:16356 itself).
OUT_V2 = os.path.join(MM, "runs", "P2B", "vb-v2-result.json")


def _part_found(part, stmts, ents, rels_sign=None):
    rels = set(part["relations"])
    found = []
    for s in stmts:
        if s["relation"] not in rels or not traversable(s):
            continue
        if part.get("sign") and str(s.get("sign")) != part["sign"]:
            continue
        if part.get("site") and (s.get("mechanism") or {}).get("site") != part["site"]:
            continue
        sid, oid = s["subject"]["id"], s["object"]["id"]
        ms = "EXACT" if sid == part["subject"] else (None if part["subject"].startswith("chebi:") else end_match(sid, part["subject"], ents))
        mo = "EXACT" if oid == part["object"] else (None if part["object"].startswith("chebi:") else end_match(oid, part["object"], ents))
        if s["relation"] == "FORMS_COMPLEX" and not (ms and mo):
            ms2 = end_match(oid, part["subject"], ents)
            mo2 = end_match(sid, part["object"], ents)
            if ms2 and mo2:
                ms, mo = ms2, mo2
        if ms and mo:
            found.append((s, "EXACT" if ms == mo == "EXACT" else "FAMILY"))
    return found


def _noise(link, stmts, ents):
    ls = link_sign(link)
    opp = {"+1": "-1", "-1": "+1"}.get(ls)
    nt = na = 0
    if not opp:
        return 0, 0
    for s in stmts:
        if sign_of(s["relation"]) != opp:
            continue
        if end_match(s["subject"]["id"], link["subject"], ents) and end_match(s["object"]["id"], link["object"], ents):
            na += 1
            nt += 1 if traversable(s) else 0
    return nt, na


def evaluate_v2(stmts, ents, vb):
    out = []
    for link in vb["links"]:
        row = {"id": link["id"]}
        if link.get("composition"):
            parts = [_part_found(p, stmts, ents) for p in link["composition"]]
            first, last = link["composition"][0], link["composition"][-1]
            single = {"subject": first["subject"], "object": last["object"], "relations": last["relations"]}
            alt = _part_found(single, stmts, ents)
            if all(parts):
                status, used, level = "FOUND", [s for p in parts for s, _ in p], "COMPOSITION"
            elif alt:
                status, used, level = "FOUND", [s for s, _ in alt], "SINGLE_STATEMENT"
            elif any(parts):
                status, used, level = "PARTIAL", [s for p in parts for s, _ in p], "PARTIAL"
            else:
                status, used, level = "MISSING", [], None
            row.update({"composition": [{"subject": p["subject"], "object": p["object"], "relations": sorted(p["relations"]),
                                         "sign": p.get("sign"), "found": bool(f), "n_matching": len(f),
                                         "matching_statements": sorted(s["stmt_id"] for s, _ in f)}
                                        for p, f in zip(link["composition"], parts)],
                        "single_statement_found": bool(alt), "status": status, "match_level": level})
            nt = na = 0
        else:
            f = _part_found(link, stmts, ents)
            used = [s for s, _ in f]
            status = "FOUND" if f else "MISSING"
            row.update({"subject": link["subject"], "object": link["object"], "relations": sorted(link["relations"]),
                        "site": link.get("site"), "status": status,
                        "match_level": ("EXACT" if any(l == "EXACT" for _, l in f) else "FAMILY") if f else None,
                        "matching_by_level": dict(sorted(collections.Counter(l for _, l in f).items()))})
            nt, na = _noise(link, stmts, ents)
        row.update({"matching_statements": sorted({s["stmt_id"] for s in used}),
                    "matching_by_route_verification": dict(sorted(collections.Counter(
                        s["extraction"]["route"] + "|" + s["evidence"]["verification"] for s in {x["stmt_id"]: x for x in used}.values()).items())),
                    "matching_by_source": dict(sorted(collections.Counter(
                        s["extraction"]["tool"] for s in {x["stmt_id"]: x for x in used}.values()).items())),
                    "noise_traversable": nt, "noise_all_admitted": na})
        out.append(row)
    return out


def result_v2(store_dir=os.path.join(MM, "store", "v2")):
    global VOCAB
    import admission
    import store
    vb = load_registry("vb-v2.json")
    saved, VOCAB = VOCAB, load_registry("vocab-v3.json")
    try:
        allst = store.read_projection(store_dir)
        adm = admission.read(store_dir)
        stmts = [s for s in allst if admission.admitted_for_use(s, adm)]
        ents = {e["id"]: e for e in read_jsonl(os.path.join(store_dir, "entities.jsonl"))}
        links = evaluate_v2(stmts, ents, vb)
        return {
            "schema": "mechmap/p2b/vb-result/v2", "registry": "vb-v2.json",
            "statements_considered": len(allst), "admitted_for_use": len(stmts),
            "traversable": sum(1 for s in stmts if traversable(s)),
            "links": links, "found": sum(1 for l in links if l["status"] == "FOUND"),
            "partial": sum(1 for l in links if l["status"] == "PARTIAL"),
            "missing": [l["id"] for l in links if l["status"] == "MISSING"],
            "pass": all(l["status"] == "FOUND" for l in links),
        }
    finally:
        VOCAB = saved


def main():
    if sys.argv[1:3] == ["--version", "2"]:
        r = result_v2()
        if sys.argv[3:] == ["--check"]:
            with open(OUT_V2, encoding="utf-8") as f:
                ok = f.read() == text(r)
            print("vb v2 --check: " + ("OK" if ok else "STALE"))
            sys.exit(0 if ok else 1)
        os.makedirs(os.path.dirname(OUT_V2), exist_ok=True)
        with open(OUT_V2, "w", encoding="utf-8", newline="\n") as f:
            f.write(text(r))
        for l in r["links"]:
            print(l["id"], l["status"], l["match_level"], len(l["matching_statements"]), l["matching_by_route_verification"], "noise", l["noise_traversable"])
        print("pass", r["pass"])
        return
    r = result()
    if sys.argv[1:] == ["--check"]:
        with open(OUT, encoding="utf-8") as f:
            ok = f.read() == text(r)
        print("vb --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text(r))
    for l in r["links"]:
        print(l["id"], l["status"], l["match_level"], len(l["matching_statements"]), l["matching_by_route_verification"], "noise", l["noise_traversable"])
    print("pass", r["pass"])


if __name__ == "__main__":
    main()
