"""P5n T3: V-B on the repaired pool (HANDOFF-2026-10-12 P3; registry/review-p5o-2026-10-12.json P5O-D1). Offline: no
network call, no model call; never adds or edits a statement, never scores or ranks (constraint 12).

The repaired pool is P5o's traversed pool (no route dropped: runs/P5O/pool.json) plus T1's CLEARED statements plus
store r3f's cleared statements (pool2.load_pool2). V-B is P5o's rule unchanged (regrun.vb_doc's): tools/vb.py
evaluate_v2 (vb-v2.json, vocab-v3) over the pass-2 graph's usable statements, a link FOUND when a statement vb's
traversable() admits matches it; pass = all ten links FOUND.
- runs/P5N/vb.json: the links, found / partial / missing, pass, P5o's result beside it, the additions' counts;
- runs/P5N/pool.json, only when V-B passes: P5o's V-A consequence carried (no route dropped) and the additions by
  stmt_id (T1's CLEARED, store r3f's new statements with their gate outcome).

    py -B discovery/mechmap/engine/val2/repair.py vb [--check]
    py -B discovery/mechmap/engine/val2/repair.py pool [--check]     # refuses unless runs/P5N/vb.json passes
"""
import json
import os
import sys

import val2path  # noqa: F401  (first: the import path)
from graph import MM, dumps_doc, route_name
import pool2

RUN_DIR = os.path.join(MM, "runs", "P5N")
P5O_VB = os.path.join(MM, "runs", "P5O", "vb.json")
P5O_POOL = os.path.join(MM, "runs", "P5O", "pool.json")
LABEL = "REGISTERED-REPAIR"
SCHEMA = "mechmap/p5n/{}/v1"


def load_json(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def frame():
    drop = load_json(P5O_POOL)["dropped_routes"]
    if drop:
        raise RuntimeError("BLOCKED: P5o's pool dropped routes; P3 carries 'no route dropped'")
    add = pool2.load_additions()
    return pool2.load_pool2(add=add), add


def vb_doc(pl, add):
    vb = val2path.load("vb_tool", os.path.join(MM, "tools", "vb.py"))
    saved = vb.VOCAB
    vb.VOCAB = vb.load_registry("vocab-v3.json")
    try:
        stmts = [pl.graph.usable[s] for s in sorted(pl.graph.usable)]
        links = vb.evaluate_v2(stmts, pl.inp.entities, vb.load_registry("vb-v2.json"))
        trav = sum(1 for s in stmts if vb.traversable(s))
    finally:
        vb.VOCAB = saved
    p5o = load_json(P5O_VB)
    return {"label": LABEL, "schema": SCHEMA.format("vb"), "registry": "vb-v2.json; validation-v1.json vb; HANDOFF-2026-10-12 P3",
            "rule": "vb-v2 on the repaired pool (P5o's traversed pool, no route dropped, plus T1's CLEARED statements plus "
                    "store r3f's cleared statements): a link is FOUND when a statement of the pass-2 graph that vb's "
                    "traversable() admits matches it; pass = all ten links FOUND",
            "additions": add.summary(), "statements_traversed": len(stmts), "vb_traversable": trav,
            "links": links, "found": sum(1 for l in links if l["status"] == "FOUND"),
            "partial": sum(1 for l in links if l["status"] == "PARTIAL"),
            "missing": [l["id"] for l in links if l["status"] == "MISSING"],
            "pass": all(l["status"] == "FOUND" for l in links),
            "p5o": {"found": p5o["found"], "partial": p5o["partial"], "missing": p5o["missing"], "pass": p5o["pass"],
                    "statements_traversed": p5o["statements_traversed"],
                    "status_by_link": {l["id"]: l["status"] for l in p5o["links"]}},
            "repaired_links": sorted(l["id"] for l in links if l["status"] == "FOUND"
                                     and next(x["status"] for x in p5o["links"] if x["id"] == l["id"]) != "FOUND")}


def pool_doc(pl, add, vb):
    if not vb["pass"]:
        raise RuntimeError("BLOCKED: V-B on the repaired pool does not pass; P3 writes no pool.json")
    p5o = load_json(P5O_POOL)
    used = set(pl.graph.usable)
    t1 = sorted(add.cleared)
    r3f = sorted(r["stmt_id"] for r in add.records)
    return {"label": LABEL, "schema": SCHEMA.format("pool"), "registry": "HANDOFF-2026-10-12 P3; validation-v1.json va consequence (P5o's)",
            "rule": "P5o's V-A consequence carried: no route dropped (runs/P5O/pool.json); the repaired pool adds T1's CLEARED "
                    "statements and store r3f's statements (each admitted only as its gate outcome allows); engine/val2/pool2.py",
            "dropped_routes": list(p5o["dropped_routes"]), "kept_routes": p5o["kept_routes"],
            "p5o_frame_statements_by_route": p5o["frame_statements_by_route"],
            "additions": add.summary(),
            "t1_cleared": t1, "t1_cleared_usable": sum(1 for s in t1 if s in used),
            "r3f_new": [{"stmt_id": s, "gate": add.gate[s]["outcome"], "usable": s in used} for s in r3f],
            "r3f_new_usable": sum(1 for s in r3f if s in used),
            "statements_usable": len(used),
            "usable_by_route": dict(sorted(__import__("collections").Counter(route_name(pl.graph.usable[s]) for s in used).items())),
            "vb_pass": vb["pass"]}


def main(argv):
    what = argv[0] if argv else ""
    if what not in ("vb", "pool"):
        sys.exit(__doc__)
    pl, add = frame()
    vb = vb_doc(pl, add)
    doc = vb if what == "vb" else pool_doc(pl, add, load_json(os.path.join(RUN_DIR, "vb.json")))
    if what == "pool" and load_json(os.path.join(RUN_DIR, "vb.json")) != json.loads(dumps_doc(vb)):
        raise RuntimeError("BLOCKED: runs/P5N/vb.json is stale; run `repair.py vb` first")
    p = os.path.join(RUN_DIR, what + ".json")
    if "--check" in argv:
        ok = os.path.exists(p) and open(p, encoding="utf-8").read().replace("\r\n", "\n") == dumps_doc(doc)
        print(f"repair {what} --check: " + ("identical" if ok else "STALE"))
        return 0 if ok else 1
    os.makedirs(RUN_DIR, exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(dumps_doc(doc))
    if what == "vb":
        print(f"vb (repaired pool): found {vb['found']}/{len(vb['links'])}, partial {vb['partial']}, missing {vb['missing']}, "
              f"pass {vb['pass']}; P5o: found {vb['p5o']['found']}, missing {vb['p5o']['missing']}; repaired {vb['repaired_links']}; "
              f"additions {json.dumps(vb['additions'], sort_keys=True)}; statements {vb['statements_traversed']}")
    else:
        print(f"pool: usable {doc['statements_usable']}, t1 cleared usable {doc['t1_cleared_usable']}/{len(doc['t1_cleared'])}, "
              f"r3f new usable {doc['r3f_new_usable']}/{len(doc['r3f_new'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
