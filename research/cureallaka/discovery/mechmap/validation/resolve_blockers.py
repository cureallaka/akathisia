"""Final-review source repair v1; frozen stores are read-only.

Fetch only the registered public ontology, PubMed and model-price endpoints.
Network bodies and literature text stay in gitignored work/. No model calls.
The repair manifest records every source/label change before independent review.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from final_claims import canonical, digest, display_hashes, text_hash
from prepare import MM, ROOT, jsonl, inputs

WORK = MM / "work/final-review-v1"
OUT = ROOT / "program/reviews/materializations-v1.json"
PMIDS = ["10363818", "16353915", "18055458", "21248720", "25818655", "26831103",
         "27068462", "32216748", "40991929", "41120321"]
URLS = {
    "ontology": "https://www.ebi.ac.uk/ols4/api/ontologies/uberon/terms?iri=http%3A%2F%2Fpurl.obolibrary.org%2Fobo%2FUBERON_0000955",
    "pubmed": "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=" + ",".join(PMIDS) + "&retmode=xml&tool=akathisia-research-program",
    "anthropic": "https://openrouter.ai/api/v1/models/anthropic/claude-opus-5.5/endpoints",
    "google": "https://openrouter.ai/api/v1/models/google/gemini-4-argon/endpoints",
}


def cached(name, fetch=False):
    url = URLS[name]
    key = text_hash(url)
    path = WORK / "http" / (key + ".body")
    if not path.exists():
        if not fetch:
            raise ValueError(f"uncached public source: {name}; use --fetch once")
        path.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": "akathisia-research-program/1.0"})
        with urllib.request.urlopen(req, timeout=45) as response:
            body = response.read()
            meta = {"url": url, "response_sha256": hashlib.sha256(body).hexdigest(),
                    "server_date": response.headers.get("Date"), "bytes": len(body)}
        path.write_bytes(body)
        path.with_suffix(".meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
        time.sleep(1.1)  # at most one request/s; PubMed is one batched request
    body = path.read_bytes()
    meta = json.loads(path.with_suffix(".meta.json").read_text(encoding="utf-8"))
    if hashlib.sha256(body).hexdigest() != meta["response_sha256"] or meta["url"] != url:
        raise ValueError("public source cache changed")
    return body, meta


def abstracts(body):
    records = {}
    for article in ET.fromstring(body).findall(".//PubmedArticle"):
        pmid = article.findtext(".//MedlineCitation/PMID")
        parts = []
        for part in article.findall(".//Article/Abstract/AbstractText"):
            text = "".join(part.itertext()).strip()
            if text:
                parts.append((part.get("Label", "") + ": " if part.get("Label") else "") + text)
        records[pmid] = {"title": "".join(article.find(".//ArticleTitle").itertext()),
                         "abstract": "\n".join(parts)}
    return records


def build(fetch=False):
    sources = {}
    payloads = {}
    for name in URLS:
        payloads[name], sources[name] = cached(name, fetch)
    ontology = json.loads(payloads["ontology"])["_embedded"]["terms"]
    term = next(t for t in ontology if t["obo_id"] == "UBERON:0000955" and not t.get("is_obsolete"))
    if term["iri"] != "http://purl.obolibrary.org/obo/UBERON_0000955":
        raise ValueError("ontology returned a different term")
    published = abstracts(payloads["pubmed"])
    if not set(PMIDS).issubset(published):
        raise ValueError("PubMed did not return every requested paper")
    records, entities, existing_texts = inputs(MM / "store/rsi8", materializations=False)
    # Exact original regimen bodies, never a dose or timing inferred from prose.
    regimens = {}
    for path in sorted((MM / "work").glob("store-*/statements.jsonl")):
        for row in jsonl(path):
            rg = (row.get("system_state") or {}).get("regimen")
            if rg:
                sha = text_hash(json.dumps(rg, sort_keys=True, ensure_ascii=False))
                regimens[sha] = rg
    needed_regimens = {((r.get("system_state") or {}).get("regimen") or {}).get("text_sha256") for r in records}
    needed_quotes = {r["evidence"]["quote_sha256"] for r in records if not existing_texts[r["stmt_id"]].get("quote")}
    original_quotes = {}
    def inspect(value):
        if isinstance(value, (str, dict, list)):
            sha = text_hash(json.dumps(value, sort_keys=True, ensure_ascii=False))
            if sha in needed_regimens:
                regimens[sha] = value
        if isinstance(value, dict) and any(k in value for k in ("drug", "dose", "duration", "route")):
            # r3_store.py:regimen_of (read-only original): blanks become None,
            # all four keys retained. Accept ONLY the existing recorded hash.
            normalized = {k: str(value[k]).strip() if value.get(k) not in (None, "") and str(value[k]).strip() else None
                          for k in ("drug", "dose", "duration", "route")}
            sha = text_hash(json.dumps(normalized, sort_keys=True, ensure_ascii=False))
            if sha in needed_regimens:
                regimens[sha] = normalized
        if isinstance(value, str) and text_hash(value) in needed_quotes:
            original_quotes[text_hash(value)] = value
        elif isinstance(value, dict):
            for child in value.values():
                inspect(child)
        elif isinstance(value, list):
            for child in value:
                inspect(child)
    for path in sorted((MM / "work").glob("p3*/extract*/*.json")):
        inspect(json.loads(path.read_text(encoding="utf-8")))
    repairs, texts, unresolved = [], [], []
    for rec in records:
        evidence = rec.get("evidence") or {}
        if existing_texts[rec["stmt_id"]].get("quote"):
            continue
        pmid = evidence.get("pmid")
        source = published.get(pmid)
        if not source or not source["abstract"]:
            unresolved.append({"stmt_id": rec["stmt_id"], "reason": "PUBLISHED_ABSTRACT_UNAVAILABLE"})
            continue
        # Prefer exact original extraction text. If it cannot be recovered,
        # explicitly rebind to the entire published abstract before new judging.
        q = original_quotes.get(evidence["quote_sha256"], source["abstract"])
        repair = {"stmt_id": rec["stmt_id"], "expected_record_sha256": digest(rec),
                  "reason": "HASH_MATCHED_LOCAL_EXTRACTION_TEXT_RECOVERY" if text_hash(q) == evidence["quote_sha256"] else "SOURCE_TEXT_REBOUND_TO_REGISTERED_PMID_ABSTRACT",
                  "pmid": pmid, "quote_sha256": text_hash(q),
                  "source_response_sha256": sources["pubmed"]["response_sha256"]}
        rg = ((rec.get("system_state") or {}).get("regimen") or {}).get("text_sha256")
        text_row = {"stmt_id": rec["stmt_id"], "quote": q}
        if rg and rg in regimens:
            text_row["regimen"] = regimens[rg]
            repair["regimen_text_sha256"] = rg
            repair["regimen_recovery"] = "EXACT_EXISTING_HASH_AFTER_DOCUMENTED_R3_BLANK_TO_NULL_NORMALIZATION"
        repairs.append(repair)
        texts.append(text_row)
    label = {"id": term["obo_id"], "expected_entity_sha256": digest(entities[term["obo_id"]]),
             "label": term["label"], "definition_source": {"url": URLS["ontology"], "iri": term["iri"],
             "response_sha256": sources["ontology"]["response_sha256"]}}
    manifest = {"schema": "final-claim-materializations/v1", "base_store": "discovery/mechmap/store/rsi8",
                "base_records_sha256": digest(records), "label_repairs": [label], "source_repairs": repairs,
                "sources": sources, "unresolved": unresolved,
                "rule": "Materialization only. No semantic approval, phenotype inference or evidence-tier promotion.",
                "text_cache": "discovery/mechmap/work/final-review-v1/materialized-texts.jsonl"}
    return manifest, texts


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--fetch", action="store_true", help="at most four registered public GETs, cached")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    if args.check and args.fetch:
        ap.error("--check never fetches")
    manifest, texts = build(args.fetch)
    outputs = {OUT: json.dumps(display_hashes(manifest), ensure_ascii=False, sort_keys=True, indent=2) + "\n",
               WORK / "materialized-texts.jsonl": "".join(canonical(r) + "\n" for r in texts)}
    changed = []
    for path, text in outputs.items():
        if not path.is_file() or path.read_text(encoding="utf-8") != text:
            changed.append(path.relative_to(ROOT).as_posix())
            if not args.check:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8", newline="\n")
    print(json.dumps({"changed": changed, "label_definitions": len(manifest["label_repairs"]),
                      "source_bindings": len(manifest["source_repairs"]), "unresolved_sources": len(manifest["unresolved"]), "model_calls": 0}))
    return int(args.check and bool(changed))


if __name__ == "__main__":
    sys.exit(main())
