"""Offline self-test for the P3c tools (HANDOFF-2026-10-07b T1 s2) on the SYNTHETIC fixtures in tests/p3c/ (and P3a's and
P3b's in tests/p3a/, tests/p3b/).

    py -B discovery/mechmap/tools/selftest_p3c.py      # -> "selftest PASS"

Covers: the hashed tools unchanged (store r3 and r3b manifests; no tracked tool modified); net_p3c (read order p3c ->
p3b -> ... -> p2, an earlier run's failure or cap marker read as a miss and sent again, a 404 reused, writes only to
http-p3c, the caps and host list, earlier profiles' install() keeping P3C, no C-side request); the selection (P3a's
PMIDs dropped and counted, the cap before the drop, de-duplication QD > QE > QF, routing, round-robin order); the three
resolution fixes (the universe label, the ChEMBL name matched when there is no preferred name, a failed lookup sent
again) with every outcome equal to resolution v2's; the builder (table v2 in the pre-store with its probe, AMBIGUOUS
phrases, table v3 in the final store, the P3c extraction block, the content id independent of the run); the carry-over
(identical, removed as AMBIGUOUS and listed, a defect); readout review v3 (candidate groups and order, the seeded order,
exclusions, constructs left for a phrase judged in part, items, entry, AMBIGUOUS across v2 and v3 and the v2 pair
removed, the cap); the gate (P6 groups, order, cap stop, the twelve re-rendered with names and their outcomes); the S
audit (pool, seeded strata, slots unchanged, agreement and kappa, no outcome changed); the diagnostic's SIGN rule; the
report block; the P3c panel self-test (node). The network is never used.
"""
import contextlib
import copy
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
ROOT = os.path.normpath(os.path.join(MM, "..", ".."))
sys.path.insert(0, HERE)
for d in ("p3a", "p3b", "p3c"):
    sys.path.insert(0, os.path.join(MM, "tests", d))
import net  # noqa: E402

net.set_offline(True)
import fixtures_p3a as F3  # noqa: E402
import fixtures_p3b as FX  # noqa: E402
import fixtures_p3c as FC  # noqa: E402
import net_p2b  # noqa: E402
import net_p2c  # noqa: E402
import net_p2d  # noqa: E402
import net_p3a  # noqa: E402
import net_p3b  # noqa: E402
import net_p3c  # noqa: E402
import p3c_report  # noqa: E402
import passb  # noqa: E402
import r3_resolve as rr  # noqa: E402
import r3_select as r3s  # noqa: E402
import r3_store as rs  # noqa: E402
import r3b_diag as rbd  # noqa: E402
import r3b_gate as rbg  # noqa: E402
import r3b_resolve as rb  # noqa: E402
import r3b_store as rbs  # noqa: E402
import r3c_diag as rcd  # noqa: E402
import r3c_gate as rcg  # noqa: E402
import r3c_resolve as rc  # noqa: E402
import r3c_select as rsel  # noqa: E402
import r3c_store as rcs  # noqa: E402
import readout_v2 as rv2  # noqa: E402
import readout_v3 as rv3  # noqa: E402
import s_audit as sa  # noqa: E402
import validate_v3  # noqa: E402
from mmlib import Firewall, load_registry  # noqa: E402

FAILS = []
N = [0]
REG = load_registry("r3-resolution-v2.json")
P10 = load_registry("mappings-v2.json")["p10"]
FW = Firewall({"schema": "fix", "patterns": [{"id": "T9", "regex": "fixforbidden"}], "mesh_descriptors": []})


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
    return None


# ---------------------------------------------------------------- 0. hashed tools unchanged
def test_hashed_tools():
    bad = []
    for store_dir, n in (("r3", 11), ("r3b", 15)):
        man = rs.read_json(os.path.join(MM, "store", store_dir, "manifest.json"))
        tv = man["tool_versions_sha256_16"]
        for t, h in tv.items():
            with open(os.path.join(HERE, t), "rb") as f:
                if hashlib.sha256(f.read()).hexdigest()[:16] != h:
                    bad.append(f"{store_dir}:{t}")
        check(len(tv) == n, f"store/{store_dir}'s manifest hashes {n} tools")
    check(not bad, "the tools store r3 and r3b hash are byte-identical: " + ",".join(bad))
    r = subprocess.run(["git", "diff", "--name-only", "HEAD", "--", "discovery/mechmap/tools", "discovery/mechmap/tests"],
                       cwd=ROOT, capture_output=True, text=True)
    check(r.returncode == 0 and not r.stdout.strip(), "no tracked tool, panel file or test fixture is modified: " + r.stdout.strip()[:200])


# ---------------------------------------------------------------- 1. net_p3c
@contextlib.contextmanager
def temp_net():
    tmp = tempfile.mkdtemp(prefix="mm-selftest-p3c-")
    saved = (net.WORK, net.CACHE, net.COUNTS, net.LOCK, net.OFFLINE, net_p3c.CACHE_P3C, net_p3c.COUNTS_P3C, net_p3c.LOCK_P3C,
             net_p3c.ROOTS_READ, dict(net_p3c.HOSTS), dict(net_p3c.DAY_CAPS))
    try:
        net.WORK = tmp
        roots = {k: os.path.join(tmp, "cache-" + k) for k in ("p3c", "p3b", "p3a", "p2d", "p2c", "p2b", "p2")}
        net.CACHE = roots["p2"]
        net.COUNTS, net.LOCK = os.path.join(tmp, "counts-p2.json"), os.path.join(tmp, "counts-p2.json.lock")
        net_p3c.CACHE_P3C = roots["p3c"]
        net_p3c.COUNTS_P3C, net_p3c.LOCK_P3C = os.path.join(tmp, "counts-p3c.json"), os.path.join(tmp, "counts-p3c.json.lock")
        net_p3c.ROOTS_READ = tuple(roots[k] for k in ("p3c", "p3b", "p3a", "p2d", "p2c", "p2b", "p2"))
        for h in net_p3c.HOSTS:
            net_p3c.HOSTS[h] = (0.0, net_p3c.HOSTS[h][1])
        net_p3c.install()
        net.OFFLINE = True
        yield tmp, roots
    finally:
        (net.WORK, net.CACHE, net.COUNTS, net.LOCK, net.OFFLINE, net_p3c.CACHE_P3C, net_p3c.COUNTS_P3C, net_p3c.LOCK_P3C,
         net_p3c.ROOTS_READ, hosts, days) = saved
        net_p3c.HOSTS.clear()
        net_p3c.HOSTS.update(hosts)
        net_p3c.DAY_CAPS.clear()
        net_p3c.DAY_CAPS.update(days)
        net_p3c.uninstall()
        shutil.rmtree(tmp, ignore_errors=True)


def put(root, url, body, status=200, method="GET", req_body="", **extra):
    p = net_p3c._root_path(root, method, url, req_body)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    rec = {"method": method, "url": url, "request_body": req_body, "status": status, "body": body, "charset": "utf-8"}
    rec.update(extra)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(rec, f)
    return p


@contextlib.contextmanager
def fake_urlopen(status=200, body=b"{}"):
    saved = net_p3c.urllib.request.urlopen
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
    net_p3c.urllib.request.urlopen = fake
    try:
        yield seen
    finally:
        net_p3c.urllib.request.urlopen = saved


def test_net_p3c():
    check(set(net_p3c.HOSTS) == {"eutils.ncbi.nlm.nih.gov", "www.ebi.ac.uk", "rest.uniprot.org"}
          and net_p3c.HOSTS["eutils.ncbi.nlm.nih.gov"] == (2.5, 400) and net_p3c.HOSTS["rest.uniprot.org"] == (1.0, 1500)
          and net_p3c.HOSTS["www.ebi.ac.uk"] == (1.0, None) and net_p3c.DAY_CAPS == {"www.ebi.ac.uk": 2000},
          "§1.3: three hosts, eutils 2.5 s and 400, UniProt 1 s and 1,500, EBI 1 s and 2,000 per UTC day")
    u = "https://www.ebi.ac.uk/chembl/api/data/molecule/search.json?q=fixq&limit=100"
    with temp_net() as (tmp, roots):
        put(roots["p3b"], u, '{"molecules": []}')
        check(net.get(u)["status"] == 200, "an earlier root's answer is read")
        put(roots["p3c"], u, '{"molecules": [1]}')
        check(json.loads(net.get(u)["body"]) == {"molecules": [1]}, "http-p3c is read first")
        f1 = "https://www.ebi.ac.uk/chembl/api/data/molecule/search.json?q=fixfail&limit=100"
        put(roots["p3b"], f1, "<html>", status=500, final_failure=True)
        check(isinstance(raises(lambda: net.get(f1), net.CacheMiss), net.CacheMiss),
              "an earlier run's final failure is a miss (offline: CacheMiss)")
        f2 = "https://rest.uniprot.org/uniprotkb/search?query=fixodd"
        put(roots["p3a"], f2, "busy", status=503)
        f3 = "https://www.ebi.ac.uk/chembl/api/data/molecule/search.json?q=fixcap&limit=100"
        put(roots["p2d"], f3, "", status=0, cap_reached=True, final_failure=True)
        f4 = "https://www.ebi.ac.uk/chembl/api/data/molecule/CHEMBL0FIXNONE.json"
        put(roots["p3a"], f4, "", status=404)
        check(isinstance(raises(lambda: net.get(f2), net.CacheMiss), net.CacheMiss)
              and isinstance(raises(lambda: net.get(f3), net.CacheMiss), net.CacheMiss) and net.get(f4)["status"] == 404,
              "an earlier status outside 200/400/404 and an earlier cap marker are misses; an earlier 404 is an answer")
        net.OFFLINE = False
        with fake_urlopen(200, b'{"molecules": ["again"]}') as seen:
            r = net.get(f1)
        p3c_rec = net_p3c._root_path(roots["p3c"], "GET", f1)
        check(r["status"] == 200 and seen == [f1] and os.path.exists(p3c_rec)
              and json.load(open(net_p3c._root_path(roots["p3b"], "GET", f1), encoding="utf-8"))["status"] == 500,
              "P3B-D6: the failed request is sent again and written to http-p3c only; the earlier record is untouched")
        net.OFFLINE = True
        check(json.loads(net.get(f1)["body"]) == {"molecules": ["again"]}, "offline, the new answer replays from http-p3c")
        check(net_p3c.counts().get("www.ebi.ac.uk") == 1, "live requests are counted per host")
        net.OFFLINE = False
        e = raises(lambda: net.get("https://raw.githubusercontent.com/fix/fix.json"), ValueError)
        check(e is not None, "a host outside §1.3 is refused")
        e = raises(lambda: net_p3c.request("GET", u + "&x=1", cside=True), ValueError)
        check(e is not None, "no C-side request")
        net_p3c.HOSTS["rest.uniprot.org"] = (0.0, 0)
        with fake_urlopen(200, b"{}"):
            e = raises(lambda: net.get("https://rest.uniprot.org/uniprotkb/search?query=fixcapq"), net.CapReached)
        check(e is not None and os.path.exists(net_p3c._root_path(roots["p3c"], "GET", "https://rest.uniprot.org/uniprotkb/search?query=fixcapq")),
              "a per-run cap reached raises CapReached and caches a marker in http-p3c")
        net_p3c.DAY_CAPS["www.ebi.ac.uk"] = 0
        e = raises(lambda: net.get("https://www.ebi.ac.uk/ols4/api/search?q=fixday"), net_p3c.DayStop)
        check(isinstance(e, net_p3b.DayStop) and isinstance(e, net_p3a.DayStop), "a day cap raises DayStop (a P3b and P3a DayStop too)")
        net.OFFLINE = True
        net_p3b.install()
        net_p3a.install()
        net_p2d.install()
        check(net.request is net_p3c.request and net_p3b.counts is net_p3c.counts, "an earlier profile's install() keeps P3C")


# ---------------------------------------------------------------- 2. selection
def test_select():
    kept = rsel.take({"QD_persistence": ["1", "2", "3", "9"], "QE_signal_to_cell": ["2", "4", "5"], "QF_cell_to_circuit": ["4", "6"]},
                     {"QD_persistence": 3, "QE_signal_to_cell": 3, "QF_cell_to_circuit": 3}, {"3", "5"})
    check(kept["QD_persistence"] == (["1", "2"], ["3"], []) and kept["QE_signal_to_cell"] == (["4"], ["5"], ["2"])
          and kept["QF_cell_to_circuit"] == (["6"], [], ["4"]),
          "selection: the cap first, then P3a's PMIDs dropped (counted per query), then QD > QE > QF de-duplication")
    saved = passb.side
    passb.side = lambda rec: "C" if rec["pmid"] in FC.C_ROUTED else "B"
    try:
        get = lambda url: {"status": 200, "fetched": "2001-01-01",  # noqa: E731
                           "body": FC.esearch_body(urllib.parse.parse_qs(urllib.parse.urlparse(url).query)["term"][0])}
        doc, items = rsel.build(sl=FC.SLICE, get=get, records=lambda pm, st: {p: FC.RECORDS[p] for p in pm if p in FC.RECORDS},
                                p3a_sel=FC.P3A_SELECTION)
    finally:
        passb.side = saved
    q = doc["queries"]
    check(q["QD_persistence"]["pmids"] == ["930001", "930002", "930004"] and q["QD_persistence"]["p3a_dropped"] == ["930003"]
          and q["QD_persistence"]["returned"] == 5, "QD: four taken by its cap, 930003 (read by P3a) dropped")
    check(q["QE_signal_to_cell"]["pmids"] == ["930011", "930013"] and q["QE_signal_to_cell"]["duplicates_dropped"] == ["930002"]
          and q["QE_signal_to_cell"]["p3a_dropped"] == ["930012"], "QE: a QD duplicate and a P3a extraction PMID dropped")
    check(q["QF_cell_to_circuit"]["pmids"] == ["930021", "930022"] and q["QF_cell_to_circuit"]["duplicates_dropped"] == ["930011"],
          "QF: a QE duplicate dropped")
    check(doc["routing"] == {"930001": "B", "930002": "B", "930004": "B", "930011": "B", "930013": "NO_ABSTRACT", "930021": "C",
                             "930022": "NO_RECORD"} and doc["routing_counts"] == {"B": 4, "C": 1, "NO_RECORD": 1, "NO_ABSTRACT": 1},
          "routing: C, NO_RECORD and NO_ABSTRACT are dropped and counted")
    check(doc["selected_for_extraction"] == ["930001", "930011", "930002", "930004"] and [x["pmid"] for x in items] == doc["selected_for_extraction"]
          and doc["p3a_dropped_total"] == 2 and doc["duplicates_dropped_total"] == 2,
          "extraction order: round-robin over QD, QE, QF, each in relevance order")
    check(set(json.dumps(doc)) and "Fix title" not in json.dumps(doc), "selection.json holds no text")


# ---------------------------------------------------------------- 3. the resolution fixes
def v1_pools(compounds=None):
    return rr.Pools(F3.SEEDS, F3.PROTEIN_NAMES, F3.FAMILIES, compounds or F3.COMPOUNDS, F3.REGIONS, F3.CELLS, F3.READOUTS, F3.guard)


def tables():
    return rb.tables_for(FX.CHECK, reg=REG, v1_small=FX.R2_SMALL,
                         universe=rb.drug_universe_index(FX.UNIVERSE, salts=set(REG["drugs"]["salt_words_dropped"])))


class FakeWeb3(FX.FakeWeb):
    """FX.FakeWeb with a ChEMBL parent that has no preferred name and the synonym that matched it."""

    def __init__(self, nopref=()):
        super().__init__()
        self.nopref = set(nopref)
        self.matched = {"chembl:CHEMBL0FIXP": "Fixparentol HCl"}

    def chembl_label(self, cid):
        return None if cid in self.nopref else super().chembl_label(cid)


def resolver3(web=None):
    return rc.Resolver3(v1_pools(), tables(), web or FakeWeb3(), REG, universe=rc.universe_labels(FX.UNIVERSE))


def test_fixes():
    R = resolver3()
    o = R.resolve("Fixuni", "DRUG")
    check(o.via == "DRUG_UNIVERSE" and R.labels[o.id] == {"kind": "DRUG", "label": "fixuniverse"}
          and R.name_fixes[o.id] == "DRUG_UNIVERSE_LABEL", "fix 1: a drug-universe hit takes the universe's label")
    o = R.resolve("Fixparentols", "DRUG")
    check(o.via == "CHEMBL" and R.labels[o.id]["label"] == "LABEL-CHEMBL0FIXP" and o.id not in R.name_fixes,
          "fix 2: a ChEMBL hit with a preferred name keeps it")
    R2 = resolver3(FakeWeb3(nopref={"chembl:CHEMBL0FIXP"}))
    o = R2.resolve("Fixparentols", "DRUG")
    check(R2.labels[o.id]["label"] == "Fixparentol HCl (ChEMBL, no preferred name)" and R2.name_fixes[o.id] == "CHEMBL_MATCHED_NAME",
          "fix 2: no preferred name -> the ChEMBL name matched, marked, never the bare id")
    names = [("Fixadol", "DRUG"), ("Fixuni", "DRUG"), ("fixshared", "DRUG"), ("Fixparentols", "DRUG"), ("fixtwol", "DRUG"),
             ("FX1234", "DRUG"), ("fixbroken", "DRUG"), ("fixcapped", "DRUG"), ("fixnone", "DRUG"), ("fixtin", "PROTEIN"),
             ("fixgene", "PROTEIN"), ("fixal nucleus", "REGION")]
    old = rb.Resolver2(v1_pools(), tables(), FX.FakeWeb(), REG)
    new = resolver3(FakeWeb3(nopref={"chembl:CHEMBL0FIXP"}))
    same = all(repr(old.resolve(n, k)) == repr(new.resolve(n, k)) for n, k in names)
    check(same, "every outcome (state, id, lookup, class) is resolution v2's")
    with temp_net() as (tmp, roots):
        w = rc.Web3(cap_file=os.path.join(tmp, "cap.json"), fw=FW)
        srch = rb.CHEMBL + "molecule/search.json?" + urllib.parse.urlencode({"q": "fixnopref", "limit": "100"})
        put(roots["p3b"], srch, json.dumps({"molecules": [
            {"molecule_chembl_id": "CHEMBL0FIXN1", "pref_name": None, "molecule_hierarchy": {"parent_chembl_id": "CHEMBL0FIXN1"},
             "molecule_synonyms": [{"molecule_synonym": "Fix-Nopref"}, {"molecule_synonym": "fixnopref"}]},
            {"molecule_chembl_id": "CHEMBL0FIXN2", "pref_name": "FIXNOPREF SODIUM", "molecule_hierarchy": {"parent_chembl_id": "CHEMBL0FIXN1"},
             "molecule_synonyms": []},
            {"molecule_chembl_id": "CHEMBL0FIXOTHER", "pref_name": "FIXOTHER", "molecule_hierarchy": None, "molecule_synonyms": []}]}))
        drug_norm = old.drug_norm
        ids = w.chembl(["fixnopref"], drug_norm)
        check(ids == {"chembl:CHEMBL0FIXN1"} and w.matched["chembl:CHEMBL0FIXN1"] == "fixnopref" and "chembl:CHEMBL0FIXN1" not in w.labels,
              "Web3: the parent of every match, the first matching name (ChEMBL's order) kept, no preferred name recorded")
        bad = rb.CHEMBL + "molecule/search.json?" + urllib.parse.urlencode({"q": "fixwasbroken", "limit": "100"})
        put(roots["p3b"], bad, "<html>", status=500, final_failure=True)
        R3 = rc.Resolver3(v1_pools(), tables(), w, REG, universe={})
        check(isinstance(raises(lambda: R3.resolve("fixwasbroken", "DRUG"), net.CacheMiss), net.CacheMiss),
              "offline, P3b's failed record is not replayed as LOOKUP_FAILED: it is a miss to be sent again")
        net.OFFLINE = False
        good = json.dumps({"molecules": [{"molecule_chembl_id": "CHEMBL0FIXWB", "pref_name": "FIXWASBROKEN",
                                          "molecule_hierarchy": {"parent_chembl_id": "CHEMBL0FIXWB"}, "molecule_synonyms": []}]})
        with fake_urlopen(200, good.encode("utf-8")) as seen:
            R4 = rc.Resolver3(v1_pools(), tables(), rc.Web3(cap_file=os.path.join(tmp, "cap2.json"), fw=FW), REG, universe={})
            o = R4.resolve("fixwasbroken", "DRUG")
        net.OFFLINE = True
        check(o.state == "RESOLVED" and o.id == "chembl:CHEMBL0FIXWB" and bad in seen,
              "fix 3 (P3B-D6): a mention P3b left LOOKUP_FAILED is looked up again and resolves when the host now answers")


# ---------------------------------------------------------------- 4. the builder
def builder(mode, table, ambiguous=(), run_of=None):
    R = resolver3()
    return rcs.Builder3(R.v1, R, P10, mode, table, ambiguous, run_of or {})


def rec1(b, s, pmid="930201", abbrevs=None):
    b.start(pmid, abbrevs or {})
    try:
        return b.record(s, pmid, "2001-02-03", [], F3.PCLASS), None
    except rs.Q as q:
        return None, q


def test_builder():
    t2 = {"fix crawling": ("construct:fix-hyperactivity", "OPPOSITE_DIRECTION")}
    amb = {"fix twitch"}
    up = F3.stmt(F3.ent("Fixadol", "DRUG"), "INCREASES_AMOUNT", F3.ent("Fix crawling", "BEHAVIOUR_MEASURE"), "q")
    r, q = rec1(builder("pre", t2, amb), up)
    check(r is not None and r["relation"] == "INHIBITS" and r["sign"] == "-1" and r["object"]["id"] == "construct:fix-hyperactivity",
          "pre-store: a table-v2 phrase maps with its direction")
    new = F3.stmt(F3.ent("Fixadol", "DRUG"), "INCREASES_AMOUNT", F3.ent("Fix scurrying", "BEHAVIOUR_MEASURE"), "q")
    r, q = rec1(builder("pre", t2, amb), new)
    check(r is None and q.cause == "NO_PHRASE" and q.candidate == "fix scurrying" and q.probe_reason is None,
          "pre-store: a phrase not in table v2 is a candidate when the readout is the only failing check")
    bad = F3.stmt(F3.ent("fixnone", "DRUG"), "INCREASES_AMOUNT", F3.ent("Fix scurrying", "BEHAVIOUR_MEASURE"), "q")
    r, q = rec1(builder("pre", t2, amb), bad)
    check(r is None and q.candidate is None and q.probe_reason == "UNRESOLVED_SUBJECT", "pre-store: another failing check -> no candidate")
    tw = F3.stmt(F3.ent("Fixadol", "DRUG"), "INCREASES_AMOUNT", F3.ent("Fix twitch", "BEHAVIOUR_MEASURE"), "q")
    r, q = rec1(builder("pre", t2, amb), tw)
    check(r is None and q.cause == "AMBIGUOUS_PHRASE" and q.candidate is None, "an AMBIGUOUS phrase is quarantined, never a candidate")
    r, q = rec1(builder("build", {"fix scurrying": ("construct:fix-dyskinesia", "SAME_DIRECTION")}, ()), new)
    check(r is not None and r["object"]["id"] == "construct:fix-dyskinesia" and r["relation"] == "CONTRIBUTES_TO",
          "final store: table v3 maps a phrase v3 entered")
    r, q = rec1(builder("build", t2, ()), new)
    check(r is None and q.cause == "NO_PHRASE" and q.candidate is None, "final store: a phrase with no entry is NO_PHRASE, no probe")
    s = F3.stmt(F3.ent("Fixadol", "DRUG"), "INCREASES_AMOUNT", F3.ent("fixamine", "SMALL_MOLECULE", "fixal striatum", "release"), "q")
    ra, _ = rec1(builder("build", {}, (), {"930201": "P3A"}), s)
    rc_, _ = rec1(builder("build", {}, (), {"930201": "P3C"}), s)
    check(ra is not None and rc_ is not None and ra["extraction"]["run_id"] == "P3A" and rc_["extraction"] == rcs.EXTRACTION_P3C
          and ra["stmt_id"] == rc_["stmt_id"] and not validate_v3.check(rc_),
          "the P3c extraction block (tool r3c_extract, run P3C) validates and leaves the content id unchanged")


# ---------------------------------------------------------------- 5. carry-over
def mk(sid, rel="INCREASES_AMOUNT", state="GENERIC", subj="chembl:CHEMBL0FIX", obj="chebi:99999", claim="FINDING", pol="SUPPORTS",
       pmid="930301", reversal="UNKNOWN"):
    return {"stmt_id": sid, "subject": {"id": subj}, "relation": rel, "object": {"id": obj}, "polarity": pol,
            "system_state": {"state": state, "regimen": None}, "labels": {"claim_type": claim}, "evidence": {"pmid": pmid},
            "mechanism": {"via": None, "site": None}, "timescale": {"onset": "UNKNOWN", "reversal": reversal}}


def test_carry():
    a, b, c, d = mk("S-a"), mk("S-b"), mk("S-c"), mk("S-d")
    co = rcs.carry_doc([a, b, c], set(), r3b_proj=[a, b])
    check(co["identical"] == 2 and co["defects"] == 0 and co["removed_ambiguous"] == 0, "carry-over: every store/r3b statement identical")
    co = rcs.carry_doc([a, c], {"S-b"}, r3b_proj=[a, b])
    check(co["removed_ambiguous"] == 1 and co["removed_ambiguous_ids"] == ["S-b"] and co["defects"] == 0,
          "a statement whose phrase table v3 made AMBIGUOUS leaves the store and is listed")
    co = rcs.carry_doc([a, dict(b, polarity="NULL_RESULT")], set(), r3b_proj=[a, b])
    check(co["defects"] == 1 and co["defect_ids"] == ["S-b"], "a changed record is a defect")
    co = rcs.carry_doc([a, b], {"S-b"}, r3b_proj=[a, b, d])
    check(co["defects"] == 1 and co["defect_ids"] == ["S-d"] and co["removed_ambiguous"] == 0, "a missing statement not listed is a defect")
    doc = {"removed_v2_pairs": [{"phrase": "fix crawling", "construct": "construct:x", "direction": "SAME_DIRECTION"}]}
    ms = [{"stmt_id": "S-1", "pmid": "930401", "names": {"READOUT": "FC"}}, {"stmt_id": "S-2", "pmid": "930402", "names": {"READOUT": "Fix crawlings"}},
          {"stmt_id": "S-3", "pmid": "930403", "names": {"READOUT": "fix running"}}, {"stmt_id": "S-4", "pmid": "930404", "names": {}}]
    got = rcs.removed_by_v3(doc, {"930401": {"FC": "fix crawling"}}, mentions_r3b=ms)
    check(got == {"S-1", "S-2"}, "removed_by_v3: the readout as written, after the abbreviation rule and normalisation: " + repr(sorted(got)))


# ---------------------------------------------------------------- 6. readout review v3
def test_readouts():
    tr, ve = FC.v2_items(), FC.v2_verdicts()
    doc = rv3.candidates_doc(tr, ve, FC.P3B_CANDIDATES, FC.v2_cleared(), FC.pre_quarantine(), r1=FC.R1, fw=FW)
    H, D, A = FC.CONSTRUCTS
    check([x["phrase"] for x in doc["unreached"]] == ["fix eps"] and doc["unreached"][0]["constructs"] == [H, D, A]
          and doc["unreached"][0]["p3c_statements"] == 1 and doc["unreached"][0]["statements"] == 3,
          "group 1: the phrases P3b never reached, all constructs, with their statement counts")
    check(doc["boundary"] == [{"phrase": "fix gamma", "constructs": [A], "entered": [D], "statements": 1, "p3c_statements": 0}],
          "group 2: the boundary phrase's unjudged construct")
    check(doc["partial_not_entered"] == [{"phrase": "fix delta", "constructs": [D, A], "entered": []}],
          "a phrase judged in part that entered nothing is not a group 1 or 2 candidate")
    new = {x["phrase"]: x for x in doc["new"]}
    check(set(new) == {"fix new one", "fix new two", "fix new three", "fix new four", "fix new five", "fix delta"}
          and new["fix delta"]["constructs"] == [D, A] and new["fix delta"]["judged_in_part_by_v2"]
          and new["fix new one"]["constructs"] == [H, D, A] and new["fix new one"]["statements"] == 2 and new["fix new one"]["pmids"] == 2,
          "group 3: P3c's phrases; a phrase judged in part returns with only its unjudged constructs")
    c = doc["counts"]
    check(c["excluded_v1_phrase"] == 1 and c["excluded_on_purpose"] == 1 and c["excluded_v2_phrase"] == 1
          and c["excluded_judged_all_seven"] == 1 and c["firewall_dropped"] == 1 and c["p3c_phrase_in_group_1_or_2"] == 1,
          "group 3 exclusions: v1, excluded on purpose, v2 phrase, judged on all constructs, firewall, already a candidate: " + json.dumps(c))
    order = [x["phrase"] for x in doc["new"]]
    doc2 = rv3.candidates_doc(tr, ve, FC.P3B_CANDIDATES, FC.v2_cleared(), FC.pre_quarantine(), r1=FC.R1, fw=FW)
    doc3 = rv3.candidates_doc(tr, ve, FC.P3B_CANDIDATES, FC.v2_cleared(), FC.pre_quarantine(), r1=FC.R1, fw=FW, seed=7)
    check(order == [x["phrase"] for x in doc2["new"]] and order != sorted(order) and order != [x["phrase"] for x in doc3["new"]],
          "the new phrases' order is seeded (20261074): reproducible, not alphabetical, seed-dependent: " + json.dumps(order))
    items, tracked = rv3.build_items(doc, bridge=FC.BRIDGE, fw=FW)
    groups = [t["group"] for t in tracked]
    phrases = [t["phrase"] for t in tracked]
    together = all(phrases.index(p) + phrases.count(p) - 1 == len(phrases) - 1 - phrases[::-1].index(p) for p in set(phrases))
    check(groups == sorted(groups) and phrases[:3] == ["fix eps"] * 3 and tracked[3]["phrase"] == "fix gamma" and tracked[3]["construct"] == A
          and together and len(items) == 3 + 1 + sum(len(x["constructs"]) for x in doc["new"])
          and items[0]["slots"] == {"MEASURE": "fix eps", "CONSTRUCT_NAME": "fix hyperactivity", "CONSTRUCT_DEFINITION": f"definition of {H}"},
          "items: groups in order, all items of a phrase together, v2's slots")
    it_of = {(t["phrase"], t["construct"]): t["item_id"] for t in tracked}
    vr = FC.vrow
    v3 = [vr(it_of[("fix gamma", A)], "SAME_DIRECTION", "SAME_DIRECTION"),          # the boundary phrase enters a second construct
          vr(it_of[("fix new one", H)], "OPPOSITE_DIRECTION", "OPPOSITE_DIRECTION"),
          vr(it_of[("fix new two", D)], "SAME_DIRECTION", None, "SAME_DIRECTION", filtered=True),
          vr(it_of[("fix new two", A)], "SAME_DIRECTION", "SAME_DIRECTION"),       # two constructs in v3: AMBIGUOUS
          vr(it_of[("fix new three", H)], "SAME_DIRECTION", "OPPOSITE_DIRECTION"),
          vr(it_of[("fix eps", H)], "NOT_A_MEASURE")]
    cd = rv3.cleared_doc(tr, ve, FC.v2_cleared(), tracked, v3, FC.V1_CLEARED, status="CAP_REACHED")
    tab = {(r["phrase"], r["construct"]): (r["direction"], r["source"]) for r in cd["table"]}
    amb = {a["phrase"]: a for a in cd["ambiguous"]}
    check(tab.get(("fix new one", H)) == ("OPPOSITE_DIRECTION", "v3") and ("fix new three", H) not in tab
          and tab.get(("fix alpha", H)) == ("SAME_DIRECTION", "v2") and tab.get(("fixomotion", H)) == ("SAME_DIRECTION", "v1"),
          "entry as v2 (J1 and J2, or J1 and S in a filtered J2's place); the v1 and v2 entries kept")
    check(set(amb) == {"fix gamma", "fix new two"} and amb["fix gamma"]["sources"] == ["v2", "v3"] and ("fix gamma", D) not in tab
          and cd["removed_v2_pairs"] == [{"phrase": "fix gamma", "construct": D, "direction": "OPPOSITE_DIRECTION"}],
          "AMBIGUOUS across v2 and v3: the boundary phrase's v2 pair is removed and listed")
    check(cd["counts"]["item_states"].get("NOT_JUDGED:CAP") == len(tracked) - len(v3) and cd["counts"]["v3_pairs_entered"] == 1,
          "a cap stop leaves the rest NOT_JUDGED:CAP")
    wrong = FC.v2_cleared()
    wrong["table"] = wrong["table"][:2]
    check(raises(lambda: rv3.cleared_doc(tr, ve, wrong, tracked, v3, FC.V1_CLEARED), ValueError) is not None,
          "table v2 must be what P3b's verdicts give")
    t, a = rcs.table_of(cd)
    check(t.get("fix new one") == (H, "OPPOSITE_DIRECTION") and "fix gamma" not in t and a == {"fix gamma", "fix new two"},
          "the final store reads table v3 and its AMBIGUOUS list")


# ---------------------------------------------------------------- 7. the gate and the twelve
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


def test_gate():
    rows = [mk("S-3"), mk("S-1", rel="ADAPTS_UP", state="ADAPTED"), mk("S-2", subj="uniprot:P0FIX1", obj="var:CL:0000540|UBERON:9000002|firing_rate"),
            mk("S-4", state="LATE_WITHDRAWAL"), mk("S-0", subj="CL:0000540", obj="construct:fix-hyperactivity", rel="CONTRIBUTES_TO"),
            mk("S-5", claim="PROPOSAL"), mk("S-9"), mk("S-6", reversal="WEEKS"), mk("S-7", subj="uniprot:P0FIX1", state="ADAPTED"),
            mk("S-8", subj="uniprot:P0FIX1", obj="var:chembl:CHEMBL0FIX|UBERON:9000002|level")]
    g = {r["stmt_id"]: rcg.group_of(r) for r in rows}
    check(g["S-1"] == 1 and g["S-4"] == 1 and g["S-6"] == 1 and g["S-7"] == 2 and g["S-0"] == 2 and g["S-2"] == 2 and g["S-3"] == 3
          and g["S-8"] == 3, "P6 groups: adaptation, withdrawal or a stated reversal; neither end a drug (a variable of a drug is a drug end); "
          "the rest (ADAPTED alone is not group 1): " + json.dumps(g))
    order = [r["stmt_id"] for r in rcg.judging_order(rows, held={"S-9"})]
    check(order == ["S-1", "S-4", "S-6", "S-0", "S-2", "S-7", "S-3", "S-8"], "judging order: groups, then stmt_id; PROPOSAL and store/r3b's not judged: " + ",".join(order))
    proj = [mk(s) for s in ("S-1", "S-3", "S-5", "S-6", "S-8", "S-9", "S-T1", "S-T2")]
    proj[2]["labels"]["claim_type"] = "PROPOSAL"
    r3bg = [{"stmt_id": "S-9", "source": "P3B", "outcome": "CLEARED", "reason": None, "problems": ["NONE", "NONE"], "verdicts": ["SUPPORTED", "SUPPORTED", None]},
            {"stmt_id": "S-T1", "source": "P3B", "outcome": "NOT_CLEARED", "reason": None, "problems": ["WRONG_ENTITY", "NONE"], "verdicts": ["NOT_SUPPORTED", "SUPPORTED", None]},
            {"stmt_id": "S-T2", "source": "P3A", "outcome": "CLEARED", "reason": None, "problems": ["NONE", "NONE"]},
            {"stmt_id": "S-8", "source": "P3B_S", "outcome": "CLEARED", "reason": None, "problems": ["NONE", "NONE"]}]
    tracked = [{"item_id": "I1", "stmt_id": "S-1"}, {"item_id": "I3", "stmt_id": "S-3"}, {"item_id": "I6", "stmt_id": "S-6"}]
    verdicts = [{"item_id": "I1", "final_state": "CLEARED", "problems": ["NONE", "NONE"], "j1": {"raw": "SUPPORTED"},
                 "j2": {"raw": None, "filtered": True}, "s": {"raw": "SUPPORTED"}},
                {"item_id": "I6", "final_state": "NOT_CLEARED", "problems": ["NONE", "WRONG_STATE"], "j1": {"raw": "SUPPORTED"},
                 "j2": {"raw": "NOT_SUPPORTED", "filtered": False}, "s": None}]
    t_tr = [{"item_id": "T1", "stmt_id": "S-T1"}, {"item_id": "T2", "stmt_id": "S-T2"}]
    t_v = [{"item_id": "T1", "final_state": "CLEARED", "problems": ["NONE", "NONE"], "j1": {"raw": "SUPPORTED"}, "j2": {"raw": "SUPPORTED"}, "s": None}]
    out = {x["stmt_id"]: x for x in rcg.gate_rows(proj, r3bg, tracked, verdicts, "CAP_REACHED", t_tr, t_v, "CAP_REACHED")}
    check(out["S-9"] == r3bg[0] and out["S-8"]["source"] == "P3B_S", "a carried-over statement keeps its store/r3b row unchanged")
    check(out["S-T1"]["source"] == "P3C_RERENDER" and out["S-T1"]["outcome"] == "CLEARED" and out["S-T1"]["p3b_outcome"] == "NOT_CLEARED"
          and out["S-T1"]["p3b_verdicts"] == ["NOT_SUPPORTED", "SUPPORTED", None],
          "one of the twelve: the new verdicts decide; P3b's stay on the row")
    check(out["S-T2"]["outcome"] == "NOT_JUDGED" and out["S-T2"]["reason"] == "CAP" and out["S-T2"]["p3b_outcome"] == "CLEARED",
          "one of the twelve the re-judging did not reach: NOT_JUDGED, its P3b outcome on record")
    check(out["S-1"]["outcome"] == "CLEARED" and out["S-1"]["verdicts"] == ["SUPPORTED", "FILTERED", "SUPPORTED"] and out["S-1"]["source"] == "P3C"
          and out["S-6"]["outcome"] == "NOT_CLEARED" and out["S-3"]["reason"] == "CAP" and out["S-5"]["reason"] == "PROPOSAL",
          "new statements: J1 and S in a filtered J2's place; NOT_CLEARED; the cap stop; PROPOSAL")
    out2 = {x["stmt_id"]: x for x in rcg.gate_rows(proj, r3bg, tracked, verdicts, None, t_tr, t_v, None)}
    check(out2["S-3"]["reason"] == "NOT_REACHED" and out2["S-T2"]["reason"] == "NOT_REACHED", "no cap stop: NOT_REACHED")
    p3b_items = [{"item_id": "a", "stmt_id": "S-T1", "slots": {"STATEMENT": "chembl:CHEMBL1201333 —INHIBITS→ x"}},
                 {"item_id": "b", "stmt_id": "S-x", "slots": {"STATEMENT": "fixadol —INHIBITS→ x"}},
                 {"item_id": "c", "stmt_id": "S-T2", "slots": {"STATEMENT": "y —INHIBITS→ CHEMBL27508"}}]
    check(rcg.twelve_ids(p3b_items) == ["S-T1", "S-T2"], "the twelve: P3b items whose STATEMENT showed a ChEMBL id")
    ents = {"chembl:CHEMBL0FIXU": {"id": "chembl:CHEMBL0FIXU", "kind": "DRUG", "label": "fixuniverse"},
            "chebi:99999": {"id": "chebi:99999", "kind": "SMALL_MOLECULE", "label": "fixamine"}}
    R = rbg.Render2(ents, FakeNames())
    r = mk("S-T1", subj="chembl:CHEMBL0FIXU", pmid="930501")
    recs = {"930501": {"title": "Fix", "abstract": "Fixuni raised fixamine."}}
    its, trk = rcg.render_rows([r], recs, R, {"S-T1": {"names": {"SUBJECT": "Fixuni"}}}, group=False)
    st = its[0]["slots"]["STATEMENT"]
    check(st.startswith('fixuniverse ("Fixuni") —INCREASES_AMOUNT→') and not rcg.CHEMBL_ID.search(st) and "group" not in trk[0],
          "re-rendered with the standard name and the text's form: " + st)
    R2 = rbg.Render2({}, FakeNames())
    check(raises(lambda: rcg.render_rows([mk("S-z", subj="chembl:CHEMBL12345", pmid="930501")], recs, R2, {}), ValueError) is not None,
          "a rendering that would show a ChEMBL id stops the item build")
    src = open(os.path.join(HERE, "r3c_gate.py"), encoding="utf-8").read()
    check("s-audit" not in src and "s_audit" not in src, "gate.jsonl never reads the S audit")


# ---------------------------------------------------------------- 8. the S audit
def test_s_audit():
    def v(i, j2, j1="SUPPORTED", filtered=False, unparseable=False):
        return {"item_id": f"R3C-{i:03d}", "j1": {"verdict": j1}, "j2": {"verdict": j2, "filtered": filtered, "unparseable": unparseable},
                "final_state": "CLEARED"}
    vs = [v(i, "SUPPORTED") for i in range(40)] + [v(100 + i, "NOT_SUPPORTED" if i % 2 else "CANNOT_DETERMINE", j1="NOT_SUPPORTED") for i in range(35)]
    vs += [v(200, "CANNOT_DETERMINE", filtered=True), v(201, "CANNOT_DETERMINE", unparseable=True)]
    items = [{"item_id": x["item_id"], "stmt_id": "S-" + x["item_id"], "pmid": "930601", "task": "statement-check-v5",
              "slots": {"TITLE": "t", "TEXT": "x", "STATEMENT": "s " + x["item_id"]}} for x in vs]
    pool = sa.pool([("P3C", vs, items)])
    check(len(pool) == 75, "the pool: items J2 answered (not filtered, not unparseable)")
    sup, non = sa.draw(pool, sa.SEED)
    sup2, non2 = sa.draw(pool, sa.SEED)
    check(len(sup) == 30 and len(non) == 30 and [r[1]["item_id"] for r in sup] == [r[1]["item_id"] for r in sup2]
          and all(r[1]["j2"]["verdict"] == "SUPPORTED" for r in sup) and all(r[1]["j2"]["verdict"] != "SUPPORTED" for r in non)
          and [r[1]["item_id"] for r in sup] != sorted(r[1]["item_id"] for r in sup),
          "the draw: 30 per stratum, seeded (20261072), reproducible")
    a_items, tracked = sa.audit_items(sup, non)
    by = {x["item_id"]: x for x in items}
    check(all(x == by[x["item_id"]] for x in a_items) and tracked[0]["stratum"] == "J2_SUPPORTED" and tracked[-1]["stratum"] == "J2_NOT_SUPPORTED_OR_CD",
          "each audit item is the judged item itself: the prompt and slots J2 received")
    s_v = [{"item_id": t["item_id"], "s": {"verdict": "SUPPORTED" if t["stratum"] == "J2_SUPPORTED" else "NOT_SUPPORTED", "filtered": False,
                                           "unparseable": False}} for t in tracked]
    s_v[-1] = {"item_id": tracked[-1]["item_id"], "s": {"verdict": "SUPPORTED", "filtered": False, "unparseable": False}}
    s_v[0] = {"item_id": tracked[0]["item_id"], "s": {"verdict": "CANNOT_DETERMINE", "filtered": True, "unparseable": False}}
    rep = sa.report(tracked, s_v)
    check(rep["s_answered"] == 59 and rep["s_abstained"] == 1 and rep["s_j2_supported_or_not"]["agree"] == 58
          and rep["j2_non_supports_s_supported"] == 1 and rep["j2_non_supports_j1_and_s_supported"] == 0,
          "the report: abstentions apart; agreement; J2 non-supports S would clear (J1 and S): " + json.dumps(rep["s_j2_supported_or_not"]))
    check(sa.kappa([("A", "A"), ("B", "B")], ("A", "B")) == 1.0 and sa.kappa([("A", "A"), ("A", "B"), ("B", "A"), ("B", "B")], ("A", "B")) == 0.0
          and sa.kappa([("A", "A")], ("A", "B")) is None, "Cohen's kappa: perfect 1, chance 0, undefined None")


# ---------------------------------------------------------------- 9. the diagnostic, the report, the panel
def test_diag_report():
    rows = [mk(f"S-{i}", pol="NULL_RESULT" if i % 2 else "SUPPORTS", pmid=f"9307{i:02d}") for i in range(12)]
    drawn = rbd.draw(rows, {}, [], {}, lambda e: None, rcd.SEED)
    signs = [r for t, r, c in drawn if t == "SIGN"]
    check(signs and all(r["polarity"] == "SUPPORTS" for r in signs) and len({r["evidence"]["pmid"] for _, r, _ in drawn}) == len(drawn)
          and rcd.SEED == 20261073, "the diagnostic: SIGN from SUPPORTS only; distinct PMIDs; seed 20261073")
    g = [{"stmt_id": "S-0", "outcome": "CLEARED", "source": "P3C"}, {"stmt_id": "S-1", "outcome": "CLEARED", "source": "P3B"},
         {"stmt_id": "S-2", "outcome": "NOT_CLEARED", "source": "P3C"}, {"stmt_id": "S-3", "outcome": "CLEARED", "source": "P3C_RERENDER"}]
    check([r["stmt_id"] for r in rcd.newly_cleared(rows, g)] == ["S-0"], "the diagnostic draws only statements newly CLEARED in P3c")
    sm = rcd.summary([{"item_id": "a", "type": "SIGN"}, {"item_id": "b", "type": "SIGN"}, {"item_id": "c", "type": "ENT"}],
                     [{"item_id": "a", "final_state": "NOT_CLEARED"}, {"item_id": "b", "final_state": "CLEARED"}])
    check(sm["per_type"]["SIGN"] == {"drawn": 2, "judged": 2, "not_cleared": 1, "fraction_not_cleared": 0.5}
          and sm["per_type"]["ENT"]["fraction_not_cleared"] is None, "the diagnostic summary per type")
    blk = p3c_report.block({k: None for k in ("selection", "extraction", "resolution", "readouts", "store_r3c", "gate", "s_audit",
                                              "diagnostic", "requests_per_host", "spend")})
    check(blk.startswith(p3c_report.BEGIN) and blk.rstrip().endswith(p3c_report.END), "the report block renders with nothing yet")
    tr = {p3c_report.transition(mk("x", subj="chebi:1", obj="CL:1")), p3c_report.transition(mk("y", subj="CL:1", obj="var:uniprot:P0FIX1|CL:2|activity")),
          p3c_report.transition(mk("z", subj="UBERON:1", obj="construct:fix"))}
    check(tr == {"L2>L3", "L3>L3", "L4>L6"}, "level transitions by the ends' levels: " + json.dumps(sorted(tr)))


def test_panel():
    env = dict(os.environ, MM_RUN="P3C")
    r = subprocess.run(["node", os.path.join(HERE, "panel", "selftest-p3c.mjs")], capture_output=True, text=True, env=env, encoding="utf-8",
                       cwd=ROOT)
    out = (r.stdout or "") + (r.stderr or "")
    check(r.returncode == 0 and "selftest PASS" in out, "the P3c panel self-test (node): " + (out.strip().splitlines()[-1][:200] if out.strip() else "no output"))


def main():
    for t in (test_hashed_tools, test_net_p3c, test_select, test_fixes, test_builder, test_carry, test_readouts, test_gate, test_s_audit,
              test_diag_report, test_panel):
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
