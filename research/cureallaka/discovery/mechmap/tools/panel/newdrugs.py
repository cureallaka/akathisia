"""New-drug universe, first-trial dates and incidence-check items (HANDOFF-2026-10-04 P8-P9, T5 s2-s3; C side).

    py -B discovery/mechmap/tools/panel/newdrugs.py universe   # ChEMBL only -> registry/drug-universe-v1.json
    py -B discovery/mechmap/tools/panel/newdrugs.py build      # PubMed on the committed universe -> items + retrieval

universe (commit it alone before any PubMed search on it): ChEMBL molecules with an ATC level-5 code
under N05A, N06A or A04A, plus molecules with max_phase >= 3 that have a mechanism on one of nine human
single-protein targets (each target's ChEMBL id is recorded). Salts and other forms map to their parent.
Names: the pref_name, then the other ChEMBL synonyms (research codes included) in alphabetical order,
at most 6 in all.

build: first-trial date = the earliest sortpubdate of ("<name>" OR ...) AND (clinical trial[pt]); a drug
is new for cutoff c when that date is on or after c (NO_TRIAL_RECORD when nothing matches). Evidence,
for every dated drug: ("<name>" OR ...) AND akathisia AND placebo AND (randomized controlled trial[pt] OR
meta-analysis[pt] OR clinical trial[pt]); meta-analyses first, then the newest, at most 8 -> incidence-check
items (text, work/items/incidence.jsonl). Retrieval record (ids, dates, counts; no text) ->
runs/P0/newdrugs/retrieval.json. Prints counts only.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pubmed as pm  # noqa: E402

UNIVERSE = os.path.join(pm.REG, "drug-universe-v1.json")
ATC_LEVEL3 = ["N05A", "N06A", "A04A"]
# gene symbol -> human UniProt accession; resolved to the ChEMBL SINGLE PROTEIN target and checked
# against its GENE_SYMBOL synonym before use
TARGETS = {"DRD2": "P14416", "DRD3": "P35462", "HTR2A": "P28223", "HTR1A": "P08908", "SLC6A4": "P31645",
           "SLC6A2": "P23975", "CHRM1": "P11229", "CHRM4": "P08173", "TAAR1": "Q96RJ0"}


def phase(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def names_for(mol):
    """pref_name first, then the other synonyms (case-insensitively distinct) in alphabetical order; <= 6."""
    pref = (mol.get("pref_name") or "").strip()
    syns = []
    for s in mol.get("molecule_synonyms") or []:
        n = (s.get("molecule_synonym") or s.get("synonyms") or "").strip()
        if n:
            syns.append(n)
    seen, out = set(), []
    if pref:
        out.append(pref)
        seen.add(pref.lower())
    for n in sorted(set(syns), key=lambda x: (x.lower(), x)):
        if n.lower() not in seen:
            seen.add(n.lower())
            out.append(n)
    return out[:6]


def display(name):
    """A ChEMBL pref_name in capitals reads as lower case unless it holds a digit (research codes)."""
    return name.lower() if name.isupper() and not re.search(r"\d", name) else name


def molecule(cid):
    return pm.get_json(pm.chembl_url("molecule/" + cid, {}))


def parent_of(mol):
    h = mol.get("molecule_hierarchy") or {}
    return h.get("parent_chembl_id") or mol["molecule_chembl_id"]


def universe():
    status = pm.get_json(pm.chembl_url("status", {}))
    targets = {}
    for gene, acc in TARGETS.items():
        rows = pm.chembl_all("target", {"target_components__accession": acc, "target_type": "SINGLE PROTEIN", "organism": "Homo sapiens"}, "targets")
        ok = []
        for t in rows:
            syms = {s.get("component_synonym") for c in t.get("target_components") or [] for s in c.get("target_component_synonyms") or [] if s.get("syn_type") == "GENE_SYMBOL"}
            if gene in syms:
                ok.append(t["target_chembl_id"])
        if len(ok) != 1:
            sys.exit(f"target {gene} ({acc}) resolved to {ok}: stop")
        targets[gene] = ok[0]
    src = {}  # molecule id (any form) -> {"atc": set, "mech": set}

    def note(cid, key, val):
        d = src.setdefault(cid, {"atc": set(), "mech": set()})
        d[key].add(val)
    for l3 in ATC_LEVEL3:
        for a in pm.chembl_all("atc_class", {"level3": l3}, "atc"):
            code = a["level5"]
            for m in pm.chembl_all("molecule", {"atc_classifications": code}, "molecules"):
                note(m["molecule_chembl_id"], "atc", code)
    for gene, tid in targets.items():
        for mech in pm.chembl_all("mechanism", {"target_chembl_id": tid}, "mechanisms"):
            if mech.get("molecule_chembl_id"):
                note(mech["molecule_chembl_id"], "mech", gene)
    drugs = {}
    for cid in sorted(src):
        mol = molecule(cid)
        par = parent_of(mol)
        pmol = mol if par == cid else molecule(par)
        d = drugs.setdefault(par, {"chembl": par, "atc": set(), "mechanism_targets": set(), "forms": set(), "mol": pmol})
        d["atc"] |= src[cid]["atc"]
        d["mechanism_targets"] |= src[cid]["mech"]
        d["forms"].add(cid)
    out, dropped = [], {"mechanism_only_below_phase_3": 0, "no_names": 0}
    for par in sorted(drugs, key=lambda x: int(x.replace("CHEMBL", ""))):
        d = drugs[par]
        mol = d["mol"]
        mp = phase(mol.get("max_phase"))
        if not d["atc"] and (mp is None or mp < 3):
            dropped["mechanism_only_below_phase_3"] += 1
            continue
        names = names_for(mol)
        if not names:
            dropped["no_names"] += 1
            continue
        out.append({"chembl": par, "label": display(names[0]), "names": names, "max_phase": mp, "first_approval": mol.get("first_approval"),
                    "atc": sorted(d["atc"]), "mechanism_targets": sorted(d["mechanism_targets"]), "forms": sorted(d["forms"], key=lambda x: int(x.replace("CHEMBL", "")))})
    pm.write_json(UNIVERSE, {
        "schema": "mechmap/drug-universe/v1", "spec": "HANDOFF-2026-10-04 P8", "chembl_release": status.get("chembl_db_version"),
        "chembl_release_date": status.get("chembl_release_date"), "atc_level3": ATC_LEVEL3,
        "targets": {g: {"uniprot": TARGETS[g], "chembl": targets[g]} for g in sorted(targets)},
        "rule": "ATC level 5 under N05A/N06A/A04A, plus max_phase >= 3 with a mechanism on a listed target; forms mapped to the parent; names = pref_name then other synonyms alphabetically, at most 6",
        "dropped": dropped, "drugs": out})
    print(json.dumps({"drugs": len(out), "atc": sum(1 for x in out if x["atc"]), "mechanism_only": sum(1 for x in out if not x["atc"]),
                      "dropped": dropped, "targets": targets, "chembl_live": pm.STATS["live"], "release": status.get("chembl_db_version")}))


def cutoffs():
    c = json.load(open(os.path.join(pm.REG, "cutoffs-v1.json"), encoding="utf-8"))
    return sorted([c["primary"]] + c["sensitivity"])


def build():
    u = json.load(open(UNIVERSE, encoding="utf-8"))
    cuts = cutoffs()
    items, rec = [], {}
    for d in u["drugs"]:
        names = pm.quoted(d["names"])
        ids, c = pm.oldest_ids(f"({names}) AND (clinical trial[pt])", 20)
        dates = pm.esummary(ids) if ids else {}
        dated = sorted((v["sortpubdate"], int(p)) for p, v in dates.items() if v["sortpubdate"])
        first = dated[0][0] if dated else None
        r = {"label": d["label"], "first_trial": first or "NO_TRIAL_RECORD", "first_trial_pmid": str(dated[0][1]) if dated else None,
             "trial_records": c, "new_for": [x for x in cuts if first and first >= x]}
        if first:
            ev_term = f"({names}) AND akathisia AND placebo AND (randomized controlled trial[pt] OR meta-analysis[pt] OR clinical trial[pt])"
            n_ev = pm.count(ev_term)
            ev = pm.esearch(ev_term, retmax=min(n_ev, 9999))[1] if n_ev else []
            summ = pm.esummary(ev) if ev else {}
            meta = lambda p: any(t.lower() == "meta-analysis" for t in summ.get(p, {}).get("pubtype", []))
            day = lambda p: int((summ.get(p, {}).get("sortpubdate") or "0000-00-00").replace("-", ""))
            ordered = sorted(ev, key=lambda p: (0 if meta(p) else 1, -day(p), -int(p)))  # meta-analyses first, then the newest
            chosen = ordered[:8]
            text = pm.efetch(chosen) if chosen else {}
            r["evidence_records"] = n_ev
            r["selected"] = [{"order": k, "pmid": p, "meta_analysis_pt": meta(p), "sortpubdate": summ.get(p, {}).get("sortpubdate"), "item": p in text}
                             for k, p in enumerate(chosen, 1)]
            for k, p in enumerate(chosen, 1):
                if p in text:
                    items.append({"item_id": pm.item_id("IN", d["chembl"], p), "task": "incidence-check", "group": d["chembl"], "order": k, "pmid": p,
                                  "title": text[p]["title"], "abstract": text[p]["abstract"], "slots": {"DRUG": d["label"]}})
        rec[d["chembl"]] = r
    pm.write_jsonl(os.path.join(pm.ITEMS, "incidence.jsonl"), items)
    pm.write_json(os.path.join(pm.RUNS, "newdrugs", "retrieval.json"), {
        "schema": "mechmap/p0-newdrug-retrieval/v1", "universe_sha256": pm.file_sha256(UNIVERSE), "cutoffs": cuts,
        "rule": "P8: first trial = earliest sortpubdate of names AND clinical trial[pt]; evidence = names AND akathisia AND placebo AND (RCT|MA|CT)[pt], meta-analyses first then newest, at most 8",
        "drugs": rec})
    newc = {x: sum(1 for r in rec.values() if x in r["new_for"]) for x in cuts}
    print(json.dumps({"drugs": len(rec), "no_trial_record": sum(1 for r in rec.values() if r["first_trial"] == "NO_TRIAL_RECORD"),
                      "new_per_cutoff": newc, "drugs_with_evidence": sum(1 for r in rec.values() if r.get("selected")),
                      "items": len(items), "eutils_live": pm.STATS["live"]}))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["universe"]:
        universe()
    elif a == ["build"]:
        build()
    else:
        sys.exit(__doc__)
