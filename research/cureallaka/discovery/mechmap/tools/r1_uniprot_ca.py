"""R1 UniProt catalytic activity (HANDOFF-2026-10-05b P4; SPEC v1.2 §17; vocab-v3.json).

    py -B discovery/mechmap/tools/r1_uniprot_ca.py fetch      # T3: one request per seed accession, plus OLS4
    py -B discovery/mechmap/tools/r1_uniprot_ca.py summary    # offline: reaction outcomes and statement counts

Accessions: the uniprot: id of every seeds-v1.json row with check OK, and every uniprot: member of a fam: row
with check OK; sorted, each once. One GET per accession:
    https://rest.uniprot.org/uniprotkb/<acc>.json?fields=accession,cc_catalytic_activity
Per CATALYTIC ACTIVITY reaction:
  NO_PUBMED   no PubMed evidence on the reaction: skipped.
  sides       UniProt lists the ChEBI cross-references sorted by number, not by side, so each one is placed by
              name: the equation (reaction.name) is split at ' = ' and ' + '; a term and a ChEBI name are
              compared after NFKC, lower case, dropping a leading stoichiometry or article and a trailing
              charge such as '(1-)'; the ChEBI names tried are the record's label and synonyms and those of
              its neutral parent. Water and hydron (vocab-v3 trivial_reaction_participants) are dropped first.
  UNPLACED    a remaining participant matches no term or terms on both sides: the reaction is skipped and
              counted (a side is never guessed).
  direction   physiologicalReactions with exactly one directionType: that direction (PHYSIOLOGICAL_L2R or
              PHYSIOLOGICAL_R2L); none or both: AS_WRITTEN (left to right). Recorded per reaction.
  USED        CATALYZES_CONVERSION(enzyme -> substrate) per substrate and INCREASES_AMOUNT(enzyme -> product)
              per product, participants ChEBI-normalised (chebi.py).
Evidence: pmid_candidates = the reaction's PubMed ids (store_v2 keeps the earliest by PubMed date, then PMID);
locus DATABASE; V3; db_record uniprot:<acc>#<RHEA id>; species HUMAN; system NOT_STATED; scope NOT_ASSESSED;
state GENERIC; quant null; source_class CURATED_DATABASE. Record: runs/P2B/retrieval/uniprot-ca.json (ids and
counts only).
"""
import json
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import net  # noqa: E402
import net_p2b  # noqa: E402
from chebi import Chebi  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
RECORD = os.path.join(MM, "runs", "P2B", "retrieval", "uniprot-ca.json")
FIELDS = "accession,cc_catalytic_activity"


def url(acc):
    return f"https://rest.uniprot.org/uniprotkb/{acc}.json?fields={FIELDS}"


def accessions(seeds):
    out = set()
    for r in seeds["rows"]:
        if r.get("check") != "OK" or not r.get("id"):
            continue
        if r["id"].startswith("uniprot:"):
            out.add(r["id"].split(":", 1)[1].split("@")[0])  # a seed protein state names its protein's accession
        if r["id"].startswith("fam:"):
            out.update(m.split(":", 1)[1].split("@")[0] for m in r.get("members") or [] if m.startswith("uniprot:"))
    return sorted(out)


def norm_name(s):
    s = re.sub(r"\s+", " ", unicodedata.normalize("NFKC", s or "").strip().lower())
    s = re.sub(r"^(?:\d+|n|a|an)\s+", "", s)
    s = re.sub(r"\((?:\d*[+-]|[+-]\d*)\)$", "", s).strip()
    return s


def names_of(ch, n):
    out = set()
    for m in (n, ch.normalise(n)):
        r = ch.record(m)
        if r:
            out.update(norm_name(x) for x in [r["label"] or ""] + list(r.get("synonyms") or []))
    out.discard("")
    return out


def place(ch, reaction):
    """(substrates, products, direction, outcome) with ChEBI-normalised ids, or outcome UNPLACED."""
    name = reaction.get("name") or ""
    sides = name.split(" = ")
    if len(sides) != 2:
        return None, None, None, "UNPLACED"
    left, right = [{norm_name(t) for t in s.split(" + ")} for s in sides]
    lhs, rhs = [], []
    for x in reaction.get("reactionCrossReferences") or []:
        if x.get("database") != "ChEBI":
            continue
        n = x["id"].split(":", 1)[1]
        if Chebi.trivial("chebi:" + n) or Chebi.trivial(ch.normalise(n)):
            continue
        nm = names_of(ch, n)
        on = [side for side, terms in (("L", left), ("R", right)) if terms & nm]
        if len(on) != 1:
            return None, None, None, "UNPLACED"
        (lhs if on[0] == "L" else rhs).append(ch.normalise(n))
    if not lhs and not rhs:
        return None, None, None, "UNPLACED"
    return sorted(set(lhs)), sorted(set(rhs)), None, "PLACED"


def direction(comment):
    dirs = {p.get("directionType") for p in comment.get("physiologicalReactions") or []}
    if dirs == {"left-to-right"}:
        return "PHYSIOLOGICAL_L2R"
    if dirs == {"right-to-left"}:
        return "PHYSIOLOGICAL_R2L"
    return "AS_WRITTEN"


def reactions(seeds, ch):
    """Per-reaction rows (ids only): acc, rhea, outcome, direction, substrates, products, pmids."""
    out = []
    for acc in accessions(seeds):
        d = net.get_json(url(acc))
        for c in d.get("comments") or []:
            if c.get("commentType") != "CATALYTIC ACTIVITY":
                continue
            r = c.get("reaction") or {}
            rhea = sorted(x["id"] for x in r.get("reactionCrossReferences") or [] if x.get("database") == "Rhea")
            pmids = sorted({e["id"] for e in r.get("evidences") or [] if e.get("source") == "PubMed" and str(e.get("id", "")).isdigit()}, key=int)
            row = {"acc": acc, "rhea": rhea[0] if rhea else None, "pmids": pmids, "direction": direction(c),
                   "substrates": [], "products": []}
            if not pmids:
                row["outcome"] = "NO_PUBMED"
            else:
                lhs, rhs, _, outcome = place(ch, r)
                row["outcome"] = "USED" if outcome == "PLACED" else outcome
                if outcome == "PLACED":
                    sub, prod = (rhs, lhs) if row["direction"] == "PHYSIOLOGICAL_R2L" else (lhs, rhs)
                    row["substrates"], row["products"] = sub, prod
            out.append(row)
    return out


def candidates(seeds, ch, run_id):
    out = []
    for row in reactions(seeds, ch):
        if row["outcome"] != "USED":
            continue
        rx = row["rhea"] or "RHEA:none"
        for rel, ids in (("CATALYZES_CONVERSION", row["substrates"]), ("INCREASES_AMOUNT", row["products"])):
            for cid in ids:
                out.append({
                    "route": "R1", "source": "UNIPROT_CA", "ref": f"uniprot_ca:{row['acc']}:{rx}:{rel}:{cid}",
                    "subj": {"src": "uniprot", "acc": row["acc"]}, "obj": {"src": "chebi_norm", "id": cid},
                    "relation": rel, "map_reason": None, "site": None,
                    "pmid_candidates": list(row["pmids"]), "pmid": None, "db_record": f"uniprot:{row['acc']}#{rx}",
                    "quote_raw": None, "locus": "DATABASE", "verification": "V3", "source_class": "CURATED_DATABASE",
                    "species_fixed": "HUMAN", "system": "NOT_STATED", "scope": "NOT_ASSESSED", "preparation": None,
                    "claim_type": "FINDING", "direction": row["direction"],
                    "extraction": {"route": "R1", "tool": "uniprot_rest", "tool_version": "cc_catalytic_activity", "run_id": run_id},
                })
    return out


def write_record(rows):
    os.makedirs(os.path.dirname(RECORD), exist_ok=True)
    out = {"schema": "mechmap/p2b/uniprot-ca/v1", "rule": "HANDOFF-2026-10-05b P4 (see tools/r1_uniprot_ca.py)",
           "accessions": len({r["acc"] for r in rows}), "reactions": rows,
           "by_outcome": {o: sum(1 for r in rows if r["outcome"] == o) for o in sorted({r["outcome"] for r in rows})},
           "by_direction": {o: sum(1 for r in rows if r["outcome"] == "USED" and r["direction"] == o)
                            for o in sorted({r["direction"] for r in rows if r["outcome"] == "USED"})}}
    with open(RECORD, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1, sort_keys=True)
        f.write("\n")
    return out


def main():
    a = sys.argv[1:]
    net_p2b.install()
    with open(os.path.join(MM, "registry", "seeds-v1.json"), encoding="utf-8") as f:
        seeds = json.load(f)
    if a[:1] in (["fetch"], ["summary"]):
        if a[:1] == ["summary"]:
            net.set_offline(True)
        accs = accessions(seeds)
        for acc in accs:
            net.get_json(url(acc))
        rows = reactions(seeds, Chebi())
        out = write_record(rows)
        print("accessions", len(accs), "reactions", len(rows), "by outcome", out["by_outcome"], "by direction", out["by_direction"])
        print("requests", net_p2b.counts())
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
