#!/usr/bin/env python3
"""Evaluate one committed corpus-query batch. Counts only.

    py -B pipeline/oracle/run.py --batch pipeline/oracle/queries/<batch-id>
    py -B pipeline/oracle/run.py --batch pipeline/oracle/queries/<batch-id> --dry-run

Loads batch.json and every Q-*.json in the directory (nothing else), validates
every spec (exit 1 if any is schema-invalid; --dry-run stops there without
reading data), orders `comparator.type == "query"` dependencies first,
evaluates, and writes one corpus-result/v1 JSON per query plus _batch.json to
data/processed/oracle/results/<batch-id>/ (gitignored). Prints a counts-only
table. COMMON RULES 9: a batch is committed before it is run.
"""

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from pipeline.oracle import engine, schema  # noqa: E402

RESULTS_ROOT = REPO_ROOT / "data" / "processed" / "oracle" / "results"


def dumps(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, indent=2) + "\n"


def load_batch(batch_dir):
    batch_dir = Path(batch_dir)
    errors = []
    batch = json.loads((batch_dir / "batch.json").read_text(encoding="utf-8"))
    errors += schema.validate_batch(batch, batch_dir.name)
    specs = {}
    for f in sorted(batch_dir.glob("Q-*.json")):
        raw = f.read_bytes()
        spec = json.loads(raw.decode("utf-8"))
        errs = schema.validate(spec)
        if isinstance(spec, dict) and spec.get("query_id") != f.stem:
            errs.append("query_id must equal the file name stem")
        errors += [f"{f.name}: {e}" for e in errs]
        specs[f.stem] = (spec, hashlib.sha256(raw).hexdigest())
    if not specs:
        errors.append("no Q-*.json in the batch directory")
    return batch, specs, errors


def order(specs):
    """Query ids with comparator-query dependencies first; otherwise by id."""
    done, out = set(), []

    def dep(qid):
        c = specs[qid][0].get("prediction", {}).get("comparator") or {}
        return c.get("query_id") if c.get("type") == "query" else None

    def visit(qid, stack):
        if qid in done:
            return
        d = dep(qid)
        if d in specs and d not in stack:
            visit(d, stack | {qid})
        done.add(qid)
        out.append(qid)

    for qid in sorted(specs):
        visit(qid, frozenset())
    return out


def batch_verdict(rule, results, labels=None):
    """SATISFIED / NOT_SATISFIED, or the batch's own verdict_labels for them."""
    if rule is None:
        return None
    verdict = "SATISFIED"
    for cond in rule["all"]:
        r = results.get(cond["query_id"])
        v = None if r is None else r["verdict"]
        if (v is None or ("verdict_in" in cond and v not in cond["verdict_in"])
                or ("verdict_not_in" in cond and v in cond["verdict_not_in"])):
            verdict = "NOT_SATISFIED"
            break
    return (labels or {}).get(verdict, verdict)


def head_sha():
    return subprocess.run(["git", "-C", str(REPO_ROOT), "rev-parse", "HEAD"],
                          capture_output=True, text=True, check=True).stdout.strip()


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch", required=True)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    batch_dir = Path(args.batch)
    batch, specs, errors = load_batch(batch_dir)
    if errors:
        for e in errors:
            print("schema error:", e)
        return 1
    print(f"{batch_dir.name}: {len(specs)} queries valid")
    if args.dry_run:
        return 0

    from pipeline.oracle.rows import data_meta, oracle_rows
    rows = oracle_rows()
    ctx_base = {"evaluated_at_commit": head_sha(), "data": data_meta(rows)}
    out_dir = RESULTS_ROOT / batch_dir.name
    out_dir.mkdir(parents=True, exist_ok=True)
    results = {}
    for qid in order(specs):
        spec, sha = specs[qid]
        ctx = dict(ctx_base, query_sha256=sha)
        results[qid] = engine.evaluate(spec, rows, results, ctx)
        (out_dir / f"{qid}.json").write_text(dumps(results[qid]), encoding="utf-8")
    summary = {"schema": "corpus-batch-result/v1", "batch": batch_dir.name,
               "batch_rule": batch.get("batch_rule"),
               "batch_verdict": batch_verdict(batch.get("batch_rule"), results,
                                              batch.get("verdict_labels")),
               "evaluated_at_commit": ctx_base["evaluated_at_commit"],
               "verdicts": {q: results[q]["verdict"] for q in sorted(results)}}
    (out_dir / "_batch.json").write_text(dumps(summary), encoding="utf-8")

    print(f"{'query_id':<24} {'verdict':<14} {'power_lane':<16} {'cohort_a':>8} {'n_a':>7}")
    for qid in sorted(results):
        r = results[qid]
        n_a = (r["statistic"] or {}).get("n_a")
        ca = (r["cohort_users"] or {}).get("a")
        print(f"{qid:<24} {r['verdict']:<14} {r['power_lane']:<16} "
              f"{'' if ca is None else ca:>8} {'' if n_a is None else n_a:>7}")
    print("batch verdict:", summary["batch_verdict"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
