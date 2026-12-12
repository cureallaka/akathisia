"""Derive the C-side fact set (seeds, held-out candidates, treatment-side negative controls) from
route R4 (SPEC.md §5.1, §6.1, §8 V-D), deterministically.

Input: G0 v2's staged edges and nodes (discovery/schema/g0/v2/staged/). Only perturbation facts are
taken: FINDING edges from a drug, chemical class, state change or modulator into an akathisia
phenotype, with a cause-like or treat-like relation. Mechanism claims (regions, proteins) are counted
and left out: on this map they are B-side questions, not facts to explain.

Dates come from PubMed (`sortpubdate`). A fact is HELD_OUT for a cutoff only if (a) none of its
R4 papers predates the cutoff and (b) PubMed has no record before the cutoff that mentions both the
perturbation and akathisia. The second test is deliberately conservative: a co-mention is not the
fact, but it means the fact may have been known, so the fact cannot count as a prediction.

    py -B discovery/mechmap/tools/derive_c.py          # fetch (cached), write registry/c-facts-v1.jsonl
    py -B discovery/mechmap/tools/derive_c.py --check  # offline: regenerate from cache, compare bytes
    ... --out registry/c-facts-v2.jsonl                # write elsewhere; the meta goes beside it

Optional inputs (both recorded, with hashes, in registry/c-facts-v1.meta.json):
    --tf <tf.jsonl>        G0 v3 triple-check states; only TF_CLEARED edges are kept (status FINAL_G0_V3)
    --anchors <jsonl>      earliest-paper anchors (R4(c)); a CLEARED anchor adds its PMID and date to its
                           fact, so a fact known before a cutoff becomes IN_SLICE there

Network: eutils.ncbi.nlm.nih.gov only, >= 0.4 s between requests, every response cached under
discovery/mechmap/work/cache/ (gitignored). Output carries ids, labels, PMIDs, dates and counts; no
abstract text.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))  # cureallaka
STAGED = os.path.join(ROOT, "discovery", "schema", "g0", "v2", "staged")
REG = os.path.normpath(os.path.join(HERE, "..", "registry"))
CACHE = os.path.normpath(os.path.join(HERE, "..", "work", "cache"))
OUT = os.path.join(REG, "c-facts-v1.jsonl")
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
TOOL = "akathisia-research-program"

CAUSE = {"INDUCES", "CAUSES", "PREDISPOSES_TO", "CONTRIBUTES_TO"}
TREAT = {"TREATS", "PREVENTS"}
AKATHISIA_ENDPOINTS = {"phenotype/akathisia", "phenotype/motor-restlessness", "phenotype/subjective-restlessness"}


def load_jsonl(p):
    with open(p, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def cached_get(url, offline):
    key = hashlib.sha256(url.encode("utf-8")).hexdigest()
    path = os.path.join(CACHE, key + ".json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    if offline:
        sys.exit(f"cache miss in --check mode (run once without --check): {url[:120]}")
    os.makedirs(CACHE, exist_ok=True)
    time.sleep(0.4)
    with urllib.request.urlopen(url, timeout=60) as r:
        data = json.loads(r.read().decode("utf-8"))
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f)
    return data


def pub_dates(pmids, offline):
    out = {}
    ids = sorted(set(pmids), key=int)
    for i in range(0, len(ids), 150):
        chunk = ids[i:i + 150]
        url = EUTILS + "esummary.fcgi?" + urllib.parse.urlencode({"db": "pubmed", "retmode": "json", "tool": TOOL, "id": ",".join(chunk)})
        res = cached_get(url, offline)["result"]
        for u in res.get("uids", []):
            spd = res[u].get("sortpubdate", "")[:10].replace("/", "-")
            out[u] = spd or None
    return out


def clean_name(s):
    s = re.sub(r"\s*\((?:synonym|chembl synonym)[^)]*\)", "", s, flags=re.I)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def names_for(node):
    names = [node.get("label") or ""] + list(node.get("names_seen") or [])
    out = []
    for n in names:
        n = clean_name(n)
        if len(n) >= 4 and n.lower() not in {x.lower() for x in out} and '"' not in n:
            out.append(n)
    return out[:6]


def prior_comention(names, cutoff, offline):
    if not names:
        return None
    end = (cutoff[:4] + "/" + cutoff[5:7] + "/" + cutoff[8:10])
    # the day before the cutoff: PubMed [dp] ranges are inclusive, so end at cutoff minus one day
    y, m, d = (int(x) for x in cutoff.split("-"))
    import datetime as dt
    prev = dt.date(y, m, d) - dt.timedelta(days=1)
    end = prev.strftime("%Y/%m/%d")
    term = "(" + " OR ".join(f'"{n}"[tiab]' for n in names) + ") AND (akathisia[tiab] OR akathisia[mh]) AND (\"1800/01/01\"[dp] : \"" + end + "\"[dp])"
    url = EUTILS + "esearch.fcgi?" + urllib.parse.urlencode({"db": "pubmed", "retmode": "json", "retmax": "0", "tool": TOOL, "term": term})
    return int(cached_get(url, offline)["esearchresult"]["count"])


MODULATOR_IDS = {"CHEBI:18248", "local:iron-deficiency", "GO:0006879", "readout/serum-ferritin"}  # iron (gate G8)


def perturbation_kind(node_id, node):
    if node_id in MODULATOR_IDS:
        return "MODULATOR"
    if node_id.startswith("chembl:") or node_id.startswith("compound/"):
        return "DRUG"
    if node_id.startswith("CHEBI:"):
        return "CHEMICAL"
    if node_id.startswith("local:") and any(w in node_id for w in ("dose", "discontinuation", "blockade")):
        return "STATE_CHANGE"
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--tf", help="G0 v3 staged/tf.jsonl")
    ap.add_argument("--anchors", help="registry/c-anchors-v1.jsonl")
    ap.add_argument("--out", help="output .jsonl (default registry/c-facts-v1.jsonl); the meta is <stem>.meta.json beside it")
    a = ap.parse_args()
    out = os.path.abspath(a.out) if a.out else OUT
    if not out.endswith(".jsonl"):
        sys.exit("--out must end in .jsonl")
    tf_states = None
    if a.tf:
        tf_states = {r["edge_id"]: r.get("tf_state") for r in load_jsonl(a.tf)}
    anchors = {}
    if a.anchors:
        for r in load_jsonl(a.anchors):
            if r.get("panel_state") == "CLEARED":
                anchors.setdefault(r["fact_id"], []).append(r)
    cutoffs_cfg = json.load(open(os.path.join(REG, "cutoffs-v1.json"), encoding="utf-8"))
    cutoffs = sorted([cutoffs_cfg["primary"]] + cutoffs_cfg["sensitivity"])
    nodes = {n["id"]: n for n in load_jsonl(os.path.join(STAGED, "nodes.jsonl"))}
    edges = load_jsonl(os.path.join(STAGED, "edges.jsonl"))

    facts, skipped = {}, {"not_finding": 0, "not_perturbation_relation": 0, "not_akathisia_endpoint": 0, "mechanism_claim": 0}
    for e in edges:
        if e.get("claim_type") != "FINDING":
            skipped["not_finding"] += 1
            continue
        if tf_states is not None and tf_states.get(e["edge_id"]) != "TF_CLEARED":
            skipped["not_tf_cleared"] = skipped.get("not_tf_cleared", 0) + 1
            continue
        rel = e["relation"]
        if rel not in CAUSE | TREAT:
            skipped["not_perturbation_relation"] += 1
            continue
        if e["to_id"] not in AKATHISIA_ENDPOINTS:
            skipped["not_akathisia_endpoint"] += 1
            continue
        node = nodes.get(e["from_id"], {})
        pk = perturbation_kind(e["from_id"], node)
        if pk is None:
            skipped["mechanism_claim"] += 1
            continue
        effect = "CAUSE" if rel in CAUSE else "TREAT"
        pol = "POS" if e["polarity"] in ("SUPPORTS", "MIXED") else "NEG"
        key = (e["from_id"], effect, pol)
        f = facts.setdefault(key, {"perturbation": {"id": e["from_id"], "label": clean_name(node.get("label") or (node.get("names_seen") or [e["from_id"]])[0]), "kind": pk},
                                    "effect": effect, "polarity": pol, "relations": set(), "endpoints": set(), "edge_ids": set(), "pmids": set(), "forms": set()})
        f["relations"].add(rel)
        f["endpoints"].add(e["to_id"])
        f["edge_ids"].add(e["edge_id"])
        f["pmids"].add(str(e["pmid"]))
        f["forms"].add((e.get("labels") or {}).get("clinical_form") or "NOT_LABELLED")

    dates = pub_dates([p for f in facts.values() for p in f["pmids"]], a.check)
    lines = []
    for key in sorted(facts):
        f = facts[key]
        fid = "CF-" + hashlib.sha256(("|".join(key)).encode("utf-8")).hexdigest()[:10]
        r4 = {p: dates.get(p) for p in sorted(f["pmids"], key=int)}
        anchor_pmids = []
        for an in anchors.get(fid, []):
            r4[str(an["pmid"])] = an["published"]
            anchor_pmids.append(str(an["pmid"]))
        r4 = dict(sorted(r4.items(), key=lambda kv: int(kv[0])))
        dated = sorted(d for d in r4.values() if d)
        first = dated[0] if dated else None
        node = nodes.get(f["perturbation"]["id"], {})
        names = names_for(node) if f["perturbation"]["kind"] in ("DRUG", "CHEMICAL") else []
        per_cut = {}
        for c in cutoffs:
            if first and first < c:
                per_cut[c] = {"role": "IN_SLICE"}
            else:
                n = prior_comention(names, c, a.check) if names else None
                if n:
                    per_cut[c] = {"role": "EXCLUDED_PRIOR_MENTION", "prior_records": n}
                elif first is None:
                    per_cut[c] = {"role": "UNDATED"}
                else:
                    per_cut[c] = {"role": "HELD_OUT", "prior_records": n}
        role_full = {("CAUSE", "POS"): "SEED_CAUSE", ("TREAT", "POS"): "SEED_TREAT", ("TREAT", "NEG"): "CONTROL_TREAT_NULL", ("CAUSE", "NEG"): "CAUSE_NULL_EVIDENCE"}[(f["effect"], f["polarity"])]
        if f["perturbation"]["kind"] == "MODULATOR":
            role_full = "MODULATOR_" + f["polarity"]
        if f["perturbation"]["kind"] == "STATE_CHANGE":
            role_full = "STATE_" + f["effect"] + "_" + f["polarity"]
        rec = {
            "fact_id": fid,
            "anchor_pmids": sorted(anchor_pmids, key=int),
            "perturbation": f["perturbation"],
            "effect": f["effect"],
            "polarity": f["polarity"],
            "relations": sorted(f["relations"]),
            "endpoints": sorted(f["endpoints"]),
            "forms": sorted(f["forms"]),
            "edge_ids": sorted(f["edge_ids"]),
            "r4_pmid_dates": r4,
            "r4_first_published": first,
            "comention_names": names,
            "role_full_run": role_full,
            "time_slices": per_cut,
            "status": "FINAL_G0_V3" if tf_states is not None else "PENDING_G0_V3",
        }
        lines.append(json.dumps(rec, ensure_ascii=False, sort_keys=True))
    text = "\n".join(lines) + "\n"

    def fsha(path):  # LF-normalised, so a CRLF checkout hashes the same
        return hashlib.sha256(open(path, "rb").read().replace(b"\r\n", b"\n")).hexdigest() if path else None

    rel = lambda p: os.path.relpath(p, ROOT).replace(os.sep, "/") if p else None
    meta = json.dumps({
        "schema": "mechmap/c-facts-meta/v1",
        "output": os.path.relpath(out, os.path.dirname(REG)).replace(os.sep, "/"),
        "output_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
        "inputs": {
            "staged_edges_sha256": fsha(os.path.join(STAGED, "edges.jsonl")),
            "staged_nodes_sha256": fsha(os.path.join(STAGED, "nodes.jsonl")),
            "cutoffs_sha256": fsha(os.path.join(REG, "cutoffs-v1.json")),
            "tf": rel(a.tf), "tf_sha256": fsha(a.tf),
            "anchors": rel(a.anchors), "anchors_sha256": fsha(a.anchors),
        },
        "skipped_edges": dict(sorted(skipped.items())),
        "facts": len(lines),
    }, indent=2, sort_keys=True) + "\n"
    META = out[:-len(".jsonl")] + ".meta.json"
    if a.check:
        old = open(out, encoding="utf-8").read() if os.path.exists(out) else ""
        old_meta = open(META, encoding="utf-8").read() if os.path.exists(META) else ""
        ok = old == text and old_meta == meta
        print("check OK" if ok else f"check FAILED: {rel(out)} or its meta differs from a fresh build with these inputs")
        sys.exit(0 if ok else 1)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    with open(META, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(meta)
    recs = [json.loads(l) for l in lines]
    from collections import Counter
    print(f"facts: {len(recs)}  skipped edges: {skipped}")
    print("full-run roles:", dict(sorted(Counter(r['role_full_run'] for r in recs).items())))
    for c in cutoffs:
        print(f"cutoff {c}:", dict(sorted(Counter(r['time_slices'][c]['role'] for r in recs).items())))
    print("sha256", hashlib.sha256(text.encode("utf-8")).hexdigest())


if __name__ == "__main__":
    main()
