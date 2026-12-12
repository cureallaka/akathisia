"""Offline self-test for the P3b tools (HANDOFF-2026-10-06d T1 s2) on the SYNTHETIC fixtures in tests/p3b/ (and the v1
pools of tests/p3a/).

    py -B discovery/mechmap/tools/selftest_p3b.py      # -> "selftest PASS"

Covers: the hashed P3a tools unchanged; net_p3b (read order p3b -> p3a -> p2d -> p2c -> p2b -> p2, earlier cap markers
read as misses, writes only to http-p3b, the per-run and UTC-day caps, the host list, net_p3a.install keeping P3B);
normalisation and the abbreviation rule; the web lookups' parsing (ChEMBL pref_name and search synonyms with parents,
UniProt primary and synonym genes, OLS4 label and exact synonyms only, ancestors, HTTP failures, the firewall, cap
persistence); every lookup path and its AMBIGUOUS case (drugs: A-seed, drug universe, ChEMBL with one parent and two,
code-name spellings, salt words, stereo kept; proteins: the receptor grammar with requires_family_word and the r
suffix, the marker table and a family marker, gene_exact under the name guard; regions: adjective, abbreviation, OLS4
under brain and outside it; cell populations: the MSN grammar, CL, the class table and the TAN place, a neuron at a
region; transmitter abbreviations; places); the unresolved classes and LOOKUP_CAP; v2 never touching a v1 RESOLVED or
AMBIGUOUS mention; the table verification; the store builder (v2 ids, the implied place and its conflict, readouts:
v1 first, exact matching after normalisation with no partial match, both sign directions, the abbreviation rule, the
pre-store probe and its candidate); the readout candidates, items, the J1 -> J2 -> S entry rule and AMBIGUOUS phrases;
the seat gate's pass, fail and selection; the judging order, the cap stop, the 28 under S and gate.jsonl; the
rendering of a mention as written; the carry-over check; the diagnostic's SIGN rule; the report block; the P3b panel
self-test (node). The network is never used: requests are served from temporary caches or fakes.
"""
import contextlib
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(MM, "tests", "p3a"))
sys.path.insert(0, os.path.join(MM, "tests", "p3b"))
import net  # noqa: E402

net.set_offline(True)
import fixtures_p3a as F3  # noqa: E402
import fixtures_p3b as FX  # noqa: E402
import net_p2b  # noqa: E402
import net_p2c  # noqa: E402
import net_p2d  # noqa: E402
import net_p3a  # noqa: E402
import net_p3b  # noqa: E402
import p3b_report  # noqa: E402
import r3_resolve as rr  # noqa: E402
import r3_store as rs  # noqa: E402
import r3b_diag as rbd  # noqa: E402
import r3b_gate as rbg  # noqa: E402
import r3b_resolve as rb  # noqa: E402
import r3b_store as rbs  # noqa: E402
import readout_v2 as rv2  # noqa: E402
import seat_gate as sg  # noqa: E402
import validate_v3  # noqa: E402
from mmlib import Firewall, load_registry  # noqa: E402

FAILS = []
N = [0]
REG = load_registry("r3-resolution-v2.json")
P10 = load_registry("mappings-v2.json")["p10"]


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


# ---------------------------------------------------------------- 0. the hashed P3a tools are unchanged
def test_hashed_tools():
    man = rs.read_json(os.path.join(MM, "store", "r3", "manifest.json"))
    bad = []
    for t, h in man["tool_versions_sha256_16"].items():
        with open(os.path.join(HERE, t), "rb") as f:
            if hashlib.sha256(f.read()).hexdigest()[:16] != h:
                bad.append(t)
    check(not bad and len(man["tool_versions_sha256_16"]) == 11, "the 11 tools store/r3's manifest hashes are byte-identical: " + ",".join(bad))


# ---------------------------------------------------------------- 1. net_p3b
@contextlib.contextmanager
def temp_net():
    tmp = tempfile.mkdtemp(prefix="mm-selftest-p3b-")
    saved = (net.WORK, net.CACHE, net.COUNTS, net.LOCK, net.OFFLINE, net_p2b.CACHE_P2B, net_p2c.CACHE_P2C, net_p2d.CACHE_P2D,
             net_p3a.CACHE_P3A, net_p3b.CACHE_P3B, net_p3b.COUNTS_P3B, net_p3b.LOCK_P3B, net_p3b.ROOTS_READ,
             dict(net_p3b.HOSTS), dict(net_p3b.DAY_CAPS))
    try:
        net.WORK, net.CACHE = tmp, os.path.join(tmp, "cache-p2")
        net.COUNTS, net.LOCK = os.path.join(tmp, "counts-p2.json"), os.path.join(tmp, "counts-p2.json.lock")
        net_p2b.CACHE_P2B = os.path.join(tmp, "cache-p2b")
        net_p2c.CACHE_P2C = os.path.join(tmp, "cache-p2c")
        net_p2d.CACHE_P2D = os.path.join(tmp, "cache-p2d")
        net_p3a.CACHE_P3A = os.path.join(tmp, "cache-p3a")
        net_p3b.CACHE_P3B = os.path.join(tmp, "cache-p3b")
        net_p3b.COUNTS_P3B, net_p3b.LOCK_P3B = os.path.join(tmp, "counts-p3b.json"), os.path.join(tmp, "counts-p3b.json.lock")
        net_p3b.ROOTS_READ = (net_p3b.CACHE_P3B, net_p3a.CACHE_P3A, net_p2d.CACHE_P2D, net_p2c.CACHE_P2C, net_p2b.CACHE_P2B, net.CACHE)
        for h in net_p3b.HOSTS:
            net_p3b.HOSTS[h] = (0.0, net_p3b.HOSTS[h][1])
        net_p3b.install()
        net.OFFLINE = True
        yield tmp
    finally:
        (net.WORK, net.CACHE, net.COUNTS, net.LOCK, net.OFFLINE, net_p2b.CACHE_P2B, net_p2c.CACHE_P2C, net_p2d.CACHE_P2D,
         net_p3a.CACHE_P3A, net_p3b.CACHE_P3B, net_p3b.COUNTS_P3B, net_p3b.LOCK_P3B, net_p3b.ROOTS_READ, hosts, days) = saved
        net_p3b.HOSTS.clear()
        net_p3b.HOSTS.update(hosts)
        net_p3b.DAY_CAPS.clear()
        net_p3b.DAY_CAPS.update(days)
        net_p3b.uninstall()
        shutil.rmtree(tmp, ignore_errors=True)


def put(root, url, body, status=200, method="GET", req_body="", **extra):
    p = net_p3b._root_path(root, method, url, req_body)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    rec = {"method": method, "url": url, "request_body": req_body, "status": status, "body": body, "charset": "utf-8"}
    rec.update(extra)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(rec, f)
    return p


@contextlib.contextmanager
def fake_urlopen(status=200, body=b"{}"):
    saved = net_p3b.urllib.request.urlopen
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
    net_p3b.urllib.request.urlopen = fake
    try:
        yield seen
    finally:
        net_p3b.urllib.request.urlopen = saved


def test_net_p3b():
    u = "https://rest.uniprot.org/uniprotkb/search?query=fixquery"
    with temp_net():
        put(net.CACHE, u, "p2")
        put(net_p3a.CACHE_P3A, u, "p3a")
        check(net.get(u)["body"] == "p3a", "read order: the P3a root before the P2 root")
        put(net_p3b.CACHE_P3B, u, "p3b")
        check(net.get(u)["body"] == "p3b", "read order: the P3b root first")
        u2 = u + "2"
        put(net_p3a.CACHE_P3A, u2, "", cap_reached=True, final_failure=True)
        put(net_p2d.CACHE_P2D, u2, "p2d")
        check(net.get(u2)["body"] == "p2d", "an earlier run's cap marker reads as a miss")
        check(isinstance(raises(lambda: net.get(u + "3"), net.CacheMiss), net.CacheMiss), "offline: a miss in every root is CacheMiss")
        net.OFFLINE = False
        with fake_urlopen(body=b"live") as seen:
            r = net.get(u + "4")
        check(r["body"] == "live" and len(seen) == 1 and os.path.exists(net_p3b.cache_path("GET", u + "4"))
              and not os.path.exists(net_p3a.cache_path("GET", u + "4")), "a live request is cached only under http-p3b")
        check(net_p3b.counts().get("rest.uniprot.org") == 1, "live requests are counted per host")
        net_p3b.HOSTS["rest.uniprot.org"] = (0.0, 1)
        e = raises(lambda: net.get(u + "5"), net.CapReached)
        check(isinstance(e, net.CapReached), "the per-run cap raises CapReached")
        net.OFFLINE = True
        check(isinstance(raises(lambda: net.get(u + "5"), net.CapReached), net.CapReached), "a cap marker replays offline")
        net.OFFLINE = False
        net_p3b.DAY_CAPS["www.ebi.ac.uk"] = 0
        e = raises(lambda: net.get("https://www.ebi.ac.uk/fix"), net_p3a.DayStop)
        check(isinstance(e, net_p3b.DayStop) and not os.path.exists(net_p3b.cache_path("GET", "https://www.ebi.ac.uk/fix")),
              "the UTC-day cap raises DayStop and caches nothing")
        check(isinstance(raises(lambda: net.get("https://openrouter.ai/api/v1/models"), ValueError), ValueError),
              "openrouter.ai is never reached through net")
        net_p3a.install()
        check(net.request is net_p3b.request, "net_p3a.install() re-installs P3B while P3B is installed")
        net.OFFLINE = True


# ---------------------------------------------------------------- 2. normalisation and abbreviations
def test_normalise():
    N_ = rb.normalise
    check(N_("D(2) receptors") == "d2 receptor" and N_("A(2A)R") == "a2ar" and N_("5-HT(1A) receptor") == "5-ht1a receptor"
          and N_("D-2") == "d2" and N_("5-HT-1A") == "5-ht1a", "subscripts lose their brackets and hyphens")
    check(N_("adenosine A2A receptors (A2AR)") == "adenosine a2a receptor", "a trailing abbreviation and a plural removed")
    check(N_("GABA(B)") == "gaba(b)" and N_("SKF-38393") == "skf-38393" and N_("sigma-1") == "sigma-1",
          "a bracket without a digit and a long code are kept")
    check(N_("ΔFosB") == "deltafosb" and N_("α2A") == "alpha2a" and N_("µ-opioid") == "mu-opioid", "Greek letters spelled out")
    check(N_("MSNs") == "msn" and N_("processes") == "process" and N_("status") == "status" and N_("nucleus") == "nucleus"
          and N_("analysis") == "analysis" and N_("D2Rs") == "d2r", "the plural rule (s, es; not ss/us/is)")
    check(rb.onto_norm("hippocampus (Crosby)") != N_("hippocampus") and rb.onto_norm("Nucleus accumbens") == N_("nucleus accumbens"),
          "an ontology name keeps its parenthesis and takes the plural rule")
    ab = rb.abbreviations(FX.TITLE, FX.ABSTRACT)
    check(ab.get("D2R") == "D2 receptors" and ab.get("FLA") == "fixal locomotor activity" and ab.get("MSNs") == "Medium spiny neurons",
          "Schwartz and Hearst: long form then (short form): " + json.dumps(ab))
    check(rb.abbreviations("the fixal locomotor activity (FLA)", "fixed lateral area (FLA)") == {},
          "a short form defined with two long forms is not used")
    check(rb.extract_pairs("we measured FLA (fixal locomotor activity) daily") == [("FLA", "fixal locomotor activity")],
          "the reverse form: short form then (long form)")
    check(rb.expand("D2R in MSNs", {"D2R": "D2 receptor", "MSN": "medium spiny neuron"}) == "D2 receptor in medium spiny neurons"
          and rb.expand("aD2R", {"D2R": "x"}) == "aD2R", "expansion: whole word, case-sensitive, a plural s kept")


# ---------------------------------------------------------------- 3. web lookups (parsing, through temporary caches)
def test_web():
    with temp_net() as tmp:
        fw = Firewall({"schema": "fix", "patterns": [{"id": "T9", "regex": "fixforbidden"}], "mesh_descriptors": []})
        w = rb.Web(cap_file=os.path.join(tmp, "cap.json"), fw=fw)
        R = resolver(web=w)
        pref = rb.CHEMBL + "molecule.json?" + urllib.parse.urlencode({"pref_name__iexact": "fixparentol", "limit": "100"})
        srch = rb.CHEMBL + "molecule/search.json?" + urllib.parse.urlencode({"q": "fixparentol", "limit": "100"})
        put(net_p3b.CACHE_P3B, pref, json.dumps({"page_meta": {"total_count": 1}, "molecules": [
            {"molecule_chembl_id": "CHEMBL0FIXX", "pref_name": "FIXPARENTOL", "molecule_hierarchy": {"parent_chembl_id": "CHEMBL0FIXX"}}]}))
        put(net_p3b.CACHE_P3B, srch, json.dumps({"page_meta": {"total_count": 4}, "molecules": [
            {"molecule_chembl_id": "CHEMBL0FIXS", "pref_name": "FIXPARENTOL HYDROCHLORIDE", "molecule_hierarchy": {"parent_chembl_id": "CHEMBL0FIXP"},
             "molecule_synonyms": [{"molecule_synonym": "Fixparentol hcl"}]},
            {"molecule_chembl_id": "CHEMBL0FIXQ", "pref_name": None, "molecule_hierarchy": {"parent_chembl_id": "CHEMBL0FIXZ"},
             "molecule_synonyms": []},
            {"molecule_chembl_id": "CHEMBL0FIXP", "pref_name": "FIXPARENTOL", "molecule_hierarchy": {"parent_chembl_id": "CHEMBL0FIXP"},
             "molecule_synonyms": []},
            {"molecule_chembl_id": "CHEMBL0FIXR", "pref_name": "FIXPARENTOLATE", "molecule_hierarchy": None, "molecule_synonyms": []}]}))
        check(w.chembl(["fixparentol"], R.drug_norm) == {"chembl:CHEMBL0FIXP"} and w.chembl_label("chembl:CHEMBL0FIXP") == "FIXPARENTOL",
              "ChEMBL: pref_name and exact synonym hits (after salt words) in the search results map to their parent; fuzzy hits "
              "and the pref_name iexact filter are not used (brief corrections C1, C2)")
        q = 'gene_exact:"fixgene" AND organism_id:9606 AND reviewed:true'
        uu = rb.UNIPROT_SEARCH + urllib.parse.quote(q, safe="-_.!~*'()") + "&fields=accession,gene_names,protein_name&size=50&format=json"
        put(net_p3b.CACHE_P3B, uu, json.dumps({"results": [
            {"primaryAccession": "P0FIXG", "genes": [{"geneName": {"value": "FIXGENE"}, "synonyms": [{"value": "FG1"}]}]},
            {"primaryAccession": "P0FIXH", "genes": [{"geneName": {"value": "FIXH"}, "synonyms": [{"value": "Fixgene"}]}]},
            {"primaryAccession": "P0FIXI", "genes": [{"geneName": {"value": "FIXI"}, "synonyms": [{"value": "FIXGENE2"}]}]}]}))
        prim, syn = w.uniprot_gene("fixgene")
        check(prim == {"P0FIXG": "FIXGENE"} and syn == {"P0FIXH": "FIXH"}, "UniProt: primary and synonym gene matches, exact after normalisation")
        so = rb.OLS_SEARCH + urllib.parse.urlencode({"q": "fixal nucleus", "ontology": "uberon", "queryFields": "label,synonym",
                                                     "exact": "true", "type": "class", "rows": "50"})
        put(net_p3b.CACHE_P3B, so, json.dumps({"response": {"docs": [
            {"obo_id": "UBERON:9000014", "label": "fixal nucleus", "iri": "http://fix/14", "exact_synonyms": []},
            {"obo_id": "UBERON:9000015", "label": "fixal nucleus proper", "iri": "http://fix/15", "exact_synonyms": ["Fixal Nucleus"]},
            {"obo_id": "UBERON:9000016", "label": "fixal other", "iri": "http://fix/16", "exact_synonyms": [], "related_synonyms": ["fixal nucleus"]},
            {"obo_id": "CL:9000016", "label": "fixal nucleus", "iri": "http://fix/c16", "exact_synonyms": []}]}}))
        hits = w.ols(["fixal nucleus"], "fixal nucleus", "uberon")
        check(set(hits) == {"UBERON:9000014", "UBERON:9000015"}, "OLS4: the label or an exact synonym, in the asked ontology; a related synonym is not enough")
        e14 = urllib.parse.quote(urllib.parse.quote("http://fix/14", safe=""), safe="")
        put(net_p3b.CACHE_P3B, rb.OLS_ANCESTORS.format(ont="uberon", iri=e14), json.dumps({"_embedded": {"terms": [{"obo_id": "UBERON:0000955"}]}}))
        e15 = urllib.parse.quote(urllib.parse.quote("http://fix/15", safe=""), safe="")
        put(net_p3b.CACHE_P3B, rb.OLS_ANCESTORS.format(ont="uberon", iri=e15), json.dumps({"_embedded": {"terms": [{"obo_id": "UBERON:0000062"}]}}))
        check(w.under_brain("http://fix/14") and not w.under_brain("http://fix/15"), "ancestors: under brain or not")
        bad = rb.CHEMBL + "molecule/search.json?" + urllib.parse.urlencode({"q": "fixbroken", "limit": "100"})
        put(net_p3b.CACHE_P3B, bad, "<html>", status=500, final_failure=True)
        e = raises(lambda: w.chembl(["fixbroken"], R.drug_norm), rb.LookupStop)
        check(isinstance(e, rb.LookupStop) and e.cls == "LOOKUP_FAILED", "HTTP 500 after net's retries is LOOKUP_FAILED")
        nf = rb.CHEMBL + "molecule/CHEMBL0FIXNONE.json"
        put(net_p3b.CACHE_P3B, nf, "", status=404)
        check(w.chembl_label("chembl:CHEMBL0FIXNONE") is None, "HTTP 404 is no record")
        e = raises(lambda: w.chembl(["fixforbidden"], R.drug_norm), rb.LookupStop)
        check(isinstance(e, rb.LookupStop) and e.cls == "FIREWALL", "a query matching the firewall term list is never sent")
        net.OFFLINE = False
        net_p3b.HOSTS["www.ebi.ac.uk"] = (0.0, 0)
        e = raises(lambda: w.chembl(["fixcapping"], R.drug_norm), rb.LookupStop)
        check(isinstance(e, rb.LookupStop) and e.cls == "LOOKUP_CAP" and os.path.exists(os.path.join(tmp, "cap.json")),
              "a cap reached is LOOKUP_CAP and is persisted")
        net.OFFLINE = True
        net_p3b.DAY_CAPS["www.ebi.ac.uk"] = 0
        w2 = rb.Web(cap_file=os.path.join(tmp, "cap.json"), fw=fw)
        e = raises(lambda: w2.chembl(["fixcapping"], R.drug_norm), rb.LookupStop)
        check(isinstance(e, rb.LookupStop) and e.cls == "LOOKUP_CAP", "offline, a persisted cap replays as LOOKUP_CAP")


# ---------------------------------------------------------------- 4. the resolver's lookup paths
def v1_pools(compounds=None):
    return rr.Pools(F3.SEEDS, F3.PROTEIN_NAMES, F3.FAMILIES, compounds or F3.COMPOUNDS, F3.REGIONS, F3.CELLS, F3.READOUTS, F3.guard)


def resolver(web=None, compounds=None, r2_small=None):
    t = rb.tables_for(FX.CHECK, reg=REG, v1_small=r2_small if r2_small is not None else FX.R2_SMALL,
                      universe=rb.drug_universe_index(FX.UNIVERSE, salts=set(REG["drugs"]["salt_words_dropped"])))
    return rb.Resolver2(v1_pools(compounds), t, web or FX.FakeWeb(), REG)


def test_lookups():
    web = FX.FakeWeb()
    R = resolver(web)
    o = R.resolve("Fixadol", "DRUG")
    check(o.state == "RESOLVED" and o.via == "V1" and not web.calls, "v2 never touches a v1 RESOLVED mention")
    o = R.resolve("fixtin", "PROTEIN")
    check(o.state == "AMBIGUOUS" and o.via == "V1" and not web.calls, "v2 never touches a v1 AMBIGUOUS mention")
    # drugs
    o = R.resolve("Fixadol citrate", "DRUG")
    check(o.id == "chembl:CHEMBL0FIX" and o.via == "V1_NORM", "salt words dropped, then the v1 pools: " + repr(o))
    check(R.resolve("Fixuni", "DRUG").via == "DRUG_UNIVERSE" and R.resolve("Fixuni", "DRUG").id == "chembl:CHEMBL0FIXU",
          "the drug universe by name")
    o = R.resolve("fixshared", "DRUG")
    check(o.state == "AMBIGUOUS" and o.via == "DRUG_UNIVERSE", "AMBIGUOUS: one name, two universe drugs")
    o = R.resolve("Fixparentols", "DRUG")
    check(o.id == "chembl:CHEMBL0FIXP" and o.via == "CHEMBL" and R.labels["chembl:CHEMBL0FIXP"]["label"] == "LABEL-CHEMBL0FIXP",
          "ChEMBL with one parent (the label read for the entity)")
    o = R.resolve("fixtwol", "DRUG")
    check(o.state == "AMBIGUOUS" and o.via == "CHEMBL" and len(o.cands) == 2, "AMBIGUOUS: two ChEMBL parents")
    o = R.resolve("FX1234", "DRUG")
    check(o.id == "chembl:CHEMBL0FIXC" and ("chembl", ("fx 1234", "fx-1234", "fx1234")) in web.calls,
          "a code name is looked up with a space, a hyphen and neither, hits pooled")
    o = R.resolve("(-)-fixparentol", "DRUG")
    check(o.state == "UNRESOLVED" and ("chembl", ("(-)-fixparentol",)) in web.calls, "a stereo prefix is kept; nothing is stripped")
    cls = {n: R.resolve(n, "DRUG").cls for n in ("high-fix diet", "fixal lesion", "FIXA knockout", "fixamol/fixidol", "fixcapped", "fixbroken", "fixnone")}
    check(cls == {"high-fix diet": "DIET", "fixal lesion": "PROCEDURE", "FIXA knockout": "GENOTYPE", "fixamol/fixidol": "MIXTURE",
                  "fixcapped": "LOOKUP_CAP", "fixbroken": "LOOKUP_FAILED", "fixnone": "OTHER"}, "drug unresolved classes: " + json.dumps(cls))
    # small molecules
    o = R.resolve("extracellular fixamine", "SMALL_MOLECULE")
    check(o.id == "chebi:99999" and o.via == "V1_NORM", "small molecules: modifiers dropped")
    comps = dict(F3.COMPOUNDS, **{"chebi:99997": ["dopamine"]})
    o = resolver(compounds=comps, r2_small={"chebi:99997"}).resolve("DA", "SMALL_MOLECULE")
    check(o.id == "chebi:99997" and o.via == "TRANSMITTER_ABBREVIATION", "a transmitter abbreviation -> the listed molecule")
    o = resolver(compounds=comps, r2_small={"chebi:99999"}).resolve("DA", "SMALL_MOLECULE")
    check(o.state == "UNRESOLVED" and o.cls == "OTHER", "a transmitter abbreviation resolves only to a molecule on the r2 list")
    check(R.resolve("[3H]fixligand binding potential", "SMALL_MOLECULE").cls == "RADIOLIGAND", "small-molecule class RADIOLIGAND")
    # proteins
    o = R.resolve("D2Rs", "PROTEIN")
    check(o.id == "uniprot:P0FIXDRD2" and o.via == "RECEPTOR_TABLE", "the receptor grammar: D2Rs -> DRD2")
    check(R.resolve("A1 receptor", "PROTEIN").state == "UNRESOLVED" and R.resolve("adenosine A1 receptors", "PROTEIN").id == "uniprot:P0FIXADORA1",
          "requires_family_word: A1 needs 'adenosine'")
    check(R.resolve("H3R", "PROTEIN").id == "uniprot:P0FIXHRH3" and R.resolve("H3 receptor", "PROTEIN").state == "UNRESOLVED",
          "requires_family_word_or_r_suffix: H3R resolves, 'H3 receptor' does not")
    check(R.resolve("mu opioid receptor", "PROTEIN_FAMILY_OR_COMPLEX").id == "uniprot:P0FIXOPRM1"
          and R.resolve("dopamine D2 autoreceptors", "PROTEIN").id == "uniprot:P0FIXDRD2"
          and R.resolve("alpha2A-adrenoceptor", "PROTEIN").id == "uniprot:P0FIXADRA2A", "family words and receptor words removed")
    check(R.resolve("D2-like receptors", "PROTEIN").state == "UNRESOLVED" and R.resolve("dopamine D5 heteroreceptor", "PROTEIN").id == "uniprot:P0FIXDRD5",
          "a class name stays unresolved; a family word selects the family")
    check(R.resolve("adenosine D2 receptor", "PROTEIN").via != "RECEPTOR_TABLE", "a code outside the named family does not resolve")
    o = R.resolve("c-Fos", "PROTEIN")
    check(o.id == "uniprot:P0FIXFOS" and o.via == "MARKER_TABLE", "the marker table")
    check(R.resolve("ERK1/2", "PROTEIN_FAMILY_OR_COMPLEX").id == "fam:FPLX:FIXERK" and R.resolve("CaMKII", "PROTEIN").via != "MARKER_TABLE",
          "a family marker the pinned FamPlex lists resolves; a dropped one does not")
    check(R.resolve("DAT", "PROTEIN").via != "MARKER_TABLE", "a dropped table row is never used")
    o = R.resolve("Fixgene", "PROTEIN")
    check(o.id == "uniprot:P0FIXG" and o.via == "UNIPROT_GENE" and R.labels["uniprot:P0FIXG"]["label"] == "FIXGENE",
          "gene_exact: a primary gene name")
    check(R.resolve("fixsyn", "PROTEIN").id == "uniprot:P0FIXS", "gene_exact: a gene synonym")
    o = R.resolve("fixdup", "PROTEIN")
    check(o.state == "AMBIGUOUS" and o.via == "UNIPROT_GENE", "AMBIGUOUS: a synonym of two genes")
    check(R.resolve("fixprim", "PROTEIN").id == "uniprot:P0FIXP1", "the name guard: another gene's primary symbol resolves only to that gene")
    n0 = len(web.calls)
    check(R.resolve("fx", "PROTEIN").state == "UNRESOLVED" and not [c for c in web.calls[n0:] if c[0] == "uniprot"],
          "gene_exact needs at least 3 characters")
    check(R.resolve("lack of FIXQ", "PROTEIN").cls == "LOSS_OF_FUNCTION" and R.resolve("[125I]fix binding sites", "PROTEIN").cls == "RADIOLIGAND_SITE",
          "protein classes")
    o = R.resolve("FG", "PROTEIN", {"FG": "fixgene"}, ctx="920001")
    o2 = R.resolve("FG", "PROTEIN", {}, ctx="920002")
    check(o.id == "uniprot:P0FIXG" and o2.state == "UNRESOLVED", "the abbreviation rule: a short form the paper defines is replaced first")
    # regions
    check(R.resolve("striatal", "REGION").id == "UBERON:9000002" and R.resolve("striatal", "REGION").via == "REGION_TABLE", "the adjective table")
    check(R.resolve("PFC", "REGION").id == "UBERON:9000020", "the region abbreviation table")
    o = R.resolve("fixal cortex", "REGION")
    check(o.id == "UBERON:9000010" and o.via == "OLS4_UBERON" and R.labels["UBERON:9000010"]["label"] == "fixal cortex", "OLS4: a term under brain")
    check(R.resolve("fixal liver", "REGION").state == "UNRESOLVED", "OLS4: a term outside brain is not used")
    check(R.resolve("fixal twin", "REGION").state == "AMBIGUOUS", "AMBIGUOUS: two UBERON terms")
    check(R.resolve("hippocampal", "REGION").state == "UNRESOLVED", "a dropped adjective row is never used")
    check(R.resolve("fixal cell cultures", "REGION").cls == "NON_ANATOMICAL" and R.resolve("various regions", "REGION").cls == "VAGUE"
          and R.resolve("fixal lesions", "REGION").cls == "PROCEDURE", "region classes")
    # cell populations
    check(R.resolve("D1-SPNs", "CELL_POPULATION").id == "CL:4023026" and R.resolve("striatonigral cells", "CELL_POPULATION").id == "CL:4023026"
          and R.resolve("D2 receptor-expressing neurons", "CELL_POPULATION").id == "CL:4023029", "the MSN grammar")
    check(R.resolve("D1-SPNs", "CELL_POPULATION").via == "MSN_GRAMMAR", "via MSN_GRAMMAR")
    check(R.resolve("medium-sized spiny neurons", "CELL_POPULATION").state == "UNRESOLVED", "a grammar row whose CL id failed its check is not used")
    o = R.resolve("fix glia", "CELL_POPULATION")
    check(o.id == "CL:9000050" and o.via == "OLS4_CL", "OLS4 CL")
    o = R.resolve("GABAergic neurons", "CELL_POPULATION")
    check(o.id == "CL:0000617" and o.via == "CLASS_TABLE" and o.place is None, "the class table")
    o = R.resolve("TANs", "CELL_POPULATION")
    check(o.id == "CL:0000108" and o.place == rb.STRIATUM, "a TAN is placed in striatum")
    o = R.resolve("striatal neurons", "CELL_POPULATION")
    check(o.id == "CL:0000540" and o.place == "UBERON:9000002" and o.via == "NEURON_AT_REGION", "a neuron at a region (adjective)")
    o = R.resolve("neurons of the fixal cortex", "CELL_POPULATION")
    check(o.id == "CL:0000540" and o.place == "UBERON:9000010", "neurons of a region (OLS4)")
    check(R.resolve("fixal liver neurons", "CELL_POPULATION").state == "UNRESOLVED", "a neuron at a place outside brain stays unresolved")
    check(R.resolve("fixrat mice", "CELL_POPULATION").cls == "GENOTYPE_OR_STRAIN" and R.resolve("fix astrocytes", "CELL_POPULATION").cls == "NON_NEURONAL",
          "cell-population classes")
    # places
    check(R.place("striatal").id == "UBERON:9000002" and R.place("D1 SPNs").id == "CL:4023026" and R.place("the FS").via == "V1",
          "places: v1, the region table, the MSN grammar")
    check(R.place("striatal neurons").state == "UNRESOLVED", "a place is never a neuron-at-region pair")


# ---------------------------------------------------------------- 5. the table verification
def test_verify_tables():
    doc = rb.verify_tables(REG, FX.FakeWeb(), v1_pools(), FX.FakeFamPlex())
    rec = {r["symbol"]: r for r in doc["receptor_table"]}
    mk = {r["key"]: r for r in doc["marker_table"]}
    check(rec["DRD2"]["state"] == "OK" and rec["DRD2"]["id"] == "uniprot:P0FIXD2R" and rec["DRD1"]["reason"] == "NO_ENTRY",
          "symbols: exactly one reviewed human entry, else dropped")
    check(mk["dat"]["reason"] == "MULTIPLE_ENTRIES" and mk["c-fos"]["state"] == "OK", "a symbol with two entries is dropped")
    fm = {r["key"]: r for r in doc["family_markers"]}
    check(fm["ERK1/2"]["id"] == "fam:FPLX:FIXERK" and fm["CaMKII"]["reason"] == "FAMPLEX_NOT_LISTED",
          "family markers: a FamPlex name or BEL equivalence, else dropped")
    adj = {r["key"]: r for r in doc["adjective_table"]}
    check(adj["striatal"]["state"] == "OK" and adj["striatal"]["id"] == "UBERON:9000002" and adj["striatal"]["via"] == "V1_NORM"
          and adj["cortical"]["reason"] == "NO_TERM", "region targets: v1 names first, then OLS4; no term -> dropped")
    cl = {r["id"]: r for r in doc["cl_ids"]}
    check(cl["CL:0000540"]["state"] == "OK" and cl["CL:0000108"]["reason"] == "OBSOLETE" and cl["CL:4023026"]["reason"] == "NOT_FOUND",
          "CL ids read by exact id: label, obsolete, not found")
    check(doc["chembl"]["chembl_db_version"] == "ChEMBL_FIX" and doc["counts"]["receptor_table"]["rows"] == len(doc["receptor_table"]),
          "the ChEMBL release and the counts are recorded")


# ---------------------------------------------------------------- 6. the builder
def builder(mode, readouts2=None):
    R = resolver()
    return rbs.Builder2(R.v1, R, P10, mode, readouts2)


def rec1(b, s, abbrevs=None, pmid="920101"):
    b.start(pmid, abbrevs or {})
    try:
        return b.record(s, pmid, "2001-02-03", [], F3.PCLASS), None
    except rs.Q as q:
        return None, q


def test_builder():
    s = F3.stmt(F3.ent("Fixparentol", "DRUG"), "INCREASES_AMOUNT", F3.ent("c-Fos", "PROTEIN", "striatal", "expression"),
                "Fixparentol increased c-Fos expression in striatal slices.")
    r, q = rec1(builder("build", {}), s)
    check(r is not None and r["subject"]["id"] == "chembl:CHEMBL0FIXP" and r["object"]["id"] == "var:uniprot:P0FIXFOS|UBERON:9000002|expression"
          and not validate_v3.check(r) and r["extraction"]["run_id"] == "P3A", "a record from v2 ids validates: " + repr(q and q.reason))
    s2 = F3.stmt(F3.ent("Fixparentol", "DRUG"), "INCREASES_AMOUNT", F3.ent("striatal neurons", "CELL_POPULATION", None, "firing_rate"), "q")
    r, q = rec1(builder("build", {}), s2)
    check(r is not None and r["object"]["id"] == "var:CL:0000540|UBERON:9000002|firing_rate" and r["context"]["region"] == "UBERON:9000002",
          "a neuron at a region takes the region as its place")
    s3 = F3.stmt(F3.ent("Fixparentol", "DRUG"), "INCREASES_AMOUNT", F3.ent("striatal neurons", "CELL_POPULATION", "fixal cortex", "firing_rate"), "q")
    r, q = rec1(builder("build", {}), s3)
    check(r is None and q.reason == "AMBIGUOUS_OBJECT_PLACE", "a stated place that differs from the neuron's region is AMBIGUOUS")
    s4 = F3.stmt(F3.ent("Fixparentol", "DRUG"), "INCREASES_AMOUNT", F3.ent("TANs", "CELL_POPULATION", "fixal cortex", "activity"), "q")
    r, q = rec1(builder("build", {}), s4)
    check(r is not None and r["object"]["id"] == "var:CL:0000108|UBERON:9000010|activity", "a TAN with a stated place keeps the stated place")
    v1 = F3.stmt(F3.ent("Fixadol", "DRUG"), "INCREASES_AMOUNT", F3.ent("fixomotion", "BEHAVIOUR_MEASURE"), "q")
    r, q = rec1(builder("build", {"fixomotion": ("construct:fix-dyskinesia", "OPPOSITE_DIRECTION")}), v1)
    check(r is not None and r["object"]["id"] == "construct:fix-hyperactivity" and r["relation"] == "CONTRIBUTES_TO" and r["sign"] == "+1",
          "readouts: v1's match first, unchanged")
    t2 = {"fix crawling": ("construct:fix-hyperactivity", "OPPOSITE_DIRECTION"), "fix chewing bout": ("construct:fix-dyskinesia", "SAME_DIRECTION")}
    up = F3.stmt(F3.ent("Fixadol", "DRUG"), "INCREASES_AMOUNT", F3.ent("Fix-crawling (FC)", "BEHAVIOUR_MEASURE"), "q")
    dn = F3.stmt(F3.ent("Fixadol", "DRUG"), "DECREASES_AMOUNT", F3.ent("fix crawling", "BEHAVIOUR_MEASURE"), "q")
    same = F3.stmt(F3.ent("Fixadol", "DRUG"), "DECREASES_AMOUNT", F3.ent("Fix chewing bouts", "BEHAVIOUR_MEASURE"), "q")
    ru, _ = rec1(builder("build", t2), up)
    rd_, _ = rec1(builder("build", t2), dn)
    rsm, _ = rec1(builder("build", t2), same)
    check(ru and ru["relation"] == "INHIBITS" and ru["sign"] == "-1" and rd_ and rd_["relation"] == "CONTRIBUTES_TO" and rd_["sign"] == "+1",
          "OPPOSITE_DIRECTION: an increase INHIBITS, a decrease CONTRIBUTES_TO")
    check(rsm and rsm["relation"] == "INHIBITS" and rsm["sign"] == "-1" and rsm["object"]["id"] == "construct:fix-dyskinesia",
          "SAME_DIRECTION: a decrease INHIBITS; matching after normalisation (case, plural)")
    part = F3.stmt(F3.ent("Fixadol", "DRUG"), "INCREASES_AMOUNT", F3.ent("inhibition of fix crawling", "BEHAVIOUR_MEASURE"), "q")
    r, q = rec1(builder("build", t2), part)
    check(r is None and q.reason == "UNMAPPED_READOUT" and q.cause == "NO_PHRASE", "no partial match: 'inhibition of <phrase>' stays unmapped")
    ab = F3.stmt(F3.ent("Fixadol", "DRUG"), "INCREASES_AMOUNT", F3.ent("FC", "BEHAVIOUR_MEASURE"), "q")
    r, q = rec1(builder("build", t2), ab, {"FC": "fix crawling"})
    check(r is not None and r["relation"] == "INHIBITS", "a readout abbreviation the paper defines is replaced first")
    asub = F3.stmt(F3.ent("fix running", "BEHAVIOUR_MEASURE"), "INCREASES_AMOUNT", F3.ent("fixamine", "SMALL_MOLECULE"), "q")
    r, q = rec1(builder("build", t2), asub)
    check(r is None and q.cause == "AS_SUBJECT", "a behaviour measure as subject stays AS_SUBJECT")
    pre = F3.stmt(F3.ent("Fixadol", "DRUG"), "INCREASES_AMOUNT", F3.ent("Fix crawling", "BEHAVIOUR_MEASURE"), "q")
    r, q = rec1(builder("pre"), pre)
    check(r is None and q.reason == "UNMAPPED_READOUT" and q.cause == "NO_PHRASE" and q.candidate == "fix crawling" and q.probe_reason is None,
          "pre-store: the readout is the only failing check -> a candidate")
    pre2 = F3.stmt(F3.ent("fixnone", "DRUG"), "INCREASES_AMOUNT", F3.ent("Fix crawling", "BEHAVIOUR_MEASURE"), "q")
    r, q = rec1(builder("pre"), pre2)
    check(r is None and q.candidate is None and q.probe_reason == "UNRESOLVED_SUBJECT", "pre-store: another failing check -> no candidate")
    check(rbs.readout_norm("Distance Travelled (DT)") == "distance traveled" and rbs.readout_norm("Stereotyped behaviours") == "stereotyped behavior"
          and rbs.readout_norm("Stop-signal_reaction times") == "stop signal reaction time", "the readout normaliser")
    doc = {"table": [{"phrase": "fix a", "construct": "construct:x", "direction": "SAME_DIRECTION"},
                     {"phrase": "Fix-a", "construct": "construct:y", "direction": "SAME_DIRECTION"},
                     {"phrase": "fix b", "construct": "construct:x", "direction": "OPPOSITE_DIRECTION"}]}
    check(rbs.readouts_v2(doc) == {"fix b": ("construct:x", "OPPOSITE_DIRECTION")}, "a table key reaching two constructs is left out")


# ---------------------------------------------------------------- 7. readout candidates, items and entry
def test_readouts():
    fw = Firewall({"schema": "fix", "patterns": [{"id": "T9", "regex": "fixforbidden"}], "mesh_descriptors": []})
    q = [{"pmid": "920201", "reason": "UNMAPPED_READOUT", "cause": "NO_PHRASE", "candidate": "fix crawling"},
         {"pmid": "920202", "reason": "UNMAPPED_READOUT", "cause": "NO_PHRASE", "candidate": "fix crawling"},
         {"pmid": "920202", "reason": "UNMAPPED_READOUT", "cause": "NO_PHRASE", "candidate": "locomotion"},
         {"pmid": "920203", "reason": "UNMAPPED_READOUT", "cause": "NO_PHRASE", "candidate": "grooming"},
         {"pmid": "920204", "reason": "UNMAPPED_READOUT", "cause": "NO_PHRASE", "candidate": "fixforbidden score"},
         {"pmid": "920205", "reason": "UNMAPPED_READOUT", "cause": "NO_PHRASE", "candidate": None, "probe_reason": "UNRESOLVED_SUBJECT"},
         {"pmid": "920206", "reason": "UNRESOLVED_SUBJECT"}]
    d = rv2.candidates_doc(q, fw=fw)
    check(d["candidates"] == [{"phrase": "fix crawling", "statements": 2, "pmids": 2}] and d["counts"]["excluded_v1_phrase"] == 1
          and d["counts"]["excluded_on_purpose"] == 1 and d["counts"]["firewall_dropped"] == 1,
          "candidates: v1 phrases and excluded_on_purpose left out, firewall flags dropped: " + json.dumps(d["counts"]))
    items, tracked = rv2.build_items(d, fw=fw, cap=3)
    check(len(tracked) == 7 and len(items) == 3 and sum(1 for t in tracked if not t["judged"]) == 4
          and items[0]["slots"]["MEASURE"] == "fix crawling" and "CONSTRUCT_DEFINITION" in items[0]["slots"],
          "one item per (phrase, construct) over seven constructs; the item cap")
    j = lambda raw, filtered=False: {"raw": raw, "filtered": filtered}  # noqa: E731
    check(rv2.entered({"j1": j("SAME_DIRECTION"), "j2": j("SAME_DIRECTION")}) == "SAME_DIRECTION"
          and rv2.entered({"j1": j("OPPOSITE_DIRECTION"), "j2": j("SAME_DIRECTION")}) is None
          and rv2.entered({"j1": j("NOT_A_MEASURE"), "j2": None}) is None, "entry needs J1 and J2 in the same direction")
    check(rv2.entered({"j1": j("OPPOSITE_DIRECTION"), "j2": j(None, True), "s": j("OPPOSITE_DIRECTION")}) == "OPPOSITE_DIRECTION"
          and rv2.entered({"j1": j("SAME_DIRECTION"), "j2": j(None, True), "s": None}) is None
          and rv2.entered({"j1": j("SAME_DIRECTION"), "j2": j("SAME_DIRECTION"), "s": j("OPPOSITE_DIRECTION")}) == "SAME_DIRECTION",
          "S counts only in place of a filtered J2")
    tr = [{"item_id": "a1", "construct": "construct:x", "phrase": "fix p", "judged": True},
          {"item_id": "a2", "construct": "construct:y", "phrase": "fix p", "judged": True},
          {"item_id": "b1", "construct": "construct:x", "phrase": "fix q", "judged": True},
          {"item_id": "c1", "construct": "construct:x", "phrase": "fix r", "judged": False}]
    vs = [{"item_id": "a1", "j1": j("SAME_DIRECTION"), "j2": j("SAME_DIRECTION")},
          {"item_id": "a2", "j1": j("OPPOSITE_DIRECTION"), "j2": j("OPPOSITE_DIRECTION")},
          {"item_id": "b1", "j1": j("OPPOSITE_DIRECTION"), "j2": j(None, True), "s": j("OPPOSITE_DIRECTION")}]
    doc = rv2.cleared_doc(tr, vs, {"construct:z": ["fixomotion"]})
    v2 = [r for r in doc["table"] if r["source"] == "v2"]
    check(doc["ambiguous"] == [{"phrase": "fix p", "constructs": ["construct:x", "construct:y"]}]
          and v2 == [{"phrase": "fix q", "construct": "construct:x", "direction": "OPPOSITE_DIRECTION", "source": "v2"}]
          and {"phrase": "fixomotion", "construct": "construct:z", "direction": "SAME_DIRECTION", "source": "v1"} in doc["table"]
          and doc["counts"]["item_states"] == {"ENTERED": 3, "NOT_JUDGED:CAP": 1}, "AMBIGUOUS across constructs; v1 phrases kept")


# ---------------------------------------------------------------- 8. the seat gate
def gate_fixture():
    tracked, j1 = [], {}
    for i in range(36):
        tracked.append({"item_id": f"P{i}", "set": "calibration_v5", "label": "POS", "type": None})
    for ty in sg.CAL_TYPES:
        for i in range(6):
            tracked.append({"item_id": f"N{ty}{i}", "set": "calibration_v5", "label": "NEG", "type": ty})
    for ty in sg.DIAG_TYPES:
        for i in range(6):
            tracked.append({"item_id": f"D{ty}{i}", "set": "r3_diagnostic_v1", "label": None, "type": ty})
    for t in tracked:
        j1[t["item_id"]] = "SUPPORTED"
    return tracked, j1


def s_rows(tracked, pos="SUPPORTED", neg="NOT_SUPPORTED", abst=0, missing=0):
    out = []
    for k, t in enumerate(tracked[missing:]):
        v = pos if t["label"] == "POS" else neg
        a = k < abst
        out.append({"item_id": t["item_id"], "s": {"verdict": "CANNOT_DETERMINE" if a else v, "filtered": a, "unparseable": False}})
    return out


def test_seat_gate():
    tr, j1 = gate_fixture()
    ok = sg.evaluate(tr, j1, s_rows(tr), "COMPLETE", 0.5)
    check(ok["passes"] and ok["TF1"] == 1.0 and ok["TF2"] == 1.0 and ok["abstentions"] == 0, "a candidate that passes every bar")
    ab = sg.evaluate(tr, j1, s_rows(tr, abst=5), "COMPLETE", 0.5)
    check(not ab["passes"] and not ab["checks"]["abstentions"] and ab["abstentions"] == 5, "more than 4 abstentions fails")
    lo = sg.evaluate(tr, j1, s_rows(tr, pos="NOT_SUPPORTED"), "COMPLETE", 0.5)
    check(not lo["passes"] and lo["TF1"] == 0.0 and not lo["checks"]["TF1"], "TF1 under 0.50 fails")
    j1b = dict(j1)
    for t in tr:
        if t["label"] == "NEG" and t["type"] == "SITE":
            j1b[t["item_id"]] = "SUPPORTED"
    hi = sg.evaluate(tr, j1b, s_rows(tr, neg="SUPPORTED"), "COMPLETE", 0.5)
    check(not hi["passes"] and not hi["checks"]["TF2"] and not hi["checks"]["per_type"] and not hi["checks"]["r3_diagnostic"],
          "negatives cleared fail TF2, the per-type bar and the diagnostic bar")
    j1c = {k: ("NOT_SUPPORTED" if k.startswith("N") else v) for k, v in j1.items()}
    rescue = sg.evaluate(tr, j1c, s_rows(tr, neg="SUPPORTED"), "COMPLETE", 0.5)
    check(rescue["checks"]["TF2"], "the combination: a negative is not cleared when J1's recorded verdict is not SUPPORTED")
    inc = sg.evaluate(tr, j1, s_rows(tr, missing=1), "BLOCKED_ROUTING", 0.1)
    check(not inc["passes"] and not inc["checks"]["complete"] and inc["missing"] == 1, "an incomplete or BLOCKED run fails")
    a = dict(ok, abstentions=2, TF1=0.9, spend_usd=0.5)
    b = dict(ok, abstentions=1, TF1=0.6, spend_usd=0.9)
    c = dict(ok, abstentions=1, TF1=0.7, spend_usd=0.9)
    d = dict(ok, abstentions=1, TF1=0.7, spend_usd=0.2)
    check(sg.select({"m/a": a, "m/b": b}) == "m/b" and sg.select({"m/b": b, "m/c": c}) == "m/c" and sg.select({"m/c": c, "m/d": d}) == "m/d"
          and sg.select({"m/x": lo, "m/y": ab}) == "NONE", "selection: fewest abstentions, then higher TF1, then lower spend; else NONE")


# ---------------------------------------------------------------- 9. the R3b gate
def mk(sid, rel="INCREASES_AMOUNT", state="GENERIC", subj="chembl:CHEMBL0FIX", obj="chebi:99999", claim="FINDING", pol="SUPPORTS", pmid="920301"):
    return {"stmt_id": sid, "subject": {"id": subj}, "relation": rel, "object": {"id": obj}, "polarity": pol,
            "system_state": {"state": state, "regimen": None}, "labels": {"claim_type": claim}, "evidence": {"pmid": pmid},
            "mechanism": {"via": None, "site": None}}


def test_gate():
    rows = [mk("S-3"), mk("S-1", rel="ADAPTS_UP", state="ADAPTED"), mk("S-2", obj="var:chebi:99999|UBERON:9000002|level"),
            mk("S-4", state="EARLY_WITHDRAWAL"), mk("S-0", obj="construct:fix-hyperactivity", rel="CONTRIBUTES_TO"),
            mk("S-5", claim="PROPOSAL"), mk("S-9")]
    order = [r["stmt_id"] for r in rbg.judging_order(rows, carried={"S-9"})]
    check(order == ["S-1", "S-4", "S-0", "S-2", "S-3"], "judging order: adaptation/withdrawal, then variables and constructs, then the rest; "
          "PROPOSAL and carried-over statements are not judged: " + ",".join(order))
    proj = [mk(s) for s in ("S-1", "S-3", "S-5", "S-8", "S-9", "S-10")]
    proj[2]["labels"]["claim_type"] = "PROPOSAL"
    r3g = [{"stmt_id": "S-8", "outcome": "NOT_CLEARED", "reason": None, "problems": ["NONE", None]},
           {"stmt_id": "S-9", "outcome": "CLEARED", "reason": None, "problems": ["NONE", "NONE"]}]
    tracked = [{"item_id": "I1", "stmt_id": "S-1"}, {"item_id": "I3", "stmt_id": "S-3"}, {"item_id": "I10", "stmt_id": "S-10"}]
    verdicts = [{"item_id": "I1", "final_state": "CLEARED", "problems": ["NONE", "NONE"], "j1": {"raw": "SUPPORTED"},
                 "j2": {"raw": None, "filtered": True}, "s": {"raw": "SUPPORTED"}}]
    s28 = [{"stmt_id": "S-8", "final_state": "CLEARED", "problems": ["NONE", "NONE"], "j1_recorded": "SUPPORTED", "s": {"raw": "SUPPORTED"}}]
    g = {x["stmt_id"]: x for x in rbg.gate_rows(proj, r3g, tracked, verdicts, s28, "CAP_REACHED")}
    check(g["S-9"]["source"] == "P3A" and g["S-9"]["outcome"] == "CLEARED", "a carried-over statement keeps its P3a outcome")
    check(g["S-8"]["source"] == "P3B_S" and g["S-8"]["outcome"] == "CLEARED" and g["S-8"]["p3a_outcome"] == "NOT_CLEARED",
          "one of P3a's 28 takes S's outcome (J1 recorded and S SUPPORTED)")
    check(g["S-1"]["outcome"] == "CLEARED" and g["S-1"]["verdicts"] == ["SUPPORTED", "FILTERED", "SUPPORTED"], "a new statement cleared with S in J2's place")
    check(g["S-3"]["outcome"] == "NOT_JUDGED" and g["S-3"]["reason"] == "CAP" and g["S-5"]["reason"] == "PROPOSAL",
          "the cap stop: the rest NOT_JUDGED:CAP; PROPOSAL never judged")
    g2 = {x["stmt_id"]: x for x in rbg.gate_rows(proj, r3g, tracked, verdicts, s28, None)}
    check(g2["S-3"]["reason"] == "NOT_REACHED", "a run that did not stop at the cap leaves NOT_REACHED")
    pv = [{"item_id": "R3-a", "j1": {"verdict": "SUPPORTED", "problem": "NONE"}, "j2": {"filtered": True}},
          {"item_id": "R3-b", "j1": {"verdict": "NOT_SUPPORTED", "problem": "WRONG_SIGN"}, "j2": {"filtered": True}},
          {"item_id": "R3-c", "j1": {"verdict": "SUPPORTED"}, "j2": {"filtered": False}}]
    pi = [{"item_id": x, "stmt_id": "S-" + x, "pmid": "920401", "task": "statement-check-v5", "slots": {"TITLE": "t", "TEXT": "x", "STATEMENT": "s"}}
          for x in ("R3-a", "R3-b", "R3-c")]
    its, trk = rbg.s28_items(pv, pi)
    check([x["item_id"] for x in its] == ["R3-a", "R3-b"] and its[0]["slots"] == pi[0]["slots"] and its[1]["j1_recorded"] == "NOT_SUPPORTED"
          and trk[0] == {"item_id": "R3-a", "stmt_id": "S-R3-a", "pmid": "920401", "j1_recorded": "SUPPORTED"},
          "the 28: only J2-filtered P3a items, ids and slots unchanged, with J1's recorded verdict")


class FakeNames:
    def registered(self, eid, signor_name=None):
        return []

    def reason(self, eid, name):
        return None

    def find(self, eid, text, signor_name=None):
        return {"shown": None}

    def names_in_text_unguarded(self, eid, texts, signor_name=None):
        return set()

    def prefetch_guard(self, names):
        pass


def test_render():
    ents = {"chembl:CHEMBL0FIXP": {"id": "chembl:CHEMBL0FIXP", "kind": "DRUG", "label": "FIXPARENTOL"},
            "uniprot:P0FIXFOS": {"id": "uniprot:P0FIXFOS", "kind": "PROTEIN", "label": "FOS"},
            "UBERON:9000002": {"id": "UBERON:9000002", "kind": "REGION", "label": "striatum"}}
    R = rbg.Render2(ents, FakeNames())
    r = mk("S-r1", subj="chembl:CHEMBL0FIXP", obj="var:uniprot:P0FIXFOS|UBERON:9000002|expression")
    R.set_mentions(r, {"names": {"SUBJECT": "Fixparentol", "OBJECT": "c-Fos", "OBJECT_PLACE": "striatal"}})
    t = R.statement(r, "Fixparentol raised c-Fos expression in striatal slices.")
    check(t == 'FIXPARENTOL ("Fixparentol") —INCREASES_AMOUNT→ FOS ("c-Fos") expression in striatum ("striatal")',
          "rendering: the standard name, then the text's own form in quotes: " + t)
    R.set_mentions(r, {"names": {"SUBJECT": "fixparentolum"}})
    t2 = R.statement(r, "Fixparentol raised FOS.")
    check(t2.startswith("FIXPARENTOL —INCREASES_AMOUNT→"), "a mention that is not in the text is not shown: " + t2)


# ---------------------------------------------------------------- 10. carry-over, the diagnostic, the report
def test_carry_diag_report():
    a, b, c = mk("S-a"), mk("S-b"), mk("S-c")
    b2 = dict(b, polarity="NULL_RESULT")
    check(rbs.carry_over([a, b], [a, b, c]) == [] and rbs.carry_over([a, b], [a, b2, c]) == ["S-b"] and rbs.carry_over([a, b], [a]) == ["S-b"],
          "carry-over: every store/r3 statement identical in store/r3b, else listed")
    nul = mk("S-n", pol="NULL_RESULT")
    sup = mk("S-s")
    check(rbd.corrupt_sign_v6(nul) is None and rbd.corrupt_sign_v6(sup)["relation"] == "DECREASES_AMOUNT",
          "va-v6: a SIGN corruption only on a SUPPORTS statement")
    rows = [mk(f"S-{i}", pol="NULL_RESULT" if i % 2 else "SUPPORTS", pmid=f"9205{i:02d}") for i in range(12)]
    drawn = rbd.draw(rows, {}, [], {}, lambda e: None, 20261062)
    signs = [r for t, r, c in drawn if t == "SIGN"]
    check(signs and all(r["polarity"] == "SUPPORTS" for r in signs) and len({r["evidence"]["pmid"] for _, r, _ in drawn}) == len(drawn),
          "the draw: SIGN from SUPPORTS only; distinct PMIDs")
    blk = p3b_report.block({"seat_gate": None, "tables": None, "store_r3b": None, "readouts": None, "gate": None, "diagnostic": None,
                            "requests_per_host": None, "spend": None})
    check(blk.startswith(p3b_report.BEGIN) and blk.rstrip().endswith(p3b_report.END), "the report block renders with nothing yet")


# ---------------------------------------------------------------- 11. the P3b panel (node)
def test_panel():
    env = dict(os.environ, MM_RUN="P3B")
    r = subprocess.run(["node", os.path.join(HERE, "panel", "selftest-p3b.mjs")], capture_output=True, text=True, env=env, encoding="utf-8")
    out = (r.stdout or "") + (r.stderr or "")
    check(r.returncode == 0 and "selftest PASS" in out, "the P3b panel self-test (node): " + out.strip().splitlines()[-1][:200] if out.strip() else "no output")


def main():
    for t in (test_hashed_tools, test_net_p3b, test_normalise, test_web, test_lookups, test_verify_tables, test_builder,
              test_readouts, test_seat_gate, test_gate, test_render, test_carry_diag_report, test_panel):
        try:
            t()
        except Exception as e:  # a crash is a failure, reported with its test
            import traceback
            traceback.print_exc()
            check(False, f"{t.__name__} raised {type(e).__name__}: {e}")
    print(f"{N[0]} checks passed, {len(FAILS)} failed" if not FAILS else f"{N[0] - len(FAILS)} checks passed, {len(FAILS)} failed")
    print("selftest PASS" if not FAILS else "selftest FAIL")
    sys.exit(0 if not FAILS else 1)


if __name__ == "__main__":
    main()
