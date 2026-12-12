"""P3c selection (HANDOFF-2026-10-07b P2, T2; registry/r3-slice-v2.json `selection`). No model call.

Each registered query (QD_persistence, QE_signal_to_cell, QF_cell_to_circuit) runs once through esearch (db pubmed,
sort relevance, retmax = its cap, JSON); its PMIDs are taken in relevance order up to its cap. Then:
1. every PMID P3a read (runs/P3A/selection.json: its queries' kept PMIDs and its extraction list) is dropped, counted
   per query;
2. a PMID shared by the new queries is kept once, the first query in registry order (QD, then QE, then QF) winning;
3. every kept PMID's PubMed record is fetched (efetch POST, batches of 200: tools/passb.py pubmed_records) and routed
   as the P2 brief's P4 (tools/r3_select.py route: side C when the title, abstract or MeSH match the firewall term
   list; NO_RECORD; NO_ABSTRACT). C-routed papers are dropped and counted, never read;
4. the B-routed papers are the extractor's, in round-robin order over the three queries (each in its relevance order).
Requests go through net (profile P3C: tools/net_p3c.py; eutils.ncbi.nlm.nih.gov, 2.5 s spacing, cached in
work/cache/http-p3c/). Writes runs/P3C/selection.json (ids, counts, routing outcomes, the esearch retrieval date; no
text) and work/items/r3c-extract.jsonl (pmid, title, abstract: the extractor's input; gitignored).

    py -B discovery/mechmap/tools/r3c_select.py            # offline (cache misses are errors)
    py -B discovery/mechmap/tools/r3c_select.py --fetch    # online (profile P3C); writes both files
    py -B discovery/mechmap/tools/r3c_select.py --check    # exit 1 when a file is stale
"""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items as it  # noqa: E402
import net  # noqa: E402
import net_p3c  # noqa: E402
import passb  # noqa: E402
import r3_select as r3s  # noqa: E402
from mmlib import load_registry  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(MM, "runs", "P3C", "selection.json")
P3A_SELECTION = os.path.join(MM, "runs", "P3A", "selection.json")
ITEMS = os.path.join(it.ITEMS, "r3c-extract.jsonl")
ORDER = ("QD_persistence", "QE_signal_to_cell", "QF_cell_to_circuit")
ROUTES = ("B", "C", "NO_RECORD", "NO_ABSTRACT")


def p3a_pmids(sel):
    """Every PMID P3a's selection kept or sent to extraction."""
    out = set(sel.get("selected_for_extraction") or [])
    for q in sel.get("order") or []:
        out |= set((sel["queries"].get(q) or {}).get("pmids") or [])
    return out


def take(lists, caps, read_before):
    """{query: (kept, dropped as read by P3a, duplicates of an earlier new query)} (module docstring steps 1-2)."""
    seen, out = set(), {}
    for q in ORDER:
        kept, p3a, dup = [], [], []
        for p in (lists.get(q) or [])[:caps[q]]:
            if p in read_before:
                p3a.append(p)
            elif p in seen:
                dup.append(p)
            else:
                kept.append(p)
                seen.add(p)
        out[q] = (kept, p3a, dup)
    return out


def build(sl=None, get=None, records=None, p3a_sel=None):
    sl = sl or load_registry("r3-slice-v2.json")
    qs = sl["selection"]["queries"]
    get = get or (lambda u: net.get(u, timeout=120))
    records = records or (lambda pm, st: passb.pubmed_records(pm, st))
    if p3a_sel is None:
        with open(P3A_SELECTION, encoding="utf-8") as f:
            p3a_sel = json.load(f)
    before = p3a_pmids(p3a_sel)
    lists, info = {}, {}
    for q in ORDER:
        url = r3s.esearch_url(qs[q]["term"], qs[q]["cap"])
        rec = get(url)
        parsed = r3s.parse_esearch(rec["body"]) if rec.get("status") == 200 else None
        lists[q] = parsed[0] if parsed else []
        info[q] = {"cap": qs[q]["cap"], "term_sha256": hashlib.sha256(qs[q]["term"].encode("utf-8")).hexdigest(),
                   "esearch_status": rec.get("status"), "esearch_count": parsed[1] if parsed else None,
                   "returned": len(lists[q]), "retrieved": rec.get("fetched")}
    kept = take(lists, {q: qs[q]["cap"] for q in ORDER}, before)
    order = [p for q in ORDER for p in kept[q][0]]
    stats = {}
    recs = records(order, stats)
    routes = r3s.route(order, recs)
    for q in ORDER:
        info[q].update({"pmids": kept[q][0], "kept": len(kept[q][0]), "p3a_dropped": kept[q][1],
                        "n_p3a_dropped": len(kept[q][1]), "duplicates_dropped": kept[q][2],
                        "routing": {k: sum(1 for p in kept[q][0] if routes[p] == k) for k in ROUTES}})
    selected = r3s.interleave([[p for p in kept[q][0] if routes[p] == "B"] for q in ORDER])
    counts = {k: sum(1 for p in order if routes[p] == k) for k in ROUTES}
    doc = {"schema": "mechmap/p3c/selection/v1", "registry": "r3-slice-v2.json", "order": list(ORDER),
           "p3a_pmids": len(before), "p3a_dropped_total": sum(len(kept[q][1]) for q in ORDER),
           "duplicates_dropped_total": sum(len(kept[q][2]) for q in ORDER),
           "queries": info, "routing": {p: routes[p] for p in order}, "routing_counts": counts,
           "total_kept": len(order), "selected_for_extraction": selected, "n_selected": len(selected),
           "pubmed_fetch": dict(sorted(stats.items()))}
    items = [{"pmid": p, "title": recs[p]["title"], "abstract": recs[p]["abstract"]} for p in selected]
    return doc, items


def main():
    args = sys.argv[1:]
    net_p3c.install()
    net.set_offline("--fetch" not in args)
    doc, items = build()
    pairs = [(OUT, json.dumps(doc, indent=1, sort_keys=True) + "\n"), (ITEMS, it.file_text(items))]
    if "--check" in args:
        ok = all(os.path.exists(p) and open(p, encoding="utf-8").read().replace("\r\n", "\n") == t for p, t in pairs)
        print("r3c_select --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    for p, t in pairs:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(t)
    print(json.dumps({q: {k: doc["queries"][q][k] for k in ("esearch_count", "returned", "n_p3a_dropped", "kept", "routing")}
                      for q in ORDER}))
    print("duplicates", doc["duplicates_dropped_total"], "routing", json.dumps(doc["routing_counts"]), "total",
          doc["total_kept"], "selected", doc["n_selected"], "requests", net_p3c.counts())


if __name__ == "__main__":
    main()
