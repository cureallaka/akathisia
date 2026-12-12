"""Offline self-test for the P2 tools (HANDOFF-2026-10-05 T1 s4) on the SYNTHETIC fixtures in tests/p2/.

    py -B discovery/mechmap/tools/selftest_p2.py      # -> "selftest PASS"

Covers: P6 resolution order, family closure and member matching with no sibling step, protein states,
orthologue mapping and each quarantine path; the P7-P9 mapping rows and every quarantine reason (through
a fake-world store build); the P10 tag rules and the quote rule (mis-encoded characters, NFKC); the
projection, stmt_id stability and store --check (two builds, byte for byte); V-B matching (EXACT, FAMILY,
PARTIAL, NOISE); calibration corruptions and the V-A draw (seed, per-PMID cap); the panel's
statement-check mapping and quote source (tools/panel/selftest-p2.mjs, with quote-rule parity).
The network is off (net.py offline): any request would fail the test.
"""
import copy
import json
import os
import random
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(MM, "tests", "p2"))
import net  # noqa: E402

net.set_offline(True)
import fixtures as F  # noqa: E402
import items as it  # noqa: E402
import make_sc_calibration as cal  # noqa: E402
import mappings  # noqa: E402
import passb  # noqa: E402
import r1_chembl  # noqa: E402
import r1_signor  # noqa: E402
import r2_indra  # noqa: E402
import resolve  # noqa: E402
import store  # noqa: E402
import va  # noqa: E402
import validate  # noqa: E402
import vb  # noqa: E402
from famplex import FamPlex  # noqa: E402
from mmlib import stmt_id  # noqa: E402

FAILS = []
N = [0]


def check(cond, what):
    N[0] += 1
    if not cond:
        FAILS.append(what)
        print("FAIL:", what)


class FakeLookups(resolve.Lookups):
    def __init__(self):
        super().__init__()
        self.acc = {e["acc"]: e for e in F.UNIPROT}

    def prefetch_accessions(self, accs):
        pass

    def prefetch_genes(self, symbols):
        pass

    def prefetch_molecules(self, ids):
        pass

    def prefetch_targets(self, ids):
        pass

    def prefetch_documents(self, ids):
        pass

    def accession(self, a):
        return self.acc.get(a.split("-")[0])

    def human_by_gene(self, symbol):
        s = (symbol or "").upper()
        return sorted((e for e in F.UNIPROT if e["gene"].upper() == s and e["taxon"] == 9606 and e["reviewed"]), key=lambda e: e["acc"])

    def molecule(self, mid):
        return F.MOLECULES.get(mid)

    def target(self, tid):
        return F.TARGETS.get(tid)

    def document(self, did):
        return F.DOCUMENTS.get(did)

    def complexes(self, acc):
        return F.COMPLEXES.get(acc, [])

    def ols4_search(self, ontology, name):
        return []

    def chebi_label(self, n):
        return F.CHEBI.get(str(n))


def resolver():
    return resolve.Resolver(FakeLookups(), FamPlex(texts=F.FAMPLEX), aliases=[])


def q_reason(fn):
    try:
        fn()
    except resolve.Quarantine as q:
        return q.reason
    return None


# ---------------------------------------------------------------- P6
def test_resolution():
    r = resolver()
    A, B = F.A, F.B
    check(r.indra_agent(A) == ("uniprot:PFIX01", None), "UP (human) first")
    check(r.indra_agent(dict(A, db_refs={"UP": "PFIX01", "HGNC": "90001", "FPLX": "FAMX"}))[0] == "uniprot:PFIX01", "UP beats FPLX")
    check(r.indra_agent({"name": "GENEB", "db_refs": {"HGNC": "90002"}})[0] == "uniprot:PFIX02", "HGNC -> UniProt")
    check(r.indra_agent({"name": "Genea", "db_refs": {"UP": "MFIX01"}})[0] == "uniprot:PFIX01", "non-human UP -> human orthologue")
    check(r.entities["uniprot:PFIX01"]["resolved_by"] in ("INDRA:UP", "ORTHOLOGUE:MFIX01"), "orthologue entity recorded")
    check(q_reason(lambda: r.indra_agent({"name": "Genez", "db_refs": {"UP": "MFIX09"}})) == "NO_HUMAN_ORTHOLOGUE", "NO_HUMAN_ORTHOLOGUE")
    check(q_reason(lambda: r.indra_agent({"name": "Geneamb", "db_refs": {"UP": "MFIX08"}})) == "AMBIGUOUS", "AMBIGUOUS orthologue")
    fam, _ = r.indra_agent({"name": "FAMX", "db_refs": {"FPLX": "FAMX"}})
    check(fam == "fam:FPLX:FAMX" and r.entities[fam]["members"] == ["uniprot:PFIX03", "uniprot:PFIX04"], "FPLX family + members")
    check(r.fp.closure("SUPERX") == ["GENEB", "GENEC", "GENED"], "isa closure through a sub-family")
    check(q_reason(lambda: r.indra_agent({"name": "FAMQ", "db_refs": {"FPLX": "FAMQ"}})) == "NO_FAMILY_MEMBERS", "NO_FAMILY_MEMBERS")
    check(q_reason(lambda: r.indra_agent({"name": "X", "db_refs": {"FPLX": "NOTAFAM"}})) == "UNRESOLVED", "FPLX name not in entities.csv")
    check(r.indra_agent({"name": "d", "db_refs": {"CHEBI": "CHEBI:9002", "CHEMBL": "CHEMBLFIX1"}})[0] == "chembl:CHEMBLFIX1", "max_phase >= 1 -> drug")
    check(r.indra_agent({"name": "m", "db_refs": {"CHEBI": "CHEBI:9002", "CHEMBL": "CHEMBLFIX2"}})[0] == "chebi:9002", "max_phase None -> chebi")
    check(r.indra_agent({"name": "m", "db_refs": {"CHEBI": "CHEBI:9003"}})[0] == "chebi:9003", "CHEBI only")
    check(q_reason(lambda: r.indra_agent({"name": "n", "db_refs": {"CHEMBL": "CHEMBLFIX3"}})) == "UNRESOLVED", "no ChEBI for a non-drug")
    st = dict(A, mods=[{"mod_type": "phosphorylation", "residue": "T", "position": "34", "is_modified": True}])
    check(r.indra_agent(st)[0] == "uniprot:PFIX01@T34:p", "protein state id")
    check(r.entities["uniprot:PFIX01@T34:p"]["label"] == "GENEA phosphorylated at T34", "state label")
    two = dict(A, mods=[{"mod_type": "phosphorylation", "residue": "T", "position": "34"}, {"mod_type": "phosphorylation", "residue": "S", "position": "45"}])
    check(q_reason(lambda: r.indra_agent(two)) == "MULTI_MOD", "MULTI_MOD")
    check(q_reason(lambda: r.indra_agent(dict(A, mods=[{"mod_type": "ubiquitination"}]))) == "UNRESOLVED", "other single modification")
    check(q_reason(lambda: r.indra_agent(dict(A, mutations=[{"position": "1"}]))) == "UNRESOLVED", "mutation")
    check(q_reason(lambda: r.indra_agent({"name": "t", "db_refs": {"TEXT": "t"}})) == "UNRESOLVED", "TEXT only")
    check(r.indra_agent({"name": "go", "db_refs": {"GO": "GO:0000001"}})[0] == "GO:0000001", "GO term")
    check(r.signor_entity("GENEB", "protein", "PFIX02", "UNIPROT")[0] == "uniprot:PFIX02", "SIGNOR UNIPROT")
    check(r.signor_entity("FAMX", "proteinfamily", "SIGNOR-PF900", "SIGNOR")[0] == "fam:FPLX:FAMX", "SIGNOR family via FamPlex equivalence")
    check(q_reason(lambda: r.signor_entity("Y", "proteinfamily", "SIGNOR-PF901", "SIGNOR")) == "NO_FAMILY_MEMBERS", "SIGNOR family without equivalence")
    check(r.signor_entity("m", "smallmolecule", "CHEBI:9003", "CHEBI")[0] == "chebi:9003", "SIGNOR CHEBI")
    check(q_reason(lambda: r.signor_entity("p", "phenotype", "SIGNOR-PH1", "SIGNOR")) == "UNRESOLVED", "SIGNOR phenotype")
    check(r.chembl_target("TFIX1") == (r.entities["uniprot:PFIX01"], "HUMAN"), "ChEMBL SINGLE PROTEIN")
    check(r.chembl_target("TFIX2")[0]["id"] == "fam:FPLX:FAMX", "ChEMBL family with an FPLX member set -> FPLX id")
    check(r.chembl_target("TFIX3")[0]["id"] == "fam:CHEMBL:TFIX3", "ChEMBL family otherwise -> fam:CHEMBL")
    check(r.chembl_target("TFIX4")[0]["id"] == "cx:CPX-FIX1", "ChEMBL complex -> unique curated Complex Portal match")
    check(q_reason(lambda: r.chembl_target("TFIX5")) == "NON_PROTEIN_TARGET", "NON_PROTEIN_TARGET")
    e, sp = r.chembl_target("TFIX6")
    check(e["id"] == "uniprot:PFIX01" and sp == "RAT", "rat target -> human orthologue, species RAT")
    check(resolve.site_code("Thr", "34") == "T34" and resolve.signor_site("Ser102") == "S102" and resolve.signor_site("") is None, "site codes")


# ---------------------------------------------------------------- P10 and the quote rule
def test_tags_and_quotes():
    p10 = mappings.P10
    T = lambda mesh, pt=("Journal Article",): (passb.tag_species(mesh, p10), passb.tag_system(mesh, list(pt), p10), passb.tag_scope(mesh, p10))  # noqa: E731
    check(T(["Animals", "Rats", "Brain"]) == ("RAT", "IN_VIVO", "IN_SCOPE"), "rat in vivo")
    check(T(["Humans", "Cell Line, Tumor", "Neoplasms"]) == ("CELL_LINE_HUMAN", "IN_VITRO_CELL_LINE", "OUT_OF_SCOPE"), "human cell line, neoplasm")
    check(T(["Mice", "Rats"])[0] == "NOT_STATED", "two species classes -> NOT_STATED")
    check(T(["Humans"], ("Randomized Controlled Trial",))[:2] == ("HUMAN", "HUMAN"), "human clinical")
    check(T(["Humans"])[1] == "NOT_STATED", "human, no clinical type -> NOT_STATED system")
    check(T(["Liver", "Neurons"])[2] == "IN_SCOPE", "a keep term wins")
    check(T(["Cells, Cultured", "Rats"])[1] == "PRIMARY_CULTURE", "primary culture")
    check(T(["In Vitro Techniques", "Rats"])[1] == "SLICE", "slice")
    check(T(["Macaca mulatta"])[0] == "NONHUMAN_PRIMATE", "primate")
    check(T(["CHO Cells", "Cricetinae"])[0] == "CELL_LINE_NONHUMAN", "non-human cell line")
    cases = [
        ("PDE10A hydrolyses cAMP", "In striatum, PDE10A hydrolyses cAMP and cGMP.", True),
        ("pde10a-hydrolyses  CAMP", "In striatum, PDE10A hydrolyses cAMP and cGMP.", True),
        ("PDE10A cAMP", "In striatum, PDE10A hydrolyses cAMP and cGMP.", False),
        ("PDE10", "PDE10A hydrolyses cAMP", False),
        ("Î²-arrestin binds DRD2", "β-arrestin binds DRD2", False),
        ("Î²-arrestin binds DRD2", "here Î²-arrestin binds DRD2 too", True),
        ("fibroblast growth", "ﬁbroblast growth factor", True),
        ("", "anything", False),
        ("—", "a — b", False),
    ]
    for q, t, want in cases:
        check(passb.quote_passes(q, t) == want, f"quote rule {q[:24]!r}")
    return [{"quote": q, "target": t, "python": passb.quote_passes(q, t)} for q, t, _ in cases]


# ---------------------------------------------------------------- P7-P9 rows
def test_mapping_rows():
    mp = r1_signor.map_pair
    check(mp("up-regulates activity", "phosphorylation", True) == ("PHOSPHORYLATES", None), "SIGNOR phospho with residue")
    check(mp("up-regulates activity", "phosphorylation", False) == (None, "NO_SITE"), "SIGNOR phospho without residue")
    check(mp("down-regulates quantity by destabilization", "phosphorylation", True)[0] == "PHOSPHORYLATES", "phospho whatever the EFFECT")
    check(mp("up-regulates activity", "dephosphorylation", True)[0] == "DEPHOSPHORYLATES", "dephospho")
    check(mp("up-regulates activity", "binding", False)[0] == "ACTIVATES", "activity/binding")
    check(mp("down-regulates activity", "", False)[0] == "INHIBITS", "activity/empty")
    check(mp("up-regulates activity", "guanine nucleotide exchange factor", False)[0] == "ACTIVATES", "GEF")
    check(mp("up-regulates quantity by expression", "transcriptional regulation", False)[0] == "EXPRESSION_UP", "expression")
    check(mp("down-regulates", "transcriptional regulation", False)[0] == "EXPRESSION_DOWN", "transcriptional regulation")
    check(mp("up-regulates quantity by stabilization", "binding", False)[0] == "INCREASES_AMOUNT", "quantity otherwise")
    check(mp("down-regulates quantity", "cleavage", False)[0] == "DECREASES_AMOUNT", "quantity otherwise (down)")
    check(mp("form complex", "binding", False)[0] == "FORMS_COMPLEX", "form complex")
    check(mp("up-regulates activity", "chemical activation", False) == (None, "UNMAPPED"), "uncovered mechanism")
    check(mp("up-regulates", "binding", False) == (None, "UNMAPPED"), "plain up-regulates")
    check(mappings.CHEMBL_RULES.get("PARTIAL AGONIST") == "PARTIAL_AGONIZES" and "RELEASING AGENT" not in mappings.CHEMBL_RULES, "ChEMBL rows")
    tmap = mappings.INDRA_TYPES
    mk = lambda s: r2_indra.make(s, "h", s["evidence"][0], "T", tmap)  # noqa: E731
    S = F.INDRA_STATEMENTS
    check(mk(S["1"])["relation"] == "ACTIVATES" and mk(S["1"])["locus"] == "ABSTRACT", "Activation, pubmed -> ABSTRACT")
    check(mk(S["2"])["site"] == "T34" and mk(S["2"])["locus"] == "V4", "Phosphorylation site; elsevier -> V4")
    check(mk(S["3"])["map_reason"] == "NO_SITE", "Phosphorylation without site")
    check(mk(S["4"])["relation"] == "FORMS_COMPLEX", "binary Complex")
    check(mk(S["5"])["map_reason"] == "NARY_COMPLEX", "n-ary Complex")
    check(mk(S["6"])["map_reason"] == "UNMAPPED", "other type")
    check(mk(S["7"])["map_reason"] == "NO_SUBJECT", "no subject")
    check(mk(S["15"])["locus"] == "OA_FULLTEXT", "pmc_oa -> OA_FULLTEXT")
    h = r2_indra.make(S["1"], "h", S["1"]["evidence"][7], "T", tmap)
    check(h["claim_type"] == "PROPOSAL", "hypothesis -> PROPOSAL")


# ---------------------------------------------------------------- fake-world store build
def patch_world():
    saved = []

    def setp(mod, name, val):
        saved.append((mod, name, getattr(mod, name)))
        setattr(mod, name, val)
    setp(r1_chembl, "mechanisms", lambda d: copy.deepcopy(F.MECHANISMS.get(d, [])))
    setp(r1_chembl, "affinity_lines", lambda drugs: [dict(a) for a in F.AFFINITY if a["chembl"] in set(drugs)])
    setp(r1_signor, "rows_for", lambda q: ([dict(r) for r in F.SIGNOR_ROWS], 200) if q == "PFIX01" else ([], 200))
    setp(r2_indra, "walk", lambda q: iter([(0, {"statements": copy.deepcopy(F.INDRA_STATEMENTS)})]) if q == "90001@HGNC" else iter([]))
    maps = mappings.build(F.SEEDS)
    reg = {"seeds-v1.json": F.SEEDS, "mappings-v1.json": maps}
    orig_read = store.read_json
    setp(store, "read_json", lambda p: copy.deepcopy(reg[os.path.basename(p)]) if os.path.basename(p) in reg else orig_read(p))
    orig_reg = store.load_registry
    setp(store, "load_registry", lambda n: copy.deepcopy(F.VB) if n == "vb-v1.json" else orig_reg(n))
    setp(vb, "load_registry", lambda n: copy.deepcopy(F.VB) if n == "vb-v1.json" else orig_reg(n))
    setp(store, "chembl_release", lambda: "ChEMBL_FIXTURE")
    setp(store, "FamPlex", lambda: FamPlex(texts=F.FAMPLEX))
    setp(store, "Lookups", FakeLookups)
    setp(r1_chembl, "fetch", lambda seeds, lk: {})
    setp(passb, "pubmed_records", lambda pmids, stats=None: {p: dict(F.PUBMED[p]) for p in pmids if p in F.PUBMED})
    setp(passb, "europepmc", lambda pmcid: dict(F.PMC.get(pmcid, {"status": 404, "body": None, "licence": None})))
    setp(store, "indra_dates", lambda: None)
    return saved, maps


def unpatch(saved):
    for mod, name, val in reversed(saved):
        setattr(mod, name, val)


def test_store_build():
    saved, maps = patch_world()
    tmp = tempfile.mkdtemp(prefix="mm-selftest-p2-")
    try:
        check(any(r["action_type"] == "RELEASING AGENT" and r["relation"] == "UNMAPPED" for r in maps["chembl_action_types"]), "mappings: unmapped action type row")
        check(any(r["mechanism"] == "phosphorylation" and r.get("requires_site") for r in maps["signor_pairs"]), "mappings: phospho row requires a site")
        m1 = store.build(False, os.path.join(tmp, "w1"), os.path.join(tmp, "s1"))
        m2 = store.build(False, os.path.join(tmp, "w2"), os.path.join(tmp, "s2"))
        same = True
        for d1, d2, names in (("w1", "w2", store.WORK_FILES), ("s1", "s2", store.store_files(os.path.join(tmp, "s1")))):
            for n in names:
                a, b = os.path.join(tmp, d1, n), os.path.join(tmp, d2, n)
                same = same and open(a, "rb").read() == open(b, "rb").read()
        check(same, "store --check: two builds are byte-identical")
        adm = it.read_jsonl(os.path.join(tmp, "w1", "statements.jsonl"))
        quar = it.read_jsonl(os.path.join(tmp, "w1", "quarantine.jsonl"))
        cside = it.read_jsonl(os.path.join(tmp, "w1", "c-side.jsonl"))
        proj = store.read_projection(os.path.join(tmp, "s1"))
        # the large-projection path: the same rows above the plain-size limit -> a deterministic gzip
        limit = store.PROJECTION_PLAIN_MAX
        store.PROJECTION_PLAIN_MAX = 10
        try:
            g1 = store.write_projection(os.path.join(tmp, "g1"), proj)
            g2 = store.write_projection(os.path.join(tmp, "g2"), proj)
        finally:
            store.PROJECTION_PLAIN_MAX = limit
        check(g1 == "statements-b.jsonl.gz" and open(os.path.join(tmp, "g1", g1), "rb").read() == open(os.path.join(tmp, "g2", g2), "rb").read()
              and store.read_projection(os.path.join(tmp, "g1")) == proj, "large projection: deterministic gzip, same rows")
        ents = {e["id"]: e for e in it.read_jsonl(os.path.join(tmp, "s1", "entities.jsonl"))}
        reasons = {q["reason"] for q in quar}
        want = set(store.REASONS) | {"NOT_ROUTED", "VALIDATION_M09"}
        check(want <= reasons, f"every quarantine reason exercised (missing {sorted(want - reasons)})")
        check(all(not validate.check(r) for r in adm), "admitted records: validator 0 errors")
        check(all(not validate.check(p, projection=True) for p in proj) and all("quote" not in p["evidence"] for p in proj), "projection valid, quote-free")
        check(all(r["stmt_id"] == stmt_id(r) for r in adm), "stmt_id is the content hash")
        check(len({r["stmt_id"] for r in adm}) == len(adm) and m1["pipeline"]["duplicate_stmt_ids_merged"] >= 1, "one record per stmt_id")
        check(all(r[w]["id"] in ents for r in adm for w in ("subject", "object")), "every admitted entity in entities.jsonl")
        check(len(cside) == 1 and cside[0]["side"] == "C", "C-routed statement in c-side.jsonl")
        by = lambda f: [r for r in adm if f(r)]  # noqa: E731
        v1 = by(lambda r: r["extraction"]["route"] == "R2" and r["evidence"]["verification"] == "V1")
        check(len(v1) == 3, f"R2 V1 count ({len(v1)})")
        check(any(r["context"]["scope"] == "OUT_OF_SCOPE" for r in v1), "OUT_OF_SCOPE tagged")
        check(any(r["context"]["species"] == "HUMAN" and r["context"]["system"] == "HUMAN" and r["labels"]["tier"] == "T1" for r in v1), "RCT human tags and tier")
        v2 = by(lambda r: r["evidence"]["verification"] == "V2")
        check(len(v2) == 1 and v2[0]["evidence"].get("licence", "").startswith("http"), "R2 V2 with licence")
        check(len(by(lambda r: r["evidence"]["verification"] == "V0")) == 1, "unchecked OA stays V0")
        check(any(r["labels"]["claim_type"] == "PROPOSAL" and r["labels"]["epistemic"] == "SPECULATIVE" for r in adm), "PROPOSAL kept as SPECULATIVE")
        fc = by(lambda r: r["relation"] == "FORMS_COMPLEX")
        check(fc and all(r["subject"]["id"] < r["object"]["id"] for r in fc), "FORMS_COMPLEX subject = the smaller id")
        sig = by(lambda r: r["extraction"]["tool"] == "signor_getdata")
        ph = [r for r in sig if r["relation"] == "PHOSPHORYLATES"]
        check(ph and ph[0]["mechanism"]["site"] == "T34" and ph[0]["evidence"]["quote_in_abstract"] is True
              and ph[0]["subject"]["id"] == "fam:FPLX:FAMX" and ph[0]["context"]["species"] == "MOUSE"
              and ph[0]["context"]["preparation"] == "BTO:0000142" and "phosphorylates" in ph[0]["evidence"]["quote"], "SIGNOR quote part, site, family, context")
        mis = [r for r in sig if r["relation"] == "EXPRESSION_DOWN"]
        check(mis and mis[0]["evidence"]["quote_in_abstract"] is False and mis[0]["context"]["species"] == "NOT_STATED", "mis-encoded SIGNOR sentence: quote_in_abstract false; other TAX_ID")
        ch = by(lambda r: r["extraction"]["tool"] == "chembl_rest")
        ant = [r for r in ch if r["relation"] == "ANTAGONIZES"]
        check(ant and ant[0]["evidence"]["pmid"] == "90000002" and ant[0]["quant"]["value"] == 8.5, "ChEMBL mechanism: earliest PubMed ref, quant")
        tr = [r for r in ch if r["relation"] == "INHIBITS_TRANSPORT"]
        check(tr and tr[0]["labels"]["source_class"] == "REGISTRY" and tr[0]["evidence"]["published"] == "1990-01-01" and tr[0]["labels"]["tier"] == "T4", "INHIBITOR on SLC -> INHIBITS_TRANSPORT; label-only V3 REGISTRY")
        binds = [r for r in ch if r["relation"] == "BINDS"]
        check(any(r["evidence"].get("pmid") == "90000002" and r["object"]["id"] == "uniprot:PFIX01" and r["context"]["species"] == "HUMAN" for r in binds), "BINDS: earliest-year document with a PMID")
        check(any(r["evidence"]["verification"] == "V4" and r["evidence"].get("db_record") == "chembl_document:DFIX2" for r in binds), "BINDS without a PMID document -> V4")
        check(any(r["context"]["species"] == "RAT" for r in binds), "BINDS on a rat target")
        fq = [q for q in quar if q["ref"] == "chembl_mechanism:3"]
        check(fq and fq[0]["record"]["quant"] and fq[0]["record"]["quant"]["value"] == 7.5, "family target quant = median over members' lines")
        res = vb.result(store_dir=os.path.join(tmp, "s1"))
        st = {l["id"]: (l["status"], l["match_level"]) for l in res["links"]}
        check(st == {"VBF1": ("FOUND", "FAMILY"), "VBF2": ("FOUND", "FAMILY")}, f"V-B on the fake store {st}")
        qc = json.load(open(os.path.join(tmp, "s1", "quarantine-counts.json"), encoding="utf-8"))
        check(qc["r2_dropped_database_evidence"] == {"signor": 1}, "database evidence dropped and counted")
    finally:
        unpatch(saved)
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)


# ---------------------------------------------------------------- V-B units
def test_vb():
    ents = {"fam:FPLX:FAMX": {"members": ["uniprot:PFIX03", "uniprot:PFIX04"]},
            "fam:FPLX:SUPERX": {"members": ["uniprot:PFIX02", "uniprot:PFIX03", "uniprot:PFIX04"]},
            "fam:FPLX:SIBY": {"members": ["uniprot:PFIX01", "uniprot:PFIX03"]}}
    em = vb.end_match
    check(em("uniprot:PFIX01", "uniprot:PFIX01", ents) == "EXACT", "EXACT")
    check(em("uniprot:PFIX03", "fam:FPLX:FAMX", ents) == "FAMILY", "member of a family")
    check(em("fam:FPLX:SUPERX", "fam:FPLX:FAMX", ents) == "FAMILY", "family containing it")
    check(em("fam:FPLX:FAMX", "uniprot:PFIX04", ents) == "FAMILY", "family containing a protein")
    check(em("fam:FPLX:SIBY", "fam:FPLX:FAMX", ents) is None, "no sibling step")
    check(em("uniprot:PFIX01@T34:p", "uniprot:PFIX01", ents) is None, "a state matches only itself")

    def S(sid, s, rel, o, ver="V1", scope="IN_SCOPE", site=None, claim="FINDING"):
        return {"stmt_id": sid, "subject": {"id": s}, "relation": rel, "object": {"id": o}, "mechanism": {"site": site},
                "evidence": {"verification": ver}, "labels": {"claim_type": claim}, "system_state": {"state": "GENERIC"},
                "context": {"scope": scope}, "side": "B", "extraction": {"route": "R2"}}
    links = {"links": [
        {"id": "L1", "subject": "uniprot:PFIX01", "object": "fam:FPLX:FAMX", "relations": ["ACTIVATES"]},
        {"id": "L2", "subject": "uniprot:PFIX02@T34:p", "object": "uniprot:PFIX01", "relations": ["INHIBITS"], "partial": "x"},
        {"id": "L3", "subject": "uniprot:PFIX01", "object": "uniprot:PFIX02", "relations": ["PHOSPHORYLATES"], "site": "T34"},
        {"id": "L4", "subject": "chebi:9003", "object": "uniprot:PFIX02", "relations": ["ACTIVATES"]},
        {"id": "L5", "subject": "uniprot:PFIX01", "object": "uniprot:PFIX04", "relations": ["ACTIVATES"]},
    ]}
    stmts = [S("S1", "uniprot:PFIX01", "ACTIVATES", "uniprot:PFIX03"), S("S2", "uniprot:PFIX01", "INHIBITS", "fam:FPLX:FAMX", ver="V3"),
             S("S3", "uniprot:PFIX02", "INHIBITS", "uniprot:PFIX01"), S("S4", "uniprot:PFIX01", "PHOSPHORYLATES", "uniprot:PFIX02", site="T75"),
             S("S5", "uniprot:PFIX01", "PHOSPHORYLATES", "uniprot:PFIX02", ver="V4", site="T34"),
             S("S6", "chebi:9003", "ACTIVATES", "uniprot:PFIX02"), S("S7", "uniprot:PFIX01", "ACTIVATES", "uniprot:PFIX04", scope="OUT_OF_SCOPE"),
             S("S8", "uniprot:PFIX01", "ACTIVATES", "uniprot:PFIX04", claim="PROPOSAL")]
    out = {l["id"]: l for l in vb.evaluate(stmts, ents, links)}
    check(out["L1"]["status"] == "FOUND" and out["L1"]["match_level"] == "FAMILY" and out["L1"]["noise_traversable"] == 1, "FOUND FAMILY with NOISE")
    check(out["L2"]["status"] == "PARTIAL", "PARTIAL: unmodified subject")
    check(out["L3"]["status"] == "MISSING", "site mismatch and V4 do not match")
    check(out["L4"]["status"] == "FOUND" and out["L4"]["match_level"] == "EXACT", "FOUND EXACT")
    check(out["L5"]["status"] == "MISSING", "OUT_OF_SCOPE non-generic relation and PROPOSAL are not traversed")


# ---------------------------------------------------------------- P13
def synth_store(n=80):
    ents = {f"uniprot:PFIX{i:02d}": {"id": f"uniprot:PFIX{i:02d}", "kind": "PROTEIN", "label": f"GEN{i:02d}", "names": [f"GEN{i:02d}"]} for i in range(1, 20)}
    stmts = []
    for i in range(n):
        s, o = f"uniprot:PFIX{1 + i % 9:02d}", f"uniprot:PFIX{10 + i % 9:02d}"
        rel = ["ACTIVATES", "INHIBITS", "PHOSPHORYLATES", "FORMS_COMPLEX"][i % 4]
        site = "T34" if rel == "PHOSPHORYLATES" else None
        pm = str(91000000 + (i // 2 if i >= 60 else i))
        rec = {"subject": {"id": s}, "object": {"id": o}, "relation": rel, "mechanism": {"via": None, "site": site},
               "context": {"species": "HUMAN", "scope": "NOT_ASSESSED"}, "system_state": {"state": "GENERIC"},
               "evidence": {"pmid": pm, "quote": f"FIXTURE: GEN{1 + i % 9:02d} acts on GEN{10 + i % 9:02d} at T34.", "verification": "V3",
                            "quote_in_abstract": True}, "extraction": {"route": "R1", "tool": "signor_getdata", "tool_version": "x"}, "side": "B"}
        rec["stmt_id"] = stmt_id(rec)
        stmts.append(rec)
    return stmts, ents, {s["evidence"]["pmid"]: "FIXTURE title" for s in stmts}


def test_p13():
    stmts, ents, titles = synth_store()
    s = stmts[2]  # PHOSPHORYLATES with site
    c = cal.corrupt(s, "DIR", 1, ents)
    check(c == {"subject": s["object"]["id"], "object": s["subject"]["id"]}, "DIR swaps")
    check(cal.corrupt(stmts[3], "DIR", 1, ents) is None, "DIR never on FORMS_COMPLEX")
    e = cal.corrupt(s, "ENT", 1, ents)
    check(e and e["object"] not in (s["object"]["id"], s["subject"]["id"]) and ents[e["object"]]["label"].lower() not in s["evidence"]["quote"].lower(), "ENT: same kind, not in the sentence")
    check(cal.corrupt(s, "SIGN", 1, ents) == {"relation": "DEPHOSPHORYLATES"}, "SIGN swap")
    si = cal.corrupt(s, "SITE", 1, ents)
    check(si and si["site"][0] == "T" and si["site"] != "T34" and si["site"][1:] not in ("34",), "SITE: same residue type, position not written")
    check(cal.corrupt(stmts[0], "SITE", 1, ents) is None, "SITE needs a site")
    check(cal.corrupt(s, "ENT", 1, ents) == cal.corrupt(s, "ENT", 1, ents), "corruption is seeded")
    saved = [(it, "load", it.load), (va, "CAL", va.CAL)]
    tmp = tempfile.mkdtemp(prefix="mm-selftest-p13-")
    try:
        it.load = lambda: (copy.deepcopy(stmts), ents, titles)
        rows, items_, info = cal.build()
        pos = [r for r in rows if r["label"] == "POS"]
        neg = [r for r in rows if r["label"] == "NEG"]
        check(len(pos) == 24 and len({r["pmid"] for r in pos}) == 24, "POS 24, one per PMID")
        check(len({r["pmid"] for r in neg}) == len(neg) and not ({r["pmid"] for r in neg} & {r["pmid"] for r in pos}), "NEG distinct PMIDs, never a POS PMID")
        bytype = {t: sum(1 for r in neg if r["type"] == t) for t in ("DIR", "ENT", "SIGN", "SITE")}
        check(bytype["DIR"] == 6 and bytype["ENT"] == 6 and bytype["SITE"] + sum(1 for r in neg if r["fallback"]) == 6, f"NEG per type {bytype}")
        check(all(i["slots"]["STATEMENT"] and "—" in i["slots"]["STATEMENT"] for i in items_), "STATEMENT slot rendered")
        check(cal.build()[0] == rows, "calibration build is deterministic")
        calp = os.path.join(tmp, "cal.jsonl")
        it.dump_jsonl(calp, rows)
        va.CAL = calp
        vrows, vitems, vinfo = va.build()
        sig = [r for r in vrows if r["frame"] == "R1-SIGNOR"]
        per = {}
        for r in sig:
            per[r["pmid"]] = per.get(r["pmid"], 0) + 1
        check(max(per.values()) <= 2, "V-A: at most 2 statements per PMID")
        check(not ({r["stmt_id"] for r in sig} & {r["stmt_id"] for r in rows}) and not ({r["pmid"] for r in sig} & {r["pmid"] for r in rows}), "V-A excludes calibration items and their PMIDs")
        check(va.build()[0] == vrows, "V-A draw is seeded")
        check(vinfo["R1-CHEMBL"].get("state") == "NOT_JUDGED", "R1-CHEMBL frame NOT_JUDGED")
    finally:
        for mod, name, val in saved:
            setattr(mod, name, val)
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)


def test_net():
    """Cap marker replay and the F2 check, with no request sent (temp cache and counts; host already at cap)."""
    tmp = tempfile.mkdtemp(prefix="mm-selftest-net-")
    saved = (net.CACHE, net.COUNTS, net.LOCK, net.OFFLINE, net.WORK)
    try:
        net.WORK, net.CACHE = tmp, os.path.join(tmp, "cache")
        net.COUNTS, net.LOCK = os.path.join(tmp, "counts.json"), os.path.join(tmp, "counts.json.lock")
        with open(net.COUNTS, "w", encoding="utf-8") as f:
            json.dump({"requests": {"signor.uniroma2.it": net.HOSTS["signor.uniroma2.it"][1]}, "last": {}}, f)
        url = "https://signor.uniroma2.it/getData.php?organism=9606&id=FIXTURE"
        net.OFFLINE = False
        try:
            net.get(url)
            got = None
        except net.CapReached:
            got = "cap"
        check(got == "cap" and os.path.exists(net.cache_path("GET", url)), "cap reached: marker cached")
        net.OFFLINE = True
        try:
            net.get(url)
            again = None
        except net.CapReached:
            again = "cap"
        check(again == "cap", "cap marker replays offline")
        try:
            net.firewall_check("https://eutils.ncbi.nlm.nih.gov/x", "tool=akathisia-research-program&id=1")
            ok_tool = True
        except net.FirewallMatch:
            ok_tool = False
        try:
            net.firewall_check("https://www.ebi.ac.uk/ols4/api/search?q=akathisia", "")
            blocked = False
        except net.FirewallMatch:
            blocked = True
        check(ok_tool and blocked, "F2: program id exempt, list terms blocked")
        # a cached final HTTP failure: a lookup returns None (counted), online and offline alike
        furl = "https://www.ebi.ac.uk/chembl/api/data/molecule.json?molecule_chembl_id__in=CHEMBLFIX9&limit=1000"
        os.makedirs(os.path.dirname(net.cache_path("GET", furl)), exist_ok=True)
        with open(net.cache_path("GET", furl), "w", encoding="utf-8") as f:
            json.dump({"method": "GET", "url": furl, "request_body": "", "status": 500, "body": "", "final_failure": True}, f)
        lk = resolve.Lookups()
        net.OFFLINE = False
        a1 = lk.molecule("CHEMBLFIX9")
        net.OFFLINE = True
        lk2 = resolve.Lookups()
        a2 = lk2.molecule("CHEMBLFIX9")
        check(a1 is None and a2 is None and lk.http_failures == 1 and lk2.http_failures == 1, "final HTTP failure: unavailable, counted, replayed")
    finally:
        net.CACHE, net.COUNTS, net.LOCK, net.OFFLINE, net.WORK = saved
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)


def test_panel(parity_cases):
    tmp = tempfile.mkdtemp(prefix="mm-selftest-panel-")
    try:
        p = os.path.join(tmp, "cases.json")
        with open(p, "w", encoding="utf-8") as f:
            json.dump(parity_cases, f)
        env = dict(os.environ, MM_RUN="P2")
        r = subprocess.run(["node", os.path.join(HERE, "panel", "selftest-p2.mjs"), p], capture_output=True, text=True, env=env, encoding="utf-8")
        check(r.returncode == 0 and "selftest PASS" in r.stdout, "panel statement-check self-test: " + (r.stdout.strip().splitlines() or ["(no output)"])[-1])
        if r.returncode != 0:
            print(r.stdout[-1500:], r.stderr[-800:])
    finally:
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    test_resolution()
    cases = test_tags_and_quotes()
    test_mapping_rows()
    test_store_build()
    test_vb()
    test_p13()
    test_net()
    test_panel(cases)
    print(f"{N[0] - len(FAILS)} checks passed, {len(FAILS)} failed")
    print("selftest PASS" if not FAILS else f"selftest FAIL ({len(FAILS)})")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
