"""SYNTHETIC fixtures for tools/selftest_p2c.py (HANDOFF-2026-10-05c T1 s2). Nothing here is real data: the
sequences are generated from a fixed seed over residues that are not S, T or Y, and S/T residues are placed by
hand; accessions, PMIDs, ChEMBL and ChEBI ids are made up (FIX / 9xxxx).

Protein FIXA (human canonical P0FIX1, 80 residues): S at 5, 12, 23, 30, 50, 60. Isoform P0FIX1-2 inserts
"KWTWK" after position 14 (positions >= 15 move +5, so S23 sits at 28; its T at 17 exists in no other sequence). Mouse Q0FIX1
deletes positions 10-11 (positions >= 12 move -2) and changes the residues at canonical 25 and 34 (two
mismatches in S30's window, neither the centre). Rat R0FIX1 is the canonical with S30 changed to T (a centre
mismatch for S30's window).
"""
import json
import random

FILLER = "ACDEFGHIKLMNPQRVW"  # no S, T, Y
CANON_ACC, ISO_ACC, MOUSE_ACC, RAT_ACC = "P0FIX1", "P0FIX1-2", "Q0FIX1", "R0FIX1"
SYMBOL = "FIXA"
S_SITES = (5, 12, 23, 30, 50, 60)
INSERT_AFTER, INSERT = 14, "KWTWK"


def _filler(n, seed):
    rng = random.Random(seed)
    return [rng.choice(FILLER) for _ in range(n)]


def canonical():
    s = _filler(80, 20261005)
    for p in S_SITES:
        s[p - 1] = "S"
    return "".join(s)


def isoform():
    c = canonical()
    return c[:INSERT_AFTER] + INSERT + c[INSERT_AFTER:]


def mouse():
    c = list(canonical())
    for p in (25, 34):  # substitutions inside S30's 15-residue window (positions 23-37), not its centre
        c[p - 1] = "W" if c[p - 1] != "W" else "V"
    c = "".join(c)
    return c[:9] + c[11:]  # positions 10 and 11 deleted


def rat():
    c = list(canonical())
    c[30 - 1] = "T"
    return "".join(c)


def fasta(entries):
    out = []
    for acc, name, seq in entries:
        out.append(f">sp|{acc}|{name} FIXTURE protein")
        out.extend(seq[i:i + 60] for i in range(0, len(seq), 60))
    return "\n".join(out) + "\n"


def human_fasta():
    return fasta([(CANON_ACC, "FIXA_HUMAN", canonical()), (ISO_ACC, "FIXA_HUMAN", isoform())])


def mouse_fasta():
    return fasta([(MOUSE_ACC, "FIXA_MOUSE", mouse())])


def rat_fasta():
    return fasta([(RAT_ACC, "FIXA_RAT", rat())])


def signor_sequence(seq, pos):
    """A SIGNOR-style SEQUENCE: the 15 residues centred on pos, the centre in lower case."""
    w = seq[pos - 8:pos + 7]
    return w[:7] + w[7].lower() + w[8:]


# ---------------------------------------------------------------- SIGNOR rows
FIELDS = ["ENTITYA", "TYPEA", "IDA", "DATABASEA", "ENTITYB", "TYPEB", "IDB", "DATABASEB", "EFFECT", "MECHANISM",
          "RESIDUE", "SEQUENCE", "TAX_ID", "CELL_DATA", "TISSUE_DATA", "MODULATOR_COMPLEX", "TARGET_COMPLEX",
          "MODIFICATIONA", "MODASEQ", "MODIFICATIONB", "MODBSEQ", "PMID", "DIRECT", "NOTES", "ANNOTATOR", "SENTENCE",
          "SIGNOR_ID", "SCORE", "EXTRA"]


def signor_line(sid, effect="up-regulates activity", mechanism="phosphorylation", residue="Ser30", pmid="90001"):
    v = {"ENTITYA": "FIXK", "TYPEA": "protein", "IDA": "P0FIXK", "DATABASEA": "UNIPROT", "ENTITYB": "FIXA",
         "TYPEB": "protein", "IDB": CANON_ACC, "DATABASEB": "UNIPROT", "EFFECT": effect, "MECHANISM": mechanism,
         "RESIDUE": residue, "SEQUENCE": "", "TAX_ID": "9606", "PMID": pmid, "DIRECT": "t",
         "SENTENCE": "FIXTURE sentence", "SIGNOR_ID": sid, "SCORE": "0.5"}
    return "\t".join(v.get(f, "") for f in FIELDS)


def signor_body():
    """Three rows, one SIGNOR_ID twice, plus a short line that is not a row."""
    return "\n".join([signor_line("SIGNOR-FIX1"), signor_line("SIGNOR-FIX2", pmid="90002"),
                      signor_line("SIGNOR-FIX1", pmid="90003"), "too\tshort", ""])


# ---------------------------------------------------------------- R4(c)
def r4c_inputs():
    """(c-facts-v2 text, aggregates, verdicts, universe, cutoffs, rule)."""
    v2 = [{"fact_id": "CF-fixseed01", "perturbation": {"id": "chembl:CHEMBLFIX1", "kind": "DRUG", "label": "fixone"},
           "effect": "CAUSE", "polarity": "POS", "role_full_run": "SEED_CAUSE", "status": "FINAL_G0_V3",
           "time_slices": {}},
          {"fact_id": "CF-fixtreat1", "perturbation": {"id": "chembl:CHEMBLFIX7", "kind": "DRUG", "label": "fixseven"},
           "effect": "TREAT", "polarity": "POS", "role_full_run": "SEED_TREAT", "status": "FINAL_G0_V3",
           "time_slices": {}}]
    v2_text = "".join(json.dumps(f, sort_keys=True) + "\n" for f in v2)
    agg = {"schema": "fixture", "rule": "fixture", "drugs": {
        "CHEMBLFIX1": {"label": "fixone", "verdict": "ELEVATED"},
        "CHEMBLFIX2": {"label": "fixtwo", "verdict": "ELEVATED"},
        "CHEMBLFIX3": {"label": "fixthree", "verdict": "ELEVATED"},
        "CHEMBLFIX4": {"label": "fixfour", "verdict": "MIXED"},
        "CHEMBLFIX5": {"label": "fixfive", "verdict": "ELEVATED"},
        "CHEMBLFIX6": {"label": "fixsix", "verdict": "ELEVATED"},
        "CHEMBLFIX8": {"label": "fixeight", "verdict": "NOT_ELEVATED"}}}
    verdicts = [
        {"group": "CHEMBLFIX2", "pmid": "90021", "final_state": "CLEARED", "class": "HIGHER"},
        {"group": "CHEMBLFIX2", "pmid": "90022", "final_state": "CLEARED", "class": "HIGHER"},
        {"group": "CHEMBLFIX2", "pmid": "90023", "final_state": "CLEARED", "class": "NOT_REPORTED"},
        {"group": "CHEMBLFIX2", "pmid": "90024", "final_state": "INSUFFICIENT", "class": "HIGHER"},
        {"group": "CHEMBLFIX3", "pmid": "90031", "final_state": "CLEARED", "class": "HIGHER"},
        {"group": "CHEMBLFIX5", "pmid": "90051", "final_state": "CLEARED", "class": "HIGHER"},
        {"group": "CHEMBLFIX6", "pmid": "90061", "final_state": "CLEARED", "class": "NOT_HIGHER"},
        {"group": "CHEMBLFIX4", "pmid": "90041", "final_state": "CLEARED", "class": "HIGHER"},
        {"group": "CHEMBLFIX8", "pmid": "90081", "final_state": "CLEARED", "class": "HIGHER"}]
    univ = {"drugs": [{"chembl": "CHEMBLFIX2", "label": "fixtwo", "names": ["FIXTWO", "Fixtwobrand"]},
                      {"chembl": "CHEMBLFIX3", "label": "fixthree", "names": []},
                      {"chembl": "CHEMBLFIX5", "label": "fixfive", "names": ["Fixfivebrand"]},
                      {"chembl": "CHEMBLFIX6", "label": "fixsix", "names": []}]}
    cutoffs = {"primary": "2011-01-01", "sensitivity": ["2006-01-01", "2016-01-01"]}
    rule = {"expected_additions": ["CHEMBLFIX2 fixtwo", "CHEMBLFIX5 fixfive", "CHEMBLFIX6 fixsix", "CHEMBLFIX9 fixnine"]}
    return v2_text, agg, verdicts, univ, cutoffs, rule


# PubMed fixture answers: sortpubdate per PMID; prior co-mention counts per (name, cutoff)
DATES = {"90021": "2008/05/01 00:00", "90022": "2013/01/01 00:00", "90031": "2004/01/01 00:00", "90051": "2012/03/01 00:00"}
COMENTION = {("fixtwo", "2006"): 3}  # any other (name, cutoff): 0


# ---------------------------------------------------------------- UniProt catalytic activity
def uca_entry():
    return {"primaryAccession": "P0FIXE", "comments": [
        {"commentType": "CATALYTIC ACTIVITY",
         "reaction": {"name": "fixsub alpha + fixsub beta = fixprod gamma",
                      "reactionCrossReferences": [{"database": "Rhea", "id": "RHEA:90001"},
                                                  {"database": "ChEBI", "id": "CHEBI:900001"},
                                                  {"database": "ChEBI", "id": "CHEBI:900002"},
                                                  {"database": "ChEBI", "id": "CHEBI:900003"}],
                      "evidences": [{"source": "PubMed", "id": "80001"}]},
         "physiologicalReactions": [{"directionType": "right-to-left"}]},
        {"commentType": "CATALYTIC ACTIVITY",
         "reaction": {"name": "fixsub delta = fixprod epsilon",
                      "reactionCrossReferences": [{"database": "Rhea", "id": "RHEA:90002"}],
                      "evidences": []}}]}


UCA_NAMES = {"900001": "fixsub alpha", "900002": "fixsub beta", "900003": "fixprod gamma"}


class FakeChebi:
    """ChEBI records by number: label from UCA_NAMES, no synonyms, every id its own neutral form."""

    def record(self, n):
        n = str(n).split(":")[-1]
        return {"label": UCA_NAMES.get(n), "synonyms": []} if n in UCA_NAMES else None

    def normalise(self, n):
        return "chebi:" + str(n).split(":")[-1]


def uca_statement(sid, rel, obj, pmid="80001", enzyme="uniprot:P0FIXE", rhea="RHEA:90001"):
    return {"stmt_id": sid, "relation": rel, "subject": {"id": enzyme}, "object": {"id": obj},
            "evidence": {"db_record": "uniprot:P0FIXE#" + rhea, "pmid": pmid}, "extraction": {"tool": "uniprot_rest"}}
