"""R3 selection (HANDOFF-2026-10-06b P4, T3; registry/r3-slice-v1.json `selection`). No model call.

Each registered query runs once through esearch (db pubmed, sort relevance, retmax = its cap, JSON); its PMIDs are
taken in relevance order up to its cap; across queries a PMID is kept once, the first query (QA_circuit,
QB_adaptation, QC_a2a, as registered) winning. Every kept PMID's PubMed record is fetched (efetch POST, batches of
200: tools/passb.py pubmed_records) and routed (P2 brief P4 F3: passb.side, side C when the title, abstract or MeSH
match the firewall term list). C-routed papers are dropped and counted, never read; a PMID PubMed does not return
is NO_RECORD, and a B-routed record with an empty abstract NO_ABSTRACT (neither is read). The rest are the extractor's
papers, in round-robin order over the three queries (each in its relevance order), so that if box E2's cap stops the
extraction, each query loses its least relevant papers rather than the last query losing all of its own.
Requests go through net (profile P3A; eutils.ncbi.nlm.nih.gov, 2.5 s spacing, cached in work/cache/http-p3a/).
Writes runs/P3A/selection.json (ids, counts, routing outcomes, the esearch retrieval date; no text) and
work/items/r3-extract.jsonl (pmid, title, abstract: the extractor's input; gitignored).

    py -B discovery/mechmap/tools/r3_select.py            # offline (cache misses are errors)
    py -B discovery/mechmap/tools/r3_select.py --fetch    # online (profile P3A); writes both files
    py -B discovery/mechmap/tools/r3_select.py --check    # exit 1 when a file is stale
"""
import hashlib
import json
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items as it  # noqa: E402
import net  # noqa: E402
import net_p3a  # noqa: E402
import passb  # noqa: E402
from mmlib import load_registry  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(MM, "runs", "P3A", "selection.json")
ITEMS = os.path.join(it.ITEMS, "r3-extract.jsonl")
ESEARCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?"
ORDER = ("QA_circuit", "QB_adaptation", "QC_a2a")


def esearch_url(term, cap):
    return ESEARCH + urllib.parse.urlencode({"db": "pubmed", "term": term, "retmax": str(cap), "sort": "relevance",
                                             "retmode": "json", "tool": passb.TOOL})


def parse_esearch(body):
    """(PMIDs in relevance order, total count) from an esearch JSON body; None when it does not parse."""
    try:
        r = json.loads(body)["esearchresult"]
        return [str(x) for x in r.get("idlist") or []], int(r.get("count") or 0)
    except (TypeError, ValueError, KeyError):
        return None


def take(lists, caps):
    """{query: (kept PMIDs, duplicates dropped)}: each list cut to its cap, then a PMID kept by an earlier query is
    dropped from a later one (P4)."""
    seen, out = set(), {}
    for q in ORDER:
        kept, dup = [], []
        for p in (lists.get(q) or [])[:caps[q]]:
            (dup if p in seen else kept).append(p)
            seen.add(p)
        out[q] = (kept, dup)
    return out


def interleave(lists):
    """Round-robin over the queries' B-routed lists, each in its relevance order (the extraction order)."""
    out = []
    for i in range(max((len(x) for x in lists), default=0)):
        out.extend(x[i] for x in lists if i < len(x))
    return out


def route(pmids, recs):
    """pmid -> B | C | NO_RECORD | NO_ABSTRACT (module docstring)."""
    out = {}
    for p in pmids:
        rec = recs.get(p)
        if rec is None:
            out[p] = "NO_RECORD"
        elif passb.side(rec) == "C":
            out[p] = "C"
        elif not (rec.get("abstract") or "").strip():
            out[p] = "NO_ABSTRACT"
        else:
            out[p] = "B"
    return out


def build(sl=None, get=None, records=None):
    sl = sl or load_registry("r3-slice-v1.json")
    qs = sl["selection"]["queries"]
    get = get or (lambda u: net.get(u, timeout=120))
    records = records or (lambda pm, st: passb.pubmed_records(pm, st))
    lists, info = {}, {}
    for q in ORDER:
        url = esearch_url(qs[q]["term"], qs[q]["cap"])
        rec = get(url)
        parsed = parse_esearch(rec["body"]) if rec.get("status") == 200 else None
        lists[q] = parsed[0] if parsed else []
        info[q] = {"cap": qs[q]["cap"], "term_sha256": hashlib.sha256(qs[q]["term"].encode("utf-8")).hexdigest(),
                   "esearch_status": rec.get("status"), "esearch_count": parsed[1] if parsed else None,
                   "returned": len(lists[q]), "retrieved": rec.get("fetched")}
    kept = take(lists, {q: qs[q]["cap"] for q in ORDER})
    order = [p for q in ORDER for p in kept[q][0]]
    stats = {}
    recs = records(order, stats)
    routes = route(order, recs)
    for q in ORDER:
        info[q].update({"pmids": kept[q][0], "kept": len(kept[q][0]), "duplicates_dropped": kept[q][1],
                        "routing": {k: sum(1 for p in kept[q][0] if routes[p] == k)
                                    for k in ("B", "C", "NO_RECORD", "NO_ABSTRACT")}})
    selected = interleave([[p for p in kept[q][0] if routes[p] == "B"] for q in ORDER])
    counts = {k: sum(1 for p in order if routes[p] == k) for k in ("B", "C", "NO_RECORD", "NO_ABSTRACT")}
    doc = {"schema": "mechmap/p3a/selection/v1", "registry": "r3-slice-v1.json", "order": list(ORDER),
           "queries": info, "routing": {p: routes[p] for p in order}, "routing_counts": counts,
           "total_kept": len(order), "selected_for_extraction": selected, "n_selected": len(selected),
           "pubmed_fetch": dict(sorted(stats.items()))}
    items = [{"pmid": p, "title": recs[p]["title"], "abstract": recs[p]["abstract"]} for p in selected]
    return doc, items


def main():
    args = sys.argv[1:]
    net_p3a.install()
    net.set_offline("--fetch" not in args)
    doc, items = build()
    pairs = [(OUT, json.dumps(doc, indent=1, sort_keys=True) + "\n"), (ITEMS, it.file_text(items))]
    if "--check" in args:
        ok = all(os.path.exists(p) and open(p, encoding="utf-8").read().replace("\r\n", "\n") == t for p, t in pairs)
        print("r3_select --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    for p, t in pairs:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(t)
    print(json.dumps({q: {k: doc["queries"][q][k] for k in ("esearch_count", "returned", "kept", "routing")}
                      for q in ORDER}))
    print("routing", json.dumps(doc["routing_counts"]), "total", doc["total_kept"], "selected", doc["n_selected"],
          "requests", net_p3a.counts())


if __name__ == "__main__":
    main()
