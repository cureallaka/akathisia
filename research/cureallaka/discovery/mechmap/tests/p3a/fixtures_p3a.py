"""SYNTHETIC fixtures for tools/selftest_p3a.py (HANDOFF-2026-10-06b T1 s2). Every entity, accession, PMID, name,
sentence, sequence and record below is invented for the test (FIX names, P0FIX accessions, PMIDs 91xxxx, ids 9000xxx,
fix-* constructs); nothing comes from a corpus, a paper or a database."""
import json

# ---------------------------------------------------------------- calibration v5 (SIGNOR-like rows on a fixture store)
ENTS = {
    "uniprot:P0FIX1": {"id": "uniprot:P0FIX1", "kind": "PROTEIN", "label": "FIXA", "names": ["FIXA"]},
    "uniprot:P0FIX2": {"id": "uniprot:P0FIX2", "kind": "PROTEIN", "label": "FIXB", "names": ["FIXB"]},
    "uniprot:P0FIX3": {"id": "uniprot:P0FIX3", "kind": "PROTEIN", "label": "FIXC", "names": ["FIXC"]},
    "uniprot:P0FIX4": {"id": "uniprot:P0FIX4", "kind": "PROTEIN", "label": "FIXD", "names": ["FIXD"]},
    "uniprot:P0FIX2@S9:p": {"id": "uniprot:P0FIX2@S9:p", "kind": "PROTEIN_STATE", "label": "FIXB phosphorylated at S9", "names": []},
    "fam:FPLX:FIXFAM": {"id": "fam:FPLX:FIXFAM", "kind": "FAMILY", "label": "FIXFAM", "names": ["FIXFAM", "Fix_family"],
                        "members": ["uniprot:P0FIX1", "uniprot:P0FIX3"]},
    "chebi:99999": {"id": "chebi:99999", "kind": "SMALL_MOLECULE", "label": "fixamine", "names": ["fixamine"]},
}
UNI = {"P0FIX1": (["FIXA"], ["FIXA", "FixAlpha"]), "P0FIX2": (["FIXB"], ["FIXB", "FixBeta", "FIXZ9"]),
       "P0FIX3": (["FIXC"], ["FIXC"]), "P0FIX4": (["FIXD"], ["FIXD"])}
OWNERS = {"fixa": ["P0FIX1"], "fixb": ["P0FIX2"], "fixc": ["P0FIX3"], "fixd": ["P0FIX4"], "fixalpha": [], "fixbeta": [],
          "fixz9": ["P0FIXZ9"], "fixfam": [], "fix_family": [], "fixamine": []}


def row(sid, a, b, pmid, sentence, mechanism="", effect="up-regulates", residue=""):
    return {"SIGNOR_ID": sid, "ENTITYA": a, "ENTITYB": b, "PMID": pmid, "SENTENCE": sentence, "MECHANISM": mechanism,
            "EFFECT": effect, "RESIDUE": residue, "SEQUENCE": "", "TYPEA": "protein"}


def rec(stmt_id, subj, rel, obj, pmid, sid, sign=None, site=None, ver="V3"):
    return {"stmt_id": stmt_id, "subject": {"id": subj}, "relation": rel, "object": {"id": obj}, "sign": sign,
            "mechanism": {"site": site, "via": None}, "side": "B",
            "evidence": {"db_record": "signor:" + sid, "pmid": pmid, "verification": ver, "quote": ""},
            "extraction": {"tool": "signor_getdata", "route": "R1"},
            "labels": {"claim_type": "FINDING"}, "system_state": {"state": "GENERIC"},
            "context": {"scope": "NOT_ASSESSED", "species": "NOT_STATED"}}


ROWS = [
    row("SIGNOR-G1", "FIXA", "FIXB", "910001", "FIXA activates FIXB."),
    row("SIGNOR-G2", "FIXA", "FIXC", "910002", "FIXA inhibits FIXC."),
    row("SIGNOR-G3", "FIXB", "FIXA", "910003", "FIXB increases FIXA protein levels."),
    row("SIGNOR-G4", "FIXA", "FIXB", "910004", "FIXA phosphorylates FIXB at Tyr-992.", mechanism="phosphorylation",
        residue="Tyr1016"),                                                        # named in mature-chain numbering
    row("SIGNOR-G5", "FIXA", "FIXC", "910005", "FIXA phosphorylates FIXC at Ser40.", mechanism="phosphorylation",
        residue="Ser12"),                                                          # a Ser at an unlisted position
    row("SIGNOR-G6", "FIXA", "FIXB", "910006", "FIXA phosphorylates FIXB at Ser9, which activates FIXB.",
        mechanism="phosphorylation", effect="up-regulates activity", residue="Ser9"),  # gives a SIGNOR ACTIVE_FORM too
    row("SIGNOR-G7", "FIXA", "FIXC", "910007", "FIXA activates FIXC."),           # judged PMID
    row("SIGNOR-G8", "FIXA", "FIXD", "910008", "FIXA activates FIXD."),
    row("SIGNOR-G9", "FIXC", "FIXD", "910009", "FIXC activates FIXD."),
    row("SIGNOR-G10", "FIXD", "FIXA", "910010", "FIXD inhibits FIXA."),
]
RECS = [
    rec("S-G1", "uniprot:P0FIX1", "ACTIVATES", "uniprot:P0FIX2", "910001", "SIGNOR-G1", sign="+1"),
    rec("S-G2", "uniprot:P0FIX1", "INHIBITS", "uniprot:P0FIX3", "910002", "SIGNOR-G2", sign="-1"),
    rec("S-G3", "uniprot:P0FIX2", "INCREASES_AMOUNT", "uniprot:P0FIX1", "910003", "SIGNOR-G3", sign="+1"),
    rec("S-G4", "uniprot:P0FIX1", "PHOSPHORYLATES", "uniprot:P0FIX2", "910004", "SIGNOR-G4", sign="+1", site="Y1016"),
    rec("S-G5", "uniprot:P0FIX1", "PHOSPHORYLATES", "uniprot:P0FIX3", "910005", "SIGNOR-G5", sign="+1", site="S12"),
    rec("S-G6", "uniprot:P0FIX1", "PHOSPHORYLATES", "uniprot:P0FIX2", "910006", "SIGNOR-G6", sign="+1", site="S9"),
    rec("S-G6A", "uniprot:P0FIX2@S9:p", "ACTIVE_FORM", "uniprot:P0FIX2", "910006", "SIGNOR-G6", sign="+1"),
    rec("S-G7", "uniprot:P0FIX1", "ACTIVATES", "uniprot:P0FIX3", "910007", "SIGNOR-G7", sign="+1"),
    rec("S-G8", "uniprot:P0FIX1", "ACTIVATES", "uniprot:P0FIX4", "910008", "SIGNOR-G8", sign="+1"),
    rec("S-G9", "uniprot:P0FIX3", "ACTIVATES", "uniprot:P0FIX4", "910009", "SIGNOR-G9", sign="+1"),
    rec("S-G10", "uniprot:P0FIX4", "INHIBITS", "uniprot:P0FIX1", "910010", "SIGNOR-G10", sign="-1"),
]
JUDGED = {"910007"}
SIGNAL = {"P0FIX2": 24}          # FIXB carries a 24-residue signal peptide


def idx():
    out = {}
    for r in RECS:
        ref = r["evidence"]["db_record"] + (":ACTIVE_FORM" if r["relation"] == "ACTIVE_FORM" else "")
        out[ref] = {"ref": ref, "state": "ADMITTED", "stmt_id": r["stmt_id"], "swapped": False}
    return out


# ---------------------------------------------------------------- UniProt Signal feature records
def uniprot_entry(features):
    return json.dumps({"primaryAccession": "P0FIX2", "features": features})


SIG_ONE = uniprot_entry([{"type": "Signal", "location": {"start": {"value": 1, "modifier": "EXACT"}, "end": {"value": 24, "modifier": "EXACT"}}}])
SIG_TWO = uniprot_entry([{"type": "Signal", "location": {"start": {"value": 1}, "end": {"value": 20}}},
                         {"type": "Signal", "location": {"start": {"value": 1}, "end": {"value": 24}}}])
SIG_FUZZY = uniprot_entry([{"type": "Signal", "location": {"start": {"value": 1}, "end": {"value": 24, "modifier": "UNSURE"}}}])
SIG_NONE = uniprot_entry([{"type": "Chain", "location": {"start": {"value": 1}, "end": {"value": 300}}}])

# A canonical sequence with tyrosines at 30, 40 and 54 (1-based) and nowhere else, non-repetitive around each.
_BASE = "MKWVTFISLLFLFSSAPRGEDCLKHNQAGIWERTHCMLKDPAIGSMNRKTLEHQCAPFTIVDSGNLKRQEMHATWGCLDSPKENRMLA"
SEQ = "".join("Y" if i + 1 in (30, 40, 54) else c for i, c in enumerate(_BASE))
assert "Y" not in _BASE and [i + 1 for i, c in enumerate(SEQ) if c == "Y"] == [30, 40, 54]


# ---------------------------------------------------------------- R3: registry stand-ins
SEEDS = [
    {"check": "OK", "id": "uniprot:P0FIX1", "kind": "PROTEIN", "name": "FA1 (both isoforms): FIXA", "source": "SPEC_6_2", "symbol": "FIXA"},
    {"check": "OK", "id": "uniprot:P0FIX7", "kind": "PROTEIN", "name": "fixtin: FIXT1", "source": "SPEC_6_2", "symbol": "FIXT1"},
    {"check": "OK", "id": "uniprot:P0FIX8", "kind": "PROTEIN", "name": "fixtin: FIXT2", "source": "SPEC_6_2", "symbol": "FIXT2"},
    {"check": "QUARANTINED:UNRESOLVED", "id": None, "kind": "REGION", "name": "FXe", "source": "CIRCUIT"},
]
PROTEIN_NAMES = {"uniprot:P0FIX1": ["FIXA", "FixAlpha"], "uniprot:P0FIX2": ["FIXB", "FixBeta", "FIXZ9"],
                 "uniprot:P0FIX3": ["FIXC", "fixer kinase C"]}
FAMILIES = {"fam:FPLX:FIXFAM": ["FIXFAM", "Fix_family"]}
COMPOUNDS = {"chebi:99999": ["fixamine"], "chebi:99998": ["fixidine"], "chembl:CHEMBL0FIX": ["fixadol", "Fixadol hydrochloride"]}
REGIONS = [
    {"id": "UBERON:9000001", "label": "fixal striatum", "names": ["fixal striatum", "FS"]},
    {"id": "UBERON:9000002", "label": "striatum", "names": ["striatum"]},
    {"id": "UBERON:9000003", "label": "lateral fixum", "names": ["external fixum", "FXe", "fixum"]},
    {"id": "UBERON:9000004", "label": "medial fixum", "names": ["internal fixum", "FXi"]},
]
CELLS = [
    {"id": "CL:9000001", "label": "indirect fix neuron", "names": ["indirect fix neuron", "iFN", "D2-FN"]},
    {"id": "CL:9000002", "label": "fix neuron", "names": ["fix neuron", "FN"]},
]
READOUTS = {"construct:fix-hyperactivity": ["fixomotion", "fix activity", "fix stereotypy"],
            "construct:fix-dyskinesia": ["fix chewing", "fix stereotypy"]}


def guard(eid, name):
    """The guard stand-in: FIXZ9 is another gene's primary name; names under 3 characters are SHORT."""
    if len(name) < 3:
        return "SHORT"
    return "OTHER_GENE:P0FIXZ9" if name == "FIXZ9" else None


TITLE = "Fixadol and the fixal striatum"
ABSTRACT = ("Fixadol increased fixamine release in the fixal striatum. iFN firing rose after fixadol. "
            "Fixadol increased fixomotion. Chronic fixadol for 21 days up-regulated FIXB density in the FS; "
            "the change recovered within 2 weeks. FIXA phosphorylates FIXB at Thr-34.")


def ent(name, kind, place=None, measure=None, site=None):
    return {"name": name, "kind": kind, "place": place, "measure": measure, "site": site}


def stmt(subject, relation, obj, quote, state="GENERIC", regimen=None, reversal=None, polarity="SUPPORTS",
         claim="FINDING", system="IN_VIVO"):
    return {"subject": subject, "relation": relation, "object": obj, "state": state, "regimen": regimen,
            "reversal": reversal, "species": "fixrat", "system": system, "polarity": polarity, "claim_type": claim,
            "quote": quote}


REG_ACUTE = {"drug": "fixadol", "dose": "1 mg/kg", "duration": "", "route": "i.p."}
REG_CHRONIC = {"drug": "fixadol", "dose": "", "duration": "21 days", "route": ""}
PCLASS = {"tier": "T1", "source_class": "PRIMARY_PEER_REVIEWED"}

ESEARCH = json.dumps({"esearchresult": {"count": "1234", "idlist": ["910101", "910102", "910103"]}})
