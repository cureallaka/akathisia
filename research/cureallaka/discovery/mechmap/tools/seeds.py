"""Seeds for P2 round 0 (HANDOFF-2026-10-05 P5) -> registry/seeds-v1.json, committed alone before any
R1 or R2 fetch (T2).

    py -B discovery/mechmap/tools/seeds.py [--offline] [--out <path>]

Sources: SPEC_6_2 (the hand list, through the P5 table), ENGAGED_TARGET (ChEMBL targets at median
pChEMBL >= 7.0 in registry/affinity-v1.jsonl for a drug with a SEED or CONTROL role in
runs/P0/engagement/drugs.json, resolved by P6), A_SEED_DRUG (the 56 drugs; R1 ChEMBL only, never an R2
agent), CIRCUIT (SPEC §6.2 regions through OLS4, context only, never queried).
UniProt rows need a human, reviewed entry whose primary gene is exactly that symbol; FamPlex rows need
the name in entities.csv at the pinned commit. A failed check quarantines the row; nothing is
substituted. Brief correction C4: a `<SYMBOL>@HGNC` query is sent as `<HGNC number>@HGNC`.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import net  # noqa: E402
from famplex import COMMIT, FamPlex  # noqa: E402
from resolve import Lookups, Quarantine, Resolver  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(MM, "registry", "seeds-v1.json")
DRUGS = os.path.join(MM, "runs", "P0", "engagement", "drugs.json")
AFFINITY = os.path.join(MM, "registry", "affinity-v1.jsonl")
ENGAGED_MIN = 7.0
FAMILY_GENE_MAX = 8

# (SPEC §6.2 name, [seed specs]) in the P5 table's order.
# gene: (kind "gene", symbol, opts); fam: ("fam", FPLX name, opts); cx: ("cx", [symbols])
HAND = [
    ("D2 (both isoforms)", [("gene", "DRD2", {"isoforms": True})]),
    ("A2A", [("gene", "ADORA2A", {})]),
    ("A2A-D2 assembly", [("cx", ["DRD2", "ADORA2A"], {})]),
    ("Galpha-olf", [("gene", "GNAL", {})]),
    ("Galpha-i/o", [("fam", "G_i_alpha", {"genes": True})]),
    ("AC5", [("gene", "ADCY5", {})]),
    ("PDE10A", [("gene", "PDE10A", {})]),
    ("PKA", [("fam", "PKA", {"genes": True})]),
    ("DARPP-32 states", [("gene", "PPP1R1B", {"states": ["T34", "T75"]})]),
    ("PP1", [("fam", "PPP1C", {"fplx_queries": ["PPP1C", "PPP1"], "gene_queries": ["PPP1CA", "PPP1CB", "PPP1CC"]})]),
    ("5-HT2A", [("gene", "HTR2A", {})]),
    ("5-HT2C", [("gene", "HTR2C", {})]),
    ("SERT", [("gene", "SLC6A4", {})]),
    ("beta-adrenergic receptors", [("fam", "ADRB", {"genes": True})]),
    ("alpha2-adrenergic receptors", [("fam", "ADRA2", {"genes": True})]),
    ("H1", [("gene", "HRH1", {})]),
    ("M1", [("gene", "CHRM1", {})]),
    ("M4", [("gene", "CHRM4", {})]),
    ("D3", [("gene", "DRD3", {})]),
    ("GluN2B", [("gene", "GRIN2B", {})]),
    ("mGluR5", [("gene", "GRM5", {})]),
    ("CaMKII", [("fam", "CAMK2_complex", {"fplx_queries": ["CAMK2_complex", "CAMK2_family"], "genes": True})]),
    ("DeltaFosB", [("gene", "FOSB", {"isoform_named": ["deltafosb", "delta-fosb", "Δfosb", "delta fosb"]})]),
    ("VMAT2", [("gene", "SLC18A2", {})]),
    ("transferrin receptor", [("gene", "TFRC", {})]),
    ("hepcidin", [("gene", "HAMP", {})]),
    ("ferritin", [("gene", "FTH1", {}), ("gene", "FTL", {}), ("ferritin_cx", ["FTH1", "FTL"], {})]),
]
# SPEC §6.2 circuit seeds as written; the slash and the cortex list are split into single names.
CIRCUIT = ["dorsal striatum", "NAc core", "NAc shell", "GPe", "STN", "GPi", "SNr", "thalamus", "VTA", "SNc",
           "lateral habenula", "locus coeruleus", "dorsal raphe", "motor cortex", "premotor cortex", "cingulate cortex"]


def hgnc_query(lk, symbol):
    hits = lk.human_by_gene(symbol)
    if len(hits) != 1 or not hits[0]["hgnc"]:
        return None
    return f"{hits[0]['hgnc'][0]}@HGNC"


def row(seed_id, name, kind, eid, source, r2=(), signor=(), check="OK", **extra):
    r = {"seed_id": seed_id, "name": name, "kind": kind, "id": eid, "source": source,
         "r2_queries": list(r2), "signor_queries": list(signor), "check": check}
    r.update(extra)
    return r


def gene_row(res, lk, seed_id, spec_name, symbol, opts):
    hits = lk.human_by_gene(symbol)
    if len(hits) != 1:
        return [row(seed_id, f"{spec_name}: {symbol}", "PROTEIN", None, "SPEC_6_2",
                    check="QUARANTINED:" + ("AMBIGUOUS" if hits else "UNRESOLVED"))]
    e = hits[0]
    q = hgnc_query(lk, symbol)
    extra = {"symbol": symbol, "hgnc_query_symbol_form": f"{symbol}@HGNC"}
    if opts.get("isoforms"):
        extra["isoforms"] = [{"ids": i["ids"], "name": i["name"], "synonyms": i.get("synonyms") or []} for i in e["isoforms"]]
    if opts.get("isoform_named"):
        named = [{"ids": i["ids"], "name": i["name"], "synonyms": i.get("synonyms") or []} for i in e["isoforms"]
                 if any(k in (" ".join([i["name"] or ""] + (i.get("synonyms") or []))).lower() for k in opts["isoform_named"])]
        extra["isoforms"] = named
        extra["isoform_note"] = "named DeltaFosB isoform recorded" if named else "UniProt names no DeltaFosB isoform"
    rows = [row(seed_id, f"{spec_name}: {symbol}", "PROTEIN", "uniprot:" + e["acc"], "SPEC_6_2",
                [q] if q else [], [e["acc"]], "OK" if q else "QUARANTINED:UNRESOLVED", **extra)]
    for st in opts.get("states", []):
        rows.append(row(f"{seed_id}@{st}", f"{spec_name}: {symbol} phosphorylated at {st}", "PROTEIN_STATE",
                        f"uniprot:{e['acc']}@{st}:p", "SPEC_6_2", check="OK", symbol=symbol))
    return rows


def fam_row(fp, lk, seed_id, spec_name, name, opts):
    if not fp.has(name):
        return [row(seed_id, f"{spec_name}: {name}", "FAMILY", None, "SPEC_6_2", check="QUARANTINED:UNRESOLVED")]
    genes = fp.closure(name)
    lk.prefetch_genes(genes + opts.get("gene_queries", []))
    fq = [f"{n}@FPLX" for n in opts.get("fplx_queries", [name])]
    bad = [n for n in opts.get("fplx_queries", [name]) if not fp.has(n)]
    gq_syms = opts.get("gene_queries") or (genes if opts.get("genes") else [])
    gq = [hgnc_query(lk, s) for s in gq_syms]
    missing = [s for s, q in zip(gq_syms, gq) if q is None]
    members = []
    for s in genes:
        h = lk.human_by_gene(s)
        if len(h) == 1:
            members.append("uniprot:" + h[0]["acc"])
    check = "OK"
    if bad:
        check = "QUARANTINED:UNRESOLVED"
    elif missing or not members:
        check = "QUARANTINED:" + ("NO_FAMILY_MEMBERS" if not members else "UNRESOLVED")
    sig = fp.fplx_to_signor(name)
    return [row(seed_id, f"{spec_name}: {name}", "FAMILY", f"fam:FPLX:{name}", "SPEC_6_2",
                fq + [q for q in gq if q], sig, check, members=sorted(set(members)), member_genes=genes,
                unresolved_gene_queries=missing)]


def main():
    args = sys.argv[1:]
    if "--offline" in args:
        net.set_offline(True)
    out = args[args.index("--out") + 1] if "--out" in args else OUT
    fp = FamPlex()
    lk = Lookups()
    res = Resolver(lk, fp)
    rows = []
    # hand list: prefetch every symbol once (batched live UniProt checks)
    syms = []
    for _, specs in HAND:
        for kind, val, opts in specs:
            if kind == "gene":
                syms.append(val)
            elif kind in ("cx", "ferritin_cx"):
                syms.extend(val)
            elif kind == "fam":
                syms.extend(fp.closure(val) + opts.get("gene_queries", []))
    lk.prefetch_genes(syms)
    for i, (spec_name, specs) in enumerate(HAND, 1):
        for j, (kind, val, opts) in enumerate(specs, 1):
            sid = f"H{i:02d}" + (f".{j}" if len(specs) > 1 else "")
            if kind == "gene":
                rows.extend(gene_row(res, lk, sid, spec_name, val, opts))
            elif kind == "fam":
                rows.extend(fam_row(fp, lk, sid, spec_name, val, opts))
            elif kind == "cx":
                accs = [lk.human_by_gene(s) for s in val]
                ok = all(len(a) == 1 for a in accs)
                eid = "cx:" + "+".join(sorted("uniprot:" + a[0]["acc"] for a in accs)) if ok else None
                rows.append(row(sid, f"{spec_name}: {'+'.join(val)}", "COMPLEX", eid, "SPEC_6_2",
                                check="OK" if ok else "QUARANTINED:UNRESOLVED",
                                members=sorted("uniprot:" + a[0]["acc"] for a in accs) if ok else []))
            elif kind == "ferritin_cx":
                accs = [lk.human_by_gene(s) for s in val]
                hits = set()
                if all(len(a) == 1 for a in accs):
                    want = {a[0]["acc"] for a in accs}
                    for el in lk.complexes(sorted(want)[0]):
                        if el.get("predictedComplex") is not False or "9606" not in str(el.get("organismName", "")):
                            continue
                        ids = {str(x.get("identifier", "")).split("-")[0] for x in el.get("interactors", []) or []
                               if str(x.get("interactorType", "")).lower() == "protein"}
                        if want <= ids and "ferritin" in str(el.get("complexName", "")).lower():
                            hits.add(el.get("complexAC"))
                    note = f"{len(hits)} curated human ferritin complex(es) containing FTH1 and FTL"
                else:
                    note = "FTH1/FTL unresolved"
                cpx = sorted(hits)[0] if len(hits) == 1 else None
                check = "OK" if cpx else "QUARANTINED:" + ("AMBIGUOUS" if len(hits) > 1 else "UNRESOLVED")
                rows.append(row(sid, f"{spec_name}: Complex Portal ferritin complex", "COMPLEX",
                                f"cx:{cpx}" if cpx else None, "SPEC_6_2", check=check, note=note))
    # engaged targets of SEED / CONTROL drugs
    with open(DRUGS, encoding="utf-8") as f:
        drugs = json.load(f)["drugs"]
    sc = {d["chembl"] for d in drugs if any(str(r).startswith(("SEED", "CONTROL")) for r in d["roles"])}
    aff = [json.loads(l) for l in open(AFFINITY, encoding="utf-8") if l.strip()]
    engaged = {}
    for a in aff:
        if a["chembl"] in sc and a.get("median_pchembl") is not None and a["median_pchembl"] >= ENGAGED_MIN:
            engaged.setdefault(a["target_chembl_id"], []).append(f"{a['chembl']}>{a['target_chembl_id']}:{a['median_pchembl']}")
    lk.prefetch_targets(sorted(engaged))
    comps = []
    for tid in sorted(engaged):
        t = lk.target(tid) or {}
        comps += [c.get("accession") for c in t.get("target_components", []) if c.get("accession")]
    lk.prefetch_accessions(comps)
    by_entity = {}
    for tid in sorted(engaged):
        t = lk.target(tid) or {}
        try:
            e, _sp = res.chembl_target(tid)
            by_entity.setdefault(e["id"], {"tids": [], "basis": [], "e": e})
            by_entity[e["id"]]["tids"].append(tid)
            by_entity[e["id"]]["basis"] += engaged[tid]
        except Quarantine as q:
            rows.append(row(f"E-{tid}", t.get("pref_name") or tid, t.get("target_type") or "UNKNOWN", None, "ENGAGED_TARGET",
                            check="QUARANTINED:" + q.reason, basis=sorted(engaged[tid]), chembl_targets=[tid]))
    for eid in sorted(by_entity):
        b = by_entity[eid]
        e = b["e"]
        r2, sig, check = [], [], "OK"
        if e["kind"] == "PROTEIN":
            q = hgnc_query(lk, e["label"])
            r2 = [q] if q else []
            sig = [eid.split(":", 1)[1]]
            check = "OK" if q else "QUARANTINED:UNRESOLVED"
        else:
            members = e.get("members", [])
            if eid.startswith("fam:FPLX:"):
                r2.append(eid.split(":", 2)[2] + "@FPLX")
                sig = fp.fplx_to_signor(eid.split(":", 2)[2])
            if len(members) <= FAMILY_GENE_MAX:
                for m in members:
                    me = res.entities.get(m)
                    q = hgnc_query(lk, me["label"]) if me else None
                    if q:
                        r2.append(q)
            if not r2:
                check = "QUARANTINED:UNRESOLVED"
        rows.append(row(f"E-{'+'.join(sorted(b['tids']))}", e["label"], e["kind"], eid, "ENGAGED_TARGET", r2, sig, check,
                        basis=sorted(b["basis"]), chembl_targets=sorted(b["tids"]), members=e.get("members")))
    # A-seed drugs (R1 ChEMBL only)
    lk.prefetch_molecules(sorted(d["chembl"] for d in drugs))
    for d in sorted(drugs, key=lambda x: x["chembl"]):
        m = lk.molecule(d["chembl"])
        rows.append(row(f"A-{d['chembl']}", (m or {}).get("pref_name") or d.get("label"), "DRUG", f"chembl:{d['chembl']}",
                        "A_SEED_DRUG", check="OK" if m else "QUARANTINED:UNRESOLVED", roles=sorted(d["roles"])))
    # circuit seeds (context only)
    for i, name in enumerate(CIRCUIT, 1):
        try:
            e = res.by_name(name, "REGION")
            rows.append(row(f"C{i:02d}", name, "REGION", e["id"], "CIRCUIT"))
        except Quarantine as q:
            rows.append(row(f"C{i:02d}", name, "REGION", None, "CIRCUIT", check="QUARANTINED:" + q.reason))
    doc = {
        "schema": "mechmap/seeds/v1",
        "brief": "HANDOFF-2026-10-05 P5 (round 0); brief correction C4 (HGNC numbers in @HGNC queries)",
        "famplex_commit": COMMIT,
        "engaged_rule": f"median pChEMBL >= {ENGAGED_MIN} in affinity-v1.jsonl, drugs with a SEED or CONTROL role; a family: the @FPLX query and, at <= {FAMILY_GENE_MAX} genes, its genes",
        "rows": rows,
    }
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, indent=1, sort_keys=True, ensure_ascii=False)
        f.write("\n")
    from collections import Counter
    print("rows", len(rows), "by source/kind", dict(sorted(Counter((r["source"], r["kind"]) for r in rows).items())))
    print("checks", dict(Counter(r["check"] for r in rows)))
    print("quarantined", [(r["seed_id"], r["name"], r["check"]) for r in rows if r["check"] != "OK"])
    print("r2 queries", len({q for r in rows for q in r["r2_queries"]}), "signor queries", len({q for r in rows for q in r["signor_queries"]}))
    print("requests", net.counts())


if __name__ == "__main__":
    main()
