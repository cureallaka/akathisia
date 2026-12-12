"""Bridge items for replacement constructs (maintainer instruction 2026-10-05): the P6 procedure of bridge.py, applied to
the constructs listed in registry/bridge-queries-r1.json (committed before any search).

    py -B discovery/mechmap/tools/panel/bridge_r1.py build

Each query and each text a B-side panel will see is checked with tools/firewall.py check first (a match stops);
top 10 by relevance; routed with tools/firewall.py route; B papers become construct-source items
(work/items/bridge-sources-r1.jsonl); one mapping-review item per replacement mapping
(work/items/bridge-review-r1.jsonl); retrieval record runs/P0/bridge-r1/retrieval.json (ids, ranks, sides).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pubmed as pm  # noqa: E402
import bridge as br  # noqa: E402

QUERIES = os.path.join(pm.REG, "bridge-queries-r1.json")


def build():
    b = json.load(open(br.BRIDGE, encoding="utf-8"))
    q = json.load(open(QUERIES, encoding="utf-8"))
    targets = []
    for qq in q["queries"]:
        hit = [(ct, mk, m) for ct in b["c_terms"] for mk, m in sorted(ct["mappings"].items()) if m["construct"] == qq["construct"]]
        if len(hit) != 1:
            sys.exit(f"{qq['construct']}: expected exactly one bridge mapping, found {len(hit)}")
        targets.append((qq, *hit[0]))
    src_items, rev_items, retrieval = [], [], {}
    for qq, ct, mk, m in targets:
        cid, term = m["construct"], qq["term"]
        slug = cid.split(":")[1]
        if not pm.firewall_check_text(term, "bridge-r1-query-" + slug):
            sys.exit(f"FIREWALL MATCH in the query for {cid}: task stops")
        if not pm.firewall_check_text(br.construct_name(cid) + ": " + m["definition"], "bridge-r1-def-" + slug):
            sys.exit(f"FIREWALL MATCH in the definition of {cid}: task stops")
        slots = {"FEATURE_DEFINITION": ct["feature_definition"], "CONSTRUCT_NAME": br.construct_name(cid), "CONSTRUCT_DEFINITION": m["definition"]}
        if not pm.firewall_check_text(" ".join(slots.values()), "bridge-r1-review-" + slug):
            sys.exit(f"FIREWALL MATCH in the mapping-review text for {cid}: task stops")
        ids, n = pm.top_ids(term, 10, sort="relevance")
        sides = pm.firewall_route(ids) if ids else {}
        text = pm.efetch([p for p in ids if sides.get(p) == "B"]) if ids else {}
        retrieval[cid] = {"c_term": ct["c_term"], "mapping": mk, "query_sha256": pm.sha256_text(term), "count": n, "top": []}
        for rank, p in enumerate(ids, 1):
            side = sides.get(p, "UNKNOWN")
            ok = side == "B" and p in text
            retrieval[cid]["top"].append({"rank": rank, "pmid": p, "side": side, "item": ok})
            if ok:
                src_items.append({"item_id": pm.item_id("BS", cid, p), "task": "construct-source", "group": cid, "order": rank, "pmid": p,
                                  "title": text[p]["title"], "abstract": text[p]["abstract"],
                                  "slots": {"CONSTRUCT_NAME": br.construct_name(cid), "CONSTRUCT_DEFINITION": m["definition"]}})
        rev_items.append({"item_id": pm.item_id("BR", ct["c_term"], mk), "task": "mapping-review", "group": ct["c_term"] + "/" + mk, "order": 1,
                          "c_term": ct["c_term"], "mapping": mk, "construct": cid, "slots": slots})
    pm.write_jsonl(os.path.join(pm.ITEMS, "bridge-sources-r1.jsonl"), src_items)
    pm.write_jsonl(os.path.join(pm.ITEMS, "bridge-review-r1.jsonl"), rev_items)
    pm.write_json(os.path.join(pm.RUNS, "bridge-r1", "retrieval.json"), {
        "schema": "mechmap/p0-bridge-retrieval/v1", "queries_file": "registry/bridge-queries-r1.json", "queries_sha256": pm.file_sha256(QUERIES),
        "rule": "P6: top 10 by relevance; routed with tools/firewall.py route; B papers become construct-source items", "constructs": retrieval})
    print(json.dumps({"constructs": len(targets), "pmids": sum(len(r["top"]) for r in retrieval.values()),
                      "sides": {s: sum(1 for r in retrieval.values() for t in r["top"] if t["side"] == s) for s in ("B", "C", "UNKNOWN")},
                      "construct_source_items": len(src_items), "mapping_review_items": len(rev_items), "eutils_live": pm.STATS["live"]}))


if __name__ == "__main__":
    if sys.argv[1:] == ["build"]:
        build()
    else:
        sys.exit(__doc__)
