"""P5n's targeted R3 selection (HANDOFF-2026-10-12 P2, T2; registry/r3f-slice-v1.json `selection`). No model call.

Each registered query (Q-VB7, then Q-VB6) runs once through esearch (db pubmed, sort relevance, retmax 25, JSON; the URL
tools/r3_select.py builds). Then, in query order and each query's relevance order:
1. a PMID an earlier R3 store read is skipped and counted: sent to extraction by P3a, P3c or P3e
   (runs/P3{A,C,E}/selection.json selected_for_extraction) or holding a statement in store/r3, r3b, r3c, r3d or r3e;
2. a PMID an earlier query here already took is skipped and counted;
3. the kept PMIDs' PubMed records are fetched (tools/passb.py pubmed_records) and routed as P3e routes them
   (tools/r3_select.py route: side C when the title, abstract or MeSH match the firewall term list; NO_RECORD;
   NO_ABSTRACT). C-routed papers are dropped and counted, never read;
4. the B-routed papers are the extractor's, in query order, then relevance order.
Requests go through profile P5N (tools/panel/net_p5n.py: eutils.ncbi.nlm.nih.gov, 2.5 s spacing, cached in
work/cache/http-p5n/). Writes runs/P5N/r3f/selection.json (ids, counts, routing outcomes, the esearch date; no text)
and work/items/r3f-extract.jsonl (pmid, title, abstract: the extractor's input; gitignored). `--register` adds the
fetched PMID lists, their sha256 and the esearch date to registry/r3f-slice-v1.json `selection.fetched` (once).

    py -B discovery/mechmap/tools/r3f_select.py --fetch      # online (profile P5N); writes both files
    py -B discovery/mechmap/tools/r3f_select.py              # offline (cache misses are errors)
    py -B discovery/mechmap/tools/r3f_select.py --check      # exit 1 when a file is stale (offline)
    py -B discovery/mechmap/tools/r3f_select.py --register   # offline; fills selection.fetched in the slice file
"""
import glob
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "panel"))
import net_p5n  # noqa: E402  (first: it imports net and every earlier profile)
import items as it  # noqa: E402
import net  # noqa: E402
import passb  # noqa: E402
import r3_select as r3s  # noqa: E402

MM = os.path.normpath(os.path.join(HERE, ".."))
SLICE = os.path.join(MM, "registry", "r3f-slice-v1.json")
OUT = os.path.join(MM, "runs", "P5N", "r3f", "selection.json")
ITEMS = os.path.join(it.ITEMS, "r3f-extract.jsonl")
RETMAX = 25
EARLIER_SELECTIONS = ("P3A", "P3C", "P3E")
EARLIER_STORES = ("r3", "r3b", "r3c", "r3d", "r3e")
ROUTES = ("B", "C", "NO_RECORD", "NO_ABSTRACT")


def load_slice():
    with open(SLICE, encoding="utf-8") as f:
        return json.load(f)


def earlier_read(mm=MM):
    """PMIDs an earlier R3 store read (module docstring step 1)."""
    out = set()
    for run in EARLIER_SELECTIONS:
        with open(os.path.join(mm, "runs", run, "selection.json"), encoding="utf-8") as f:
            out |= {str(p) for p in json.load(f).get("selected_for_extraction") or []}
    for st in EARLIER_STORES:
        with open(os.path.join(mm, "store", st, "statements-b.jsonl"), encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    p = (json.loads(line).get("evidence") or {}).get("pmid")
                    if p:
                        out.add(str(p))
    return out


def pmid_hash(pmids):
    return hashlib.sha256(",".join(pmids).encode("utf-8")).hexdigest()


def build(sl=None, get=None, records=None, read=None):
    sl = sl or load_slice()
    sel = sl["selection"]
    if sel["esearch"]["retmax"] != RETMAX or sel["esearch"]["sort"] != "relevance":
        raise ValueError("r3f-slice-v1.json does not register retmax 25, sort relevance")
    get = get or (lambda u: net.get(u, timeout=120))
    records = records or (lambda pm, st: passb.pubmed_records(pm, st))
    read = earlier_read() if read is None else read
    queries, kept, seen = {}, [], set()
    for q in sel["order"]:
        term = sel["queries"][q]["term"]
        rec = get(r3s.esearch_url(term, RETMAX))
        parsed = r3s.parse_esearch(rec["body"]) if rec.get("status") == 200 else None
        listed = parsed[0] if parsed else []
        k, d_read, d_dup = [], [], []
        for p in listed:
            if p in read:
                d_read.append(p)
            elif p in seen:
                d_dup.append(p)
            else:
                k.append(p)
                seen.add(p)
        kept += k
        queries[q] = {"link": sel["queries"][q]["link"], "term_sha256": hashlib.sha256(term.encode("utf-8")).hexdigest(),
                      "esearch_status": rec.get("status"), "count": parsed[1] if parsed else None, "retrieved": rec.get("fetched"),
                      "pmids": listed, "pmids_sha256": pmid_hash(listed), "returned": len(listed),
                      "skipped_read_earlier": d_read, "n_skipped_read_earlier": len(d_read),
                      "skipped_taken_by_earlier_query": d_dup, "n_skipped_taken_by_earlier_query": len(d_dup),
                      "kept": k, "n_kept": len(k)}
    stats = {}
    recs = records(kept, stats) if kept else {}
    routes = r3s.route(kept, recs)
    selected = [p for p in kept if routes[p] == "B"]
    doc = {"schema": "mechmap/p5n/r3f-selection/v1", "registry": "r3f-slice-v1.json", "order": list(sel["order"]),
           "earlier_read_pmids": len(read), "queries": queries,
           "kept_pmids": kept, "routing": {p: routes[p] for p in kept},
           "routing_counts": {r: sum(1 for p in kept if routes[p] == r) for r in ROUTES},
           "selected_for_extraction": selected, "n_selected": len(selected),
           "selected_by_query": {q: [p for p in queries[q]["kept"] if routes[p] == "B"] for q in sel["order"]},
           "pubmed_fetch": dict(sorted(stats.items()))}
    items = [{"pmid": p, "title": recs[p]["title"], "abstract": recs[p]["abstract"]} for p in selected]
    return doc, items


def register(doc):
    """Fill r3f-slice-v1.json selection.fetched from the selection (once; a second call must agree)."""
    sl = load_slice()
    fetched = {q: {"retrieved": doc["queries"][q]["retrieved"], "count": doc["queries"][q]["count"],
                   "pmids": doc["queries"][q]["pmids"], "pmids_sha256": doc["queries"][q]["pmids_sha256"]}
               for q in doc["order"]}
    if sl["selection"].get("fetched") not in (None, fetched):
        raise SystemExit("r3f-slice-v1.json selection.fetched is already filled and differs")
    sl["selection"]["fetched"] = fetched
    with open(SLICE, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(sl, indent=1, ensure_ascii=False) + "\n")
    return fetched


def main():
    args = sys.argv[1:]
    net_p5n.install()
    net.set_offline("--fetch" not in args)
    doc, items = build()
    if "--register" in args:
        f = register(doc)
        print("registered", json.dumps({q: {k: v for k, v in x.items() if k != "pmids"} for q, x in f.items()}, sort_keys=True))
        return
    pairs = [(OUT, json.dumps(doc, indent=1, sort_keys=True) + "\n"), (ITEMS, it.file_text(items))]
    if "--check" in args:
        ok = all(os.path.exists(p) and open(p, encoding="utf-8").read().replace("\r\n", "\n") == t for p, t in pairs)
        print("r3f_select --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    for p, t in pairs:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(t)
    print(json.dumps({q: {k: doc["queries"][q][k] for k in ("count", "returned", "n_skipped_read_earlier",
                                                             "n_skipped_taken_by_earlier_query", "n_kept", "retrieved")}
                      for q in doc["order"]}, sort_keys=True))
    print(json.dumps({k: doc[k] for k in ("earlier_read_pmids", "routing_counts", "n_selected", "pubmed_fetch")}, sort_keys=True))
    print("requests (profile P5N)", json.dumps(net_p5n.counts(), sort_keys=True))


if __name__ == "__main__":
    main()
