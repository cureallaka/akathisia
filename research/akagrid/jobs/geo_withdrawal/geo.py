"""GEO post-withdrawal search (T3; Lane O; $0). Registration: queries_v1.json.

    py -B jobs/geo_withdrawal/geo.py --fetch               # new runs/<stamp>_geo-withdrawal/ (record, datasets.json)
    py -B jobs/geo_withdrawal/geo.py --finalize runs/<dir> # merge review_v1.json, check every PRESENT quote

--fetch runs the registered db=gds queries and esummary on the union (every
request cached by URL hash, >= 2.5 s apart), applies the mechanical prescreen
(no withdrawal vocabulary -> ABSENT), and writes a review sheet for the rest to
the gitignored outputs/. --finalize takes the reviewer's verdicts from
review_v1.json, re-finds every PRESENT quote verbatim in the cached esummary
response (the check function; exit 1 on any miss), and writes datasets.json.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "jobs" / "lit_index"))
sys.path.insert(0, str(ROOT / "jobs" / "lbd_persistent"))
sys.path.insert(0, str(ROOT))
import fetch_pubmed as fp  # noqa: E402
from plan_corpus import EUTILS_SETTINGS  # noqa: E402

REG = HERE / "queries_v1.json"
REVIEW = HERE / "review_v1.json"
BATCH = 200


def build_queries(reg: dict) -> dict[str, str]:
    t, s, e = reg["terms"], reg["tissues"], reg["entry_filter"]
    q = {}
    for d in reg["drugs"]:
        q[f"D_{d}"] = f"{d} AND {t} AND {e}"
    for d in reg["drugs"]:
        q[f"T_{d}"] = f"{d} AND {t} AND {s} AND {e}"
    q["K_antipsychotic"] = f"(antipsychotic OR neuroleptic) AND {t} AND {e}"
    q["K_antidepressant"] = f'(antidepressant OR SSRI OR "serotonin reuptake") AND {t} AND {e}'
    q["K_benzodiazepine"] = f"benzodiazepine AND {t} AND {e}"
    assert len(q) == reg["n_queries"]
    return q


def esearch(term: str) -> tuple[int, list[str]]:
    d = json.loads(fp.eutils("esearch.fcgi", {"db": "gds", "term": term, "retmax": 10000, "retmode": "json"}))
    r = d["esearchresult"]
    return int(r["count"]), list(r.get("idlist") or [])


def esummary(uids: list[str]) -> dict[str, dict]:
    """uid -> esummary document, one cached POST per batch of 200 sorted uids."""
    out = {}
    for i in range(0, len(uids), BATCH):
        chunk = uids[i:i + BATCH]
        d = json.loads(fp.eutils("esummary.fcgi", {"db": "gds", "id": ",".join(chunk), "retmode": "json",
                                                   "version": "2.0"}, post=True))
        res = d.get("result") or {}
        for u in res.get("uids") or []:
            out[u] = res[u]
    return out


def sentences_matching(text: str, rx: re.Pattern) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.;])\s+", text) if rx.search(s)]


def quote_found(quote: str, doc: dict) -> bool:
    """The check function: the quote occurs verbatim in the cached title or summary."""
    return bool(quote) and (quote in (doc.get("title") or "") or quote in (doc.get("summary") or ""))


def fetch() -> None:
    reg = json.loads(REG.read_text(encoding="utf-8"))
    fp.CONFIG.update(EUTILS_SETTINGS)
    from lib.runrec import RunRecord, budget_gate
    budget_gate(0.0, "GEO search (keyless E-utilities)")
    rec = RunRecord("geo-withdrawal", platform="local", lane="O", cost_estimate_usd=0.0,
                    registration="jobs/geo_withdrawal/queries_v1.json", request_budget=reg["request_budget"],
                    eutils_settings={k: v for k, v in EUTILS_SETTINGS.items() if k != "cache"})
    rec.write()
    try:
        queries = build_queries(reg)
        counts, hits = {}, {}
        for qid, term in queries.items():
            n, ids = esearch(term)
            counts[qid] = {"count": n, "ids_returned": len(ids)}
            for u in ids:
                hits.setdefault(u, []).append(qid)
        uids = sorted(hits, key=int)
        docs = esummary(uids)
        rx = re.compile(reg["prescreen"]["regex"], re.IGNORECASE)
        rows, sheet = [], []
        for u in uids:
            d = docs.get(u, {})
            text = (d.get("title") or "") + " " + (d.get("summary") or "")
            pos = bool(rx.search(text))
            rows.append({"uid": u, "accession": d.get("accession"), "entrytype": d.get("entrytype"),
                         "taxon": d.get("taxon"), "n_samples": d.get("n_samples"), "pdat": d.get("pdat"),
                         "title": d.get("title"), "queries": hits[u], "prescreen_match": pos,
                         "verdict": "PENDING_REVIEW" if pos else "ABSENT",
                         "verdict_source": None if pos else "prescreen (mechanical)"})
            if pos:
                sheet.append({"uid": u, "accession": d.get("accession"), "title": d.get("title"),
                              "matching_sentences": sentences_matching(d.get("summary") or "", rx)})
        (rec.dir / "datasets.json").write_text(json.dumps({"registration": reg["id"], "query_counts": counts,
                                                           "series": rows}, indent=1, ensure_ascii=False) + "\n",
                                               encoding="utf-8", newline="\n")
        (rec.outputs / "review_sheet.json").write_text(json.dumps(sheet, indent=1, ensure_ascii=False), encoding="utf-8")
        rec.finish(status="fetched", cost_actual_usd=0.0, eutils_requests=fp.STATS["requests"],
                   eutils_cache_hits=fp.STATS["cache_hits"], eutils_failures=fp.STATS["failures"],
                   n_queries=len(queries), union_series=len(uids), esummary_docs=len(docs),
                   prescreen_positive=len(sheet), within_request_budget=fp.STATS["requests"] <= reg["request_budget"])
        print(json.dumps({"dir": str(rec.dir), "query_counts": counts, "union": len(uids),
                          "prescreen_positive": len(sheet), "eutils": fp.STATS}, indent=1))
    except BaseException as exc:
        rec.finish(status="error", cost_actual_usd=0.0, error=repr(exc)[:500])
        raise


def finalize(run_dir: Path) -> int:
    reg = json.loads(REG.read_text(encoding="utf-8"))
    fp.CONFIG.update(EUTILS_SETTINGS)
    ds_path = run_dir / "datasets.json"
    ds = json.loads(ds_path.read_text(encoding="utf-8"))
    review = json.loads(REVIEW.read_text(encoding="utf-8"))
    verdicts = review["verdicts"]
    docs = esummary(sorted((r["uid"] for r in ds["series"]), key=int))  # cached: zero requests
    missing, bad = [], []
    for r in ds["series"]:
        if r["verdict"] == "ABSENT" and r["verdict_source"] == "prescreen (mechanical)":
            continue
        v = verdicts.get(r["accession"])
        if v is None:
            missing.append(r["accession"])
            continue
        assert v["verdict"] in ("PRESENT", "UNCLEAR", "ABSENT"), v
        r.update(verdict=v["verdict"], verdict_source=review["reviewer"], reason=v.get("reason"))
        if v["verdict"] == "PRESENT":
            r["quote"] = v["quote"]
            r["quote_check"] = quote_found(v["quote"], docs.get(r["uid"], {}))
            if not r["quote_check"]:
                bad.append(r["accession"])
    tally = {}
    for r in ds["series"]:
        tally[r["verdict"]] = tally.get(r["verdict"], 0) + 1
    present = sorted(r["accession"] for r in ds["series"] if r["verdict"] == "PRESENT")
    ds["verdict_counts"] = dict(sorted(tally.items()))
    ds["present"] = present
    ds["decision"] = reg["decision"]["if_any_present"] if present else reg["decision"]["if_none"]
    ds_path.write_text(json.dumps(ds, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    rec_path = run_dir / "record.json"
    rec = json.loads(rec_path.read_text(encoding="utf-8"))
    rec.update(status="ran" if not (missing or bad) else "error", verdict_counts=ds["verdict_counts"],
               present=present, quote_check_failures=bad, unreviewed=missing,
               reviewer=review["reviewer"], finalize_eutils_requests=fp.STATS["requests"])
    rec_path.write_text(json.dumps(rec, indent=2), encoding="utf-8")
    print(json.dumps({"verdict_counts": ds["verdict_counts"], "present": present, "unreviewed": missing,
                      "quote_check_failures": bad, "finalize_requests": fp.STATS["requests"]}, indent=1))
    return 1 if (missing or bad) else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--fetch", action="store_true")
    g.add_argument("--finalize", metavar="RUN_DIR")
    args = ap.parse_args()
    if args.fetch:
        fetch()
        return 0
    return finalize(Path(args.finalize))


if __name__ == "__main__":
    sys.exit(main())
