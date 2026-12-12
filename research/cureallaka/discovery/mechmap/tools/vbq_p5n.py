"""P5n V-B repair queue (HANDOFF-2026-10-12 P1, T1 s1; registry/review-p5o-2026-10-12.json P5O-D1). No model call, no
network. Written before any judging call.

The statements a judging pass could add to the links P5o's V-B did not find (runs/P5O/vb.json: every link whose status
is not FOUND). On the whole current store, as P5o's pool loads it (engine/val1/pool.py: store v3 plus store/r3e, engine
v8's carry), tools/vb.py evaluate_v2 (vocab-v3, vb-v2.json) runs over every statement; a statement matching a missing
link is queued when
- it has no verdict: none in runs/P5{Y,Z,V,U,S,R,Q}/judging/verdicts.jsonl, store/r3*/gate.jsonl or P5O's V-A panel
  (runs/P5O/va-panel/verdicts.jsonl) — P1: never re-judged, abstentions included;
- engine v8 admits it as GATED in pass 1 (graph2.classify2), so a CLEARED verdict can make it usable. Any other
  never-judged match is listed under `not_queued` with the engine's reason and is never judged.
Order: VB order (vb-v2.json), then stmt_id; a statement matching two links is queued once, under the first.
Brief correction BC1 (HANDOFF-2026-10-12 §10): the brief's F3 counted 21; this rule on the disk gives the count below.

    py -B discovery/mechmap/tools/vbq_p5n.py            # writes runs/P5N/repair-queue.json
    py -B discovery/mechmap/tools/vbq_p5n.py --check    # exit 1 when the file is stale
"""
import collections
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(MM, "engine", "val1"))
import val1path  # noqa: E402,F401  (first: the import path)
from graph import read_jsonl, route_name  # noqa: E402
from graph2 import classify2, read_bare  # noqa: E402
from graph8 import load_inputs8  # noqa: E402

OUT = os.path.join(MM, "runs", "P5N", "repair-queue.json")
VERDICT_RUNS = ("P5Y", "P5Z", "P5V", "P5U", "P5S", "P5R", "P5Q")
VA_PANEL = os.path.join(MM, "runs", "P5O", "va-panel", "verdicts.jsonl")
P5O_VB = os.path.join(MM, "runs", "P5O", "vb.json")


def vb_tool():
    vb = val1path.load("vb_tool", os.path.join(MM, "tools", "vb.py"))
    vb.VOCAB = vb.load_registry("vocab-v3.json")
    return vb


def earlier_verdicts(mm=MM):
    """stmt_id -> sorted sources of every earlier verdict (on-demand runs, R3 gates, P5O's V-A panel)."""
    out = collections.defaultdict(set)
    for r in VERDICT_RUNS:
        for v in read_jsonl(os.path.join(mm, "runs", r, "judging", "verdicts.jsonl")):
            if v.get("stmt_id"):
                out[v["stmt_id"]].add(r)
    for p in sorted(glob.glob(os.path.join(mm, "store", "r3*", "gate.jsonl"))):
        for v in read_jsonl(p):
            if v.get("stmt_id"):
                out[v["stmt_id"]].add(os.path.basename(os.path.dirname(p)))
    for v in read_jsonl(VA_PANEL):
        if v.get("stmt_id"):
            out[v["stmt_id"]].add("P5O-VA")
    return out


def build():
    vb = vb_tool()
    reg = vb.load_registry("vb-v2.json")
    with open(P5O_VB, encoding="utf-8") as f:
        p5o = json.load(f)
    missing = [l["id"] for l in p5o["links"] if l["status"] != "FOUND"]
    inp = load_inputs8(MM, r3="store/r3e", run="P5Q", with_verdicts=True)
    by_id = {s["stmt_id"]: s for s in inp.records}
    links = vb.evaluate_v2(inp.records, inp.entities, reg)
    judged = earlier_verdicts()
    queue, not_queued, seen, per_link = [], [], set(), []
    for l in links:
        if l["id"] not in missing:
            continue
        stats = collections.Counter()
        for s in l["matching_statements"]:
            r = by_id[s]
            if s in judged:
                stats["has_verdict"] += 1
                continue
            adm, reason, _ = classify2(read_bare(r)[0], inp, 1)
            row = {"stmt_id": s, "vb_link": l["id"], "route": route_name(r), "relation": r["relation"],
                   "verification": (r.get("evidence") or {}).get("verification"), "pmid": str((r.get("evidence") or {}).get("pmid")),
                   "site": (r.get("mechanism") or {}).get("site")}
            if adm != "GATED":
                stats["not_queued:" + str(adm or reason)] += 1
                not_queued.append({**row, "reason": adm or reason})
                continue
            if s in seen:
                stats["queued_under_earlier_link"] += 1
                continue
            seen.add(s)
            stats["queued:" + row["route"]] += 1
            queue.append({**row, "candidate_paths": None, "walk_hops": None})
        per_link.append({"id": l["id"], "status_whole_store": l["status"], "p5o_status": next(x["status"] for x in p5o["links"] if x["id"] == l["id"]),
                         "matching_whole_store": len(l["matching_statements"]), **dict(sorted(stats.items()))})
    return {
        "schema": "mechmap/p5n/repair-queue/v1", "label": "REGISTERED-REPAIR",
        "brief": "HANDOFF-2026-10-12.md P1 (BC1: F3's rule applied on the disk)",
        "rule": __doc__.split("\n\n")[1].strip().replace("\n", " "),
        "missing_links_p5o": missing, "statements_on_store": len(inp.records),
        "links": per_link, "queued": len(queue),
        "queued_by_link_route": {f"{k[0]}|{k[1]}": v for k, v in sorted(collections.Counter((q["vb_link"], q["route"]) for q in queue).items())},
        "queue": queue, "not_queued": not_queued,
    }


def text(doc):
    return json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def main():
    doc = build()
    t = text(doc)
    if sys.argv[1:] == ["--check"]:
        ok = os.path.exists(OUT) and open(OUT, encoding="utf-8").read().replace("\r\n", "\n") == t
        print("repair-queue --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(t)
    print("queued", doc["queued"], json.dumps(doc["queued_by_link_route"], sort_keys=True), "not_queued", len(doc["not_queued"]))
    for l in doc["links"]:
        print(" ", json.dumps(l, sort_keys=True))


if __name__ == "__main__":
    main()
