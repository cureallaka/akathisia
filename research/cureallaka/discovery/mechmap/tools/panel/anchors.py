"""Earliest-paper anchor items (HANDOFF-2026-10-04 P7, T5 s1; C side, not filtered).

    py -B discovery/mechmap/tools/panel/anchors.py build

For every C fact whose perturbation kind is DRUG or CHEMICAL: PubMed
  ("<name>"[tiab] OR ...) AND (akathisia[tiab] OR akathisia[mh])   with sort=pub_date (newest first),
paged from the end when over 500 hits (retstart = count - 500) to get the oldest 500; sorted by
sortpubdate ascending (ties by PMID); the first 10 become fact-check items in that order, with the P7a
FINDING text for the fact's role. The panel runs them with --stop-at-first-cleared. Items (text) ->
work/items/anchors.jsonl; retrieval record (ids, dates, counts; no text) -> runs/P0/anchors/retrieval.json.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pubmed as pm  # noqa: E402

FACTS = os.path.join(pm.REG, "c-facts-v1.jsonl")
FINDING = {  # P7a, <label> = the fact's perturbation label
    "SEED_CAUSE": "akathisia developed during or after exposure to {label}, and the paper attributes it to {label}",
    "SEED_TREAT": "{label} reduced akathisia",
    "CONTROL_TREAT_NULL": "{label} was tested as a treatment for akathisia and did not reduce it more than the comparison",
    "CAUSE_NULL_EVIDENCE": "{label} was given and akathisia did not increase",
}


def query(names):
    return "(" + " OR ".join('"' + n.replace('"', "") + '"[tiab]' for n in names) + ") AND (akathisia[tiab] OR akathisia[mh])"


def oldest500(term):
    c = pm.count(term)
    if c == 0:
        return [], 0
    start = c - 500 if c > 500 else 0
    _, ids = pm.esearch(term, sort="pub_date", retstart=start, retmax=500)
    return ids, c


def build():
    facts = [f for f in pm.read_jsonl(FACTS) if f["perturbation"]["kind"] in ("DRUG", "CHEMICAL")]
    items, retrieval = [], {}
    for f in sorted(facts, key=lambda x: x["fact_id"]):
        role = f["role_full_run"]
        if role not in FINDING:
            sys.exit(f"{f['fact_id']}: role {role} has no P7a FINDING text")
        names = f["comention_names"]
        if not names:
            retrieval[f["fact_id"]] = {"role": role, "names": 0, "count": 0, "first10": []}
            continue
        term = query(names)
        ids, c = oldest500(term)
        dates = pm.esummary(ids) if ids else {}
        order = sorted(ids, key=lambda p: (dates.get(p, {}).get("sortpubdate") or "9999-99-99", int(p)))
        first = order[:10]
        text = pm.efetch(first) if first else {}
        retrieval[f["fact_id"]] = {"role": role, "label": f["perturbation"]["label"], "names": len(names), "query": term, "count": c,
                                   "retrieved": len(ids), "first10": [{"order": k, "pmid": p, "sortpubdate": dates.get(p, {}).get("sortpubdate"),
                                                                       "item": p in text} for k, p in enumerate(first, 1)]}
        finding = FINDING[role].format(label=f["perturbation"]["label"])
        for k, p in enumerate(first, 1):
            if p not in text:
                continue
            items.append({"item_id": pm.item_id("AN", f["fact_id"], p), "task": "fact-check", "group": f["fact_id"], "order": k, "pmid": p,
                          "published": dates.get(p, {}).get("sortpubdate"), "title": text[p]["title"], "abstract": text[p]["abstract"],
                          "slots": {"FINDING": finding}})
    pm.write_jsonl(os.path.join(pm.ITEMS, "anchors.jsonl"), items)
    pm.write_json(os.path.join(pm.RUNS, "anchors", "retrieval.json"), {
        "schema": "mechmap/p0-anchor-retrieval/v1", "c_facts_sha256": pm.file_sha256(FACTS),
        "rule": "P7: tiab names AND akathisia; sort=pub_date paged from the end above 500; sortpubdate ascending (ties by PMID); first 10 judged in order with fact-check, stop at the first CLEARED",
        "facts": retrieval})
    print(json.dumps({"facts": len(facts), "facts_with_hits": sum(1 for r in retrieval.values() if r.get("count")),
                      "items": len(items), "no_abstract_items": sum(1 for i in items if not i["abstract"].strip()), "eutils_live": pm.STATS["live"]}))


if __name__ == "__main__":
    if sys.argv[1:] == ["build"]:
        build()
    else:
        sys.exit(__doc__)
