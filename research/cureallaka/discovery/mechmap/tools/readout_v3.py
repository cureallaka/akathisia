"""Readout review v3 (HANDOFF-2026-10-07b P5, T4; registry/r3-readouts-v3.json). No model call here; the panel runs
through tools/panel/panel-p3c.mjs --name readout-review-v3 (task readout-review-v2, prompt unchanged: J1 on every item,
J2 on J1's direction answers, seat S on J2's content-filter abstentions; entry as v2).

    py -B discovery/mechmap/tools/readout_v3.py candidates [--check]  # runs/P3C/readout-candidates.json
    py -B discovery/mechmap/tools/readout_v3.py items [--check]       # work/items/readout-review-v3.jsonl + runs/P3C/readout-review/items.jsonl
    py -B discovery/mechmap/tools/readout_v3.py cleared [--check]     # runs/P3C/readouts-v3-cleared.json

Candidates, in this order (r3-readouts-v3.json `candidates`):
  1 unreached: the phrases P3b's review never reached (runs/P3B/readout-review: no item of the phrase has a verdict),
    in P3b's item order, all seven constructs;
  2 boundary: a phrase P3b's review judged in part and entered for a construct: its constructs P3b did not judge.
    (Phrases judged in part that entered nothing are not candidates here; they return only through group 3.)
  3 new: the normalised object-side behaviour measure of every P3c statement in the pre-store
    (work/store-r3c-pre/quarantine.jsonl: run P3C, UNMAPPED_READOUT, cause NO_PHRASE, every other check passing), that
    is no group 1 or 2 phrase, no v1 phrase, no excluded_on_purpose phrase, no v2 phrase (in table v2 or its AMBIGUOUS
    list), was not judged against all seven constructs by P3b's review, and that the firewall does not flag (each
    exclusion counted); its constructs are the ones no earlier review judged. Phrases in sorted order, shuffled with
    random.Random(20261074) (never alphabetical).
Items: one per (phrase, construct) in that order, all items of a phrase together, constructs in r3-readouts-v1.json's
order; slots MEASURE, CONSTRUCT_NAME, CONSTRUCT_DEFINITION as v2 (tools/readout_v2.py). No item cap: the panel stops at
the $5 sub-cap and the rest are NOT_JUDGED.
Cleared table v3: entry as v2 (tools/readout_v2.py entered: J1's raw verdict is SAME_DIRECTION or OPPOSITE_DIRECTION
and J2's is the same, or J2's answer was a content-filter abstention and S's is the same). A phrase entered for two or
more constructs across v2 and v3 is AMBIGUOUS and unused; a v2 pair that this makes AMBIGUOUS is listed in
removed_v2_pairs (its statements leave the store: tools/r3c_store.py carry-over). The table: v1's CLEARED phrases
(SAME_DIRECTION, source v1), v2's entered pairs (source v2) and v3's (source v3) that are not AMBIGUOUS.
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
from mmlib import Firewall, load_registry  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
RUNS_P3C = os.path.join(MM, "runs", "P3C")
CANDIDATES = os.path.join(RUNS_P3C, "readout-candidates.json")
RUN_DIR = os.path.join(RUNS_P3C, "readout-review")
ITEMS = os.path.join(it.ITEMS, "readout-review-v3.jsonl")
TRACKED_ITEMS = os.path.join(RUN_DIR, "items.jsonl")
CLEARED = os.path.join(RUNS_P3C, "readouts-v3-cleared.json")
PRE_QUARANTINE = os.path.join(MM, "work", "store-r3c-pre", "quarantine.jsonl")
P3B_RUN_DIR = rv2.RUN_DIR
TASK = rv2.TASK
SEED = 20261074


def constructs_order(r1=None):
    r1 = r1 or load_registry("r3-readouts-v1.json")
    return [row["construct"] for row in r1["readouts"]]


def v2_review(tracked, verdicts):
    """Per phrase in P3b's item order: {construct: verdict row or None} (None = not judged)."""
    by = {v["item_id"]: v for v in verdicts}
    out = {}
    for t in tracked:
        out.setdefault(t["phrase"], {})[t["construct"]] = by.get(t["item_id"]) if t.get("judged", True) else None
    return out


def candidates_doc(p3b_tracked, p3b_verdicts, p3b_cands, v2_cleared, pre_quarantine, r1=None, fw=None, seed=SEED):
    fw = fw or Firewall()
    r1 = r1 or load_registry("r3-readouts-v1.json")
    cons = constructs_order(r1)
    v1, excl = rv2.v1_keys(r1)
    review = v2_review(p3b_tracked, p3b_verdicts)
    stm_b = {c["phrase"]: c for c in p3b_cands["candidates"]}
    counts = collections.Counter()
    unreached, boundary, partial_other = [], [], []
    for ph, by_c in review.items():
        judged = {c: v for c, v in by_c.items() if v is not None}
        if not judged:
            unreached.append(ph)
        elif len(judged) < len(by_c):
            left = [c for c in cons if c in by_c and by_c[c] is None]
            entered = sorted(c for c, v in judged.items() if rv2.entered(v))
            (boundary if entered else partial_other).append({"phrase": ph, "constructs": left, "entered": entered})
    g12 = set(unreached) | {b["phrase"] for b in boundary}
    v2_phrases = {rbs.readout_norm(r["phrase"]) for r in v2_cleared["table"] if r["source"] == "v2"}
    v2_phrases |= {rbs.readout_norm(a["phrase"]) for a in v2_cleared["ambiguous"]}
    stm_c, pm_c = collections.Counter(), collections.defaultdict(set)
    for q in pre_quarantine:
        if (q.get("run") == "P3C" and q.get("reason") == "UNMAPPED_READOUT" and q.get("cause") == "NO_PHRASE"
                and q.get("candidate")):
            stm_c[q["candidate"]] += 1
            pm_c[q["candidate"]].add(q["pmid"])
    new = []
    for ph in sorted(stm_c):
        by_c = review.get(ph) or {}
        if ph in g12:
            counts["p3c_phrase_in_group_1_or_2"] += 1
        elif ph in v1:
            counts["excluded_v1_phrase"] += 1
        elif ph in excl:
            counts["excluded_on_purpose"] += 1
        elif ph in v2_phrases:
            counts["excluded_v2_phrase"] += 1
        elif by_c and all(by_c.get(c) is not None for c in cons):
            counts["excluded_judged_all_seven"] += 1
        elif fw.hits(ph):
            counts["firewall_dropped"] += 1
        else:
            left = [c for c in cons if by_c.get(c) is None]
            new.append({"phrase": ph, "statements": stm_c[ph], "pmids": len(pm_c[ph]), "constructs": left,
                        "judged_in_part_by_v2": bool(by_c and any(v is not None for v in by_c.values()))})
    random.Random(seed).shuffle(new)
    g1 = [{"phrase": ph, "statements": (stm_b.get(ph) or {}).get("statements", 0), "pmids": (stm_b.get(ph) or {}).get("pmids", 0),
           "p3c_statements": stm_c.get(ph, 0), "constructs": [c for c in cons if c in review[ph]]} for ph in unreached]
    for b in boundary:
        b.update({"statements": (stm_b.get(b["phrase"]) or {}).get("statements", 0), "p3c_statements": stm_c.get(b["phrase"], 0)})
    counts.update({"unreached_phrases": len(g1), "unreached_statements": sum(x["statements"] for x in g1),
                   "boundary_phrases": len(boundary), "boundary_items": sum(len(b["constructs"]) for b in boundary),
                   "partial_not_entered_phrases": len(partial_other),
                   "partial_not_entered_items": sum(len(x["constructs"]) for x in partial_other),
                   "p3c_candidate_statements": sum(stm_c.values()), "p3c_distinct_phrases": len(stm_c),
                   "new_phrases": len(new), "new_statements": sum(x["statements"] for x in new),
                   "new_items": sum(len(x["constructs"]) for x in new)})
    return {"schema": "mechmap/p3c/readout-candidates/v1", "registry": "r3-readouts-v3.json candidates",
            "sources": {"unreached_and_boundary": "runs/P3B/readout-review (items.jsonl, verdicts.jsonl)",
                        "new": "work/store-r3c-pre/quarantine.jsonl (r3c_store.py pre), P3c statements"},
            "seed": seed, "unreached": g1, "boundary": boundary, "partial_not_entered": partial_other, "new": new,
            "counts": dict(sorted(counts.items()))}


def item_id(construct, phrase):
    return "RR3-" + hashlib.sha256(f"{construct}|{phrase}".encode("utf-8")).hexdigest()[:10]


def build_items(cands, bridge=None, fw=None):
    defs = rv.definitions(bridge or load_registry("bridge-v1.json"))
    fw = fw or Firewall()
    items, tracked = [], []
    for group, key in ((1, "unreached"), (2, "boundary"), (3, "new")):
        for c in cands[key]:
            for k in c["constructs"]:
                slots = {"MEASURE": c["phrase"], "CONSTRUCT_NAME": rv.construct_name(k), "CONSTRUCT_DEFINITION": defs[k]}
                hits = [h for v in slots.values() for h in fw.hits(v)]
                if hits:
                    raise ValueError(f"firewall match in a readout-v3 item ({k}): {sorted(set(hits))}")
                iid = item_id(k, c["phrase"])
                items.append({"item_id": iid, "construct": k, "phrase": c["phrase"], "task": TASK, "slots": slots})
                tracked.append({"item_id": iid, "construct": k, "phrase": c["phrase"], "group": group})
    if len({t["item_id"] for t in tracked}) != len(tracked):
        raise ValueError("a (phrase, construct) pair appears twice among the v3 items")
    return items, tracked


def entered_pairs(tracked, verdicts):
    """{phrase: {construct: direction}} of entered items, and the item states."""
    by = {v["item_id"]: v for v in verdicts}
    per, states = collections.defaultdict(dict), collections.Counter()
    for t in tracked:
        if not t.get("judged", True):
            states["NOT_JUDGED:CAP"] += 1
            continue
        v = by.get(t["item_id"])
        if v is None:
            states["NOT_JUDGED:NOT_REACHED"] += 1
            continue
        d = rv2.entered(v)
        states["ENTERED" if d else "NOT_ENTERED"] += 1
        if d:
            per[t["phrase"]][t["construct"]] = d
    return per, states


def cleared_doc(p3b_tracked, p3b_verdicts, v2_cleared, tracked, verdicts, v1_cleared, status=None):
    per2, _ = entered_pairs(p3b_tracked, p3b_verdicts)
    per3, states = entered_pairs(tracked, verdicts)
    if status == "CAP_REACHED" and states.get("NOT_JUDGED:NOT_REACHED"):
        states["NOT_JUDGED:CAP"] += states.pop("NOT_JUDGED:NOT_REACHED")
    # table v2 as P3b wrote it must be what its verdicts give (else this module misreads them)
    mine = rv2.cleared_doc(p3b_tracked, p3b_verdicts, v1_cleared)
    if mine["table"] != v2_cleared["table"] or mine["ambiguous"] != v2_cleared["ambiguous"]:
        raise ValueError("runs/P3B/readouts-v2-cleared.json is not what P3b's verdicts give")
    table = [{"phrase": p, "construct": c, "direction": "SAME_DIRECTION", "source": "v1"}
             for c in sorted(v1_cleared) for p in v1_cleared[c]]
    ambiguous, removed, entered3 = [], [], []
    v2_table = {(r["phrase"], r["construct"]): r["direction"] for r in v2_cleared["table"] if r["source"] == "v2"}
    for ph in sorted(set(per2) | set(per3)):
        both = {c: (d, "v2") for c, d in per2.get(ph, {}).items()}
        for c, d in per3.get(ph, {}).items():
            both.setdefault(c, (d, "v3"))
            entered3.append((ph, c, d))
        if len(both) >= 2:
            ambiguous.append({"phrase": ph, "constructs": sorted(both), "sources": sorted({s for _, s in both.values()})})
            for c, (d, s) in sorted(both.items()):
                if s == "v2" and (ph, c) in v2_table:      # it was v2's only entry, so v3 made the phrase AMBIGUOUS
                    removed.append({"phrase": ph, "construct": c, "direction": d})
            continue
        (c, (d, s)), = both.items()
        table.append({"phrase": ph, "construct": c, "direction": d, "source": s})
    v3 = [r for r in table if r["source"] == "v3"]
    counts = {"items": len(tracked), "item_states": dict(sorted(states.items())),
              "v1_phrases": sum(1 for r in table if r["source"] == "v1"),
              "v2_pairs_kept": sum(1 for r in table if r["source"] == "v2"), "v3_pairs_entered": len(v3),
              "v3_items_entered": len(entered3), "ambiguous_phrases": len(ambiguous),
              "ambiguous_phrases_new_in_v3": sum(1 for a in ambiguous if "v3" in a["sources"]),
              "removed_v2_pairs": len(removed),
              "entered_by_construct_and_direction": dict(sorted(collections.Counter(
                  f"{r['construct']}:{r['direction']}" for r in v3).items())),
              "j2_calls": sum(1 for v in verdicts if v.get("j2")), "s_calls": sum(1 for v in verdicts if v.get("s"))}
    return {"schema": "mechmap/p3c/readouts-v3-cleared/v1", "registry": "r3-readouts-v3.json",
            "verdicts": "runs/P3C/readout-review/verdicts.jsonl", "table": table, "ambiguous": ambiguous,
            "removed_v2_pairs": removed, "counts": counts}


def _write_or_check(path, txt, check, label):
    if check:
        ok = os.path.exists(path) and open(path, encoding="utf-8").read().replace("\r\n", "\n") == txt
        print(f"{label} --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(txt)


def _p3b():
    return (it.read_jsonl(os.path.join(P3B_RUN_DIR, "items.jsonl")), it.read_jsonl(os.path.join(P3B_RUN_DIR, "verdicts.jsonl")),
            rs.read_json(rv2.CANDIDATES), rs.read_json(rv2.CLEARED))


def main():
    a = sys.argv[1:]
    if a[:1] == ["candidates"]:
        tr, ve, cands, v2c = _p3b()
        doc = candidates_doc(tr, ve, cands, v2c, rs.read_jsonl(PRE_QUARANTINE))
        _write_or_check(CANDIDATES, json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n", "--check" in a,
                        "readout-candidates-v3")
        print(json.dumps(doc["counts"]))
        return
    if a[:1] == ["items"]:
        items, tracked = build_items(rs.read_json(CANDIDATES))
        if "--check" in a:
            ok = all(os.path.exists(p) and open(p, encoding="utf-8").read().replace("\r\n", "\n") == it.file_text(x)
                     for p, x in ((ITEMS, items), (TRACKED_ITEMS, tracked)))
            print("readout-review-v3 items --check: " + ("OK" if ok else "STALE"))
            sys.exit(0 if ok else 1)
        it.dump_jsonl(ITEMS, items)
        it.dump_jsonl(TRACKED_ITEMS, tracked)
        g = collections.Counter(t["group"] for t in tracked)
        print("readout-review-v3 items", len(items), "by group", json.dumps(dict(sorted(g.items()))))
        return
    if a[:1] == ["cleared"]:
        tr, ve, _c, v2c = _p3b()
        tracked = it.read_jsonl(TRACKED_ITEMS)
        vpath = os.path.join(RUN_DIR, "verdicts.jsonl")
        verdicts = it.read_jsonl(vpath) if os.path.exists(vpath) else []
        st = (rs.read_json(os.path.join(RUN_DIR, "run.json")) or {}).get("status")
        doc = cleared_doc(tr, ve, v2c, tracked, verdicts, rs.cleared_readouts(), st)
        _write_or_check(CLEARED, json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n", "--check" in a,
                        "readouts-v3-cleared")
        print(json.dumps(doc["counts"]))
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
