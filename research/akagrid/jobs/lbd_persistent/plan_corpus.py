"""Count-only plan for the persistence corpus (T1 step 1): esearch counts, registered fallbacks.

Reads the pre-registered queries_v1.json, counts every sub-query on PubMed,
applies the registered fallbacks (F1: 2000-2026; F2: [tiab] -> [ti]) where a
cap is exceeded, counts the union, and writes plan.json (sub-query counts,
applied fallbacks, the final union string). No efetch. Every request goes
through jobs/lit_index/fetch_pubmed.eutils with the shared-IP settings and
the URL-hash cache, so a re-run costs zero requests.

    py -B jobs/lbd_persistent/plan_corpus.py            # writes out/lit/pubmed-2026-09-25-persistence/plan.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "jobs" / "lit_index"))
sys.path.insert(0, str(ROOT))
import fetch_pubmed as fp  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = ROOT / "out" / "lit" / "pubmed-2026-09-25-persistence"
EUTILS_SETTINGS = {"interval": 2.5, "tool": "akathisia-research-program",
                   "cache": str(ROOT / "out" / "cache" / "eutils")}


def f1(q: str) -> str:
    return f"({q}) AND (2000[dp] : 2026[dp])"


def f2(q: str) -> str:
    return q.replace("[tiab]", "[ti]")


def resolve(sq: dict, cap: int, steps: list[str] | None = None) -> dict:
    """Apply F1 then F2 (on top of F1) until the count fits the cap; record every count."""
    steps = list(steps or [])
    q = sq["query"]
    for s in steps:
        q = f1(q) if s == "F1" else f2(q)
    trail = [{"fallbacks": list(steps), "count": fp.esearch_count(q)}]
    for step, fn in (("F1", f1), ("F2", f2)):
        if trail[-1]["count"] <= cap or step in steps:
            continue
        q = fn(q)
        steps.append(step)
        trail.append({"fallbacks": list(steps), "count": fp.esearch_count(q)})
    over = trail[-1]["count"] > cap
    return {"id": sq["id"], "name": sq["name"], "registered_query": sq["query"], "query": q,
            "fallbacks": steps, "count": trail[-1]["count"], "counts_trail": trail,
            "excluded": over}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--queries", default=str(HERE / "queries_v1.json"))
    ap.add_argument("--out", default=str(OUT))
    args = ap.parse_args()
    fp.CONFIG.update(EUTILS_SETTINGS)

    reg = json.loads(Path(args.queries).read_text(encoding="utf-8"))
    cap, ucap = reg["sub_query_cap"], reg["union_cap"]
    subs = [resolve(sq, cap) for sq in reg["sub_queries"]]

    def union(rows):
        return " OR ".join(f"({r['query']})" for r in rows if not r["excluded"])

    u = union(subs)
    union_trail = [{"count": fp.esearch_count(u), "fallbacks": {r["id"]: r["fallbacks"] for r in subs}}]
    # Union over its cap: F1 then F2 on the largest remaining sub-query, one at a time.
    while union_trail[-1]["count"] > ucap:
        cand = [r for r in subs if not r["excluded"] and len(r["fallbacks"]) < 2]
        if not cand:
            break
        big = max(cand, key=lambda r: r["count"])
        nxt = "F1" if "F1" not in big["fallbacks"] else "F2"
        subs[subs.index(big)] = resolve(next(sq for sq in reg["sub_queries"] if sq["id"] == big["id"]),
                                        cap, big["fallbacks"] + [nxt])
        u = union(subs)
        union_trail.append({"count": fp.esearch_count(u), "fallbacks": {r["id"]: r["fallbacks"] for r in subs}})

    plan = {
        "registration": reg["id"], "sub_query_cap": cap, "union_cap": ucap,
        "sub_queries": subs, "union_query": u, "union_count": union_trail[-1]["count"],
        "union_trail": union_trail, "union_fits": union_trail[-1]["count"] <= ucap,
        "eutils": dict(fp.STATS),
    }
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "plan.json").write_text(json.dumps(plan, indent=2), encoding="utf-8")
    for r in subs:
        print(f"{r['id']:3} {r['count']:>7}  fallbacks={r['fallbacks'] or '-'}  excluded={r['excluded']}  trail={[t['count'] for t in r['counts_trail']]}")
    print(f"union {plan['union_count']} (cap {ucap}, fits={plan['union_fits']}); eutils {plan['eutils']}")


if __name__ == "__main__":
    main()
