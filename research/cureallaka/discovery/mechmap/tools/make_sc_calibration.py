"""Statement-check calibration set (HANDOFF-2026-10-05 P13; registry/va-v1.json `calibration`).
No model call.

    py -B discovery/mechmap/tools/make_sc_calibration.py            # -> runs/P2/calibration-sc-v1.jsonl + work/items/
    py -B discovery/mechmap/tools/make_sc_calibration.py --check    # exit 1 when stale

Frame: admitted SIGNOR statements (va-v1 admitted: V1/V2/V3) whose SIGNOR sentence passed the quote
rule against the PubMed title or abstract (evidence.quote_in_abstract true), sorted by stmt_id and
shuffled with the calibration seed. POS: walk the shuffled frame, at most one per PMID, until 24.
NEG: walk on, never a POS PMID, every NEG item a distinct PMID; per type in the order DIR, ENT, SIGN,
SITE take the next statements the corruption applies to, until 6 each; a SITE shortfall is filled
with further SIGN items (fallback: true, logged). Each corruption draws from its own RNG seeded with
"<seed>:<stmt_id>:<type>", so an item does not depend on the walk order of others.
"""
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items as it  # noqa: E402
from mmlib import load_registry  # noqa: E402

OUT = os.path.join(it.RUNS, "calibration-sc-v1.jsonl")
ITEMS_OUT = os.path.join(it.ITEMS, "sc-calibration.jsonl")  # panel --name sc-calibration
SWAP = {"ACTIVATES": "INHIBITS", "INHIBITS": "ACTIVATES", "INCREASES_AMOUNT": "DECREASES_AMOUNT",
        "DECREASES_AMOUNT": "INCREASES_AMOUNT", "EXPRESSION_UP": "EXPRESSION_DOWN", "EXPRESSION_DOWN": "EXPRESSION_UP",
        "PHOSPHORYLATES": "DEPHOSPHORYLATES", "DEPHOSPHORYLATES": "PHOSPHORYLATES"}


def corrupt(s, ctype, seed, ents):
    """{field: new value} or None when the corruption does not apply."""
    rng = random.Random(f"{seed}:{s['stmt_id']}:{ctype}")
    subj, obj, rel = s["subject"]["id"], s["object"]["id"], s["relation"]
    sentence = s["evidence"].get("quote") or ""
    if ctype == "DIR":
        if rel == "FORMS_COMPLEX" or subj == obj:
            return None
        return {"subject": obj, "object": subj}
    if ctype == "ENT":
        kind = (ents.get(obj) or {}).get("kind")
        low = sentence.lower()
        cands = []
        for eid in sorted(ents):
            e = ents[eid]
            if eid in (obj, subj) or e.get("kind") != kind:
                continue
            words = [e.get("label") or ""] + list(e.get("names") or [])
            if any(w and w.lower() in low for w in words):
                continue
            cands.append(eid)
        return {"object": rng.choice(cands)} if cands else None
    if ctype == "SIGN":
        return {"relation": SWAP[rel]} if rel in SWAP else None
    if ctype == "SITE":
        site = (s.get("mechanism") or {}).get("site")
        if not site or site[0] not in "STY":
            return None
        written = {int(n) for n in re.findall(r"\d+", sentence)}
        pos = [p for p in range(1, 1000) if p not in written and p != int(site[1:])]
        return {"site": site[0] + str(rng.choice(pos))}
    raise ValueError(ctype)


def build():
    va = load_registry("va-v1.json")
    cal = va["calibration"]
    stmts, ents, titles = it.load()
    frame = sorted((s for s in stmts if it.admitted_va(s) and s["extraction"]["tool"] == "signor_getdata"
                    and s["evidence"].get("quote_in_abstract") is True and s["evidence"].get("pmid")),
                   key=lambda s: s["stmt_id"])
    order = list(frame)
    random.Random(cal["seed"]).shuffle(order)
    pos, pos_pm = [], set()
    for s in order:
        if len(pos) == cal["pos"]:
            break
        if s["evidence"]["pmid"] not in pos_pm:
            pos.append(s)
            pos_pm.add(s["evidence"]["pmid"])
    pos_ids = {s["stmt_id"] for s in pos}
    rest = [s for s in order if s["stmt_id"] not in pos_ids and s["evidence"]["pmid"] not in pos_pm]
    used = set(pos_pm)
    neg = []
    for ctype in cal["types"]:
        n = 0
        for s in rest:
            if n == cal["neg_per_type"]:
                break
            if s["evidence"]["pmid"] in used:
                continue
            c = corrupt(s, ctype, cal["seed"], ents)
            if c is None:
                continue
            neg.append((s, ctype, c, False))
            used.add(s["evidence"]["pmid"])
            n += 1
        if ctype == "SITE" and n < cal["neg_per_type"]:
            short = cal["neg_per_type"] - n
            for s in rest:
                if short == 0:
                    break
                if s["evidence"]["pmid"] in used:
                    continue
                c = corrupt(s, "SIGN", cal["seed"], ents)
                if c is None:
                    continue
                neg.append((s, "SIGN", c, True))
                used.add(s["evidence"]["pmid"])
                short -= 1
    rows, item_rows = [], []
    for s in pos:
        iid = it.item_id(s["stmt_id"])
        rows.append({"item_id": iid, "stmt_id": s["stmt_id"], "pmid": s["evidence"]["pmid"], "frame": "CALIBRATION",
                     "label": "POS", "type": None, "corrupted": None, "fallback": False})
        item_rows.append(item(iid, s, {}, titles, ents, "POS", None))
    for s, ctype, c, fb in neg:
        iid = it.item_id(s["stmt_id"], ctype)
        rows.append({"item_id": iid, "stmt_id": s["stmt_id"], "pmid": s["evidence"]["pmid"], "frame": "CALIBRATION",
                     "label": "NEG", "type": ctype, "corrupted": c, "fallback": fb})
        item_rows.append(item(iid, s, c, titles, ents, "NEG", ctype))
    rows.sort(key=lambda r: r["item_id"])
    item_rows.sort(key=lambda r: r["item_id"])
    random.Random(va["panel_shuffle_seed"]).shuffle(item_rows)
    return rows, item_rows, {"frame": len(frame), "pos": len(pos), "neg": len(neg),
                             "site_fallback": sum(1 for x in neg if x[3])}


def item(iid, s, c, titles, ents, label, ctype):
    subj = c.get("subject", s["subject"]["id"])
    obj = c.get("object", s["object"]["id"])
    rel = c.get("relation", s["relation"])
    site = c.get("site", (s.get("mechanism") or {}).get("site"))
    return {"item_id": iid, "stmt_id": s["stmt_id"], "pmid": s["evidence"]["pmid"], "label": label, "type": ctype,
            "task": "statement-check",
            "slots": {"TITLE": titles.get(s["evidence"]["pmid"], ""), "SENTENCE": s["evidence"].get("quote") or "",
                      "STATEMENT": it.statement_text(subj, rel, obj, site, ents)}}


# ---------------------------------------------------------------- calibration v2 (HANDOFF-2026-10-05b P8)
# `--version 2 [--fetch | --check]`. registry/va-v2.json `calibration`; no model call.
# Rows: SIGNOR's full human dataset (getData.php?organism=9606, one request, cached), mapped exactly as store v2
# maps SIGNOR rows (r1_signor.candidates over those rows, mappings-v2.json; UNMAPPED / NO_SITE / INDIRECT_EFFECT
# drop out) and resolved as store v2 resolves them (store_v2.resolve_spec_v2, ChEBI normalisation, the FORMS_COMPLEX
# order). Frame, in order: (1) the row's PMID has at most 3 rows in the dataset; (2) no quarantine reason; (3) fresh:
# no PMID a P2 panel judged; (4) a PubMed record, side B after routing (passb.side); (5) the record (store.record_of)
# passes validate_v3 and is V3; (6) its stmt_id was not judged by a P2 panel; (7) some sentence part names both
# entities (items_v2: the text slot is the sentence, not the abstract fallback); (8) a site row: a part that names
# both entities names a residue of the site's type. Draw: the frame sorted by stmt_id, shuffled with
# random.Random(seed); POS one per PMID until 24; NEG walks on, never a POS PMID, each a distinct PMID, per type in the
# order DIR, ENT, SIGN, SITE until 6 each; no SITE->SIGN fallback (va-v2 does not carry va-v1's site_fallback). Fewer
# than 48 distinct PMIDs, or a type short: UNDERPOWERED (reported, never filled from another source).
# ENT draws from store v2's entities; corruptions are va-v1's, judged against the TEXT shown.
# --fetch (T3, online) fills the caches the build needs: lookups, UniProt gene synonyms, PubMed records.
OUT_V2 = os.path.join(it.MM, "runs", "P2B", "calibration-sc-v2.jsonl")
FRAME_V2 = os.path.join(it.MM, "runs", "P2B", "calibration-frame-v2.json")
ITEMS_OUT_V2 = os.path.join(it.ITEMS, "sc-calibration-v2.jsonl")  # panel --name sc-calibration-v2
FULL_URL = "https://signor.uniroma2.it/getData.php?organism=9606"


def full_rows():
    import net
    import r1_signor
    rec = net.get(FULL_URL, timeout=600)
    seen, rows = set(), []
    for line in rec["body"].split("\n"):
        if not line.strip():
            continue
        f = line.rstrip("\r").split("\t")
        if len(f) < 28:
            continue
        r = dict(zip(r1_signor.FIELDS, f[:28]))
        if r["SIGNOR_ID"] not in seen:
            seen.add(r["SIGNOR_ID"])
            rows.append(r)
    return rows


def build_v2(online=False):
    import collections
    import json
    import net
    import net_p2b
    import passb
    import r1_signor
    import store
    import store_v2
    import validate_v3
    import items_v2 as iv
    from chebi import Chebi
    from famplex import FamPlex
    from resolve import Lookups, Resolver
    net_p2b.install()
    net.set_offline(not online)
    va = load_registry("va-v2.json")
    cal = va["calibration"]
    maps = store.read_json(os.path.join(it.MM, "registry", "mappings-v2.json"))
    rows = full_rows()
    by_id = {r["SIGNOR_ID"]: r for r in rows}
    per_pm = collections.Counter(r["PMID"].strip() for r in rows)
    saved = r1_signor.all_rows
    r1_signor.all_rows = lambda seeds: (rows, [])
    try:
        cands = r1_signor.candidates(None, maps, "P2B-CAL")
    finally:
        r1_signor.all_rows = saved
    judged_ids, judged_pm = iv.p2_judged()
    info = collections.OrderedDict()
    info["rows"] = len(rows)
    c1 = [c for c in cands if c["pmid_candidates"] and per_pm[c["pmid_candidates"][0]] <= 3]
    info["1_pmid_at_most_3_rows"] = len(c1)
    c2 = [c for c in c1 if not c.get("map_reason")]
    info["2_mapped"] = len(c2)
    c3 = [c for c in c2 if iv.fresh(None, c["pmid_candidates"][0], judged_ids, judged_pm)]
    info["3_fresh_pmid"] = len(c3)
    lk = Lookups()
    res = Resolver(lk, FamPlex())
    ch = Chebi()
    stats = collections.Counter()
    store.prefetch(res, c3)
    store_v2.resolve_all(res, ch, c3, stats, {})
    for c in c3:
        if not c["reasons"]:
            store_v2.normalise(res, ch, c, stats)
        if c.get("relation") == "FORMS_COMPLEX" and c["s_id"] and c["o_id"] and c["o_id"] < c["s_id"]:
            c["s_id"], c["o_id"], c["s_iso"], c["o_iso"] = c["o_id"], c["s_id"], c["o_iso"], c["s_iso"]
            c["swapped"] = True
    c4 = [c for c in c3 if not c["reasons"]]
    info["4_resolved"] = len(c4)
    pmids = sorted({c["pmid_candidates"][0] for c in c4}, key=int)
    records = passb.pubmed_records(pmids, {})
    syn = iv.uniprot_names(sorted({x.split(":", 1)[1].split("@")[0] for c in c4 for x in (c["s_id"], c["o_id"])
                                   if x and x.startswith("uniprot:")}))
    p10 = maps["p10"]
    frame = []
    n5 = n6 = n7 = n8 = 0
    for c in c4:
        c["pmid"] = c["pmid_candidates"][0]
        rec = records.get(c["pmid"])
        if rec is None or passb.side(rec) != "B":
            continue
        c["pubmed"], c["side"] = rec, "B"
        n5 += 1
        r = store.record_of(c, {}, {}, p10, stats)
        r["stmt_id"] = stmt_id_of(r)
        if validate_v3.check(r) or r["evidence"].get("verification") != "V3":
            continue
        n6 += 1
        if not iv.fresh(r["stmt_id"], c["pmid"], judged_ids, judged_pm):
            continue
        n7 += 1
        row = by_id[c["ref"].split(":", 1)[1]]
        na, nb = row["ENTITYA"], row["ENTITYB"]
        if c.get("swapped"):
            na, nb = nb, na
        names_a = iv.names_for(r["subject"]["id"], na, res.entities, syn)
        names_b = iv.names_for(r["object"]["id"], nb, res.entities, syn)
        text, why = iv.calibration_text(row["SENTENCE"], names_a, names_b, (r.get("mechanism") or {}).get("site"))
        if why:
            continue
        n8 += 1
        frame.append({"r": r, "text": text, "signor_id": row["SIGNOR_ID"]})
    info["5_side_B"] = n5
    info["6_valid_V3"] = n6
    info["7_fresh_stmt"] = n7
    info["8_names_both_and_site"] = n8
    info["frame_distinct_pmids"] = len({f["r"]["evidence"]["pmid"] for f in frame})
    frame.sort(key=lambda f: f["r"]["stmt_id"])
    order = list(frame)
    random.Random(cal["seed"]).shuffle(order)
    pos, pos_pm = [], set()
    for f in order:
        if len(pos) == cal["pos"]:
            break
        if f["r"]["evidence"]["pmid"] not in pos_pm:
            pos.append(f)
            pos_pm.add(f["r"]["evidence"]["pmid"])
    pos_ids = {f["r"]["stmt_id"] for f in pos}
    rest = [f for f in order if f["r"]["stmt_id"] not in pos_ids and f["r"]["evidence"]["pmid"] not in pos_pm]
    store_ents = {e["id"]: e for e in it.read_jsonl(os.path.join(iv.STORE_V2, "entities.jsonl"))}
    used = set(pos_pm)
    neg = []
    for ctype in cal["types"]:
        n = 0
        for f in rest:
            if n == cal["neg_per_type"]:
                break
            if f["r"]["evidence"]["pmid"] in used:
                continue
            view = dict(f["r"], evidence=dict(f["r"]["evidence"], quote=f["text"]))
            pool = dict(store_ents)  # replacements come from store v2's entities; the item's own ends give the kind
            for end in (f["r"]["subject"]["id"], f["r"]["object"]["id"]):
                if end not in pool and end in res.entities:
                    pool[end] = res.entities[end]
            cc = corrupt(view, ctype, cal["seed"], pool)
            if cc is None:
                continue
            neg.append((f, ctype, cc))
            used.add(f["r"]["evidence"]["pmid"])
            n += 1
    ents_all = {**store_ents, **res.entities}
    out_rows, item_rows = [], []
    for f in pos:
        r = f["r"]
        iid = it.item_id(r["stmt_id"])
        out_rows.append({"item_id": iid, "stmt_id": r["stmt_id"], "pmid": r["evidence"]["pmid"], "frame": "CALIBRATION",
                         "label": "POS", "type": None, "corrupted": None, "text_slot": "SENTENCE", "signor_id": f["signor_id"]})
        item_rows.append(item_v2(iid, f, {}, records, ents_all, "POS", None))
    for f, ctype, cc in neg:
        r = f["r"]
        iid = it.item_id(r["stmt_id"], ctype)
        out_rows.append({"item_id": iid, "stmt_id": r["stmt_id"], "pmid": r["evidence"]["pmid"], "frame": "CALIBRATION",
                         "label": "NEG", "type": ctype, "corrupted": cc, "text_slot": "SENTENCE", "signor_id": f["signor_id"]})
        item_rows.append(item_v2(iid, f, cc, records, ents_all, "NEG", ctype))
    out_rows.sort(key=lambda r: r["item_id"])
    item_rows.sort(key=lambda r: r["item_id"])
    random.Random(va["panel_shuffle_seed"]).shuffle(item_rows)
    by_type = {t: sum(1 for x in neg if x[1] == t) for t in cal["types"]}
    pms = {r["pmid"] for r in out_rows}
    info.update({"pos": len(pos), "neg": len(neg), "neg_by_type": by_type, "distinct_pmids_drawn": len(pms),
                 "minimum_distinct_pmids": cal["minimum_distinct_pmids"],
                 "state": "UNDERPOWERED" if (len(pos) < cal["pos"] or any(v < cal["neg_per_type"] for v in by_type.values())
                                             or len(pms) < cal["minimum_distinct_pmids"]) else "AS_REGISTERED"})
    frame_doc = {"schema": "mechmap/p2b/calibration-frame/v2", "registry": "va-v2.json", "steps": dict(info),
                 "requests_note": "counts only; the frame's statements are listed by the drawn items"}
    return out_rows, item_rows, frame_doc


def stmt_id_of(r):
    from mmlib import stmt_id
    return stmt_id(r)


def item_v2(iid, f, c, records, ents, label, ctype):
    import items_v2 as iv
    r = f["r"]
    subj = c.get("subject", r["subject"]["id"])
    obj = c.get("object", r["object"]["id"])
    rel = c.get("relation", r["relation"])
    site = c.get("site", (r.get("mechanism") or {}).get("site"))
    rec = records.get(r["evidence"]["pmid"]) or {}
    return {"item_id": iid, "stmt_id": r["stmt_id"], "pmid": r["evidence"]["pmid"], "label": label, "type": ctype,
            "task": iv.TASK,
            "slots": {"TITLE": rec.get("title", ""), "TEXT": f["text"],
                      "STATEMENT": iv.statement_text(subj, rel, obj, site, ents, r.get("sign"))}}


def main_v2(args):
    import json
    rows, item_rows, frame_doc = build_v2(online="--fetch" in args)
    ftext = json.dumps(frame_doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n"
    if "--check" in args:
        ok = os.path.exists(OUT_V2) and open(OUT_V2, encoding="utf-8").read() == it.file_text(rows)
        ok = ok and os.path.exists(ITEMS_OUT_V2) and open(ITEMS_OUT_V2, encoding="utf-8").read() == it.file_text(item_rows)
        ok = ok and os.path.exists(FRAME_V2) and open(FRAME_V2, encoding="utf-8").read() == ftext
        print("calibration v2 --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    if "--fetch" in args:
        print("fetch pass done:", json.dumps(frame_doc["steps"]))
        return
    it.dump_jsonl(OUT_V2, rows)
    it.dump_jsonl(ITEMS_OUT_V2, item_rows)
    os.makedirs(os.path.dirname(FRAME_V2), exist_ok=True)
    with open(FRAME_V2, "w", encoding="utf-8", newline="\n") as f:
        f.write(ftext)
    print(json.dumps(frame_doc["steps"]))


def main():
    if sys.argv[1:3] == ["--version", "2"]:
        main_v2(sys.argv[3:])
        return
    rows, item_rows, info = build()
    if sys.argv[1:] == ["--check"]:
        ok = os.path.exists(OUT) and open(OUT, encoding="utf-8").read() == it.file_text(rows)
        ok = ok and os.path.exists(ITEMS_OUT) and open(ITEMS_OUT, encoding="utf-8").read() == it.file_text(item_rows)
        print("calibration --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    it.dump_jsonl(OUT, rows)
    it.dump_jsonl(ITEMS_OUT, item_rows)
    print(info, "by type", {t: sum(1 for r in rows if r["type"] == t) for t in ["DIR", "ENT", "SIGN", "SITE"]})


if __name__ == "__main__":
    main()
