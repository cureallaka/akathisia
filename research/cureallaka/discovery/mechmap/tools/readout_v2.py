"""Readout review v2 (HANDOFF-2026-10-06d P3, P5; registry/r3-readouts-v2.json `extension`). No model call here; the
panel runs through tools/panel/panel-p3b.mjs --name readout-review-v2 (J1 on every item, J2 on J1's direction answers,
seat S on J2's content-filter abstentions).

    py -B discovery/mechmap/tools/readout_v2.py candidates [--check]  # runs/P3B/readout-candidates.json (P3)
    py -B discovery/mechmap/tools/readout_v2.py items [--check]       # work/items/readout-review-v2.jsonl + runs/P3B/readout-review/items.jsonl
    py -B discovery/mechmap/tools/readout_v2.py cleared [--check]     # runs/P3B/readouts-v2-cleared.json (P5)

Candidates: the `candidate` phrases of the pre-store (work/store-r3b-pre/quarantine.jsonl: UNMAPPED_READOUT, cause
NO_PHRASE, every other check passing), already normalised (r3b_store.readout_norm after the abbreviation rule);
a phrase equal to a normalised v1 phrase or a normalised excluded_on_purpose phrase is left out (counted), and a
phrase the firewall flags is dropped (counted FIREWALL). Each kept phrase with its statement and PMID counts.
Items: one per (phrase, construct) for v1's seven constructs (registry order), phrases in sorted order; MEASURE = the
phrase, CONSTRUCT_NAME and CONSTRUCT_DEFINITION as P3a's readout review set them (tools/readout_review.py); at most
cap_items (4,000) items, the rest NOT_JUDGED:CAP.
Entry (`entered`): J1's raw verdict is SAME_DIRECTION or OPPOSITE_DIRECTION and J2's raw verdict is the same, or J2's
answer was a content-filter abstention and seat S's raw verdict is the same; no arbiter. A phrase entering for two or
more constructs is AMBIGUOUS and unused. The cleared table: v1's CLEARED phrases (SAME_DIRECTION, source v1) plus the
entered pairs (source v2) with their direction.
"""
import collections
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items as it  # noqa: E402
import r3b_store as rbs  # noqa: E402
import readout_review as rv  # noqa: E402
from mmlib import Firewall, load_registry  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
RUNS_P3B = rbs.RUNS_P3B
CANDIDATES = os.path.join(RUNS_P3B, "readout-candidates.json")
RUN_DIR = os.path.join(RUNS_P3B, "readout-review")
ITEMS = os.path.join(it.ITEMS, "readout-review-v2.jsonl")
TRACKED_ITEMS = os.path.join(RUN_DIR, "items.jsonl")
CLEARED = rbs.CLEARED_V2
TASK = "readout-review-v2"
DIRECTIONS = ("SAME_DIRECTION", "OPPOSITE_DIRECTION")


def v1_keys(r1=None):
    r1 = r1 or load_registry("r3-readouts-v1.json")
    phrases = {rbs.readout_norm(p) for row in r1["readouts"] for p in row["phrases"]}
    excluded = {rbs.readout_norm(p) for p in r1["excluded_on_purpose"]}
    return phrases, excluded


def candidates_doc(quarantine, r1=None, fw=None):
    fw = fw or Firewall()
    v1, excl = v1_keys(r1)
    stm, pm = collections.Counter(), collections.defaultdict(set)
    for q in quarantine:
        if q.get("reason") == "UNMAPPED_READOUT" and q.get("cause") == "NO_PHRASE" and q.get("candidate"):
            stm[q["candidate"]] += 1
            pm[q["candidate"]].add(q["pmid"])
    counts = collections.Counter()
    kept = []
    for ph in sorted(stm):
        if ph in v1:
            counts["excluded_v1_phrase"] += 1
        elif ph in excl:
            counts["excluded_on_purpose"] += 1
        elif fw.hits(ph):
            counts["firewall_dropped"] += 1
        else:
            kept.append({"phrase": ph, "statements": stm[ph], "pmids": len(pm[ph])})
    counts.update({"candidate_statements": sum(stm.values()), "distinct_phrases": len(stm), "kept": len(kept),
                   "kept_statements": sum(k["statements"] for k in kept)})
    return {"schema": "mechmap/p3b/readout-candidates/v1", "registry": "r3-readouts-v2.json extension.candidates",
            "source": "work/store-r3b-pre/quarantine.jsonl (r3b_store.py pre)", "candidates": kept,
            "counts": dict(sorted(counts.items()))}


def item_id(construct, phrase):
    return "RR2-" + hashlib.sha256(f"{construct}|{phrase}".encode("utf-8")).hexdigest()[:10]


def build_items(cands, r1=None, bridge=None, fw=None, cap=None):
    r1 = r1 or load_registry("r3-readouts-v1.json")
    cap = cap if cap is not None else load_registry("r3-readouts-v2.json")["extension"]["cap_items"]
    defs = rv.definitions(bridge or load_registry("bridge-v1.json"))
    fw = fw or Firewall()
    constructs = [row["construct"] for row in r1["readouts"]]
    items, tracked = [], []
    for c in cands["candidates"]:
        for k in constructs:
            slots = {"MEASURE": c["phrase"], "CONSTRUCT_NAME": rv.construct_name(k), "CONSTRUCT_DEFINITION": defs[k]}
            hits = [h for v in slots.values() for h in fw.hits(v)]
            if hits:
                raise ValueError(f"firewall match in a readout-v2 item ({k}): {sorted(set(hits))}")
            iid = item_id(k, c["phrase"])
            row = {"item_id": iid, "construct": k, "phrase": c["phrase"]}
            if len(items) < cap:
                items.append(dict(row, task=TASK, slots=slots))
                tracked.append(dict(row, judged=True))
            else:
                tracked.append(dict(row, judged=False))
    return items, tracked


def entered(v):
    """The direction an item enters with, or None (module docstring)."""
    d1 = ((v.get("j1") or {}).get("raw"))
    if d1 not in DIRECTIONS:
        return None
    j2 = v.get("j2") or {}
    if j2.get("filtered"):
        return d1 if (v.get("s") or {}).get("raw") == d1 else None
    return d1 if j2.get("raw") == d1 else None


def cleared_doc(tracked, verdicts, v1_cleared):
    by = {v["item_id"]: v for v in verdicts}
    per_phrase = collections.defaultdict(dict)
    states = collections.Counter()
    for t in tracked:
        v = by.get(t["item_id"])
        if not t.get("judged", True):
            states["NOT_JUDGED:CAP"] += 1
            continue
        if v is None:
            states["NOT_JUDGED:NOT_REACHED"] += 1
            continue
        d = entered(v)
        states["ENTERED" if d else "NOT_ENTERED"] += 1
        if d:
            per_phrase[t["phrase"]][t["construct"]] = d
    table = [{"phrase": p, "construct": c, "direction": "SAME_DIRECTION", "source": "v1"}
             for c in sorted(v1_cleared) for p in v1_cleared[c]]
    ambiguous = []
    for ph in sorted(per_phrase):
        cs = per_phrase[ph]
        if len(cs) >= 2:
            ambiguous.append({"phrase": ph, "constructs": sorted(cs)})
            continue
        (c, d), = cs.items()
        table.append({"phrase": ph, "construct": c, "direction": d, "source": "v2"})
    v2 = [r for r in table if r["source"] == "v2"]
    counts = {"items": len(tracked), "item_states": dict(sorted(states.items())),
              "v1_phrases": len(table) - len(v2), "v2_pairs_entered": len(v2), "ambiguous_phrases": len(ambiguous),
              "entered_by_construct_and_direction": dict(sorted(collections.Counter(
                  f"{r['construct']}:{r['direction']}" for r in v2).items())),
              "j2_calls": sum(1 for v in verdicts if v.get("j2")), "s_calls": sum(1 for v in verdicts if v.get("s"))}
    return {"schema": "mechmap/p3b/readouts-v2-cleared/v1", "registry": "r3-readouts-v2.json",
            "verdicts": "runs/P3B/readout-review/verdicts.jsonl", "table": table, "ambiguous": ambiguous, "counts": counts}


def _write_or_check(path, txt, check, label):
    if check:
        ok = os.path.exists(path) and open(path, encoding="utf-8").read().replace("\r\n", "\n") == txt
        print(f"{label} --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(txt)


def main():
    a = sys.argv[1:]
    if a[:1] == ["candidates"]:
        q = rbs.rs.read_jsonl(os.path.join(rbs.WORK_PRE, "quarantine.jsonl"))
        doc = candidates_doc(q)
        _write_or_check(CANDIDATES, json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n", "--check" in a,
                        "readout-candidates")
        print(json.dumps(doc["counts"]))
        return
    if a[:1] == ["items"]:
        cands = rbs.rs.read_json(CANDIDATES)
        items, tracked = build_items(cands)
        if "--check" in a:
            ok = all(os.path.exists(p) and open(p, encoding="utf-8").read().replace("\r\n", "\n") == it.file_text(x)
                     for p, x in ((ITEMS, items), (TRACKED_ITEMS, tracked)))
            print("readout-review-v2 items --check: " + ("OK" if ok else "STALE"))
            sys.exit(0 if ok else 1)
        it.dump_jsonl(ITEMS, items)
        it.dump_jsonl(TRACKED_ITEMS, tracked)
        print("readout-review-v2 items", len(items), "tracked", len(tracked), "not judged (cap)", len(tracked) - len(items))
        return
    if a[:1] == ["cleared"]:
        tracked = it.read_jsonl(TRACKED_ITEMS)
        vpath = os.path.join(RUN_DIR, "verdicts.jsonl")
        verdicts = it.read_jsonl(vpath) if os.path.exists(vpath) else []
        v1 = rbs.rs.cleared_readouts()
        doc = cleared_doc(tracked, verdicts, v1)
        _write_or_check(CLEARED, json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n", "--check" in a,
                        "readouts-v2-cleared")
        print(json.dumps(doc["counts"]))
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
