"""R1 SIGNOR (HANDOFF-2026-10-05 P8): one getData.php?organism=9606&id=<x> per seed SIGNOR query.

    py -B discovery/mechmap/tools/r1_signor.py fetch

Rows have no header and 29 tab-separated fields read by position (F4): 1 ENTITYA, 2 TYPEA, 3 IDA,
4 DATABASEA, 5 ENTITYB, 6 TYPEB, 7 IDB, 8 DATABASEB, 9 EFFECT, 10 MECHANISM, 11 RESIDUE, 12 SEQUENCE,
13 TAX_ID, 14 CELL_DATA, 15 TISSUE_DATA, 16-21 complex and modification fields, 22 PMID, 23 DIRECT,
24 NOTES, 25 ANNOTATOR, 26 SENTENCE, 27 SIGNOR_ID, 28 SCORE. A row returned by several queries is one
row (by SIGNOR_ID). Every (EFFECT, MECHANISM) pair maps through mappings-v1.json; DIRECT f ->
INDIRECT_EFFECT. Context: TAX_ID 9606 HUMAN, 10090 MOUSE, 10116 RAT, -1 NOT_STATED, any other id
recorded and NOT_STATED; CELL_DATA and TISSUE_DATA BTO ids in context.preparation; system NOT_STATED;
scope NOT_ASSESSED; locus DATABASE; V3 with a PMID, else V4. The quote (chosen in tools/store.py): the
first ` | `-part of SENTENCE that passes the quote rule against the PubMed title or abstract, else the
first part, with evidence.quote_in_abstract true/false.
"""
import json
import os
import re
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import net  # noqa: E402
from resolve import signor_site  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
FIELDS = ["ENTITYA", "TYPEA", "IDA", "DATABASEA", "ENTITYB", "TYPEB", "IDB", "DATABASEB", "EFFECT", "MECHANISM",
          "RESIDUE", "SEQUENCE", "TAX_ID", "CELL_DATA", "TISSUE_DATA", "MODULATOR_COMPLEX", "TARGET_COMPLEX",
          "MODIFICATIONA", "MODASEQ", "MODIFICATIONB", "MODBSEQ", "PMID", "DIRECT", "NOTES", "ANNOTATOR", "SENTENCE",
          "SIGNOR_ID", "SCORE"]
TAX = {"9606": "HUMAN", "10090": "MOUSE", "10116": "RAT", "-1": "NOT_STATED"}
BTO = re.compile(r"BTO:\d+")


def url(q):
    return "https://signor.uniroma2.it/getData.php?" + urllib.parse.urlencode({"organism": "9606", "id": q})


def queries(seeds):
    out = []
    for r in seeds["rows"]:
        for q in r["signor_queries"]:
            if q not in out:
                out.append(q)
    return out


def rows_for(q):
    rec = net.get(url(q))
    if rec["status"] != 200:
        return [], rec["status"]
    rows = []
    for line in rec["body"].split("\n"):
        if not line.strip():
            continue
        f = line.rstrip("\r").split("\t")
        if len(f) < 28:
            continue
        rows.append(dict(zip(FIELDS, f[:28])))
    return rows, 200


def all_rows(seeds):
    """(rows deduplicated by SIGNOR_ID in query order, per-query counts)."""
    seen, rows, per = set(), [], []
    for q in queries(seeds):
        rs, st = rows_for(q)
        per.append({"query": q, "status": st, "rows": len(rs)})
        for r in rs:
            if r["SIGNOR_ID"] not in seen:
                seen.add(r["SIGNOR_ID"])
                rows.append(r)
    return rows, per


def map_pair(effect, mechanism, has_residue):
    """P8 rules -> (relation or None, reason or None). Effects and mechanisms compared lower-case."""
    e, m = (effect or "").strip().lower(), (mechanism or "").strip().lower()
    up, down = e.startswith("up-regulates"), e.startswith("down-regulates")
    if m in ("phosphorylation", "dephosphorylation"):
        if not has_residue:
            return None, "NO_SITE"
        return ("PHOSPHORYLATES" if m == "phosphorylation" else "DEPHOSPHORYLATES"), None
    if e in ("up-regulates activity", "down-regulates activity") and m in (
            "binding", "catalytic activity", "guanine nucleotide exchange factor", "gtpase-activating protein", ""):
        return ("ACTIVATES" if up else "INHIBITS"), None
    if (up or down) and (e.endswith("quantity by expression") or m == "transcriptional regulation"):
        return ("EXPRESSION_UP" if up else "EXPRESSION_DOWN"), None
    if (up or down) and "quantity" in e:
        return ("INCREASES_AMOUNT" if up else "DECREASES_AMOUNT"), None
    if e == "form complex":
        return "FORMS_COMPLEX", None
    return None, "UNMAPPED"


def pairs_seen(seeds):
    rows, _ = all_rows(seeds)
    return sorted({(r["EFFECT"], r["MECHANISM"]) for r in rows})


def candidates(seeds, maps, run_id):
    pmap = {(p["effect"], p["mechanism"]): p for p in maps["signor_pairs"]}
    rows, _ = all_rows(seeds)
    out = []
    for r in rows:
        site = signor_site(r["RESIDUE"])
        p = pmap.get((r["EFFECT"], r["MECHANISM"]))
        if p is None:
            rel, reason = None, "UNMAPPED"
        elif p.get("requires_site"):
            rel, reason = (p["relation"], None) if site else (None, "NO_SITE")
        else:
            rel, reason = (p["relation"], None) if p["relation"] != "UNMAPPED" else (None, "UNMAPPED")
        if reason is None and r["DIRECT"].strip().lower() == "f":
            reason = "INDIRECT_EFFECT"
        pm = r["PMID"].strip()
        tax = r["TAX_ID"].strip()
        prep = sorted(set(BTO.findall(r["CELL_DATA"] + " " + r["TISSUE_DATA"])))
        out.append({
            "route": "R1", "source": "SIGNOR", "ref": f"signor:{r['SIGNOR_ID']}",
            "subj": {"src": "signor", "name": r["ENTITYA"], "type": r["TYPEA"], "id": r["IDA"], "db": r["DATABASEA"]},
            "obj": {"src": "signor", "name": r["ENTITYB"], "type": r["TYPEB"], "id": r["IDB"], "db": r["DATABASEB"]},
            "relation": rel, "map_reason": reason, "site": site if rel in ("PHOSPHORYLATES", "DEPHOSPHORYLATES") else None,
            "effect": r["EFFECT"], "mechanism": r["MECHANISM"],
            "pmid_candidates": [pm] if pm.isdigit() else [], "pmid": None, "db_record": f"signor:{r['SIGNOR_ID']}",
            "quote_raw": r["SENTENCE"], "quote_parts": [s for s in r["SENTENCE"].split(" | ")], "locus": "DATABASE",
            "verification": "V3" if pm.isdigit() else "V4", "source_class": "CURATED_DATABASE",
            "species_fixed": TAX.get(tax, "NOT_STATED"), "tax_id": tax,
            "system": "NOT_STATED", "scope": "NOT_ASSESSED", "preparation": ";".join(prep) if prep else None,
            "claim_type": "FINDING",
            "extraction": {"route": "R1", "tool": "signor_getdata", "tool_version": "getData.php", "run_id": run_id},
        })
    return out


def main():
    a = sys.argv[1:]
    if a[:1] == ["fetch"]:
        with open(os.path.join(MM, "registry", "seeds-v1.json"), encoding="utf-8") as f:
            seeds = json.load(f)
        rows, per = all_rows(seeds)
        print("queries", len(per), "rows", len(rows), "statuses", sorted({p["status"] for p in per}))
        print("requests", net.counts())
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
