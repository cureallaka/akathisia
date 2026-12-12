"""Rebuild runs/P3C/extractor-ledger.json from the extractor's raw call records (HANDOFF-2026-10-07b T3; a blocking-bug
fix, brief correction C4: the session that ran the extraction ended with the driver mid-write, leaving the ledger as
NUL bytes). No model call and no network.

Every raw record in work/raw/p3c-extract/<pmid>.json[.retry] that is not a transport error is one call the driver
priced (tools/panel/r3_extract.mjs ExtractorLedger.add): input, cached, cache-write and output tokens from its usage,
the amendment-1 price at seats-v1.json's arbiter rates (the extractor's prices: in, out, cache_read, cache_write),
OpenRouter's reported cost, and a void call when its served check failed. Numbers are rounded to 1e-6 as the driver
saves them; the key order is the driver's.

    py -B discovery/mechmap/tools/p3c_ledger_rebuild.py            # write the ledger
    py -B discovery/mechmap/tools/p3c_ledger_rebuild.py --check    # exit 1 unless the ledger equals the rebuild
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
RAW = os.path.join(MM, "work", "raw", "p3c-extract")
LEDGER = os.path.join(MM, "runs", "P3C", "extractor-ledger.json")
PRICED_AT = "registry/seats-v1.json openai/gpt-6.1-sol in/out with the amendment-1 cache prices"


def prices():
    with open(os.path.join(MM, "registry", "seats-v1.json"), encoding="utf-8") as f:
        p = json.load(f)["seats"]["arbiter"]["price_usd_per_mtok"]
    return p["in"], p["out"], p["cache_read"], p["cache_write"]


def price_call(usage, pr):
    pin, pout = usage.get("prompt_tokens") or 0, usage.get("completion_tokens") or 0
    det = usage.get("prompt_tokens_details") or {}
    cached, w = det.get("cached_tokens") or 0, det.get("cache_write_tokens") or 0
    p_in, p_out, p_cr, p_cw = pr
    return (max(0, pin - cached - w) * p_in + cached * p_cr + w * p_cw + pout * p_out) / 1e6


def rebuild(raw_dir=RAW, pr=None):
    pr = pr or prices()
    d = {"schema": "mechmap/p3c/extractor-ledger/v1", "priced_at": PRICED_AT, "calls": 0, "inputTokens": 0, "cachedTokens": 0,
         "cacheWriteTokens": 0, "outputTokens": 0, "costUsd": 0.0, "openrouter_cost_usd": 0.0, "void_calls": 0}
    for name in sorted(os.listdir(raw_dir)):
        with open(os.path.join(raw_dir, name), encoding="utf-8") as f:
            r = json.load(f)
        if r.get("error"):
            continue
        u = r.get("usage") or {}
        det = u.get("prompt_tokens_details") or {}
        d["calls"] += 1
        d["inputTokens"] += u.get("prompt_tokens") or 0
        d["outputTokens"] += u.get("completion_tokens") or 0
        d["cachedTokens"] += det.get("cached_tokens") or 0
        d["cacheWriteTokens"] += det.get("cache_write_tokens") or 0
        d["costUsd"] += price_call(u, pr)
        if isinstance(u.get("cost"), (int, float)):
            d["openrouter_cost_usd"] += u["cost"]
        if not (r.get("served_check") or {}).get("ok", False):
            d["void_calls"] += 1
    for k in ("costUsd", "openrouter_cost_usd"):
        d[k] = round(d[k], 6)
    return d


def main():
    doc = rebuild()
    if "--check" in sys.argv[1:]:
        with open(LEDGER, encoding="utf-8") as f:
            cur = json.load(f)
        same = {k: cur.get(k) for k in doc} == doc or all(
            (abs(cur.get(k, 0) - v) <= 1e-5 if isinstance(v, float) else cur.get(k) == v) for k, v in doc.items())
        print("extractor ledger --check: " + ("OK (equals the raw records)" if same else "DIFFERENT"), json.dumps(doc))
        sys.exit(0 if same else 1)
    with open(LEDGER, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(doc, indent=2) + "\n")
    print("rebuilt", json.dumps(doc))


if __name__ == "__main__":
    main()
