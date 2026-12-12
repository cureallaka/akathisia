"""Offline, deterministic preparation of final-encoding reviews; no model calls.

Text stays under gitignored mechmap/work/. A tracked manifest contains hashes,
IDs and counts only. Reads candidate literature stores, never patient data or
the scientific evaluation layer. Historical stores/verdicts are not modified.
"""
from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from final_claims import PROMPT, digest, display_hashes, read_display_hashes, make_item, text_hash  # noqa: E402
from projection import interpretation  # noqa: E402

ROOT = HERE.parents[2]
MM = HERE.parent


def jsonl(path):
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def contained(path, base):
    path = path.resolve()
    if not path.is_relative_to(base.resolve()):
        raise ValueError(f"path must stay under {base}")
    return path


def inputs(store, materializations=True):
    store = contained(Path(store), MM / "store")
    records = jsonl(store / "statements-b.jsonl")
    if not records:
        raise ValueError("candidate store has no statements")
    if len({r["stmt_id"] for r in records}) != len(records):
        raise ValueError("duplicate statement IDs in candidate store")
    entities = {}
    # The final candidate store wins; do not replace a missing canonical label
    # silently from an alias pool. Missing meanings become explicit work items.
    for path in (MM / "store/v3/entities.jsonl", store / "entities.jsonl"):
        entities.update({r["id"]: r for r in jsonl(path)})
    # Content-addressed quote/regimen lookup. Never copy an earlier endpoint or
    # context over the final record; only recover text matching its existing hash.
    quotes, regimens = {}, {}
    needed_q = {(r.get("evidence") or {}).get("quote_sha256") for r in records}
    needed_r = {((r.get("system_state") or {}).get("regimen") or {}).get("text_sha256")
                for r in records}
    cache_paths = set((MM / "work").glob("store-*/statements.jsonl"))
    # RSI builds retained newer source text separately from the original store
    # caches. These explicit literature-only locations contain no test facts.
    for version in ("rsi1", "rsi3", "rsi4"):
        cache_paths.update((MM / "work" / version / "build").glob("r3*/work/statements.jsonl"))
    for path in sorted(cache_paths):
        for row in jsonl(path):
            q = (row.get("evidence") or {}).get("quote")
            if isinstance(q, str) and text_hash(q) in needed_q:
                quotes[text_hash(q)] = q
            rg = (row.get("system_state") or {}).get("regimen")
            if rg:
                sha = text_hash(json.dumps(rg, sort_keys=True, ensure_ascii=False))
                if sha in needed_r:
                    regimens[sha] = rg
    texts = {}
    for row in records:
        ev = row.get("evidence") or {}
        rg = (row.get("system_state") or {}).get("regimen") or {}
        texts[row["stmt_id"]] = {"quote": ev.get("quote") or quotes.get(ev.get("quote_sha256")),
                                  "regimen": regimens.get(rg.get("text_sha256")),
                                  "interpretation": interpretation(row)}
    if materializations:
        records, entities, texts = apply_materializations(records, entities, texts, store)
    return records, entities, texts


def apply_materializations(records, entities, texts, store, *, root=None, private_text=True):
    root = root or ROOT
    path = root / "program/reviews/materializations-v1.json"
    if not path.exists():
        return records, entities, texts
    manifest = read_display_hashes(json.loads(path.read_text(encoding="utf-8")))
    if (root / manifest["base_store"]).resolve() != Path(store).resolve():
        return records, entities, texts
    if manifest.get("schema") != "final-claim-materializations/v1" or digest(records) != manifest["base_records_sha256"]:
        raise ValueError("materialization base store changed")
    for repair in manifest["label_repairs"]:
        eid = repair["id"]
        if digest(entities.get(eid)) != repair["expected_entity_sha256"]:
            raise ValueError("canonical entity changed before label materialization")
        entities[eid] = dict(entities[eid], label=repair["label"], definition_source=repair["definition_source"])
    local_texts = {r["stmt_id"]: r for r in jsonl(contained(root / manifest["text_cache"], root / "discovery/mechmap/work"))} if private_text else {}
    by_id = {r["stmt_id"]: r for r in records}
    for repair in manifest["source_repairs"]:
        rec = by_id[repair["stmt_id"]]
        if digest(rec) != repair["expected_record_sha256"] or rec["evidence"].get("pmid") != repair["pmid"]:
            raise ValueError("source repair changes an unregistered record")
        supplied = local_texts.get(rec["stmt_id"], {})
        quote = supplied.get("quote")
        if private_text and (not quote or text_hash(quote) != repair["quote_sha256"]):
            raise ValueError("materialized source text changed or is unavailable")
        previous = rec["evidence"]["quote_sha256"]
        if repair["quote_sha256"] != previous:
            rec["evidence"]["previous_quote_sha256"] = previous
            rec["evidence"]["materialization_reason"] = repair["reason"]
        rec["evidence"]["quote_sha256"] = repair["quote_sha256"]
        rec["evidence"]["source_response_sha256"] = repair["source_response_sha256"]
        if private_text:
            texts[rec["stmt_id"]]["quote"] = quote
            if "regimen" in supplied:
                texts[rec["stmt_id"]]["regimen"] = supplied["regimen"]
    return records, entities, texts


def prepare(store):
    records, entities, texts = inputs(store)
    items = [make_item(r, entities, **texts[r["stmt_id"]]) for r in records]
    items.sort(key=lambda x: x["stmt_id"])
    return items, manifest_for(items, records, entities, store)


def manifest_for(items, records, entities, store):
    rows = [{k: it[k] for k in ("stmt_id", "claim_sha256", "prompt_sha256", "item_sha256",
                                "blockers", "missing_labels")} for it in items]
    manifest = {"schema": "final-claim-review-preparation/v1",
                "digest_encoding": "sha256-hex-groups-of-8",
                "candidate_store": Path(store).resolve().relative_to(ROOT).as_posix(),
                "candidate_snapshot_sha256": digest(records), "entity_snapshot_sha256": digest(entities),
                "prompt_sha256": text_hash(PROMPT), "items_sha256": digest(rows),
                "counts": {"claims": len(items), "reviewable": sum(not x["blockers"] for x in items),
                           "blocked": sum(bool(x["blockers"]) for x in items),
                           "blockers": dict(sorted(collections.Counter(b for x in items for b in x["blockers"]).items()))},
                "claims": rows, "model_calls": 0}
    return manifest


def prepared_outputs(items, manifest):
    return {MM / "work/final-claims-v1/items.jsonl": "".join(json.dumps(x, ensure_ascii=False, sort_keys=True) + "\n" for x in items),
            MM / "runs/FINAL-CLAIMS-V1/preparation.json": json.dumps(display_hashes(manifest), ensure_ascii=False, sort_keys=True, indent=2) + "\n"}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--store", default=str(MM / "store/rsi8"))
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    items, manifest = prepare(args.store)
    outputs = prepared_outputs(items, manifest)
    for path, text in outputs.items():
        if args.check:
            if not path.is_file() or path.read_text(encoding="utf-8") != text:
                raise SystemExit("STALE: " + str(path.relative_to(ROOT)))
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8", newline="\n")
    print(json.dumps(manifest["counts"]))


if __name__ == "__main__":
    main()
