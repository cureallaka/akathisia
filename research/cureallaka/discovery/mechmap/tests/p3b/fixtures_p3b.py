"""SYNTHETIC fixtures for tools/selftest_p3b.py (HANDOFF-2026-10-06d T1 s2). Every id, accession (P0FIX...), ChEMBL id
(CHEMBL0FIX...), ontology id (UBERON:90000xx, CL:90000xx), PMID (92xxxx), name and sentence below is invented for the
test; nothing comes from a corpus, a paper or a database. The registry's own rules (receptor codes, marker keys, the
MSN grammar, the class table) are used as registered, mapped to invented ids."""
import r3b_resolve as rb
from mmlib import load_registry

REG = load_registry("r3-resolution-v2.json")


def _receptor_rows():
    out = []
    for r in rb.receptor_rows(REG):
        out.append(dict(r, state="OK", reason=None, id="uniprot:P0FIX" + r["symbol"], accession="P0FIX" + r["symbol"]))
    return out


CHECK = {
    "schema": "mechmap/p3b/tables-check/v1",
    "chembl": {"chembl_db_version": "ChEMBL_FIX", "chembl_release_date": "2001-01-01"},
    "receptor_table": _receptor_rows(),
    "marker_table": [
        {"key": "c-fos", "symbol": "FOS", "state": "OK", "reason": None, "id": "uniprot:P0FIXFOS", "accession": "P0FIXFOS"},
        {"key": "deltafosb", "symbol": "FOSB", "state": "OK", "reason": None, "id": "uniprot:P0FIXFOSB", "accession": "P0FIXFOSB"},
        {"key": "dat", "symbol": "SLC6A3", "state": "DROPPED", "reason": "MULTIPLE_ENTRIES", "id": None, "accession": None},
    ],
    "family_markers": [{"key": "ERK1/2", "state": "OK", "reason": None, "id": "fam:FPLX:FIXERK"},
                       {"key": "CaMKII", "state": "DROPPED", "reason": "FAMPLEX_NOT_LISTED", "id": None}],
    "adjective_table": [
        {"key": "striatal", "target": "striatum", "state": "OK", "reason": None, "id": "UBERON:9000002", "via": "V1_NORM", "label": None},
        {"key": "cortical", "target": "cerebral cortex", "state": "OK", "reason": None, "id": "UBERON:9000010", "via": "OLS4_UBERON",
         "label": "fixal cortex"},
        {"key": "hippocampal", "target": "hippocampus", "state": "DROPPED", "reason": "NO_TERM", "id": None, "via": None, "label": None},
    ],
    "abbreviation_table": [
        {"key": "pfc", "target": "prefrontal cortex", "state": "OK", "reason": None, "id": "UBERON:9000020", "via": "OLS4_UBERON",
         "label": "fixal prefrontal cortex"},
    ],
    "cl_ids": [
        {"id": "CL:0000540", "expected_label": "neuron", "state": "OK", "reason": None, "label": "neuron"},
        {"id": "CL:0000617", "expected_label": "GABAergic neuron", "state": "OK", "reason": None, "label": "GABAergic neuron"},
        {"id": "CL:0000108", "expected_label": "cholinergic neuron", "state": "OK", "reason": None, "label": "cholinergic neuron"},
        {"id": "CL:4023026", "expected_label": "direct pathway medium spiny neuron", "state": "OK", "reason": None,
         "label": "direct pathway medium spiny neuron"},
        {"id": "CL:4023029", "expected_label": "indirect pathway medium spiny neuron", "state": "OK", "reason": None,
         "label": "indirect pathway medium spiny neuron"},
        {"id": "CL:1001474", "expected_label": "medium spiny neuron", "state": "DROPPED", "reason": "LABEL_MISMATCH", "label": "fix"},
    ],
    "counts": {},
}

UNIVERSE = {"drugs": [{"chembl": "CHEMBL0FIXU", "label": "fixuniverse", "names": ["FIXUNIVERSE", "Fixuni"]},
                      {"chembl": "CHEMBL0FIXV", "label": "fixvee", "names": ["fixshared"]},
                      {"chembl": "CHEMBL0FIXW", "label": "fixdoubleu", "names": ["fixshared"]}]}
R2_SMALL = {"chebi:99999", "chebi:99998"}


class FakeWeb:
    """Stands in for r3b_resolve.Web: canned answers for invented names; `calls` records every lookup."""

    def __init__(self):
        self.calls = []
        self.labels = {}

    def _stop(self, q):
        if "fixcapped" in q:
            raise rb.LookupStop("LOOKUP_CAP")
        if "fixbroken" in q:
            raise rb.LookupStop("LOOKUP_FAILED")

    def chembl(self, spellings, drug_norm):
        self.calls.append(("chembl", tuple(spellings)))
        out = set()
        for s in spellings:
            self._stop(s)
            out |= {"fixparentol": {"chembl:CHEMBL0FIXP"}, "fixtwol": {"chembl:CHEMBL0FIXA", "chembl:CHEMBL0FIXB"},
                    "fx-1234": {"chembl:CHEMBL0FIXC"}}.get(s, set())
        return out

    def chembl_label(self, cid):
        return "LABEL-" + cid.split(":", 1)[1]

    def uniprot_gene(self, name):
        self.calls.append(("uniprot", name))
        self._stop(name)
        prim = {"fixgene": {"P0FIXG": "FIXGENE"}, "fixprim": {"P0FIXP1": "FIXPRIM"}}.get(name, {})
        syn = {"fixsyn": {"P0FIXS": "FIXS1"}, "fixdup": {"P0FIXD1": "FIXD1", "P0FIXD2": "FIXD2"},
               "fixprim": {"P0FIXP2": "OTHERFIX"}}.get(name, {})
        return prim, syn

    def ols(self, forms, n, ontology):
        self.calls.append(("ols", ontology, n))
        self._stop(n)
        if ontology == "uberon":
            return {"fixal cortex": {"UBERON:9000010": ("fixal cortex", "iri:10")},
                    "fixal liver": {"UBERON:9000011": ("fixal liver", "iri:11")},
                    "fixal twin": {"UBERON:9000012": ("fixal twin a", "iri:12"), "UBERON:9000013": ("fixal twin b", "iri:13")},
                    "fixal nucleus": {"UBERON:9000014": ("fixal nucleus", "iri:14")}}.get(n, {})
        return {"fix glia": {"CL:9000050": ("fix glia", "iri:50")}}.get(n, {})

    def under_brain(self, iri):
        return iri != "iri:11"

    def ols_term(self, oid):
        return {"CL:0000540": ("neuron", False), "CL:0000617": ("GABAergic neuron", False),
                "CL:0000108": ("cholinergic neuron", True)}.get(oid)

    def chembl_status(self):
        return {"chembl_db_version": "ChEMBL_FIX", "chembl_release_date": "2001-01-01"}

    def uniprot_symbol(self, symbol):
        return {"DRD2": [("P0FIXD2R", "DRD2")], "FOS": [("P0FIXFOS", "FOS")], "SLC6A3": [("P0FIXA", "SLC6A3"), ("P0FIXB", "SLC6A3")]}.get(symbol, [])


class FakeFamPlex:
    entities = {"FIXERK", "CAMK2_complex"}
    equiv = [("BEL", "ERK1/2", "FIXERK"), ("BEL", "Fix Family", "FIXERK"), ("IP", "IPR0", "CAMK2_complex")]


TITLE = "Fixadol, D2 receptors (D2R) and fixal locomotor activity (FLA)"
ABSTRACT = ("Medium spiny neurons (MSNs) of the fixal striatum express D2R. Fixadol increased fixal locomotor activity "
            "(FLA) and c-Fos in striatal neurons. Fixgene levels rose.")
