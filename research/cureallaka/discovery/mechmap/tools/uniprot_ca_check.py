"""UniProt catalytic-activity check (HANDOFF-2026-10-05c P5; deterministic, offline, no model call).

    py -B discovery/mechmap/tools/uniprot_ca_check.py            # -> runs/P2C/uniprot-ca-check.json
    py -B discovery/mechmap/tools/uniprot_ca_check.py --check    # exit 1 when the file is stale

For every seed accession (r1_uniprot_ca.accessions), the cached UniProt entry is re-read and every CATALYTIC
ACTIVITY reaction with PubMed evidence is placed again by the registered rules (r1_uniprot_ca.place: sides by
name, water and hydron dropped, ChEBI-normalised; r1_uniprot_ca.direction: PHYSIOLOGICAL_R2L swaps the sides).
A placed reaction is USED. Then every store-v3 statement of the route (extraction.tool uniprot_rest; admitted,
work/store-v3/statements.jsonl) is confirmed against its reaction (evidence.db_record uniprot:<acc>#<RHEA id>):
  REACTION     the record names a USED reaction of that entry;
  ENZYME       subject is uniprot:<the entry's primary accession>;
  RELATION     CATALYZES_CONVERSION or INCREASES_AMOUNT;
  PARTICIPANT  the object is a substrate (CATALYZES_CONVERSION) or a product (INCREASES_AMOUNT) of the reaction,
               after normalisation, on the side its direction gives;
  PMID         evidence.pmid is one of the reaction's PubMed evidence ids.
A statement failing any test is a mismatch (listed by stmt_id with the failed tests). A USED reaction's
(relation, participant) with no admitted statement is listed as expected_without_statement (reported; not a
mismatch: a missing statement adds no edge). Output: counts and ids only.
"""
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import net  # noqa: E402
import net_p2c  # noqa: E402
import r1_uniprot_ca as r1u  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(MM, "runs", "P2C", "uniprot-ca-check.json")
WORK_V3 = os.path.join(MM, "work", "store-v3")
RELATIONS = ("CATALYZES_CONVERSION", "INCREASES_AMOUNT")


def reactions(entries, ch):
    """({(acc, rhea): {primary, pmids, direction, substrates, products}} for USED reactions, outcome counts)."""
    used, outcomes = {}, collections.Counter()
    for acc in sorted(entries):
        d = entries[acc] or {}
        for c in d.get("comments") or []:
            if c.get("commentType") != "CATALYTIC ACTIVITY":
                continue
            r = c.get("reaction") or {}
            rhea = sorted(x["id"] for x in r.get("reactionCrossReferences") or [] if x.get("database") == "Rhea")
            pmids = sorted({str(e["id"]) for e in r.get("evidences") or []
                            if e.get("source") == "PubMed" and str(e.get("id", "")).isdigit()}, key=int)
            if not pmids:
                outcomes["NO_PUBMED"] += 1
                continue
            lhs, rhs, _, oc = r1u.place(ch, r)
            if oc != "PLACED":
                outcomes["UNPLACED"] += 1
                continue
            dirn = r1u.direction(c)
            sub, prod = (rhs, lhs) if dirn == "PHYSIOLOGICAL_R2L" else (lhs, rhs)
            outcomes["USED"] += 1
            used[(acc, rhea[0] if rhea else "RHEA:none")] = {
                "primary": d.get("primaryAccession") or acc, "pmids": pmids, "direction": dirn,
                "substrates": sorted(set(sub)), "products": sorted(set(prod))}
    return used, outcomes


def confirm(statements, used):
    """(checked, mismatches [{stmt_id, failed: [...]}], expected_without_statement [ids])."""
    mism, seen = [], set()
    for s in sorted(statements, key=lambda s: s["stmt_id"]):
        failed = []
        dbr = s["evidence"].get("db_record") or ""
        acc, _, rhea = dbr.partition("#")
        acc = acc.split(":", 1)[1] if acc.startswith("uniprot:") else None
        rx = used.get((acc, rhea)) if acc else None
        if rx is None:
            failed.append("REACTION")
        else:
            if (s.get("subject") or {}).get("id") != "uniprot:" + rx["primary"]:
                failed.append("ENZYME")
            rel = s.get("relation")
            if rel not in RELATIONS:
                failed.append("RELATION")
            else:
                parts = rx["substrates"] if rel == "CATALYZES_CONVERSION" else rx["products"]
                obj = (s.get("object") or {}).get("id")
                if obj not in parts:
                    failed.append("PARTICIPANT")
                else:
                    seen.add((acc, rhea, rel, obj))
            if str(s["evidence"].get("pmid")) not in rx["pmids"]:
                failed.append("PMID")
        if failed:
            mism.append({"stmt_id": s["stmt_id"], "db_record": dbr, "failed": failed})
    expected = sorted(f"{a}#{r}:{rel}:{p}" for (a, r), rx in used.items() for rel, ps in
                      (("CATALYZES_CONVERSION", rx["substrates"]), ("INCREASES_AMOUNT", rx["products"])) for p in ps
                      if (a, r, rel, p) not in seen)
    return len(statements), mism, expected


def store_statements(work_dir=WORK_V3):
    out = []
    with open(os.path.join(work_dir, "statements.jsonl"), encoding="utf-8") as f:
        for line in f:
            if '"uniprot_rest"' in line:
                s = json.loads(line)
                if s["extraction"]["tool"] == "uniprot_rest":
                    out.append(s)
    return out


def build():
    from chebi import Chebi
    net_p2c.install()
    net.set_offline(True)
    with open(os.path.join(MM, "registry", "seeds-v1.json"), encoding="utf-8") as f:
        seeds = json.load(f)
    entries = {acc: net.get_json(r1u.url(acc)) for acc in r1u.accessions(seeds)}
    used, outcomes = reactions(entries, Chebi())
    stmts = store_statements()
    n, mism, missing = confirm(stmts, used)
    return {"schema": "mechmap/p2c/uniprot-ca-check/v1", "rule": "HANDOFF-2026-10-05c P5 (tools/uniprot_ca_check.py)",
            "store": "store v3 (work/store-v3/statements.jsonl, extraction.tool uniprot_rest)",
            "accessions": len(entries), "reactions_by_outcome": dict(sorted(outcomes.items())),
            "used_reactions": sorted(f"{a}#{r}" for a, r in used),
            "statements_checked": n, "confirmed": n - len(mism), "mismatches": mism,
            "mismatch_count": len(mism), "expected_without_statement": missing}


def text(doc):
    return json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def main():
    doc = build()
    t = text(doc)
    if sys.argv[1:] == ["--check"]:
        ok = os.path.exists(OUT) and open(OUT, encoding="utf-8").read().replace("\r\n", "\n") == t
        print("uniprot-ca-check --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(t)
    print("reactions", doc["reactions_by_outcome"], "statements", doc["statements_checked"], "confirmed",
          doc["confirmed"], "mismatches", doc["mismatch_count"], "expected without statement",
          len(doc["expected_without_statement"]))


if __name__ == "__main__":
    main()
