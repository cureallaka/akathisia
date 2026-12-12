"""Offline self-test for the P2d tools (HANDOFF-2026-10-06 T1 s2) on the SYNTHETIC fixtures in tests/p2d/.

    py -B discovery/mechmap/tools/selftest_p2d.py      # -> "selftest PASS"

Covers: net_p2d (read order p2d -> p2c -> p2b -> p2, earlier cap markers read as misses, writes only to http-p2d,
per-run and UTC-day caps, the host list, no C-side flag, net_p2b/net_p2c.install keeping P2D); name matching (whole
word, case, the length rule, the guard dropping another gene's primary name and keeping a family member's, the shown
name, the rendering, the batched guard question and its split at 500 results, UniProt name parsing); the PubMed PMC
id (never a reference's) and the PMC body paragraphs; the sentence splitter and the both-entities filter (first 3,
the firewall); the text-slot order (kinds 1, 2, 3); the ACTIVE_FORM source-claim rendering (POS, DIR, ENT, less
active); every verb family and hedge word of va-v4.json on planted sentences; the fresh-paper exclusion across all
six files; the calibration v4 frame steps and draw on a synthetic store; the R1-SIGNOR v4 sample and its rendering
record; each gate and route branch of P6; the P2d panel self-test. The network is never used: requests are served
from temporary caches or fakes, and the real caches are not touched.
"""
import collections
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(MM, "tests", "p2d"))
import net  # noqa: E402

net.set_offline(True)
import fixtures_p2d as F  # noqa: E402
import ft_sentences as ft  # noqa: E402
import items_v3 as iv3  # noqa: E402
import items_v4 as iv4  # noqa: E402
import names as nm  # noqa: E402
import net_p2b  # noqa: E402
import net_p2c  # noqa: E402
import net_p2d  # noqa: E402
import p2d_report  # noqa: E402
from mmlib import Firewall, load_registry  # noqa: E402

FAILS = []
N = [0]


def check(cond, what):
    N[0] += 1
    if not cond:
        FAILS.append(what)
        print("FAIL:", what)


def raises(fn, exc):
    try:
        fn()
    except exc as e:
        return e
    except Exception as e:  # the wrong exception
        return ("WRONG", type(e).__name__, str(e)[:80])
    return None


@contextlib.contextmanager
def temp_net():
    tmp = tempfile.mkdtemp(prefix="mm-selftest-p2d-")
    saved = (net.WORK, net.CACHE, net.COUNTS, net.LOCK, net.OFFLINE, net_p2b.CACHE_P2B, net_p2c.CACHE_P2C,
             net_p2d.CACHE_P2D, net_p2d.COUNTS_P2D, net_p2d.LOCK_P2D, net_p2d.ROOTS_READ)
    try:
        net.WORK, net.CACHE = tmp, os.path.join(tmp, "cache-p2")
        net.COUNTS, net.LOCK = os.path.join(tmp, "counts-p2.json"), os.path.join(tmp, "counts-p2.json.lock")
        net_p2b.CACHE_P2B = os.path.join(tmp, "cache-p2b")
        net_p2c.CACHE_P2C = os.path.join(tmp, "cache-p2c")
        net_p2d.CACHE_P2D = os.path.join(tmp, "cache-p2d")
        net_p2d.COUNTS_P2D, net_p2d.LOCK_P2D = os.path.join(tmp, "counts-p2d.json"), os.path.join(tmp, "counts-p2d.json.lock")
        net_p2d.ROOTS_READ = (net_p2d.CACHE_P2D, net_p2c.CACHE_P2C, net_p2b.CACHE_P2B, net.CACHE)
        net_p2d.install()
        net.OFFLINE = True
        yield tmp
    finally:
        (net.WORK, net.CACHE, net.COUNTS, net.LOCK, net.OFFLINE, net_p2b.CACHE_P2B, net_p2c.CACHE_P2C,
         net_p2d.CACHE_P2D, net_p2d.COUNTS_P2D, net_p2d.LOCK_P2D, net_p2d.ROOTS_READ) = saved
        net_p2d.uninstall()
        shutil.rmtree(tmp, ignore_errors=True)


def put(root, url, body, status=200, method="GET", req_body="", **extra):
    p = net_p2d._root_path(root, method, url, req_body)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    rec = {"method": method, "url": url, "request_body": req_body, "status": status, "body": body, "charset": "utf-8"}
    rec.update(extra)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(rec, f)
    return p


def counts(c):
    with open(net_p2d.COUNTS_P2D, "w", encoding="utf-8") as f:
        json.dump(c, f)


@contextlib.contextmanager
def fake_urlopen(status=200, body=b"{}"):
    saved = net_p2d.urllib.request.urlopen
    seen = []

    class R:
        def __init__(self):
            self.status = status

        def read(self):
            return body

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def fake(req, timeout=None):
        seen.append(req.full_url)
        if status >= 400:
            raise urllib.error.HTTPError(req.full_url, status, "fixture", {}, io.BytesIO(body))
        return R()
    net_p2d.urllib.request.urlopen = fake
    try:
        yield seen
    finally:
        net_p2d.urllib.request.urlopen = saved


def names_obj():
    """A Names object on the fixture tables (no file, no request)."""
    x = nm.Names(F.ENTS, guard_file=None, uniprot_file=None)
    x.uni = {k: (list(v[0]), list(v[1])) for k, v in F.UNI.items()}
    x.owners = {k: list(v) for k, v in F.OWNERS.items()}
    return x


# ---------------------------------------------------------------- 1. net_p2d
def test_net_p2d():
    with temp_net():
        a = "https://rest.uniprot.org/uniprotkb/search?query=accession:FIXA&format=fasta"
        put(net.CACHE, a, "FIXTURE-P2")
        check(net.get(a)["body"] == "FIXTURE-P2", "the P2 root is read")
        put(net_p2b.CACHE_P2B, a, "FIXTURE-P2B")
        check(net.get(a)["body"] == "FIXTURE-P2B", "the P2b root is read before the P2 root")
        put(net_p2c.CACHE_P2C, a, "FIXTURE-P2C")
        check(net.get(a)["body"] == "FIXTURE-P2C", "the P2c root is read before the P2b root")
        put(net_p2d.CACHE_P2D, a, "FIXTURE-P2D")
        check(net.get(a)["body"] == "FIXTURE-P2D", "the P2d root is read first")
        b = "https://rest.uniprot.org/uniprotkb/search?query=accession:FIXB&format=fasta"
        for root in (net_p2c.CACHE_P2C, net_p2b.CACHE_P2B, net.CACHE):
            put(root, b, "", status=0, cap_reached=True, final_failure=True)
        check(isinstance(raises(lambda: net.get(b), net.CacheMiss), net.CacheMiss), "P2c, P2b and P2 cap markers read as misses")
        net.OFFLINE = False
        counts({"requests": {"rest.uniprot.org": 800}, "last": {}})
        c = "https://rest.uniprot.org/uniprotkb/search?query=accession:FIXC&format=fasta"
        e = raises(lambda: net.get(c), net.CapReached)
        check(isinstance(e, net.CapReached) and not isinstance(e, net_p2d.DayStop), "UniProt per-run cap 800 raises CapReached")
        check(os.path.exists(net_p2d._root_path(net_p2d.CACHE_P2D, "GET", c))
              and not any(os.path.exists(net_p2d._root_path(r, "GET", c)) for r in (net_p2c.CACHE_P2C, net_p2b.CACHE_P2B, net.CACHE)),
              "a cap marker is written to the P2d root only")
        counts({"requests": {"eutils.ncbi.nlm.nih.gov": 400}, "last": {}})
        p = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=900001"
        check(isinstance(raises(lambda: net.get(p), net.CapReached), net.CapReached), "E-utilities per-run cap 400")
        d = "https://www.ebi.ac.uk/ols4/api/v2/ontologies/chebi/entities/FIX"
        counts({"requests": {"www.ebi.ac.uk": 5000}, "last": {}, "by_day": {"www.ebi.ac.uk": {net_p2d.utc_day(): 500}}})
        e = raises(lambda: net.get(d), net_p2d.DayStop)
        check(isinstance(e, net_p2d.DayStop) and isinstance(e, net_p2c.DayStop)
              and not os.path.exists(net_p2d._root_path(net_p2d.CACHE_P2D, "GET", d)),
              "EBI day cap 500 raises DayStop (a net_p2c.DayStop) and caches nothing (no per-run cap)")
        counts({"requests": {}, "last": {}})
        for g in ("https://signor.uniroma2.it/getData.php?organism=9606", "https://db.indra.bio/statements/from_agents?agent=FIX"):
            check(isinstance(raises(lambda: net.get(g), ValueError), ValueError), "not a P2d host (never asked live): " + g[:30])
        g = "https://db.indra.bio/statements/from_agents?agent=FIX"
        put(net_p2c.CACHE_P2C, g, "FIXTURE-G")
        check(net.get(g)["body"] == "FIXTURE-G", "a cached earlier record of that host is still read")
        u = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?term=akathisia%5Btiab%5D&tool=akathisia-research-program"
        check(isinstance(raises(lambda: net.get(u), net.FirewallMatch), net.FirewallMatch), "a request naming a firewall term is refused")
        check(isinstance(raises(lambda: net.get(u, cside=True), ValueError), ValueError), "P2d makes no C-side request")
        with fake_urlopen(200, b'{"ok": 1}') as seen:
            v = "https://rest.uniprot.org/uniprotkb/P0FIX1.json"
            rec = net.get(v)
        check(rec["status"] == 200 and len(seen) == 1 and os.path.exists(net_p2d._root_path(net_p2d.CACHE_P2D, "GET", v))
              and net_p2d.counts().get("rest.uniprot.org") == 1, "a live request is counted and cached in the P2d root")
        net_p2b.install()
        check(net.request is net_p2d.request, "net_p2b.install() keeps profile P2D while it is installed")
        net_p2c.install()
        check(net.request is net_p2d.request, "net_p2c.install() keeps profile P2D while it is installed")


# ---------------------------------------------------------------- 2. names, the guard, the rendering
def test_names():
    occ = nm.occurrences
    check(occ("RAB5IP", "the Rab5ip protein") == [(4, "Rab5ip")], "case-insensitive whole word; the name as written")
    check(occ("FIXA", "FIXAB and xFIXA and FIXA1") == [], "a name inside a longer word is not found")
    check(occ("FIXA", "(FIXA), FIXA-dependent") == [(1, "FIXA"), (8, "FIXA")], "punctuation and hyphens bound a word")
    check(nm.guard_reason("FA", F.OWNERS, {"P0FIX1"}) == "SHORT" and nm.guard_reason("FIX", {}, set()) is None,
          "the length rule (at least 3 characters)")
    check(nm.guard_reason("FIXZ9", F.OWNERS, {"P0FIX2"}) == "OTHER_GENE:P0FIXZ9", "another gene's primary name is dropped")
    check(nm.guard_reason("FIXB", F.OWNERS, {"P0FIX2"}) is None, "the entity's own primary name is kept")
    check(nm.own_accessions("fam:FPLX:FIXFAM", F.ENTS) == {"P0FIX1", "P0FIX3"}
          and nm.guard_reason("FIXC", F.OWNERS, nm.own_accessions("fam:FPLX:FIXFAM", F.ENTS)) is None,
          "a family member's gene name is not another gene's")
    check(nm.own_accessions("uniprot:P0FIX2@S9:p", F.ENTS) == {"P0FIX2"} and nm.own_accessions("chebi:99999", F.ENTS) == set(),
          "a state's own entry is its protein's; a small molecule has none")
    x = names_obj()
    reg = x.registered("uniprot:P0FIX1")
    check(reg[:2] == ["FIXA", "FixAlpha"] and "Fix-alpha kinase" in reg and "FA" in reg, "protein registered names, label first")
    fam = x.registered("fam:FPLX:FIXFAM", "FIX family")
    check(fam == ["FIXFAM", "Fix_family", "FIX family", "FIXA", "FIXC"], "family names: label, names, SIGNOR name, members' gene names")
    check(x.registered("uniprot:P0FIX2@S9:p") == x.registered("uniprot:P0FIX2"), "a state takes its protein's names")
    f = x.find("uniprot:P0FIX2", "FIXZ9 binds; FixBeta and FIXB do too")
    check(f["found"] == ["FIXB", "FixBeta", "FIXZ9"] and f["dropped"] == [{"name": "FIXZ9", "reason": "OTHER_GENE:P0FIXZ9"}]
          and f["shown"] == "FixBeta", "find: names found, the guard's drop, the shown name prefers a non-label name")
    g = x.find("uniprot:P0FIX1", "fixa only")
    check(g["shown"] == "fixa" and nm.show_entity("uniprot:P0FIX1", F.ENTS, g["shown"]) == 'FIXA ("fixa")',
          "a label-only find is shown as written")
    check(nm.show_entity("fam:FPLX:FIXFAM", F.ENTS, "Fix_family") == 'FIXFAM (protein family) ("Fix_family")'
          and nm.show_entity("uniprot:P0FIX3", F.ENTS, None) == "FIXC", "the rendering, with and without a shown name")
    check(x.names_in("uniprot:P0FIX2", "only FIXZ9 here") is False and x.names_in("uniprot:P0FIX2", "fixbeta here") is True,
          "naming needs a name that survives the guard")
    check(nm.choose_shown([(10, "FIXA"), (2, "FixAlpha"), (2, "FixAlphaX")], "FIXA") == "FixAlphaX",
          "shown name order: non-label, earliest, longest")
    e = {"primaryAccession": "P0FIX9", "genes": [{"geneName": {"value": "FIXN"}, "synonyms": [{"value": "FN9"}],
                                                   "orfNames": [{"value": "ORF9"}]}],
         "proteinDescription": {"recommendedName": {"fullName": {"value": "Fix nine"}, "shortNames": [{"value": "FN"}]},
                                "alternativeNames": [{"fullName": {"value": "Ninth fix"}}]}}
    check(nm.parse_uniprot_names(e) == (["FIXN"], ["FIXN", "FN9", "Fix nine", "FN", "Ninth fix"]),
          "UniProt names: gene name and synonyms, recommended and alternative names; no ORF name")
    bs = nm.guard_batches(["a" * 500, "b" * 500, "c" * 500, "d"])
    check(bs == [["a" * 500, "b" * 500], ["c" * 500, "d"]] and len(nm.guard_batches(["x%d" % i for i in range(90)])) == 3,
          "guard batches: at most 40 names and 1,200 characters")
    with temp_net():
        y = nm.Names(F.ENTS, guard_file=None, uniprot_file=None)
        put(net_p2d.CACHE_P2D, nm.guard_url(["fixq1", "traf9"]),
            F.guard_json([("P0FIXQ", "FIXQ1"), ("P0TANK", "TANKX")] + [("P0X%03d" % i, "OTHER%d" % i) for i in range(498)]))
        put(net_p2d.CACHE_P2D, nm.guard_url(["fixq1"]), F.guard_json([("P0FIXQ", "FIXQ1")]))
        put(net_p2d.CACHE_P2D, nm.guard_url(["traf9"]), F.guard_json([("P0TANK", "TANKX"), ("P0TRAF9", "TRAF9")]))
        y.prefetch_guard(["FIXQ1", "TRAF9", "FQ"])
        check(y.owners == {"fixq1": ["P0FIXQ"], "traf9": ["P0TRAF9"]}, "a 500-result batch is split; only primary names own a name")
        put(net_p2d.CACHE_P2D, nm.uniprot_names_url(["P0FIX7"]), F.uniprot_search_json([("P0FIX7", "FIXG", ["Gfix"], "Fix gamma", ["FG7"])]))
        y.prefetch_uniprot(["P0FIX7"])
        check(y.uni["P0FIX7"] == (["FIXG"], ["FIXG", "Gfix", "Fix gamma", "FG7", "Fix gamma alt"]), "batched UniProt names parsed")


# ---------------------------------------------------------------- 3. PubMed PMC id, PMC paragraphs, sentences
def test_fulltext():
    got = ft.parse_pubmed_pmcids(F.PUBMED_XML)
    check(got == {"900001": "PMC9000001", "900002": None}, "the PMC id comes from PubmedData, never from a reference list")
    paras = ft.parse_pmc_paragraphs(F.PMC_XML)
    p1 = paras.get("PMC9000001") or []
    check(len(p1) == 4 and p1[0].startswith("FIXTURE opening.") and "The FIXA kinase" in p1[0]
          and p1[3].startswith("Outer FIXA paragraph") and "nested FIXB" in p1[3] and paras.get("PMC9000003") is None,
          "body paragraphs: top-level <p> only, inline markup kept, nested <p> not repeated; no body -> None")
    s = ft.split_sentences(p1[0])
    check(s == ["FIXTURE opening.", "FIXA binds FIXB in cells (see Fig. 1. Panel A).",
                "The FIXA kinase phosphorylates FIXB. a lower-case start stays."],
          "splitter: '. ' + upper case; no split inside parentheses or before lower case")
    check(ft.split_sentences("Is FIXA here? Yes! It is. done") == ["Is FIXA here?", "Yes!", "It is. done"], "'? ' and '! ' split too")
    both = lambda t: "FIXA" in t and "FIXB" in t  # noqa: E731
    fw = Firewall()
    kept, nfw = ft.select(p1 + ["FIXA and FIXB in akathisia. FIXA and FIXB last."], both, lambda t: bool(fw.hits(t)))
    check(kept == ["FIXA binds FIXB in cells (see Fig. 1. Panel A).", "The FIXA kinase phosphorylates FIXB. a lower-case start stays.",
                   "FIXA and FIXB again here."] and nfw == 0, "the first 3 sentences naming both, in document order")
    kept, nfw = ft.select(["FIXA and FIXB in akathisia. FIXA and FIXB last."], both, lambda t: bool(fw.hits(t)))
    check(kept == ["FIXA and FIXB last."] and nfw == 1, "a firewall-matching sentence is never kept, and is counted")
    with temp_net():
        net.OFFLINE = True
        put(net_p2d.CACHE_P2D, ft.EFETCH, F.PUBMED_XML, method="POST", req_body=ft.pubmed_body(["900001", "900002", "900003"]))
        st = {}
        check(ft.pmc_ids(["900003", "900001", "900002"], st) == {"900001": "PMC9000001", "900002": None, "900003": None} and not st,
              "pmc_ids: sorted batch; an answered batch without a PMID means no PMC id")
        put(net_p2d.CACHE_P2D, ft.EFETCH, F.PMC_XML, method="POST", req_body=ft.pmc_body_request(["PMC9000001", "PMC9000003"]))
        got = ft.pmc_paragraphs(["PMC9000003", "PMC9000001"], st)
        check(len(got["PMC9000001"]) == 4 and got["PMC9000003"] is None, "pmc_paragraphs: one sorted request of at most 100")


# ---------------------------------------------------------------- 4. verbs and hedges
PLANT = {
    "ACTIVATES": ["activat", "stimulat", "induc", "enhanc", "increas", "promot", "potentiat", "upregulat", "up-regulat"],
    "INHIBITS": ["inhibit", "suppress", "block", "reduc", "decreas", "attenuat", "abolish", "prevent", "antagoni", "inactivat",
                 "downregulat", "down-regulat"],
}


def test_verbs_hedges():
    va = load_registry("va-v4.json")["calibration"]
    verbs, hedges = va["relation_verbs"], va["hedge_words"]
    for rel, prose in iv4.COMPOSITE.items():
        check(verbs[rel] == [prose], f"va-v4 {rel} still reads as encoded")
    simple = [r for r in verbs if r not in iv4.COMPOSITE]
    check(sorted(simple) == sorted(["ACTIVATES", "INHIBITS", "DEPHOSPHORYLATES", "INCREASES_AMOUNT", "DECREASES_AMOUNT",
                                    "FORMS_COMPLEX", "CATALYZES_CONVERSION", "TRANSLOCATES"]), "the simple families")
    for rel in simple:
        for stem in verbs[rel]:
            check(iv4.verb_ok(rel, f"FIXA {stem}ed by FIXB.", verbs), f"{rel}: planted '{stem}' at a word start")
            check(not iv4.verb_ok(rel, f"FIXA x{stem}ed by FIXB.", verbs), f"{rel}: '{stem}' not at a word start")
        check(not iv4.verb_ok(rel, "FIXA and FIXB were seen.", verbs), f"{rel}: no verb")
    check(iv4.verb_ok("PHOSPHORYLATES", "FIXA phosphorylates FIXB.", verbs), "PHOSPHORYLATES: phosphorylat")
    check(not iv4.verb_ok("PHOSPHORYLATES", "FIXA dephosphorylates FIXB.", verbs)
          and not iv4.verb_ok("PHOSPHORYLATES", "FIXA de-phosphorylates FIXB.", verbs), "PHOSPHORYLATES: not preceded by de")
    check(iv4.verb_ok("DEPHOSPHORYLATES", "FIXA dephosphorylates FIXB.", verbs), "DEPHOSPHORYLATES: dephosphorylat")
    for rel, fam in (("EXPRESSION_UP", "INCREASES_AMOUNT"), ("EXPRESSION_DOWN", "DECREASES_AMOUNT")):
        for stem in verbs[fam]:
            for w in ("express", "transcri", "mRNA"):
                check(iv4.verb_ok(rel, f"FIXA {stem}s {w}x of FIXB.", verbs), f"{rel}: '{stem}' with '{w}'")
        check(not iv4.verb_ok(rel, f"FIXA {verbs[fam][0]}s FIXB.", verbs), f"{rel}: no expression word")
        check(not iv4.verb_ok(rel, "FIXA expression of FIXB.", verbs), f"{rel}: no {fam} word")
    for w in ("phosphorylat", "dephosphorylat"):
        for stem in PLANT["ACTIVATES"] + PLANT["INHIBITS"]:
            check(iv4.verb_ok("ACTIVE_FORM", f"FIXA {w}ion of FIXB {stem}s it.", verbs), f"ACTIVE_FORM: '{w}' with '{stem}'")
    check(PLANT["ACTIVATES"] == verbs["ACTIVATES"] and PLANT["INHIBITS"] == verbs["INHIBITS"], "planted ACTIVATES/INHIBITS = va-v4")
    check(not iv4.verb_ok("ACTIVE_FORM", "FIXA phosphorylates FIXB.", verbs), "ACTIVE_FORM: no activity word")
    check(not iv4.verb_ok("ACTIVE_FORM", "FIXA activates FIXB.", verbs), "ACTIVE_FORM: no modification word")
    check(not iv4.verb_ok("UNKNOWN_RELATION", "FIXA activates FIXB.", verbs), "a relation without a family never passes")
    for h in hedges:
        check(iv4.hedged(f"FIXA {h} act on FIXB.", hedges), f"hedge '{h}' as a word")
        check(iv4.hedged(f"FIXA {h}zz act on FIXB.", hedges), f"hedge '{h}' at a word start (C1)")
        check(not iv4.hedged(f"FIXA x{h} act on FIXB.", hedges), f"hedge '{h}' not at a word start does not match")
        check(iv4.hedged_whole(f"FIXA {h} act on FIXB.", hedges) and not iv4.hedged_whole(f"FIXA {h}zz act on FIXB.", hedges),
              f"hedge '{h}': the literal whole-word rule (diagnostic only)")
    check(iv4.hedged("FIXA possibly acts on FIXB.", hedges) and not iv4.hedged_whole("FIXA possibly acts on FIXB.", hedges),
          "C1: 'possibl' matches 'possibly'; the literal whole-word rule would not")
    r_site = {"mechanism": {"site": "T5"}, "subject": {"id": "uniprot:P0FIX1"}, "object": {"id": "uniprot:P0FIX3"}}
    check(not iv4.site_stated(r_site, "FIXA phosphorylates FIXC.") and iv4.site_stated(r_site, "FIXA phosphorylates FIXC at Thr-12.")
          and iv4.site_stated({"mechanism": {"site": None}, "subject": {"id": "x"}, "object": {"id": "y"}}, "no site"),
          "C2: the site clause (a residue of the site's type with a position, va-v2)")
    check(iv4.hedged("FIXA may act. FIXB is MAY-bound.", hedges), "case-insensitive hedge")


# ---------------------------------------------------------------- 5. fresh papers (six files)
def test_fresh_papers():
    tmp = tempfile.mkdtemp(prefix="mm-selftest-p2d-runs-")
    try:
        pms = ("91001", "91002", "91003", "91004", "91005", "91006")
        check(len(iv4.JUDGED_FILES) == 6, "six judged files")
        for (run, f), pm in zip(iv4.JUDGED_FILES, pms):
            os.makedirs(os.path.join(tmp, run), exist_ok=True)
            with open(os.path.join(tmp, run, f), "w", encoding="utf-8") as fh:
                fh.write(json.dumps({"item_id": "X-" + pm, "stmt_id": "S-" + pm, "pmid": pm}) + "\n")
        judged = iv4.judged_pmids(tmp)
        check(judged == set(pms), "every PMID of the six judged files is excluded")
        check([x[0] for x in iv4.JUDGED_FILES] == ["P2", "P2", "P2B", "P2B", "P2C", "P2C"]
              and ("P2C", "calibration-sc-v3.jsonl") in iv4.JUDGED_FILES and ("P2C", "va-sample-v3.jsonl") in iv4.JUDGED_FILES,
              "the P2, P2b and P2c calibration and V-A files")
        check(not iv4.fresh("91006", judged) and iv4.fresh("91007", judged) and not iv4.fresh(None, judged),
              "fresh(): judged PMIDs and missing PMIDs are not fresh")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ---------------------------------------------------------------- 6. source claim and STATEMENT rendering
class FakeBook:
    """A SiteBook stand-in: every site VERIFIED with one mouse position (sites.render shows it)."""

    def __init__(self, ents, rows):
        self.unverified, self.sx = {}, type("S", (), {"failed": []})()
        self.ents = ents

    def of(self, r):
        so = iv3.site_of(r)
        if so is None:
            return None
        return {"protein": so[0], "site": so[1], "state": "VERIFIED",
                "positions": [{"sequence": "Q0FIXM", "species": "MOUSE", "residue": so[1][0], "position": int(so[1][1:]) + 2}]}

    def drawable(self, r):
        return True


def test_claim_rendering():
    x = names_obj()
    namer = iv4.Namer(x, F.ENTS)
    recs = {r["stmt_id"]: r for r in F.RECS}
    rows = {r["SIGNOR_ID"]: r for r in F.ROWS}
    ends = iv4.Ends(recs, F.idx(), F.ENTS, rows)
    r = recs["S-F6A"]
    en = ends.of(r)
    check(en["claim"] and en["a"] == "uniprot:P0FIX1" and en["b"] == "uniprot:P0FIX2" and en["effect"] == "more active",
          "a SIGNOR ACTIVE_FORM statement is a source claim: enzyme from the row's own statement, substrate, effect")
    text = "FixAlpha phosphorylates FIXB at Ser9, which activates FIXB."
    book = FakeBook(F.ENTS, rows)
    eqs = iv3.site_map(r, book)
    shown, erecs = iv4.render_names(en, text, namer)
    st = iv4.statement_v4(r, en, {}, F.ENTS, eqs, shown)
    check(st == 'FIXA ("FixAlpha") modifies FIXB ("FIXB") at S9 (also S11 in mouse Q0FIXM), making FIXB ("FIXB") more active',
          "POS source claim: '<enzyme> modifies <substrate> at <site>, making <substrate> more active'")
    check([e["role"] for e in erecs] == ["enzyme", "substrate"] and erecs[0]["found"] == ["FixAlpha"], "rendering record roles and names")
    shown, _ = iv4.render_names(en, text, namer, {"dir": True})
    st = iv4.statement_v4(r, en, {"dir": True}, F.ENTS, eqs, shown)
    check(st.startswith('FIXB ("FIXB") modifies FIXA ("FixAlpha") at S9') and st.endswith('making FIXA ("FixAlpha") more active'),
          "DIR on a source claim exchanges enzyme and substrate")
    shown, _ = iv4.render_names(en, text, namer, {"object": "uniprot:P0FIX4"})
    st = iv4.statement_v4(r, en, {"object": "uniprot:P0FIX4"}, F.ENTS, eqs, shown)
    check(st == 'FIXA ("FixAlpha") modifies FIXD at S9 (also S11 in mouse Q0FIXM), making FIXD more active',
          "ENT on a source claim replaces the substrate")
    row2 = dict(rows["SIGNOR-F6"], EFFECT="down-regulates activity", MECHANISM="dephosphorylation")
    ends2 = iv4.Ends(recs, F.idx(), F.ENTS, dict(rows, **{"SIGNOR-F6": row2}))
    check(ends2.of(r)["effect"] == "less active", "down-regulates activity -> 'less active' (the row's claim)")
    row3 = dict(rows["SIGNOR-F6"], MECHANISM="ubiquitination")
    ends3 = iv4.Ends(recs, F.idx(), F.ENTS, dict(rows, **{"SIGNOR-F6": row3}))
    e3 = ends3.of(r)
    check(not e3["claim"] and e3["a"] == "uniprot:P0FIX2@S9:p", "not a phosphorylation row: the statement as stored")
    st = iv4.statement_v4(r, e3, {}, F.ENTS, eqs, {})
    check(st == "FIXB phosphorylated at S9 (also S11 in mouse Q0FIXM) —ACTIVE_FORM (+1)→ FIXB", "the stored ACTIVE_FORM rendering")
    r1 = recs["S-F1"]
    en1 = ends.of(r1)
    t1 = "FixAlpha activates FIXB in cells."
    for c, want in (({}, 'FIXA ("FixAlpha") —ACTIVATES→ FIXB ("FIXB")'),
                    ({"subject": "uniprot:P0FIX2", "object": "uniprot:P0FIX1"}, 'FIXB ("FIXB") —ACTIVATES→ FIXA ("FixAlpha")'),
                    ({"object": "uniprot:P0FIX3"}, 'FIXA ("FixAlpha") —ACTIVATES→ FIXC'),
                    ({"relation": "INHIBITS"}, 'FIXA ("FixAlpha") —INHIBITS→ FIXB ("FIXB")')):
        shown, _ = iv4.render_names(en1, t1, namer, c)
        check(iv4.statement_v4(r1, en1, c, F.ENTS, {}, shown) == want, "statement v4 with names: " + want)
    ends_none = iv4.Ends({k: v for k, v in recs.items() if k != "S-F6"}, F.idx(), F.ENTS, rows)
    ends_none.main = {}
    en0 = ends_none.of(r)
    check(en0["claim"] and en0["a"] is None and en0["na"] == "FIXA", "a claim whose enzyme has no entity keeps the SIGNOR name")
    shown, _ = iv4.render_names(en0, "FIXA modifies FIXB", namer)
    check(iv4.statement_v4(r, en0, {}, F.ENTS, eqs, shown).startswith('FIXA ("FIXA") modifies FIXB ("FIXB")'),
          "an enzyme without an entity is shown by its SIGNOR name")


# ---------------------------------------------------------------- 7. calibration v4 and R1-SIGNOR v4 on a synthetic store
def test_builders():
    va = load_registry("va-v4.json")
    va = dict(va, calibration=dict(va["calibration"], seed=7, pos=2, neg_per_type=1, types=["DIR", "ENT", "SIGN"],
                                   minimum_distinct_pmids=5), panel_shuffle_seed=8,
              frames=[dict(va["frames"][0], n=20)], draw={"seed": 9, "method": "as va-v2.json"})
    saved = iv3.SiteBook
    iv3.SiteBook = FakeBook
    try:
        x = names_obj()
        recs = {r["stmt_id"]: r for r in F.RECS}
        titles = {r["PMID"]: "FIXTURE title" for r in F.ROWS}
        out, items, doc = iv4.build_calibration(F.ROWS, recs, F.idx(), F.ENTS, titles, F.JUDGED, x, va=va)
        st = doc["steps"]
        want = {"rows": 13, "1_pmid_at_most_3_rows": 13, "2_statement_admitted": 14, "3_fresh_pmid": 13, "4_V3": 12,
                "5_prefilter_hedge_free_parts_verb": 10, "6_kind1": 8, "7_kind1_text_verb_no_hedge": 8, "8_site_named": 7,
                "frame_distinct_pmids": 6, "frame_source_claims": 1,
                "diagnostic_frame_literal_whole_word_hedges": {"7_verb_no_whole_word_hedge": 9, "8_site_named": 8}}
        check(all(st.get(k) == v for k, v in want.items()), "calibration frame steps: " + json.dumps({k: st.get(k) for k in want}))
        pos = [o for o in out if o["label"] == "POS"]
        neg = [o for o in out if o["label"] == "NEG"]
        check(len(pos) == 2 and len({o["pmid"] for o in pos}) == 2, "two POS, one per PMID")
        check(all(v <= 1 for v in st["neg_by_type"].values()) and len(neg) == sum(st["neg_by_type"].values()), "NEG per type at most 1")
        check(len({o["pmid"] for o in out}) == len(out) and not ({o["pmid"] for o in neg} & {o["pmid"] for o in pos}),
              "every item a distinct PMID; no NEG shares a POS PMID")
        check(st["state"] == ("AS_REGISTERED" if len(neg) == 3 and len(out) >= 5 else "UNDERPOWERED"), "frame state")
        by = {i["item_id"]: i for i in items}
        check(all(o["text_slot"] == "SENTENCE" and o["text_slot_kind"] == 1 and o["rendering"]["item_id"] == o["item_id"] for o in out),
              "calibration items are kind 1 and carry their rendering record")
        for o in out:
            t = by[o["item_id"]]["slots"]
            check(iv4.verb_ok(recs[o["stmt_id"]]["relation"], t["TEXT"], va["calibration"]["relation_verbs"])
                  and not iv4.hedged(t["TEXT"], va["calibration"]["hedge_words"]), "every drawn TEXT states its claim: " + o["item_id"])
            if o["source_claim"]:
                check(" modifies " in t["STATEMENT"] and ", making " in t["STATEMENT"], "a drawn source claim renders as the row's claim")
        check(all(o["corrupted"] is None or o["label"] == "NEG" for o in out), "only NEG items carry a corruption")
        check(not any(o["stmt_id"] in ("S-F4", "S-F5", "S-F8", "S-F9", "S-F10", "S-F12", "S-F13") for o in out),
              "hedged (whole word or stem), unnamed, guarded, judged, V2 and site-unstated rows are never drawn")
        cal_rows = out

        class FakeFT:
            stats = collections.Counter()

            def __init__(self):
                self.asked = []

            def prefetch(self, pmids):
                self.asked.extend(pmids)

            def of(self, pm):
                if pm == "900105":
                    return "PMC9", ["FIXA activates FIXC in akathisia models. FIXA activates FIXC strongly. Unrelated."], None
                return None, None, "NO_PMCID"
        ftx = FakeFT()
        abstracts = {"900108": {"title": "FIXTURE title", "abstract": "FIXTURE abstract."}}
        vout, vitems, vdoc = iv4.build_va(F.ROWS, recs, F.idx(), F.ENTS, titles, abstracts, F.JUDGED, [], x, ftx, va=va)
        fr = vdoc["frames"]["R1-SIGNOR"]
        check(fr["1_admitted_signor_traversable"] == 14 and fr["2_fresh_pmid"] == 13 and fr["drawn"] == 13,
              "R1-SIGNOR frame steps: " + json.dumps({k: fr.get(k) for k in ("1_admitted_signor_traversable", "2_fresh_pmid", "drawn")}))
        check(fr["text_slot"] == {"ABSTRACT": 1, "FULL_TEXT": 1, "SENTENCE": 11}, "text-slot kinds 1, 2, 3: " + json.dumps(fr["text_slot"]))
        check(sorted(ftx.asked) == ["900105", "900108"], "full text is asked only where kind 1 fails")
        k = {o["stmt_id"]: o for o in vout}
        vi = {i["stmt_id"]: i for i in vitems}
        check(k["S-F5"]["rendering"]["sentence_count"] == 1 and k["S-F5"]["rendering"]["firewall_sentences_dropped"] == 1
              and vi["S-F5"]["slots"]["TEXT"] == "FIXA activates FIXC strongly.", "kind 2: the first both-entity sentence, firewall drop counted")
        check(k["S-F8"]["rendering"]["kind3_reason"] == "NO_PMCID" and vi["S-F8"]["slots"]["TEXT"] == "FIXTURE title FIXTURE abstract.",
              "kind 3: title and abstract, with its reason")
        check(vi["S-F4"]["slots"]["TEXT"] == "FIXA may activate FIXB." and k["S-F4"]["text_slot_kind"] == 1,
              "R1 kind 1: the curator parts naming both (no hedge rule outside calibration)")
        check(vi["S-F1"]["slots"]["TEXT"] == "FixAlpha activates FIXB in cells.", "kind 1 keeps only the parts naming both")
        check(k["S-F6A"]["source_claim"] and " modifies " in vi["S-F6A"]["slots"]["STATEMENT"], "R1 source claim rendered as the row's claim")
        rend = iv4.rendering_rows(cal_rows, vout)
        check(len(rend) == len(cal_rows) + len(vout) and rend[0]["frame"] == "CALIBRATION" and rend[-1]["frame"] == "R1-SIGNOR",
              "the rendering record: calibration then R1-SIGNOR")
        dropped = [d for o in vout for e in o["rendering"]["entities"] for d in e["dropped"]]
        check({"name": "FIXZ9", "reason": "OTHER_GENE:P0FIXZ9"} in dropped, "the guard's drops are recorded")
        vout2, _, _ = iv4.build_va(F.ROWS, recs, F.idx(), F.ENTS, titles, abstracts, F.JUDGED, [{"pmid": "900101"}], x, FakeFT(), va=va)
        check("900101" not in {o["pmid"] for o in vout2} and len(vout2) == 12, "calibration PMIDs leave the R1-SIGNOR frame")
    finally:
        iv3.SiteBook = saved


# ---------------------------------------------------------------- 8. gate and routes (P6)
def test_routes():
    v2 = {"rule": "x", "routes": [{"route": "R1-ChEMBL", "state": "TRAVERSE", "basis_file": "runs/P2B/chembl-check.json", "basis_value": 1},
                                  {"route": "R1-UniProt-CA", "state": "TRAVERSE", "basis_file": "b", "basis_value": 2},
                                  {"route": "R1-SIGNOR", "state": "GATED", "basis_file": "c", "basis_value": 3},
                                  {"route": "R2", "state": "GATED", "basis_file": "d", "basis_value": 4},
                                  {"route": "R3", "state": "GATED", "basis_file": "e", "basis_value": 5}]}
    sig_hi = {"precision": 0.95, "floor": 0.9, "state": "COMPLETE", "wilson95": [0.9, 0.98]}
    sig_lo = dict(sig_hi, precision=0.85)
    sig_eq = dict(sig_hi, precision=0.9)
    sig_inc = dict(sig_hi, state="INCOMPLETE")
    for verdict, sig, gate, r1 in (("PASS", sig_hi, "OPEN", "TRAVERSE"), ("PASS", sig_eq, "OPEN", "TRAVERSE"),
                                   ("PASS", sig_lo, "OPEN", "GATED"), ("PASS", sig_inc, "OPEN", "GATED"),
                                   ("FAIL", sig_hi, "CLOSED", "GATED"), ("UNDERPOWERED", sig_hi, "CLOSED", "GATED"),
                                   ("INCOMPLETE", sig_hi, "CLOSED", "GATED"), ("PASS", dict(sig_hi, precision=None), "OPEN", "GATED")):
        g, rows = p2d_report.gate_and_routes({"verdict": verdict, "TF1": 0.9, "TF2": 1.0, "catch_per_type": {}}, sig, v2)
        st = {r["route"]: r["state"] for r in rows}
        check(g["state"] == gate and st["R1-SIGNOR"] == r1, f"P6 branch {verdict}/{sig.get('precision')}/{sig.get('state')} -> {gate}, {r1}")
        check(st["R1-ChEMBL"] == "TRAVERSE" and st["R1-UniProt-CA"] == "TRAVERSE" and st["R2"] == "GATED" and st["R3"] == "GATED"
              and all(r["basis_file"] == "registry/routes-v2.json" for r in rows if r["route"] != "R1-SIGNOR"),
              "the other routes as routes-v2.json, citing it")
        check(all(r.get("basis_file") and "basis_value" in r for r in rows) and g["basis_file"] == "runs/P2D/metrics.json",
              "every row cites its file and value")


# ---------------------------------------------------------------- 9. panel
def test_panel():
    env = dict(os.environ, MM_RUN="P2D")
    r = subprocess.run(["node", os.path.join(HERE, "panel", "selftest-p2d.mjs")], capture_output=True, text=True, env=env, encoding="utf-8")
    check(r.returncode == 0 and "selftest PASS" in r.stdout, "panel statement-check-v4 self-test: " + (r.stdout.strip().splitlines() or ["(no output)"])[-1])


def main():
    test_net_p2d()
    test_names()
    test_fulltext()
    test_verbs_hedges()
    test_fresh_papers()
    test_claim_rendering()
    test_builders()
    test_routes()
    test_panel()
    print(f"{N[0] - len(FAILS)} checks passed, {len(FAILS)} failed")
    print("selftest PASS" if not FAILS else f"selftest FAIL ({len(FAILS)})")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
