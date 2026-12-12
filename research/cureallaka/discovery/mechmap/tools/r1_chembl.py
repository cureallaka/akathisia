"""R1 ChEMBL for the 56 A-seed drugs (HANDOFF-2026-10-05 P7).

    py -B discovery/mechmap/tools/r1_chembl.py fetch     # mechanisms, targets, molecules, documents -> cache

Mechanisms: mechanism.json?molecule_chembl_id=<id>; action types map through mappings-v1.json
(INHIBITOR -> INHIBITS_TRANSPORT when the target's gene symbol starts with SLC, else INHIBITS).
BINDS: one statement per affinity-v1.jsonl line, evidence = the earliest-year document among its
document_chembl_ids that has a PubMed id. Quant: the affinity median pChEMBL for (drug, target), or
for a family target the median over its members' lines; none -> NO_QUANT.
Mechanism evidence: a PubMed mechanism_ref gives its PMID (the earliest by PubMed date when several);
regulatory refs only (DailyMed, FDA) -> db_record chembl_mechanism:<mec_id>, published = first
approval (YYYY-01-01), source_class REGISTRY, V3; any other refs only -> V4 (also mixed regulatory and
other refs without a PubMed ref: the v1.1 V3 exception needs regulatory refs only).
`candidates()` yields unresolved candidate dicts for tools/store.py; nothing here prints text.
"""
import json
import os
import statistics
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import net  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
CHEMBL = "https://www.ebi.ac.uk/chembl/api/data/"
AFFINITY = os.path.join(MM, "registry", "affinity-v1.jsonl")
REGULATORY = {"DailyMed", "FDA"}
QUANT_MEASURE = "median pChEMBL (Ki/Kd, human)"


def mechanism_url(mid):
    return CHEMBL + "mechanism.json?" + urllib.parse.urlencode({"molecule_chembl_id": mid, "limit": "1000"})


def a_seed_drugs(seeds):
    return sorted(r["id"].split(":", 1)[1] for r in seeds["rows"] if r["source"] == "A_SEED_DRUG" and r["id"])


def mechanisms(mid):
    j = net.get_json(mechanism_url(mid))
    return sorted(j.get("mechanisms", []), key=lambda m: m.get("mec_id") or 0)


def affinity_lines(drugs):
    ds = set(drugs)
    return [json.loads(l) for l in open(AFFINITY, encoding="utf-8") if l.strip() and json.loads(l)["chembl"] in ds]


def fetch(seeds, lk):
    drugs = a_seed_drugs(seeds)
    mechs = {d: mechanisms(d) for d in drugs}
    tids = {m["target_chembl_id"] for ms in mechs.values() for m in ms if m.get("target_chembl_id")}
    aff = affinity_lines(drugs)
    tids |= {a["target_chembl_id"] for a in aff}
    lk.prefetch_molecules(drugs)
    lk.prefetch_targets(sorted(tids))
    lk.prefetch_documents(sorted({d for a in aff for d in a.get("document_chembl_ids", [])}))
    return {"drugs": len(drugs), "mechanisms": sum(len(v) for v in mechs.values()), "targets": len(tids),
            "affinity_lines": len(aff), "action_types": sorted({m.get("action_type") or "" for ms in mechs.values() for m in ms})}


def action_types_seen(seeds):
    return sorted({m.get("action_type") or "" for d in a_seed_drugs(seeds) for m in mechanisms(d)})


def _base(route_tool_version, run_id):
    return {"route": "R1", "system": "NOT_STATED", "scope": "NOT_ASSESSED", "preparation": None, "claim_type": "FINDING",
            "extraction": {"route": "R1", "tool": "chembl_rest", "tool_version": route_tool_version, "run_id": run_id}}


def candidates(seeds, maps, lk, release, run_id):
    """Unresolved candidate dicts (see tools/store.py for the shape)."""
    drugs = a_seed_drugs(seeds)
    amap = {r["action_type"]: r["relation"] for r in maps["chembl_action_types"]}
    out = []
    for d in drugs:
        for m in mechanisms(d):
            c = _base(release, run_id)
            at = m.get("action_type") or ""
            rel = amap.get(at, "UNMAPPED")
            refs = m.get("mechanism_refs") or []
            types = {r.get("ref_type") for r in refs}
            pmids = sorted({str(r.get("ref_id")).strip() for r in refs if r.get("ref_type") == "PubMed" and str(r.get("ref_id") or "").strip().isdigit()}, key=int)
            c.update({
                "source": "CHEMBL_MECHANISM", "ref": f"chembl_mechanism:{m.get('mec_id')}",
                "subj": {"src": "chembl_molecule", "id": d},
                "obj": {"src": "chembl_target", "id": m.get("target_chembl_id")} if m.get("target_chembl_id") else None,
                "relation": None if rel == "UNMAPPED" else rel, "map_reason": "UNMAPPED" if rel == "UNMAPPED" else None,
                "action_type": at, "site": None, "quant_rule": "affinity",
                "drug": d, "target": m.get("target_chembl_id"),
                "pmid_candidates": pmids, "pmid": None, "db_record": f"chembl_mechanism:{m.get('mec_id')}",
                "quote_raw": None, "locus": "DATABASE",
            })
            if not c["obj"]:
                c["map_reason"] = c["map_reason"] or "NO_SUBJECT"
            if pmids:
                c["verification"], c["source_class"] = "V3", "CURATED_DATABASE"
            elif types and types <= REGULATORY:
                mol = lk.molecule(d) or {}
                fa = mol.get("first_approval")
                c["verification"], c["source_class"] = "V3", "REGISTRY"
                c["published"] = f"{int(fa):04d}-01-01" if fa else None
            else:
                c["verification"], c["source_class"] = "V4", "CURATED_DATABASE"
                c["published"] = None
            out.append(c)
    for a in affinity_lines(drugs):
        c = _base(release, run_id)
        docs = []
        for did in a.get("document_chembl_ids", []):
            doc = lk.document(did)
            if doc and doc.get("pubmed_id"):
                docs.append((doc.get("year") or 9999, int(doc["pubmed_id"]), did))
        docs.sort()
        c.update({
            "source": "CHEMBL_BINDS", "ref": f"chembl_affinity:{a['chembl']}|{a['target_chembl_id']}",
            "subj": {"src": "chembl_molecule", "id": a["chembl"]},
            "obj": {"src": "chembl_target", "id": a["target_chembl_id"]},
            "relation": "BINDS", "map_reason": None, "action_type": None, "site": None,
            "quant": {"measure": QUANT_MEASURE, "value": a["median_pchembl"], "unit": "-log10 M"} if a.get("median_pchembl") is not None else None,
            "drug": a["chembl"], "target": a["target_chembl_id"],
            "pmid_candidates": [str(docs[0][1])] if docs else [], "pmid": None, "quote_raw": None, "locus": "DATABASE",
        })
        if docs:
            c["verification"], c["source_class"], c["db_record"] = "V3", "CURATED_DATABASE", f"chembl_document:{docs[0][2]}"
        else:
            years = sorted((lk.document(x) or {}).get("year") or 9999 for x in a.get("document_chembl_ids", [])) or [9999]
            first = sorted(a.get("document_chembl_ids", []))[0] if a.get("document_chembl_ids") else None
            c["verification"], c["source_class"] = "V4", "CURATED_DATABASE"
            c["db_record"] = f"chembl_document:{first}" if first else c["ref"]
            c["published"] = f"{years[0]:04d}-01-01" if years[0] != 9999 else None
        out.append(c)
    return out


def quant_for(drug, tid, members, aff_by_pair, tgt_entity_of):
    """The affinity median pChEMBL for (drug, target id); else, for a family or complex target, the
    median over the drug's lines whose target resolves to one of its members; else None (NO_QUANT)."""
    a = aff_by_pair.get((drug, tid))
    if a and a.get("median_pchembl") is not None:
        return {"measure": QUANT_MEASURE, "value": a["median_pchembl"], "unit": "-log10 M"}
    if not members:
        return None
    ms = set(members)
    vals = [x["median_pchembl"] for (d, t), x in sorted(aff_by_pair.items())
            if d == drug and x.get("median_pchembl") is not None and tgt_entity_of.get(t) in ms]
    if not vals:
        return None
    return {"measure": QUANT_MEASURE, "value": statistics.median(vals), "unit": "-log10 M"}


def main():
    a = sys.argv[1:]
    if a[:1] == ["fetch"]:
        from resolve import Lookups
        with open(os.path.join(MM, "registry", "seeds-v1.json"), encoding="utf-8") as f:
            seeds = json.load(f)
        lk = Lookups()
        print(json.dumps(fetch(seeds, lk), sort_keys=True))
        print("requests", net.counts())
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
