"""Bridge sources and review items (HANDOFF-2026-10-04 P6, T4; B side, firewall P4).

    py -B discovery/mechmap/tools/panel/bridge.py build   # 12 queries -> top 10 by relevance -> route -> B items

Reads registry/bridge-queries-v1.json (one PubMed query per construct, committed before any search) and
registry/bridge-v1.json. Every query is checked with tools/firewall.py check before it is sent (a match
stops the task); every candidate PMID is routed with tools/firewall.py route and only papers routed B
become items. Construct-source items -> work/items/bridge-sources.jsonl (text, gitignored);
mapping-review items (no paper text) -> work/items/bridge-review.jsonl; the retrieval record (ids,
ranks, sides; no text) -> runs/P0/bridge/retrieval.json. Prints counts only.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pubmed as pm  # noqa: E402

QUERIES = os.path.join(pm.REG, "bridge-queries-v1.json")
BRIDGE = os.path.join(pm.REG, "bridge-v1.json")


def construct_name(cid):
    return cid.split(":", 1)[1].replace("-", " ")


def constructs(bridge):
    """[(construct_id, definition, kind)] -- 9 mappings then 3 separability endpoints."""
    out = []
    for ct in bridge["c_terms"]:
        for mk in sorted(ct["mappings"]):
            m = ct["mappings"][mk]
            out.append((m["construct"], m["definition"], "mapping"))
    for ep in bridge["separability_endpoints"]:
        out.append((ep["construct"], ep["definition"], "endpoint"))
    return out


def build():
    bridge = json.load(open(BRIDGE, encoding="utf-8"))
    q = json.load(open(QUERIES, encoding="utf-8"))
    cons = constructs(bridge)
    qmap = {x["construct"]: x["term"] for x in q["queries"]}
    if sorted(qmap) != sorted(c for c, _, _ in cons) or len(q["queries"]) != 12:
        sys.exit("bridge-queries-v1.json must hold exactly one query for each of the 12 constructs")
    # P4: every query, and every construct text a B-side panel will see, passes the firewall first.
    for cid, definition, _ in cons:
        if not pm.firewall_check_text(qmap[cid], "bridge-query-" + cid.split(":")[1]):
            sys.exit(f"FIREWALL MATCH in the query for {cid}: task stops")
        if not pm.firewall_check_text(construct_name(cid) + ": " + definition, "bridge-def-" + cid.split(":")[1]):
            sys.exit(f"FIREWALL MATCH in the definition of {cid}: task stops")
    retrieval, ranked = {}, {}
    for cid, _, kind in cons:
        ids, n = pm.top_ids(qmap[cid], 10, sort="relevance")
        ranked[cid] = ids
        retrieval[cid] = {"kind": kind, "query_sha256": pm.sha256_text(qmap[cid]), "count": n, "top": []}
    sides = pm.firewall_route([p for ids in ranked.values() for p in ids])
    text = pm.efetch([p for p, s in sides.items() if s == "B"])
    src_items = []
    for cid, definition, kind in cons:
        for rank, p in enumerate(ranked[cid], 1):
            side = sides.get(p, "UNKNOWN")
            has = p in text
            retrieval[cid]["top"].append({"rank": rank, "pmid": p, "side": side, "item": side == "B" and has})
            if side == "B" and has:
                src_items.append({"item_id": pm.item_id("BS", cid, p), "task": "construct-source", "group": cid, "order": rank, "pmid": p,
                                  "title": text[p]["title"], "abstract": text[p]["abstract"],
                                  "slots": {"CONSTRUCT_NAME": construct_name(cid), "CONSTRUCT_DEFINITION": definition}})
    rev_items = []
    for ct in bridge["c_terms"]:
        for mk in sorted(ct["mappings"]):
            m = ct["mappings"][mk]
            slots = {"FEATURE_DEFINITION": ct["feature_definition"], "CONSTRUCT_NAME": construct_name(m["construct"]), "CONSTRUCT_DEFINITION": m["definition"]}
            if not pm.firewall_check_text(" ".join(slots.values()), "bridge-review-" + ct["c_term"].split(":")[1] + "-" + mk):
                sys.exit(f"FIREWALL MATCH in the mapping-review text for {ct['c_term']} {mk}: task stops")
            rev_items.append({"item_id": pm.item_id("BR", ct["c_term"], mk), "task": "mapping-review", "group": ct["c_term"] + "/" + mk, "order": 1,
                              "c_term": ct["c_term"], "mapping": mk, "construct": m["construct"], "slots": slots})
    pm.write_jsonl(os.path.join(pm.ITEMS, "bridge-sources.jsonl"), src_items)
    pm.write_jsonl(os.path.join(pm.ITEMS, "bridge-review.jsonl"), rev_items)
    pm.write_json(os.path.join(pm.RUNS, "bridge", "retrieval.json"), {
        "schema": "mechmap/p0-bridge-retrieval/v1", "queries_file": "registry/bridge-queries-v1.json",
        "queries_sha256": pm.file_sha256(QUERIES), "rule": "top 10 by relevance (sort=relevance); routed with tools/firewall.py route; B papers become construct-source items",
        "constructs": retrieval})
    sides_n = {}
    for s in sides.values():
        sides_n[s] = sides_n.get(s, 0) + 1
    print(json.dumps({"constructs": len(cons), "pmids": sum(len(v) for v in ranked.values()), "sides": sides_n,
                      "construct_source_items": len(src_items), "mapping_review_items": len(rev_items), "eutils_live": pm.STATS["live"]}))


if __name__ == "__main__":
    if sys.argv[1:] == ["build"]:
        build()
    else:
        sys.exit(__doc__)
