"""Readout review v5 and table v5 (HANDOFF-2026-10-08d P5, T4; registry/r3-slice-v4.json `readout_review`). No model
call here; the panel runs through tools/panel/panel-p3e.mjs --name readout-review-v5 (task readout-review-v2, prompt
unchanged: J1 on every item, J2 on J1's direction answers, seat S on J2's content-filter abstentions; entry as v2).

    py -B discovery/mechmap/tools/readout_v5.py candidates [--check]  # runs/P3E/readout-candidates.json
    py -B discovery/mechmap/tools/readout_v5.py items [--check]       # work/items/readout-review-v5.jsonl + runs/P3E/readout-review/items.jsonl
    py -B discovery/mechmap/tools/readout_v5.py cleared [--check]     # runs/P3E/readouts-v5-cleared.json

Candidates (as r3-readouts-v3.json's third group, for P3e's statements): the normalised object-side behaviour measure
of every P3e statement in the pre-store (work/store-r3e-pre/quarantine.jsonl: run P3E, UNMAPPED_READOUT, cause
NO_PHRASE, every other check passing: `candidate` set), that is no v1 phrase, no excluded_on_purpose phrase, no
phrase of table v4 (a table row, a multi entry, an own-name entry used or unused), no AMBIGUOUS phrase of tables v2 or
v3, was not judged against all seven constructs by an earlier review (v2, v3, v4: an item with a verdict), and that the
firewall does not flag (each exclusion counted); its constructs are the ones no earlier review judged. Phrases in
sorted order, shuffled with random.Random(20261084) (never alphabetical).
Items: one per (phrase, construct) in that order, all items of a phrase together, constructs in r3-readouts-v1.json's
order; slots MEASURE, CONSTRUCT_NAME, CONSTRUCT_DEFINITION as v2. No item cap: the panel stops at the $2 sub-cap and
the rest are NOT_JUDGED.
Table v5: table v4's construction (tools/readout_v4.py table_doc: v1's phrases, then per phrase the constructs entered
across the reviews, a construct's direction from the earliest review that entered it; one construct a row, an own name
its construct, two or more a multi entry) over reviews v2, v3, v4 and v5. Table v4 rebuilt from v2-v4's verdicts must
equal runs/P3D/readouts-v4-cleared.json (else this module misreads them). A v5 phrase is no table v4 phrase, so no
table v4 entry changes.
"""
import collections
import hashlib
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items as it  # noqa: E402
import r3_store as rs  # noqa: E402
import r3b_store as rbs  # noqa: E402
import readout_review as rv  # noqa: E402
import readout_v2 as rv2  # noqa: E402
import readout_v3 as rv3  # noqa: E402
import readout_v4 as rv4  # noqa: E402
from mmlib import Firewall, load_registry  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
RUNS_P3E = os.path.join(MM, "runs", "P3E")
CANDIDATES = os.path.join(RUNS_P3E, "readout-candidates.json")
RUN_DIR = os.path.join(RUNS_P3E, "readout-review")
ITEMS = os.path.join(it.ITEMS, "readout-review-v5.jsonl")
TRACKED_ITEMS = os.path.join(RUN_DIR, "items.jsonl")
CLEARED = os.path.join(RUNS_P3E, "readouts-v5-cleared.json")
PRE_QUARANTINE = os.path.join(MM, "work", "store-r3e-pre", "quarantine.jsonl")
TASK = rv2.TASK
SEED = 20261084


def earlier_reviews():
    """[(source, tracked, verdicts)] of reviews v2 (P3B), v3 (P3C) and v4 (P3D)."""
    out = []
    for src, d in (("v2", rv2.RUN_DIR), ("v3", rv3.RUN_DIR), ("v4", rv4.RUN_DIR)):
        out.append((src, it.read_jsonl(os.path.join(d, "items.jsonl")), it.read_jsonl(os.path.join(d, "verdicts.jsonl"))))
    return out


def judged_pairs(reviews):
    """{phrase: {constructs judged}} over the earlier reviews (an item with a verdict)."""
    out = collections.defaultdict(set)
    for _src, tracked, verdicts in reviews:
        done = {v["item_id"] for v in verdicts}
        for t in tracked:
            if t["item_id"] in done:
                out[t["phrase"]].add(t["construct"])
    return out


def table_v4_phrases(v4_doc, v2_doc, v3_doc):
    """Normalised phrases table v4 holds or that tables v2/v3 listed AMBIGUOUS."""
    ph = {rbs.readout_norm(r["phrase"]) for r in v4_doc["table"]}
    ph |= {rbs.readout_norm(m["phrase"]) for m in v4_doc.get("multi") or []}
    ph |= {rbs.readout_norm(o["phrase"]) for k in ("own_name", "own_name_unused") for o in v4_doc.get(k) or []}
    ph |= {rbs.readout_norm(a["phrase"]) for d in (v2_doc, v3_doc) for a in (d or {}).get("ambiguous") or []}
    return ph


def candidates_doc(pre_quarantine, reviews, v4_doc, v2_doc, v3_doc, r1=None, fw=None, seed=SEED):
    fw = fw or Firewall()
    r1 = r1 or load_registry("r3-readouts-v1.json")
    cons = rv3.constructs_order(r1)
    v1, excl = rv2.v1_keys(r1)
    in_v4 = table_v4_phrases(v4_doc, v2_doc, v3_doc)
    judged = judged_pairs(reviews)
    stm, pm = collections.Counter(), collections.defaultdict(set)
    for q in pre_quarantine:
        if (q.get("run") == "P3E" and q.get("reason") == "UNMAPPED_READOUT" and q.get("cause") == "NO_PHRASE"
                and q.get("candidate")):
            stm[q["candidate"]] += 1
            pm[q["candidate"]].add(q["pmid"])
    counts = collections.Counter()
    new = []
    for ph in sorted(stm):
        done = judged.get(ph) or set()
        if ph in v1:
            counts["excluded_v1_phrase"] += 1
        elif ph in excl:
            counts["excluded_on_purpose"] += 1
        elif ph in in_v4:
            counts["excluded_table_v4_or_ambiguous_phrase"] += 1
        elif all(c in done for c in cons):
            counts["excluded_judged_all_seven"] += 1
        elif fw.hits(ph):
            counts["firewall_dropped"] += 1
        else:
            new.append({"phrase": ph, "statements": stm[ph], "pmids": len(pm[ph]), "constructs": [c for c in cons if c not in done],
                        "judged_in_part_before": bool(done)})
    random.Random(seed).shuffle(new)
    counts.update({"p3e_candidate_statements": sum(stm.values()), "p3e_distinct_phrases": len(stm), "new_phrases": len(new),
                   "new_statements": sum(x["statements"] for x in new), "new_items": sum(len(x["constructs"]) for x in new)})
    return {"schema": "mechmap/p3e/readout-candidates/v1", "registry": "r3-slice-v4.json readout_review",
            "sources": {"new": "work/store-r3e-pre/quarantine.jsonl (r3e_store.py pre), P3e statements",
                        "judged_before": "runs/P3B, runs/P3C, runs/P3D readout-review (items.jsonl, verdicts.jsonl)"},
            "seed": seed, "new": new, "counts": dict(sorted(counts.items()))}


def item_id(construct, phrase):
    return "RR5-" + hashlib.sha256(f"{construct}|{phrase}".encode("utf-8")).hexdigest()[:10]


def build_items(cands, bridge=None, fw=None):
    defs = rv.definitions(bridge or load_registry("bridge-v1.json"))
    fw = fw or Firewall()
    items, tracked = [], []
    for c in cands["new"]:
        for k in c["constructs"]:
            slots = {"MEASURE": c["phrase"], "CONSTRUCT_NAME": rv.construct_name(k), "CONSTRUCT_DEFINITION": defs[k]}
            hits = [h for v in slots.values() for h in fw.hits(v)]
            if hits:
                raise ValueError(f"firewall match in a readout-v5 item ({k}): {sorted(set(hits))}")
            iid = item_id(k, c["phrase"])
            items.append({"item_id": iid, "construct": k, "phrase": c["phrase"], "task": TASK, "slots": slots})
            tracked.append({"item_id": iid, "construct": k, "phrase": c["phrase"], "group": 3})
    if len({t["item_id"] for t in tracked}) != len(tracked):
        raise ValueError("a (phrase, construct) pair appears twice among the v5 items")
    return items, tracked


def table_doc_v5(reviews, v5_tracked, v5_verdicts, v4_doc, v1_cleared=None, status=None, constructs=None):
    """Table v5 (module docstring); raises when table v4 rebuilt from the earlier verdicts is not runs/P3D's."""
    v1_cleared = v1_cleared if v1_cleared is not None else rs.cleared_readouts()
    constructs = constructs or rv3.constructs_order()
    per = []
    for src, tracked, verdicts in reviews:
        done = {v["item_id"] for v in verdicts}
        p, _ = rv3.entered_pairs([t for t in tracked if t["item_id"] in done], verdicts)
        per.append((src, p))
    mine4 = rv4.table_doc(v1_cleared, per, None, constructs)
    for k in ("table", "multi", "own_name", "own_name_unused"):
        if mine4[k] != v4_doc[k]:
            raise ValueError(f"table v4 rebuilt from reviews v2-v4 differs from runs/P3D/readouts-v4-cleared.json ({k})")
    per5, st5 = rv3.entered_pairs(v5_tracked, v5_verdicts)
    if status == "CAP_REACHED" and st5.get("NOT_JUDGED:NOT_REACHED"):
        st5["NOT_JUDGED:CAP"] += st5.pop("NOT_JUDGED:NOT_REACHED")
    doc = rv4.table_doc(v1_cleared, per + [("v5", per5)], None, constructs)
    v4_rows = {(r["phrase"], r["construct"]) for r in v4_doc["table"]}
    if not v4_rows <= {(r["phrase"], r["construct"]) for r in doc["table"]} or any(
            m not in doc["multi"] for m in v4_doc["multi"]):
        raise ValueError("table v5 changes a table v4 entry")
    doc["schema"] = "mechmap/p3e/readouts-v5-cleared/v1"
    doc["registry"] = "r3-slice-v4.json readout_review"
    doc["verdicts"] = doc["verdicts"] + ["runs/P3E/readout-review/verdicts.jsonl"]
    c = doc["counts"]
    c["v5_items"] = len(v5_tracked)
    c["v5_item_states"] = dict(sorted(st5.items()))
    c["v5_pairs_entered"] = sum(len(v) for v in per5.values())
    c["v5_phrases_entered"] = len(per5)
    c["v5_rows"] = sum(1 for r in doc["table"] if r["source"] == "v5")
    c["v5_multi_phrases"] = sum(1 for m in doc["multi"] if any(x["source"] == "v5" for x in m["constructs"]))
    c["j2_calls"] = sum(1 for v in v5_verdicts if v.get("j2"))
    c["s_calls"] = sum(1 for v in v5_verdicts if v.get("s"))
    return doc


def main():
    a = sys.argv[1:]
    chk = "--check" in a
    if a[:1] == ["candidates"]:
        doc = candidates_doc(rs.read_jsonl(PRE_QUARANTINE), earlier_reviews(), rs.read_json(rv4.CLEARED),
                             rs.read_json(rv2.CLEARED), rs.read_json(rv3.CLEARED))
        rv3._write_or_check(CANDIDATES, json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n", chk,
                            "readout-candidates-v5")
        print(json.dumps(doc["counts"]))
        return
    if a[:1] == ["items"]:
        items, tracked = build_items(rs.read_json(CANDIDATES))
        if chk:
            ok = all(os.path.exists(p) and open(p, encoding="utf-8").read().replace("\r\n", "\n") == it.file_text(x)
                     for p, x in ((ITEMS, items), (TRACKED_ITEMS, tracked)))
            print("readout-review-v5 items --check: " + ("OK" if ok else "STALE"))
            sys.exit(0 if ok else 1)
        it.dump_jsonl(ITEMS, items)
        it.dump_jsonl(TRACKED_ITEMS, tracked)
        print("readout-review-v5 items", len(items), "phrases", len({t["phrase"] for t in tracked}))
        return
    if a[:1] == ["cleared"]:
        tracked = it.read_jsonl(TRACKED_ITEMS) if os.path.exists(TRACKED_ITEMS) else []
        vp = os.path.join(RUN_DIR, "verdicts.jsonl")
        verdicts = it.read_jsonl(vp) if os.path.exists(vp) else []
        st = (rs.read_json(os.path.join(RUN_DIR, "run.json")) or {}).get("status")
        doc = table_doc_v5(earlier_reviews(), tracked, verdicts, rs.read_json(rv4.CLEARED), status=st)
        rv3._write_or_check(CLEARED, json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n", chk,
                            "readouts-v5-cleared")
        print(json.dumps(doc["counts"]))
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
