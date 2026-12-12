"""RSI-1's leftovers (HANDOFF-2026-10-13b T0 step 6; review-rsi-1-2026-10-13.json RSI1-D4). No model call.

    py -B discovery/mechmap/tools/rsi2_leftovers.py dry-run   # corrected dry run (tools/rsi2_resolve.py), nothing sent
    py -B discovery/mechmap/tools/rsi2_leftovers.py retry     # the retry, live within the dry run's cap

dry-run: resolution v4 (Resolver4D) over every stored R3 extraction (parts r3e and r3f, as tools/rsi1_store.py), twice:
- `rsi1_start`: http-rsi1 and http-rsi2 hidden (empty roots) -- the cache state RSI-1's own dry run saw; the
  prediction is compared with the ChEMBL requests RSI-1 actually needed (every record in work/cache/http-rsi1);
- `now`: the current chain (base profiles, http-rsi1 read only, http-rsi2).
Each writes predicted URLs by host and lookup kind, the label bound (one molecule read per drug form a dry run stopped)
and the cap (prediction plus 10%, rounded up, at most 150; brief §1.2) to runs/RSI-2/leftovers-dry-run.json.
retry: profile RSI2 live for www.ebi.ac.uk ChEMBL only, with `now`'s cap; both parts rebuilt into a fresh
work/rsi2/t0/retry-*/ (gitignored); lookup-cap files work/rsi2/lookup-cap-<part>.json; runs/RSI-2/leftovers.json: live
counts, the http-rsi2 records (URL, status, molecules), the rule hits and lookup stops of the names RSI-1 capped,
and store r3f's capped lookups (work/p5n/r3f/lookup-cap.json) by host and lookup kind with their status under §1.2.
Everything runs under tools/rsi2_guard.py (network refused in dry-run). No wall-clock in any tracked file.
"""
import collections
import json
import math
import os
import sys
import tempfile
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "panel"))
import rsi2_guard  # noqa: E402

MM = os.path.normpath(os.path.join(HERE, ".."))
WORK_RSI2 = os.path.join(MM, "work", "rsi2")
RUNS_RSI2 = os.path.join(MM, "runs", "RSI-2")
DRY_DOC = os.path.join(RUNS_RSI2, "leftovers-dry-run.json")
DOC = os.path.join(RUNS_RSI2, "leftovers.json")
PARTS = ("r3e", "r3f")
BRIEF = "discovery/mechmap/HANDOFF-2026-10-13b.md"
CAP_MAX = 150


def rel(p):
    return os.path.relpath(p, MM).replace(os.sep, "/")


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(obj, indent=1, sort_keys=True, ensure_ascii=False) + "\n")


def hostname(url):
    return urllib.parse.urlparse(url).hostname


def lookup_kind(url):
    if "molecule/search.json" in url:
        return "CHEMBL_SEARCH"
    if "/chembl/api/data/molecule/" in url:
        return "CHEMBL_MOLECULE"
    if "uniprotkb/search" in url and "gene_exact" in url:
        return "UNIPROT_GENE"
    if "ols4/api/search" in url:
        return "OLS4_SEARCH"
    return "OTHER"


def cache_urls(root):
    """url -> (status, cap_reached) of every record under a net.py-format cache root."""
    out = {}
    if not os.path.isdir(root):
        return out
    for d in sorted(os.listdir(root)):
        for n in sorted(os.listdir(os.path.join(root, d))):
            rec = read_json(os.path.join(root, d, n))
            out[rec["url"]] = (rec.get("status"), bool(rec.get("cap_reached")))
    return out


def run_parts(online, out, cap_dir):
    """Both parts through tools/rsi2_resolve.py build_part; (stops by part, dry forms, hits by part)."""
    import rsi2_resolve as r2
    stops, forms, hits = {}, set(), {}
    for part in PARTS:
        _man, _qc, res4 = r2.build_part(part, online, out, os.path.join(out, "names"), cap_dir,
                                        r3e_store_dir=os.path.join(out, "r3e", "store"))
        stops[part] = dict(sorted(res4.stops.items()))
        forms |= res4.dry_forms
        hits[part] = res4.hits
    return stops, forms, hits


def predict(tag, hide):
    import rsi1_net
    import rsi1_store
    import rsi2_net
    os.makedirs(os.path.join(WORK_RSI2, "dry"), exist_ok=True)
    tmp = tempfile.mkdtemp(prefix=tag + "-", dir=os.path.join(WORK_RSI2, "dry"))
    rsi2_net.PREDICTED.clear()
    rsi2_net.dry(True)
    rsi2_net.set_caps({})
    try:
        if hide:
            empty = os.path.join(tmp, "empty-root")
            os.makedirs(empty)
            with rsi1_store.patched(rsi1_net, CACHE_RSI1=empty), rsi1_store.patched(rsi2_net, CACHE_RSI2=empty):
                stops, forms, _hits = run_parts(True, tmp, tmp)
        else:
            stops, forms, _hits = run_parts(True, tmp, tmp)
    finally:
        rsi2_net.dry(False)
    pred = {h: sorted(u) for h, u in sorted(rsi2_net.PREDICTED.items())}
    by_kind = collections.Counter((hostname(u), lookup_kind(u)) for us in pred.values() for u in us)
    n = {h: len(u) for h, u in pred.items()}
    with_labels = dict(n)
    if forms:
        with_labels["www.ebi.ac.uk"] = with_labels.get("www.ebi.ac.uk", 0) + len(forms)
    caps = {h: (None if v > CAP_MAX else min(CAP_MAX, int(math.ceil(v * 1.1)))) for h, v in with_labels.items()}
    caps.setdefault("www.ebi.ac.uk", 0)
    print(tag, "scratch", rel(tmp))
    return {"predicted_urls": pred, "predicted_by_host": n,
            "predicted_by_host_and_lookup": {f"{h}:{k}": v for (h, k), v in sorted(by_kind.items())},
            "label_requests_upper_bound": len(forms), "label_bound_forms": sorted(forms),
            "predicted_with_label_bound_by_host": dict(sorted(with_labels.items())),
            "dry_run_mention_stops_by_part": stops, "caps": dict(sorted(caps.items()))}


def dry_run():
    rsi2_guard.install(network=False)
    import rsi1_net
    start = predict("rsi1_start", True)
    now = predict("now", False)
    needed = cache_urls(rsi1_net.CACHE_RSI1)
    need_search = {u for u in needed if lookup_kind(u) == "CHEMBL_SEARCH"}
    need_mol = {u for u in needed if lookup_kind(u) == "CHEMBL_MOLECULE"}
    pred_all = {u for us in start["predicted_urls"].values() for u in us}
    start["rsi1_needed"] = {
        "source": "every record in work/cache/http-rsi1 (RSI-1's live requests and its one cap marker)",
        "search_urls": len(need_search), "molecule_reads": len(need_mol),
        "cap_markers": sum(1 for s, c in needed.values() if c),
        "search_urls_predicted": len(need_search & pred_all),
        "search_urls_not_predicted": sorted(need_search - pred_all),
        "molecule_reads_predicted_by_url": len(need_mol & pred_all),
        "rsi1_dry_run_predicted_searches": read_json(os.path.join(MM, "runs", "RSI-1", "dry-run.json"))
        ["predicted_by_host_and_lookup"].get("www.ebi.ac.uk:CHEMBL_SEARCH")}
    doc = {"schema": "mechmap/rsi2-leftovers-dry-run/v1", "brief": BRIEF + " T0 s6",
           "resolution": "rsi1-resolution-v4 (tools/rsi2_resolve.py Resolver4D: every search form counted)",
           "unit": "distinct request URLs the build would send live (cache first); nothing was sent",
           "cap_rule": "brief §1.2: www.ebi.ac.uk (ChEMBL) only; the prediction (searches plus the label bound) plus "
                       "10%, rounded up, at most 150",
           "rsi1_start": start, "now": now}
    write_json(DRY_DOC, doc)
    for tag in ("rsi1_start", "now"):
        d = doc[tag]
        print(tag, "predicted", json.dumps(d["predicted_by_host_and_lookup"]), "label bound",
              d["label_requests_upper_bound"], "caps", json.dumps(d["caps"]), "stops",
              json.dumps(d["dry_run_mention_stops_by_part"]))
    print("rsi1 needed", json.dumps({k: v for k, v in start["rsi1_needed"].items() if k != "source"}))
    return 0


def retry():
    rsi2_guard.install(network=True)
    import rsi1_net
    import rsi2_net
    dry = read_json(DRY_DOC)
    caps = {h: c for h, c in dry["now"]["caps"].items() if h in rsi2_net.LIVE_HOSTS}
    rsi2_net.set_caps(caps)
    os.makedirs(os.path.join(WORK_RSI2, "t0"), exist_ok=True)
    out = tempfile.mkdtemp(prefix="retry-", dir=os.path.join(WORK_RSI2, "t0"))
    stops, _forms, hits = run_parts(True, out, WORK_RSI2)
    rsi1_capped = read_json(os.path.join(MM, "work", "rsi1", "lookup-cap-r3e.json"))
    queries = sorted({urllib.parse.parse_qs(urllib.parse.urlparse(u).query).get("q", [""])[0] for u in rsi1_capped})
    own = cache_urls(rsi2_net.CACHE_RSI2)
    records = []
    for u, (st, cap) in sorted(own.items()):
        p = rsi2_net.cached("GET", u)
        body = read_json(p).get("body") or ""
        try:
            j = json.loads(body)
        except ValueError:
            j = {}
        mols = [m.get("molecule_chembl_id") for m in (j.get("molecules") or [])] if isinstance(j, dict) else []
        records.append({"url": u, "lookup": lookup_kind(u), "status": st, "cap_reached": cap,
                        "molecules": len(mols), "first_ids": mols[:5]})
    capped_hits = []
    for part, hs in hits.items():
        for (c, name, kind), h in sorted(hs.items(), key=lambda x: (str(x[0][0]), x[0][1], x[0][2])):
            key = "".join(ch for ch in name.lower() if ch.isalnum())
            if any("".join(ch for ch in q if ch.isalnum()) in key for q in queries):
                capped_hits.append({"part": part, "name": name, "kind": kind, "rule": h["rule"], "state": h["state"],
                                    "id": h["id"], "before": h["before"]})
    import r3f_store as rfs
    f_capped = read_json(rfs.CAP_FILE_F)
    by = collections.Counter(f"{hostname(u)}:{lookup_kind(u)}" for u in f_capped)
    doc = {"schema": "mechmap/rsi2-leftovers/v1", "brief": BRIEF + " T0 s6",
           "dry_run": rel(DRY_DOC), "caps": caps,
           "live_requests_by_host": dict(sorted(rsi2_net.counts().items())),
           "http_rsi2_records": records,
           "rsi1_capped_queries": queries, "rsi1_capped_names_after_retry": capped_hits,
           "lookup_stops_by_part": stops,
           "store_r3f_capped_lookups": {
               "source": rel(rfs.CAP_FILE_F), "urls": len(f_capped), "by_host_and_lookup": dict(sorted(by.items())),
               "status": "NOT RETRIED: none is a ChEMBL search; brief §1.2 allows www.ebi.ac.uk ChEMBL search only "
                         "(rest.uniprot.org is not listed; the OLS4 searches are on www.ebi.ac.uk but are not ChEMBL)"}}
    write_json(DOC, doc)
    print("scratch", rel(out), "live", json.dumps(doc["live_requests_by_host"]), "caps", json.dumps(caps))
    for r in records:
        print(" ", r["lookup"], r["status"], "cap" if r["cap_reached"] else "", r["molecules"], r["first_ids"], r["url"][:120])
    print("rsi1 capped names after retry", json.dumps(capped_hits, ensure_ascii=False))
    print("stops", json.dumps(stops))
    print("store r3f capped", json.dumps(doc["store_r3f_capped_lookups"]["by_host_and_lookup"]))
    _ = rsi1_net
    return 0


def main():
    a = sys.argv[1:]
    if a[:1] == ["dry-run"]:
        sys.exit(dry_run())
    if a[:1] == ["retry"]:
        sys.exit(retry())
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
