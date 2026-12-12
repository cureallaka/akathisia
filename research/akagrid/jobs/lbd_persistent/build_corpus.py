"""Fetch and tag the persistence corpus (T1 steps 2-3), under one run record.

Order: plan.json (from plan_corpus.py) -> budget gate ($0) -> record.json
(status "launching") -> jobs/lit_index/fetch_pubmed.py on the union ->
per-sub-query PubMed id sets (esearch, date-windowed under 10,000 ids, cached)
-> tags.json + a tag table merged into meta.json -> record finalized with the
request count. Every E-utilities call is cached by URL hash, so a re-run is
free and byte-identical in its tag table.

    py -B jobs/lbd_persistent/build_corpus.py
"""

from __future__ import annotations

import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "jobs" / "lit_index"))
sys.path.insert(0, str(ROOT))
import fetch_pubmed as fp  # noqa: E402
from lib.runrec import RunRecord, budget_gate, sha256_file  # noqa: E402

from plan_corpus import EUTILS_SETTINGS, OUT  # noqa: E402

REQUEST_BUDGET = 450  # T1 share of the round's 900 E-utilities requests


def id_set(query: str, count: int) -> set[str]:
    """All PubMed ids for a query: one esearch per date window of < 10,000 ids."""
    if count >= fp.HISTORY_CEILING:
        windows = fp.plan_windows(query, 1900, 2027)
    else:
        windows = [(query, 1900, 2027, count)]
    ids: set[str] = set()
    for wq, _, _, n in windows:
        xml = fp.eutils("esearch.fcgi", {"db": "pubmed", "term": wq, "retmax": max(n, 1), "retmode": "xml"})
        ids |= {e.text for e in ET.fromstring(xml).iter("Id") if e.text}
    return ids


def main() -> None:
    plan_path = OUT / "plan.json"
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    if not plan["union_fits"]:
        raise SystemExit("plan.json: union over its cap after fallbacks; stop the line (not fetched)")
    budget_gate(0.0, "persistence corpus (local CPU + keyless E-utilities)")
    rec = RunRecord("persistence-corpus", platform="local", lane="O", cost_estimate_usd=0.0,
                    registration="jobs/lbd_persistent/queries_v1.json",
                    plan_sha256=sha256_file(plan_path), out_dir=str(OUT.relative_to(ROOT)).replace("\\", "/"),
                    request_budget=REQUEST_BUDGET, eutils_settings={k: v for k, v in EUTILS_SETTINGS.items() if k != "cache"})
    rec.write()
    try:
        cmd = [sys.executable, "-B", str(ROOT / "jobs" / "lit_index" / "fetch_pubmed.py"),
               "--query", plan["union_query"], "--no-akapath", "--out", str(OUT),
               "--interval", str(EUTILS_SETTINGS["interval"]), "--tool", EUTILS_SETTINGS["tool"],
               "--cache", EUTILS_SETTINGS["cache"]]
        subprocess.run(cmd, check=True)
        meta_path = OUT / "meta.json"
        meta = json.loads(meta_path.read_text(encoding="utf-8"))

        fp.CONFIG.update(EUTILS_SETTINGS)
        corpus = {}
        with (OUT / "corpus.jsonl").open(encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                corpus[r["pmid"]] = bool(r["abstract"])
        fetched = set(corpus)
        tags: dict[str, list[str]] = {p: [] for p in sorted(fetched, key=int)}
        id_sets, union_ids = {}, set()
        for sq in plan["sub_queries"]:
            id_sets[sq["id"]] = ids = id_set(sq["query"], sq["count"])
            union_ids |= ids
            for p in ids & fetched:
                tags[p].append(sq["id"])
        table = []
        for sq in plan["sub_queries"]:
            hit = id_sets[sq["id"]] & fetched
            table.append({"id": sq["id"], "name": sq["name"], "fallbacks": sq["fallbacks"],
                          "esearch_count": sq["count"], "ids_returned": len(id_sets[sq["id"]]),
                          "in_corpus": len(hit),
                          "in_corpus_with_abstract": sum(1 for p in hit if corpus[p]),
                          "only_this_sub_query": sum(1 for p in hit if tags[p] == [sq["id"]])})
        (OUT / "tags.json").write_text(json.dumps(tags, indent=0), encoding="utf-8")
        ntag = {}
        for t in tags.values():
            ntag[len(t)] = ntag.get(len(t), 0) + 1
        meta["persistence"] = {
            "registration": plan["registration"], "union_esearch_count": plan["union_count"],
            "records": len(fetched), "with_abstract": sum(corpus.values()),
            "tag_table": table, "records_by_tag_count": {str(k): ntag[k] for k in sorted(ntag)},
            "untagged_fetched": ntag.get(0, 0),
            "ids_not_fetched": len(union_ids - fetched),
            "tagging_eutils": dict(fp.STATS),
        }
        meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
        requests = meta["eutils"]["requests"] + fp.STATS["requests"]
        rec.finish(status="ran", cost_actual_usd=0.0, eutils_requests=requests,
                   eutils_cache_hits=meta["eutils"]["cache_hits"] + fp.STATS["cache_hits"],
                   eutils_failures=meta["eutils"]["failures"] + fp.STATS["failures"],
                   records=len(fetched), with_abstract=sum(corpus.values()),
                   union_esearch_count=plan["union_count"], ids_not_fetched=len(union_ids - fetched),
                   corpus_sha256=sha256_file(OUT / "corpus.jsonl"), tags_sha256=sha256_file(OUT / "tags.json"),
                   within_request_budget=requests <= REQUEST_BUDGET)
        print(json.dumps(meta["persistence"], indent=1))
        print(f"record: {rec.path}  requests={requests}")
    except BaseException as exc:
        rec.finish(status="error", cost_actual_usd=0.0, error=repr(exc)[:500])
        raise


if __name__ == "__main__":
    main()
