"""P3e selection (HANDOFF-2026-10-08d P2, T2; registry/r3-slice-v4.json `selection`). No model call.

The registered query QF_cell_to_circuit (its term as r3-slice-v2.json registers it) runs once through esearch (db pubmed,
sort relevance, retmax 375, JSON). Then:
1. ranks 126 to 375 of the relevance order are taken (250 PMIDs; positions 125..374 of the list);
2. every PMID P3a or P3c read is dropped, counted: P3a's (runs/P3A/selection.json: its queries' kept PMIDs and its
   extraction list) first, then P3c's (runs/P3C/selection.json, the same two lists);
3. every kept PMID's PubMed record is fetched (efetch POST, batches of 200: tools/passb.py pubmed_records) and routed as
   the P2 brief's P4 (tools/r3_select.py route: side C when the title, abstract or MeSH match the firewall term list;
   NO_RECORD; NO_ABSTRACT). C-routed papers are dropped and counted, never read;
4. the B-routed papers are the extractor's, in relevance order.
`kept_pmids` keeps the kept PMIDs in window order (the record fetch's batches; store r3e re-reads them offline).
Also recorded: how many of today's ranks 1-125 are P3c's 125 QF PMIDs (the order's drift since 2026-10-07; nothing
depends on it). Requests go through net (profile P3E: tools/net_p3e.py; eutils.ncbi.nlm.nih.gov, 2.5 s spacing, cached
in work/cache/http-p3e/). Writes runs/P3E/selection.json (ids, counts, routing outcomes, the esearch retrieval date; no
text) and work/items/r3e-extract.jsonl (pmid, title, abstract: the extractor's input; gitignored).

    py -B discovery/mechmap/tools/r3e_select.py            # offline (cache misses are errors)
    py -B discovery/mechmap/tools/r3e_select.py --fetch    # online (profile P3E); writes both files
    py -B discovery/mechmap/tools/r3e_select.py --check    # exit 1 when a file is stale (offline)
"""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items as it  # noqa: E402
import net  # noqa: E402
import net_p3e  # noqa: E402
import passb  # noqa: E402
import r3_select as r3s  # noqa: E402
import r3c_select as r3cs  # noqa: E402
from mmlib import load_registry  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(MM, "runs", "P3E", "selection.json")
P3A_SELECTION = r3cs.P3A_SELECTION
P3C_SELECTION = os.path.join(MM, "runs", "P3C", "selection.json")
ITEMS = os.path.join(it.ITEMS, "r3e-extract.jsonl")
QUERY = "QF_cell_to_circuit"
FIRST, LAST = 126, 375          # ranks, 1-based, inclusive (r3-slice-v4.json selection.take)
ROUTES = r3cs.ROUTES


def window(pmids, first=FIRST, last=LAST):
    """Ranks first..last (1-based, inclusive) of a relevance-ordered list."""
    return list(pmids[first - 1:last])


def take(win, read_a, read_c):
    """(kept, dropped as read by P3a, dropped as read by P3c) in window order; P3a is checked first."""
    kept, da, dc = [], [], []
    for p in win:
        if p in read_a:
            da.append(p)
        elif p in read_c:
            dc.append(p)
        else:
            kept.append(p)
    return kept, da, dc


def check_registry(sl4):
    t = sl4["selection"]["take"]
    if f"ranks {FIRST} to {LAST}" not in t or QUERY not in sl4["selection"]["query"]:
        raise ValueError("r3-slice-v4.json selection does not register this window or query")


def build(sl2=None, sl4=None, get=None, records=None, p3a_sel=None, p3c_sel=None):
    sl2 = sl2 or load_registry("r3-slice-v2.json")
    sl4 = sl4 or load_registry("r3-slice-v4.json")
    check_registry(sl4)
    term = sl2["selection"]["queries"][QUERY]["term"]
    get = get or (lambda u: net.get(u, timeout=120))
    records = records or (lambda pm, st: passb.pubmed_records(pm, st))
    if p3a_sel is None:
        with open(P3A_SELECTION, encoding="utf-8") as f:
            p3a_sel = json.load(f)
    if p3c_sel is None:
        with open(P3C_SELECTION, encoding="utf-8") as f:
            p3c_sel = json.load(f)
    read_a, read_c = r3cs.p3a_pmids(p3a_sel), r3cs.p3a_pmids(p3c_sel)
    url = r3s.esearch_url(term, LAST)
    rec = get(url)
    parsed = r3s.parse_esearch(rec["body"]) if rec.get("status") == 200 else None
    listed = parsed[0] if parsed else []
    win = window(listed)
    kept, da, dc = take(win, read_a, read_c)
    stats = {}
    recs = records(kept, stats)
    routes = r3s.route(kept, recs)
    selected = [p for p in kept if routes[p] == "B"]
    p3c_qf = set((p3c_sel["queries"].get(QUERY) or {}).get("pmids") or []) | set((p3c_sel["queries"].get(QUERY) or {}).get("p3a_dropped") or [])
    doc = {"schema": "mechmap/p3e/selection/v1", "registry": "r3-slice-v4.json", "query": QUERY,
           "term_registry": "r3-slice-v2.json", "term_sha256": hashlib.sha256(term.encode("utf-8")).hexdigest(),
           "esearch": {"retmax": LAST, "sort": "relevance", "status": rec.get("status"),
                       "count": parsed[1] if parsed else None, "returned": len(listed), "retrieved": rec.get("fetched")},
           "ranks": [FIRST, LAST], "window": len(win),
           "ranks_1_to_125_in_p3c_qf": sum(1 for p in listed[:FIRST - 1] if p in p3c_qf),
           "p3a_pmids": len(read_a), "p3c_pmids": len(read_c),
           "p3a_dropped": da, "n_p3a_dropped": len(da), "p3c_dropped": dc, "n_p3c_dropped": len(dc),
           "kept": len(kept), "kept_pmids": kept, "routing": {p: routes[p] for p in kept},
           "routing_counts": {k: sum(1 for p in kept if routes[p] == k) for k in ROUTES},
           "selected_for_extraction": selected, "n_selected": len(selected),
           "pubmed_fetch": dict(sorted(stats.items()))}
    items = [{"pmid": p, "title": recs[p]["title"], "abstract": recs[p]["abstract"]} for p in selected]
    return doc, items


def main():
    args = sys.argv[1:]
    net_p3e.install()
    net.set_offline("--fetch" not in args)
    doc, items = build()
    pairs = [(OUT, json.dumps(doc, indent=1, sort_keys=True) + "\n"), (ITEMS, it.file_text(items))]
    if "--check" in args:
        ok = all(os.path.exists(p) and open(p, encoding="utf-8").read().replace("\r\n", "\n") == t for p, t in pairs)
        print("r3e_select --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    for p, t in pairs:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(t)
    print(json.dumps({k: doc[k] for k in ("esearch", "ranks", "window", "ranks_1_to_125_in_p3c_qf", "n_p3a_dropped",
                                          "n_p3c_dropped", "kept", "routing_counts", "n_selected")}))
    print("requests", json.dumps(net_p3e.counts()))


if __name__ == "__main__":
    main()
