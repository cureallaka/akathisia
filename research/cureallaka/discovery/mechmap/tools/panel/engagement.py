"""Engagement sources (HANDOFF-2026-10-04 P11, T6; B side).

    py -B discovery/mechmap/tools/panel/engagement.py drugs      # the drug list -> runs/P0/engagement/drugs.json
    py -B discovery/mechmap/tools/panel/engagement.py affinity   # ChEMBL Ki/Kd -> registry/affinity-v1.jsonl
    py -B discovery/mechmap/tools/panel/engagement.py build-pet  # PubMed PET/SPECT occupancy -> occupancy items

Drugs: every DRUG-kind seed fact (chembl:<id> as is; compound/<slug> takes external_ids.chembl from
graph/compounds/<slug>.md, else is resolved by name in ChEMBL and the resolution recorded), the new-drug
set (registry/newdrugs-v1.jsonl) and the cause-side controls (registry/controls-v1.json).
Affinity: activity.json?molecule_chembl_id=<id>&standard_type__in=Ki,Kd&target_organism=Homo sapiens&
pchembl_value__isnull=false, one line per drug x target (n, median pchembl, document ids).
PET: ("<name>" OR ...) AND occupancy[tiab] AND (PET[tiab] OR positron[tiab] OR SPECT[tiab]), checked with
tools/firewall.py check before it is sent; at most 8 by relevance, routed B only -> occupancy items
(text, work/items/occupancy.jsonl); retrieval record -> runs/P0/occupancy/retrieval.json. Counts only.
"""
import json
import os
import re
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pubmed as pm  # noqa: E402
import newdrugs as nd  # noqa: E402

DRUGS = os.path.join(pm.RUNS, "engagement", "drugs.json")
AFFINITY = os.path.join(pm.REG, "affinity-v1.jsonl")
GRAPH_COMPOUNDS = os.path.join(pm.ROOT, "graph", "compounds")


def graph_chembl(slug):
    p = os.path.join(GRAPH_COMPOUNDS, slug + ".md")
    if not os.path.exists(p):
        return None
    head = open(p, encoding="utf-8").read().split("\n---", 1)[0]
    m = re.search(r"^external_ids:\s*\{[^}]*chembl:\s*\"?(CHEMBL\d+)\"?", head, re.M)
    return m.group(1) if m else None


def resolve_by_name(label):
    """ChEMBL id for a drug name: exact pref_name, else exact synonym (parent form). None if not unique."""
    rows = pm.chembl_all("molecule", {"pref_name__iexact": label}, "molecules")
    ids = sorted({nd.parent_of(r) for r in rows})
    if len(ids) == 1:
        return ids[0], "pref_name"
    rows = pm.chembl_all("molecule", {"molecule_synonyms__molecule_synonym__iexact": label}, "molecules")
    ids = sorted({nd.parent_of(r) for r in rows})
    if len(ids) == 1:
        return ids[0], "synonym"
    return None, f"ambiguous_or_missing({len(ids)})"


def drugs():
    facts = [f for f in pm.read_jsonl(os.path.join(pm.REG, "c-facts-v1.jsonl")) if f["perturbation"]["kind"] == "DRUG"]
    out = {}
    for f in facts:
        pid, label = f["perturbation"]["id"], f["perturbation"]["label"]
        if pid.startswith("chembl:"):
            cid, how = pid.split(":", 1)[1], "fact_id"
        elif pid.startswith("compound/"):
            cid, how = graph_chembl(pid.split("/", 1)[1]), "graph_external_ids"
            if not cid:
                cid, how = resolve_by_name(label)
                how = "name:" + how
        else:
            cid, how = None, "unsupported_id"
        key = cid or pid
        d = out.setdefault(key, {"chembl": cid, "label": nd.display(label) if label.isupper() else label, "roles": [], "seed_ids": [], "resolved_by": how})
        d["roles"].append("SEED:" + f["role_full_run"])
        if pid not in d["seed_ids"]:
            d["seed_ids"].append(pid)
    nd_path = os.path.join(pm.REG, "newdrugs-v1.jsonl")
    for r in pm.read_jsonl(nd_path):
        d = out.setdefault(r["chembl"], {"chembl": r["chembl"], "label": r["label"], "roles": [], "seed_ids": [], "resolved_by": "universe"})
        d["roles"].append("NEW")
    ctl = json.load(open(os.path.join(pm.REG, "controls-v1.json"), encoding="utf-8"))
    for r in (ctl.get("cause_side") or {}).get("drugs") or []:
        d = out.setdefault(r["chembl"], {"chembl": r["chembl"], "label": r["label"], "roles": [], "seed_ids": [], "resolved_by": "universe"})
        d["roles"].append("CONTROL")
    universe = {x["chembl"]: x for x in json.load(open(nd.UNIVERSE, encoding="utf-8"))["drugs"]}
    rows = []
    for key in sorted(out):
        d = out[key]
        d["roles"] = sorted(set(d["roles"]))
        if d["chembl"] in universe:
            d["names"] = universe[d["chembl"]]["names"]
        elif d["chembl"]:
            d["names"] = nd.names_for(nd.molecule(d["chembl"]))
        else:
            d["names"] = []
        rows.append(d)
    pm.write_json(DRUGS, {"schema": "mechmap/p0-engagement-drugs/v1", "rule": "P11: seed DRUG facts + newdrugs-v1.jsonl + controls-v1.json cause_side", "drugs": rows})
    print(json.dumps({"drugs": len(rows), "unresolved": sum(1 for d in rows if not d["chembl"]), "by_resolution": {k: sum(1 for d in rows if d["resolved_by"] == k) for k in sorted({d["resolved_by"] for d in rows})},
                      "chembl_live": pm.STATS["live"]}))


def affinity():
    ds = json.load(open(DRUGS, encoding="utf-8"))["drugs"]
    status = pm.get_json(pm.chembl_url("status", {}))
    lines, per_drug = [], {}
    for d in ds:
        if not d["chembl"]:
            continue
        acts = pm.chembl_all("activity", {"molecule_chembl_id": d["chembl"], "standard_type__in": "Ki,Kd", "target_organism": "Homo sapiens", "pchembl_value__isnull": "false"}, "activities")
        by = {}
        for a in acts:
            try:
                v = float(a.get("pchembl_value"))
            except (TypeError, ValueError):
                continue
            t = by.setdefault(a["target_chembl_id"], {"v": [], "docs": set()})
            t["v"].append(v)
            if a.get("document_chembl_id"):
                t["docs"].add(a["document_chembl_id"])
        per_drug[d["chembl"]] = len(by)
        for tid in sorted(by, key=lambda x: int(x.replace("CHEMBL", ""))):
            t = by[tid]
            lines.append({"chembl": d["chembl"], "target_chembl_id": tid, "n": len(t["v"]), "median_pchembl": round(statistics.median(t["v"]), 3),
                          "document_chembl_ids": sorted(t["docs"], key=lambda x: int(x.replace("CHEMBL", "")))})
    pm.write_jsonl(AFFINITY, lines)
    print(json.dumps({"drugs_queried": len(per_drug), "drugs_with_targets": sum(1 for v in per_drug.values() if v), "lines": len(lines),
                      "chembl_release": status.get("chembl_db_version"), "chembl_live": pm.STATS["live"]}))


def build_pet():
    ds = json.load(open(DRUGS, encoding="utf-8"))["drugs"]
    queries, ranked = {}, {}
    for d in ds:
        if not d["chembl"] or not d["names"]:
            continue
        term = f"({pm.quoted(d['names'])}) AND occupancy[tiab] AND (PET[tiab] OR positron[tiab] OR SPECT[tiab])"
        if not pm.firewall_check_text(term, "pet-" + d["chembl"]):
            sys.exit(f"FIREWALL MATCH in the PET query for {d['chembl']}: task stops")
        queries[d["chembl"]] = term
    rec = {}
    for cid, term in queries.items():
        ids, n = pm.top_ids(term, 8, sort="relevance")
        ranked[cid] = ids
        rec[cid] = {"query_sha256": pm.sha256_text(term), "count": n, "top": []}
    sides = pm.firewall_route([p for ids in ranked.values() for p in ids]) if any(ranked.values()) else {}
    text = pm.efetch([p for p, s in sides.items() if s == "B"]) if sides else {}
    label = {d["chembl"]: d["label"] for d in ds}
    items = []
    for cid, ids in ranked.items():
        for k, p in enumerate(ids, 1):
            side = sides.get(p, "UNKNOWN")
            ok = side == "B" and p in text
            rec[cid]["top"].append({"rank": k, "pmid": p, "side": side, "item": ok})
            if ok:
                items.append({"item_id": pm.item_id("OC", cid, p), "task": "occupancy", "group": cid, "order": k, "pmid": p,
                              "title": text[p]["title"], "abstract": text[p]["abstract"], "slots": {"DRUG": label[cid]}})
    pm.write_jsonl(os.path.join(pm.ITEMS, "occupancy.jsonl"), items)
    pm.write_json(os.path.join(pm.RUNS, "occupancy", "retrieval.json"), {
        "schema": "mechmap/p0-occupancy-retrieval/v1", "drugs_file": "runs/P0/engagement/drugs.json", "drugs_sha256": pm.file_sha256(DRUGS),
        "rule": "P11.2: names AND occupancy[tiab] AND (PET|positron|SPECT)[tiab], firewall-checked; at most 8 by relevance; routed B only",
        "drugs": rec})
    sides_n = {}
    for s in sides.values():
        sides_n[s] = sides_n.get(s, 0) + 1
    print(json.dumps({"drugs_queried": len(queries), "drugs_with_hits": sum(1 for v in ranked.values() if v), "pmids": len(sides), "sides": sides_n,
                      "items": len(items), "eutils_live": pm.STATS["live"]}))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["drugs"]:
        drugs()
    elif a == ["affinity"]:
        affinity()
    elif a == ["build-pet"]:
        build_pet()
    else:
        sys.exit(__doc__)
