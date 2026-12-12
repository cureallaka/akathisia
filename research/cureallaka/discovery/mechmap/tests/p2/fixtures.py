"""SYNTHETIC fixtures for tools/selftest_p2.py (HANDOFF-2026-10-05 T1 s4). Every id, name, PMID and
sentence here is invented for the tests and says FIX/FIXTURE; no number in them is data."""

# ---------------- UniProt (FakeLookups) ----------------
def up(acc, gene, taxon=9606, hgnc=None, reviewed=True, isoforms=None):
    return {"acc": acc, "gene": gene, "taxon": taxon, "reviewed": reviewed, "hgnc": [hgnc] if hgnc else [],
            "isoforms": isoforms or []}


UNIPROT = [
    up("PFIX01", "GENEA", hgnc="90001"), up("PFIX02", "GENEB", hgnc="90002"), up("PFIX03", "GENEC", hgnc="90003"),
    up("PFIX04", "GENED", hgnc="90004"), up("PFIX05", "GENEAMB", hgnc="90005"), up("PFIX06", "GENEAMB", hgnc="90006"),
    up("PFIX07", "SLC99A1", hgnc="90007"),
    up("MFIX01", "Genea", taxon=10090), up("MFIX09", "Genez", taxon=10090), up("MFIX08", "Geneamb", taxon=10090),
]

# ---------------- FamPlex (texts for FamPlex(texts=...)) ----------------
FAMPLEX = {
    "relations.csv": "\r\n".join([
        "HGNC,GENEC,isa,FPLX,FAMX", "HGNC,GENED,isa,FPLX,FAMX", "FPLX,FAMX,isa,FPLX,SUPERX", "HGNC,GENEB,isa,FPLX,SUPERX",
        "HGNC,GENEQ,isa,FPLX,FAMQ", "HGNC,GENEC,isa,FPLX,SIBY", "HGNC,GENEA,isa,FPLX,SIBY",
        "HGNC,GENEC,isa,FPLX,VBFAM", "HGNC,GENED,isa,FPLX,VBFAM", "HGNC,GENEAMB,isa,FPLX,VBFAM"]) + "\r\n",
    "entities.csv": "FAMX\r\nSUPERX\r\nFAMQ\r\nSIBY\r\nVBFAM\r\n",
    "equivalences.csv": "SIGNOR,SIGNOR-PF900,FAMX\r\nSIGNOR,SIGNOR-C900,SUPERX\r\n",
}

# ---------------- ChEMBL ----------------
MOLECULES = {
    "CHEMBLFIX1": {"molecule_chembl_id": "CHEMBLFIX1", "pref_name": "FIXDRUG", "max_phase": "4.0", "chebi_par_id": 9001,
                   "first_approval": 1990, "molecule_hierarchy": {"parent_chembl_id": "CHEMBLFIX1"}},
    "CHEMBLFIX2": {"molecule_chembl_id": "CHEMBLFIX2", "pref_name": "FIXPROBE", "max_phase": None, "chebi_par_id": 9002},
    "CHEMBLFIX3": {"molecule_chembl_id": "CHEMBLFIX3", "pref_name": "FIXNOCHEBI", "max_phase": "0", "chebi_par_id": None},
    "CHEMBLFIX4": {"molecule_chembl_id": "CHEMBLFIX4", "pref_name": "FIXLABELDRUG", "max_phase": "4.0", "chebi_par_id": None,
                   "first_approval": 2004, "molecule_hierarchy": {"parent_chembl_id": "CHEMBLFIX4"}},
}
CHEBI = {"9001": "fixdrug", "9002": "fixmolecule", "9003": "fixmetabolite", "9004": "fixsecondmessenger"}


def tgt(tid, ttype, comps, tax=9606, name=None):
    return {"target_chembl_id": tid, "target_type": ttype, "tax_id": tax, "pref_name": name or tid,
            "target_components": [{"accession": a} for a in comps]}


TARGETS = {t["target_chembl_id"]: t for t in [
    tgt("TFIX1", "SINGLE PROTEIN", ["PFIX01"]), tgt("TFIX2", "PROTEIN FAMILY", ["PFIX03", "PFIX04"]),
    tgt("TFIX3", "PROTEIN FAMILY", ["PFIX01", "PFIX02"], name="FIX family three"),
    tgt("TFIX4", "PROTEIN COMPLEX", ["PFIX01", "PFIX02"]), tgt("TFIX5", "ORGANISM", []),
    tgt("TFIX6", "SINGLE PROTEIN", ["MFIX01"], tax=10116), tgt("TFIX7", "SINGLE PROTEIN", ["PFIX07"]),
    tgt("TFIX8", "SINGLE PROTEIN", ["PFIX03"]), tgt("TFIX9", "PROTEIN FAMILY", ["PFIX02", "PFIX04"]),
]}
DOCUMENTS = {
    "DFIX1": {"document_chembl_id": "DFIX1", "pubmed_id": 90000001, "year": 2001},
    "DFIX2": {"document_chembl_id": "DFIX2", "pubmed_id": None, "year": 1999},
    "DFIX3": {"document_chembl_id": "DFIX3", "pubmed_id": 90000002, "year": 1995},
}
COMPLEXES = {"PFIX01": [{"complexAC": "CPX-FIX1", "complexName": "FIX complex", "organismName": "Homo sapiens; 9606",
                         "predictedComplex": False,
                         "interactors": [{"identifier": "PFIX01", "interactorType": "protein"},
                                         {"identifier": "PFIX02", "interactorType": "protein"},
                                         {"identifier": "CHEBI:29108", "interactorType": "small molecule"}]},
                        {"complexAC": "CPX-FIX2", "complexName": "FIX predicted", "organismName": "Homo sapiens; 9606",
                         "predictedComplex": True, "interactors": [{"identifier": "PFIX01", "interactorType": "protein"}]}]}

# ---------------- PubMed (passb records) ----------------
def pm(title, abstract, mesh, pubtypes=("Journal Article",), published="2001-01-01"):
    return {"title": title, "abstract": abstract, "mesh": list(mesh), "pubtypes": list(pubtypes), "published": published}


PUBMED = {
    "90000001": pm("FIXTURE title one", "FIXTURE: GENEA activates GENEC in rat striatum. GENEB binds fixmetabolite.",
                   ["Animals", "Rats", "Brain"]),
    "90000002": pm("FIXTURE title two", "FIXTURE: the fix kinase phosphorylates GENEB at threonine 34.",
                   ["Animals", "Mice"], published="1995-06-15"),
    "90000003": pm("FIXTURE title three", "FIXTURE: GENEA inhibits GENEB in hepatocytes.",
                   ["Animals", "Rats", "Hepatocytes", "Liver"]),
    "90000004": pm("FIXTURE akathisia title", "FIXTURE: this record is routed to the C side by its title.",
                   ["Humans"]),
    "90000005": pm("FIXTURE title five", "FIXTURE: unrelated abstract.", ["Humans", "Cell Line"],
                   pubtypes=("Journal Article", "Review")),
    "90000006": pm("FIXTURE title six", "FIXTURE: GENEA activates fixmetabolite.", ["Humans"],
                   pubtypes=("Randomized Controlled Trial",)),
}
PMC = {"PMCFIX1": {"status": 200, "body": "FIXTURE body: In neurons, FIXTURE: GENEC activates GENED strongly.", "licence": "http://creativecommons.org/licenses/by/4.0/"},
       "PMCFIX2": {"status": 200, "body": "FIXTURE body: nothing relevant here.", "licence": "cc0"}}


# ---------------- INDRA (pages for r2_indra.candidates) ----------------
def ag(name, **refs):
    return {"name": name, "db_refs": refs}


def ev(text, pmid, api="reach", cs="pubmed", sh=None, pmcid=None, negated=False, hypothesis=False):
    e = {"text": text, "pmid": pmid, "source_api": api, "annotations": {"content_source": cs},
         "epistemics": {"negated": negated, "hypothesis": hypothesis}, "source_hash": sh,
         "text_refs": {"PMID": pmid} | ({"PMCID": pmcid} if pmcid else {})}
    return e


A = ag("GENEA", UP="PFIX01", HGNC="90001")
B = ag("GENEB", UP="PFIX02", HGNC="90002")
C = ag("GENEC", UP="PFIX03", HGNC="90003")
D = ag("GENED", UP="PFIX04", HGNC="90004")
INDRA_STATEMENTS = {
    "1": {"type": "Activation", "subj": A, "obj": C, "evidence": [
        ev("FIXTURE: GENEA activates GENEC in rat striatum.", "90000001", sh=101),          # V1
        ev("FIXTURE: GENEA activates GENEC in rat striatum.", "90000001", api="sparser", sh=102),  # same sentence -> same stmt_id
        ev("FIXTURE: a sentence that is not in the abstract.", "90000001", sh=103),        # V4 QUOTE_NOT_IN_ABSTRACT
        ev("FIXTURE: GENEA activates GENEC (database).", "90000001", api="signor", sh=104),  # dropped (database)
        ev("FIXTURE: GENEA activates GENEC (odd reader).", "90000001", api="oddreader", sh=105),  # UNKNOWN_SOURCE
        ev("", "90000001", sh=106),                                                          # NO_TEXT
        ev("FIXTURE: GENEA does not activate GENEC.", "90000001", sh=107, negated=True),      # NEGATED
        ev("FIXTURE: GENEA may activate GENEC.", "90000001", sh=108, hypothesis=True),         # PROPOSAL (kept, V4)
    ]},
    "2": {"type": "Phosphorylation", "enz": A, "sub": B, "residue": "T", "position": "34", "evidence": [
        ev("FIXTURE: GENEA phosphorylates GENEB at T34.", "90000002", cs="elsevier", sh=201)]},   # V4 locus none
    "3": {"type": "Phosphorylation", "enz": A, "sub": B, "evidence": [ev("FIXTURE: GENEA phosphorylates GENEB.", "90000002", sh=301)]},  # NO_SITE
    "4": {"type": "Complex", "members": [C, A], "evidence": [ev("FIXTURE: GENEC binds GENEA.", "90000001", sh=401)]},  # FORMS_COMPLEX, ordered
    "5": {"type": "Complex", "members": [A, B, C], "evidence": [ev("FIXTURE: three bind.", "90000001", sh=501)]},     # NARY_COMPLEX
    "6": {"type": "Gef", "gef": A, "ras": B, "evidence": [ev("FIXTURE: gef.", "90000001", sh=601)]},                  # UNMAPPED
    "7": {"type": "Activation", "subj": None, "obj": B, "evidence": [ev("FIXTURE: something activates GENEB.", "90000001", sh=701)]},  # NO_SUBJECT
    "8": {"type": "Activation", "subj": ag("FIXDRUG", CHEBI="CHEBI:9001", CHEMBL="CHEMBLFIX1"), "obj": B,
          "evidence": [ev("FIXTURE: FIXDRUG activates GENEB.", "90000001", sh=801)]},                                # STATE_UNRESOLVED
    "9": {"type": "Inhibition", "subj": A, "obj": B, "evidence": [ev("FIXTURE: GENEA inhibits GENEB in hepatocytes.", "90000003", sh=901)]},  # V1 OUT_OF_SCOPE
    "10": {"type": "Activation", "subj": ag("Genez", UP="MFIX09"), "obj": B, "evidence": [ev("FIXTURE: Genez activates GENEB.", "90000001", sh=1001)]},  # NO_HUMAN_ORTHOLOGUE
    "11": {"type": "Activation", "subj": ag("Geneamb", UP="MFIX08"), "obj": B, "evidence": [ev("FIXTURE: Geneamb activates GENEB.", "90000001", sh=1101)]},  # AMBIGUOUS
    "12": {"type": "Activation", "subj": dict(A, mods=[{"mod_type": "phosphorylation", "residue": "T", "position": "34"},
                                                       {"mod_type": "phosphorylation", "residue": "S", "position": "45"}]), "obj": B,
           "evidence": [ev("FIXTURE: doubly phosphorylated GENEA activates GENEB.", "90000001", sh=1201)]},           # MULTI_MOD
    "13": {"type": "Activation", "subj": ag("FAMQ", FPLX="FAMQ"), "obj": B, "evidence": [ev("FIXTURE: FAMQ activates GENEB.", "90000001", sh=1301)]},  # NO_FAMILY_MEMBERS
    "14": {"type": "Activation", "subj": ag("thing", TEXT="thing"), "obj": B, "evidence": [ev("FIXTURE: thing activates GENEB.", "90000001", sh=1401)]},  # UNRESOLVED
    "15": {"type": "Activation", "subj": C, "obj": D, "evidence": [
        ev("FIXTURE: GENEC activates GENED strongly.", "90000001", cs="pmc_oa", pmcid="PMCFIX1", sh=1501),   # V2 (both endpoints VBFAM members)
        ev("FIXTURE: GENEC activates GENED, elsewhere.", "90000001", cs="pmc_oa", pmcid="PMCFIX2", sh=1502)]},  # V4 (checked, fails)
    "16": {"type": "Activation", "subj": A, "obj": B, "evidence": [ev("FIXTURE: GENEA activates GENEB.", "90000099", sh=1601)]},  # NOT_ROUTED
    "17": {"type": "Activation", "subj": A, "obj": B, "evidence": [ev("FIXTURE akathisia title", "90000004", sh=1701)]},           # side C
    "18": {"type": "Activation", "subj": A, "obj": ag("fixmetabolite", CHEBI="CHEBI:9003"), "evidence": [
        ev("FIXTURE: GENEA activates fixmetabolite.", "90000006", sh=1801)]},                                                     # V1 HUMAN RCT
    "19": {"type": "Activation", "subj": B, "obj": A, "evidence": [ev("FIXTURE: GENEB activates GENEA, from a cord pdf.", "90000001", cs="cord19_pdf", sh=1901)]},  # V4
    "20": {"type": "Activation", "subj": C, "obj": D, "evidence": [ev("FIXTURE: unchecked OA sentence.", "90000005", cs="manuscripts", sh=2001)]},  # V0 (no PMCID)
}

# ---------------- SIGNOR rows (r1_signor.rows_for) ----------------
def srow(a, ta, ida, dba, b, tb, idb, dbb, effect, mech, residue, tax, pmid, direct, sentence, sid, cell=""):
    return {"ENTITYA": a, "TYPEA": ta, "IDA": ida, "DATABASEA": dba, "ENTITYB": b, "TYPEB": tb, "IDB": idb, "DATABASEB": dbb,
            "EFFECT": effect, "MECHANISM": mech, "RESIDUE": residue, "SEQUENCE": "", "TAX_ID": tax, "CELL_DATA": cell,
            "TISSUE_DATA": "", "MODULATOR_COMPLEX": "", "TARGET_COMPLEX": "", "MODIFICATIONA": "", "MODASEQ": "",
            "MODIFICATIONB": "", "MODBSEQ": "", "PMID": pmid, "DIRECT": direct, "NOTES": "", "ANNOTATOR": "", "SENTENCE": sentence,
            "SIGNOR_ID": sid, "SCORE": "0.5"}


SIGNOR_ROWS = [
    srow("FAMX", "proteinfamily", "SIGNOR-PF900", "SIGNOR", "GENEB", "protein", "PFIX02", "UNIPROT", "up-regulates activity",
         "phosphorylation", "Thr34", "10090", "90000002", "t",
         "FIXTURE: an unrelated first part | FIXTURE: the fix kinase phosphorylates GENEB at threonine 34.", "SIGNOR-FIX1", "BTO:0000142"),
    srow("GENEA", "protein", "PFIX01", "UNIPROT", "GENEC", "protein", "PFIX03", "UNIPROT", "up-regulates activity", "binding", "",
         "9606", "90000001", "t", "FIXTURE: GENEA activates GENEC in rat striatum.", "SIGNOR-FIX2"),
    srow("GENEA", "protein", "PFIX01", "UNIPROT", "GENEB", "protein", "PFIX02", "UNIPROT", "up-regulates activity", "binding", "",
         "9606", "90000001", "f", "FIXTURE: indirect.", "SIGNOR-FIX3"),                                                    # INDIRECT_EFFECT
    srow("GENEA", "protein", "PFIX01", "UNIPROT", "GENEB", "protein", "PFIX02", "UNIPROT", "up-regulates activity",
         "chemical activation", "", "9606", "90000001", "t", "FIXTURE: unmapped.", "SIGNOR-FIX4"),                       # UNMAPPED
    srow("GENEA", "protein", "PFIX01", "UNIPROT", "GENEB", "protein", "PFIX02", "UNIPROT", "up-regulates activity",
         "phosphorylation", "", "-1", "90000001", "t", "FIXTURE: no site.", "SIGNOR-FIX5"),                              # NO_SITE
    srow("GENEB", "protein", "PFIX02", "UNIPROT", "fixmetabolite", "smallmolecule", "CHEBI:9003", "CHEBI", "form complex", "binding",
         "", "9606", "", "t", "FIXTURE: no pmid row.", "SIGNOR-FIX6"),                                                    # V4 (no PMID)
    srow("GENEA", "protein", "PFIX01", "UNIPROT", "Î²-fixin", "protein", "PFIX03", "UNIPROT", "down-regulates quantity by expression",
         "transcriptional regulation", "", "12345", "90000001", "t", "FIXTURE: GENEA represses Î²-fixin.", "SIGNOR-FIX7"),  # mis-encoded, quote_in_abstract false
    srow("FIXPHENO", "phenotype", "SIGNOR-PH900", "SIGNOR", "GENEB", "protein", "PFIX02", "UNIPROT", "up-regulates", "",
         "", "9606", "90000001", "t", "FIXTURE: phenotype.", "SIGNOR-FIX8"),                                              # UNMAPPED + UNRESOLVED
]

# ---------------- ChEMBL mechanisms (r1_chembl.mechanisms) and affinity lines ----------------
MECHANISMS = {
    "CHEMBLFIX1": [
        {"mec_id": 1, "action_type": "ANTAGONIST", "target_chembl_id": "TFIX1", "mechanism_refs": [
            {"ref_type": "PubMed", "ref_id": "90000002"}, {"ref_type": "PubMed", "ref_id": "90000001"}]},   # earliest PubMed date: 90000002
        {"mec_id": 2, "action_type": "INHIBITOR", "target_chembl_id": "TFIX7", "mechanism_refs": [{"ref_type": "DailyMed", "ref_id": "x"}]},  # INHIBITS_TRANSPORT, REGISTRY V3
        {"mec_id": 3, "action_type": "AGONIST", "target_chembl_id": "TFIX2", "mechanism_refs": [{"ref_type": "Wikipedia", "ref_id": "x"}]},   # family quant, V4
        {"mec_id": 4, "action_type": "RELEASING AGENT", "target_chembl_id": "TFIX1", "mechanism_refs": []},                                    # UNMAPPED
        {"mec_id": 5, "action_type": "ANTAGONIST", "target_chembl_id": "TFIX9", "mechanism_refs": [{"ref_type": "FDA", "ref_id": "x"}]},       # NO_QUANT
        {"mec_id": 6, "action_type": "ANTAGONIST", "target_chembl_id": "TFIX5", "mechanism_refs": [{"ref_type": "FDA", "ref_id": "x"}]},       # NON_PROTEIN_TARGET
    ],
}
AFFINITY = [
    {"chembl": "CHEMBLFIX1", "target_chembl_id": "TFIX1", "median_pchembl": 8.5, "n": 3, "document_chembl_ids": ["DFIX1", "DFIX3"]},
    {"chembl": "CHEMBLFIX1", "target_chembl_id": "TFIX7", "median_pchembl": 7.0, "n": 1, "document_chembl_ids": ["DFIX2"]},
    {"chembl": "CHEMBLFIX1", "target_chembl_id": "TFIX6", "median_pchembl": 6.0, "n": 1, "document_chembl_ids": ["DFIX1"]},
    {"chembl": "CHEMBLFIX1", "target_chembl_id": "TFIX8", "median_pchembl": 7.5, "n": 1, "document_chembl_ids": ["DFIX1"]},
]

# ---------------- seeds / mappings / V-B for the end-to-end build ----------------
SEEDS = {"rows": [
    {"seed_id": "A-CHEMBLFIX1", "id": "chembl:CHEMBLFIX1", "source": "A_SEED_DRUG", "check": "OK", "kind": "DRUG",
     "r2_queries": [], "signor_queries": []},
    {"seed_id": "H01", "id": "uniprot:PFIX01", "source": "SPEC_6_2", "check": "OK", "kind": "PROTEIN",
     "r2_queries": ["90001@HGNC"], "signor_queries": ["PFIX01"]},
]}
VB = {"links": [
    {"id": "VBF1", "subject": "uniprot:PFIX01", "object": "fam:FPLX:VBFAM", "relations": ["ACTIVATES"]},
    {"id": "VBF2", "subject": "fam:FPLX:VBFAM", "object": "uniprot:PFIX04", "relations": ["ACTIVATES"]},
]}
