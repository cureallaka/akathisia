"""The readout review (HANDOFF-2026-10-06b P3, T4; registry/r3-readouts-v1.json `review`). No model call here; the
panel runs through tools/panel/panel-p3a.mjs --name readout-review (task readout-review, G0's combine() with the
arbiter on splits, not load-bearing).

    py -B discovery/mechmap/tools/readout_review.py items              # work/items/readout-review.jsonl + runs/P3A/readout-review/items.jsonl
    py -B discovery/mechmap/tools/readout_review.py cleared [--check]  # runs/P3A/readouts-cleared.json from the verdicts

Items: one per (phrase, construct), in registry order: MEASURE = the phrase, CONSTRUCT_NAME = the construct id's slug
with spaces (tools/panel/bridge.py construct_name), CONSTRUCT_DEFINITION = its definition in bridge-v1.json (the
mapping's, else the separability endpoint's). Every slot passes the firewall term list (F2) or nothing is written.
A phrase is used only when its item's final state is CLEARED; every other phrase goes to the gap register (P3).
"""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items as it  # noqa: E402
from mmlib import Firewall, load_registry  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
RUN_DIR = os.path.join(MM, "runs", "P3A", "readout-review")
ITEMS = os.path.join(it.ITEMS, "readout-review.jsonl")
TRACKED_ITEMS = os.path.join(RUN_DIR, "items.jsonl")
CLEARED = os.path.join(MM, "runs", "P3A", "readouts-cleared.json")
TASK = "readout-review"


def construct_name(cid):
    return cid.split(":", 1)[1].replace("-", " ")


def definitions(bridge):
    """construct id -> its bridge-v1 definition (mappings first, then separability endpoints)."""
    out = {}
    for ct in bridge["c_terms"]:
        for m in ct["mappings"].values():
            out.setdefault(m["construct"], m["definition"])
    for e in bridge["separability_endpoints"]:
        out.setdefault(e["construct"], e["definition"])
    return out


def item_id(construct, phrase):
    return "RR-" + hashlib.sha256(f"{construct}|{phrase}".encode("utf-8")).hexdigest()[:10]


def build_items(readouts=None, bridge=None, fw=None):
    readouts = readouts or load_registry("r3-readouts-v1.json")
    defs = definitions(bridge or load_registry("bridge-v1.json"))
    fw = fw or Firewall()
    items, tracked = [], []
    for row in readouts["readouts"]:
        c = row["construct"]
        if c not in defs:
            raise ValueError(f"no bridge-v1 definition for {c}")
        for ph in row["phrases"]:
            slots = {"MEASURE": ph, "CONSTRUCT_NAME": construct_name(c), "CONSTRUCT_DEFINITION": defs[c]}
            hits = [h for v in slots.values() for h in fw.hits(v)]
            if hits:
                raise ValueError(f"firewall match in a readout item ({c}): {sorted(set(hits))}")
            iid = item_id(c, ph)
            items.append({"item_id": iid, "task": TASK, "construct": c, "phrase": ph, "slots": slots})
            tracked.append({"item_id": iid, "construct": c, "phrase": ph})
    return items, tracked


def cleared_doc(tracked, verdicts):
    """{cleared: construct -> [phrases]} from the verdict table (rows keyed by item_id)."""
    by = {v["item_id"]: v for v in verdicts}
    cleared, other = {}, []
    for t in tracked:
        st = (by.get(t["item_id"]) or {}).get("final_state") or "NOT_JUDGED"
        if st == "CLEARED":
            cleared.setdefault(t["construct"], []).append(t["phrase"])
        else:
            other.append({"construct": t["construct"], "phrase": t["phrase"], "final_state": st})
    counts = {"items": len(tracked), "cleared": sum(len(v) for v in cleared.values()), "not_cleared": len(other)}
    return {"schema": "mechmap/p3a/readouts-cleared/v1", "registry": "r3-readouts-v1.json",
            "verdicts": "runs/P3A/readout-review/verdicts.jsonl", "cleared": cleared, "not_used": other, "counts": counts}


def main():
    a = sys.argv[1:]
    if a[:1] == ["items"]:
        items, tracked = build_items()
        it.dump_jsonl(ITEMS, items)
        it.dump_jsonl(TRACKED_ITEMS, tracked)
        print("readout-review items", len(items))
        return
    if a[:1] == ["cleared"]:
        tracked = it.read_jsonl(TRACKED_ITEMS)
        vpath = os.path.join(RUN_DIR, "verdicts.jsonl")
        verdicts = it.read_jsonl(vpath) if os.path.exists(vpath) else []
        doc = cleared_doc(tracked, verdicts)
        txt = json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n"
        if "--check" in a:
            ok = os.path.exists(CLEARED) and open(CLEARED, encoding="utf-8").read().replace("\r\n", "\n") == txt
            print("readouts-cleared --check: " + ("OK" if ok else "STALE"))
            sys.exit(0 if ok else 1)
        with open(CLEARED, "w", encoding="utf-8", newline="\n") as f:
            f.write(txt)
        print(json.dumps(doc["counts"]))
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
