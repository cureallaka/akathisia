"""SYNTHETIC fixtures for tools/selftest_p2d.py (HANDOFF-2026-10-06 T1 s2). Every entity, accession, PMID, sentence
and record below is invented for the test (FIX names, P0FIX accessions, PMIDs 9xxxxx); nothing comes from a corpus,
a paper or a database."""
import json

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
# acc -> (primary gene names, registered names), as names.parse_uniprot_names returns them
UNI = {
    "P0FIX1": (["FIXA"], ["FIXA", "FixAlpha", "Fix-alpha kinase", "FA"]),
    "P0FIX2": (["FIXB"], ["FIXB", "FixBeta", "FIXZ9"]),
    "P0FIX3": (["FIXC"], ["FIXC"]),
    "P0FIX4": (["FIXD"], ["FIXD", "Dfix"]),
}
# lower-cased name -> accessions whose primary gene name it is (FIXZ9 is another gene's primary name)
OWNERS = {"fixa": ["P0FIX1"], "fixb": ["P0FIX2"], "fixc": ["P0FIX3"], "fixd": ["P0FIX4"], "fixalpha": [], "fixbeta": [],
          "fixz9": ["P0FIXZ9"], "fix-alpha kinase": [], "dfix": [], "fixfam": [], "fixamine": [], "fix_family": []}


def uniprot_search_json(entries):
    """A UniProt search response: entries = [(accession, primary, synonyms, recommended full, short names)]."""
    res = []
    for acc, prim, syn, full, short in entries:
        res.append({"primaryAccession": acc,
                    "genes": [{"geneName": {"value": prim}, "synonyms": [{"value": s} for s in syn]}],
                    "proteinDescription": {"recommendedName": {"fullName": {"value": full},
                                                               "shortNames": [{"value": s} for s in short]},
                                           "alternativeNames": [{"fullName": {"value": full + " alt"}}]}})
    return json.dumps({"results": res})


def guard_json(pairs):
    """A gene_exact search response: pairs = [(accession, primary gene name)]."""
    return json.dumps({"results": [{"primaryAccession": a, "genes": [{"geneName": {"value": g}}]} for a, g in pairs]})


PUBMED_XML = """<?xml version="1.0"?>
<PubmedArticleSet>
<PubmedArticle><MedlineCitation><PMID>900001</PMID><Article><ArticleTitle>FIXTURE title one</ArticleTitle></Article></MedlineCitation>
<PubmedData><ArticleIdList><ArticleId IdType="pubmed">900001</ArticleId><ArticleId IdType="pmc">PMC9000001</ArticleId></ArticleIdList>
<ReferenceList><Reference><ArticleIdList><ArticleId IdType="pmc">PMC1111111</ArticleId></ArticleIdList></Reference></ReferenceList></PubmedData></PubmedArticle>
<PubmedArticle><MedlineCitation><PMID>900002</PMID><Article><ArticleTitle>FIXTURE title two</ArticleTitle></Article></MedlineCitation>
<PubmedData><ArticleIdList><ArticleId IdType="pubmed">900002</ArticleId></ArticleIdList>
<ReferenceList><Reference><ArticleIdList><ArticleId IdType="pmc">PMC2222222</ArticleId></ArticleIdList></Reference></ReferenceList></PubmedData></PubmedArticle>
</PubmedArticleSet>"""

PMC_XML = """<?xml version="1.0"?>
<pmc-articleset>
<article><front><article-meta><article-id pub-id-type="pmc">PMC9000001</article-id></article-meta></front>
<body><sec><title>Results</title>
<p>FIXTURE opening. FIXA binds FIXB in cells (see Fig. 1. Panel A). The <italic>FIXA</italic> kinase phosphorylates FIXB. a lower-case start stays.</p>
<p>Unrelated paragraph about FIXD? Yes! FIXB is activated by FixAlpha. FIXA and FIXB again here.</p>
<list><list-item><p>FIXA and FIXB in a list.</p></list-item></list>
<p>Outer FIXA paragraph <list><list-item><p>nested FIXB</p></list-item></list> end.</p>
</sec></body></article>
<article><front><article-meta><article-id pub-id-type="pmc">PMC9000003</article-id></article-meta></front>
<!-- no body: not in the open-access set --></article>
</pmc-articleset>"""


def row(sid, a, b, pmid, sentence, mechanism="", effect="up-regulates", residue="", typea="protein"):
    return {"SIGNOR_ID": sid, "ENTITYA": a, "ENTITYB": b, "PMID": pmid, "SENTENCE": sentence, "MECHANISM": mechanism,
            "EFFECT": effect, "RESIDUE": residue, "SEQUENCE": "", "TYPEA": typea}


def rec(stmt_id, subj, rel, obj, pmid, sid, sign=None, site=None, ver="V3", scope="NOT_ASSESSED"):
    return {"stmt_id": stmt_id, "subject": {"id": subj}, "relation": rel, "object": {"id": obj}, "sign": sign,
            "mechanism": {"site": site, "via": None}, "side": "B",
            "evidence": {"db_record": "signor:" + sid, "pmid": pmid, "verification": ver, "quote": ""},
            "extraction": {"tool": "signor_getdata", "route": "R1"},
            "labels": {"claim_type": "FINDING"}, "system_state": {"state": "GENERIC"},
            "context": {"scope": scope, "species": "NOT_STATED"}}


# Calibration fixture: rows, statements, signor-index. Expected frame steps are asserted in the self-test.
ROWS = [
    row("SIGNOR-F1", "FIXA", "FIXB", "900101", "FixAlpha activates FIXB in cells. | An unrelated part."),
    row("SIGNOR-F2", "FIXA", "FIXC", "900102", "FIXA inhibits FIXC."),
    row("SIGNOR-F3", "FIXB", "FIXA", "900103", "FIXB increases FIXA protein levels."),
    row("SIGNOR-F4", "FIXA", "FIXB", "900104", "FIXA may activate FIXB."),                     # hedged
    row("SIGNOR-F5", "FIXA", "FIXC", "900105", "FIXA activates a partner."),                   # FIXC not named
    row("SIGNOR-F6", "FIXA", "FIXB", "900106", "FIXA phosphorylates FIXB at Ser9, which activates FIXB.",
        mechanism="phosphorylation", effect="up-regulates activity", residue="Ser9"),
    row("SIGNOR-F7", "FIXC", "FIXB", "900107", "FIXC is bound to FIXB (FIXZ9)."),
    row("SIGNOR-F8", "FIXA", "FIXB", "900108", "FIXA binds FIXZ9.", effect="form complex"),    # FIXZ9 is another gene's name
    row("SIGNOR-F9", "FIXA", "FIXC", "900109", "FIXA activates FIXC.", ),                      # judged PMID (not fresh)
    row("SIGNOR-F10", "FIXA", "FIXB", "900110", "FIXA activates FIXB."),                       # V2 (not V3)
    row("SIGNOR-F11", "FIXFAM", "FIXD", "900111", "Fix_family members FIXC and FIXA suppress Dfix."),
    row("SIGNOR-F12", "FIXA", "FIXC", "900112", "FIXA phosphorylates FIXC.", mechanism="phosphorylation",
        residue="Thr5"),                                                                        # site not named (C2)
    row("SIGNOR-F13", "FIXB", "FIXC", "900113", "FIXB activation of FIXC suggests a link."),   # hedge stem only (C1)
]
RECS = [
    rec("S-F1", "uniprot:P0FIX1", "ACTIVATES", "uniprot:P0FIX2", "900101", "SIGNOR-F1"),
    rec("S-F2", "uniprot:P0FIX1", "INHIBITS", "uniprot:P0FIX3", "900102", "SIGNOR-F2"),
    rec("S-F3", "uniprot:P0FIX2", "INCREASES_AMOUNT", "uniprot:P0FIX1", "900103", "SIGNOR-F3"),
    rec("S-F4", "uniprot:P0FIX1", "ACTIVATES", "uniprot:P0FIX2", "900104", "SIGNOR-F4"),
    rec("S-F5", "uniprot:P0FIX1", "ACTIVATES", "uniprot:P0FIX3", "900105", "SIGNOR-F5"),
    rec("S-F6", "uniprot:P0FIX1", "PHOSPHORYLATES", "uniprot:P0FIX2", "900106", "SIGNOR-F6", site=None),
    rec("S-F6A", "uniprot:P0FIX2@S9:p", "ACTIVE_FORM", "uniprot:P0FIX2", "900106", "SIGNOR-F6", sign="+1"),
    rec("S-F7", "uniprot:P0FIX3", "FORMS_COMPLEX", "uniprot:P0FIX2", "900107", "SIGNOR-F7"),
    rec("S-F8", "uniprot:P0FIX1", "FORMS_COMPLEX", "uniprot:P0FIX2", "900108", "SIGNOR-F8"),
    rec("S-F9", "uniprot:P0FIX1", "ACTIVATES", "uniprot:P0FIX3", "900109", "SIGNOR-F9"),
    rec("S-F10", "uniprot:P0FIX1", "ACTIVATES", "uniprot:P0FIX2", "900110", "SIGNOR-F10", ver="V2"),
    rec("S-F11", "fam:FPLX:FIXFAM", "INHIBITS", "uniprot:P0FIX4", "900111", "SIGNOR-F11"),
    rec("S-F12", "uniprot:P0FIX1", "PHOSPHORYLATES", "uniprot:P0FIX3", "900112", "SIGNOR-F12", site="T5"),
    rec("S-F13", "uniprot:P0FIX2", "ACTIVATES", "uniprot:P0FIX3", "900113", "SIGNOR-F13"),
]
JUDGED = {"900109"}


def idx():
    out = {}
    for r in RECS:
        ref = r["evidence"]["db_record"] + (":ACTIVE_FORM" if r["relation"] == "ACTIVE_FORM" else "")
        out[ref] = {"ref": ref, "state": "ADMITTED", "stmt_id": r["stmt_id"], "swapped": False}
    return out
