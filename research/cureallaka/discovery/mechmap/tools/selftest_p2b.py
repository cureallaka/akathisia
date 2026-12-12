"""Offline self-test for the P2b tools (HANDOFF-2026-10-05b T1 s2) on the SYNTHETIC fixtures in tests/p2b/.

    py -B discovery/mechmap/tools/selftest_p2b.py      # -> "selftest PASS"

Covers: net_p2b (the separate cache root, a P2 cap marker read as a miss, per-run caps, the UTC-day cap, the 429
day stop, the host list); the INDRA stop rules (END, LOW_EVIDENCE_TAIL, DAY_CAP, 429) and walk_v2; ChEBI
normalisation and the trivial participants; UniProt reaction sides and direction; every ACTIVE_FORM sign case and
the no-site refusal (INDRA and SIGNOR); Conversion mapping; each admission reason; the full-text fallback order and
its replay; the calibration v2 text and site tests and fresh-item exclusion; V-B v2 composition and the ChEBI-exact
endpoint; TEXT-slot selection and the v2 STATEMENT line; the ChEMBL check on planted mismatches; validate_v3's
fixtures; the P2b panel self-test (tools/panel/selftest-p2b.mjs). The network is never used: every request a test
makes is served from a temporary cache or a fake, and the real caches are not touched.
"""
import contextlib
import datetime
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
sys.path.insert(0, os.path.join(MM, "tests", "p2b"))
import net  # noqa: E402

net.set_offline(True)
import admission  # noqa: E402
import cands_v2  # noqa: E402
import chebi as chebi_mod  # noqa: E402
import chembl_check  # noqa: E402
import fixtures_p2b as F  # noqa: E402
import items_v2 as iv  # noqa: E402
import make_sc_calibration as cal  # noqa: E402
import net_p2b  # noqa: E402
import passb_p2b  # noqa: E402
import r1_chembl  # noqa: E402
import r1_uniprot_ca  # noqa: E402
import r2_complete  # noqa: E402
import r2_indra  # noqa: E402
import store_v2  # noqa: E402
import validate_v3  # noqa: E402
import vb  # noqa: E402
from mmlib import load_registry  # noqa: E402

FAILS = []
N = [0]


def check(cond, what):
    N[0] += 1
    if not cond:
        FAILS.append(what)
        print("FAIL:", what)


@contextlib.contextmanager
def temp_net():
    tmp = tempfile.mkdtemp(prefix="mm-selftest-p2b-")
    saved = (net.WORK, net.CACHE, net.COUNTS, net.LOCK, net.OFFLINE, net_p2b.CACHE_P2B, net_p2b.COUNTS_P2B, net_p2b.LOCK_P2B)
    try:
        net.WORK, net.CACHE = tmp, os.path.join(tmp, "cache-p2")
        net.COUNTS, net.LOCK = os.path.join(tmp, "counts-p2.json"), os.path.join(tmp, "counts-p2.json.lock")
        net_p2b.CACHE_P2B = os.path.join(tmp, "cache-p2b")
        net_p2b.COUNTS_P2B, net_p2b.LOCK_P2B = os.path.join(tmp, "counts-p2b.json"), os.path.join(tmp, "counts-p2b.json.lock")
        net_p2b.install()
        net.OFFLINE = True
        yield tmp
    finally:
        (net.WORK, net.CACHE, net.COUNTS, net.LOCK, net.OFFLINE, net_p2b.CACHE_P2B, net_p2b.COUNTS_P2B, net_p2b.LOCK_P2B) = saved
        net_p2b.uninstall()
        shutil.rmtree(tmp, ignore_errors=True)


def put(root, url, body, status=200, method="GET", req_body="", **extra):
    p = net_p2b._root_path(root, method, url, req_body)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    rec = {"method": method, "url": url, "request_body": req_body, "status": status, "body": body, "charset": "utf-8"}
    rec.update(extra)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(rec, f)
    return p


def counts(c):
    with open(net_p2b.COUNTS_P2B, "w", encoding="utf-8") as f:
        json.dump(c, f)


def raises(fn, exc):
    try:
        fn()
    except exc as e:
        return e
    except Exception as e:  # the wrong exception
        return ("WRONG", type(e).__name__, str(e)[:80])
    return None


# ---------------------------------------------------------------- 1. net_p2b
def test_net_p2b():
    with temp_net():
        a = "https://signor.uniroma2.it/getData.php?organism=9606&id=FIXA"
        b = "https://signor.uniroma2.it/getData.php?organism=9606&id=FIXB"
        put(net.CACHE, a, "FIXTURE-A")
        put(net.CACHE, b, "", status=0, cap_reached=True, final_failure=True)
        check(net.get(a)["body"] == "FIXTURE-A", "P2 root is read (offline)")
        e = raises(lambda: net.get(b), net.CacheMiss)
        check(isinstance(e, net.CacheMiss), "a P2 cap marker reads as a miss under P2B (not CapReached)")
        put(net_p2b.CACHE_P2B, b, "FIXTURE-B")
        check(net.get(b)["body"] == "FIXTURE-B", "the P2b root is read first")
        net.OFFLINE = False
        counts({"requests": {"signor.uniroma2.it": 3}, "last": {}})
        c = "https://signor.uniroma2.it/getData.php?organism=9606&id=FIXC"
        e = raises(lambda: net.get(c), net.CapReached)
        check(isinstance(e, net.CapReached) and not isinstance(e, net_p2b.DayStop), "per-run cap (signor 3) raises CapReached")
        check(os.path.exists(net_p2b._root_path(net_p2b.CACHE_P2B, "GET", c)) and not os.path.exists(net_p2b._root_path(net.CACHE, "GET", c)),
              "a per-run cap marker is cached in the P2b root only")
        day = net_p2b.utc_day()
        d = "https://db.indra.bio/statements/from_agents?agent=FIX%40HGNC&format=json&ev_limit=50&max_stmts=200&offset=0"
        counts({"requests": {"db.indra.bio": 5000}, "last": {}, "by_day": {"db.indra.bio": {day: 1000}}})
        e = raises(lambda: net.get(d), net_p2b.DayStop)
        check(isinstance(e, net_p2b.DayStop) and "day cap" in str(e), "INDRA day cap 1,000 raises DayStop (no per-run cap)")
        check(not os.path.exists(net_p2b._root_path(net_p2b.CACHE_P2B, "GET", d)), "a day cap caches nothing")
        counts({"requests": {}, "last": {}, "stopped": {"db.indra.bio": day}})
        e = raises(lambda: net.get(d), net_p2b.DayStop)
        check(isinstance(e, net_p2b.DayStop) and "429" in str(e), "a recorded 429 stop holds for the UTC day")
        counts({"requests": {}, "last": {}, "stopped": {"db.indra.bio": "2000-01-01"}})
        saved = net_p2b.urllib.request.urlopen

        def fake_urlopen(req, timeout=None):
            raise urllib.error.HTTPError(req.full_url, 429, "Too Many Requests", {}, io.BytesIO(b""))
        net_p2b.urllib.request.urlopen = fake_urlopen
        try:
            e = raises(lambda: net.get(d), net_p2b.DayStop)
        finally:
            net_p2b.urllib.request.urlopen = saved
        rc = net_p2b.read_counts()
        check(isinstance(e, net_p2b.DayStop) and rc.get("stopped", {}).get("db.indra.bio") == day
              and not os.path.exists(net_p2b._root_path(net_p2b.CACHE_P2B, "GET", d)), "an HTTP 429 stops INDRA for the UTC day, caches nothing")
        counts({"requests": {}, "last": {}})
        g = "https://raw.githubusercontent.com/sorgerlab/famplex/FIXTURE/entities.csv"
        e = raises(lambda: net.get(g), ValueError)
        check(isinstance(e, ValueError), "a host outside the P2b list is never asked live")
        put(net.CACHE, g, "FIXTURE-G")
        check(net.get(g)["body"] == "FIXTURE-G", "a cached P2 record of that host is still read (rebuilds)")
        check(net.counts() == net_p2b.counts(), "net.counts reports the P2b counts once installed")


# ---------------------------------------------------------------- 2. INDRA stop rules
def test_indra_stops():
    tmp = tempfile.mkdtemp(prefix="mm-selftest-p2b-indra-")
    saved = (r2_complete.P2_RECORD, r2_complete.RECORD, r2_complete.HEART, r2_complete.LOG, r2_complete.WORK, r2_indra.get_page)
    try:
        r2_complete.P2_RECORD = os.path.join(tmp, "r2-queries.json")
        r2_complete.RECORD = os.path.join(tmp, "r2-completion.json")
        r2_complete.HEART, r2_complete.LOG, r2_complete.WORK = os.path.join(tmp, "hb.json"), os.path.join(tmp, "log"), tmp
        with open(r2_complete.P2_RECORD, "w", encoding="utf-8") as f:
            json.dump({"queries": [{"query": q, "pages": 1, "status": "TRUNCATED"} for q in ("Q1", "Q2", "Q3")]
                       + [{"query": "Q4", "pages": 1, "status": "COMPLETE"}]}, f)
        small = F.page({"S1": F.stmt("Activation", "S1", [F.ev("1")], subj=F.agent("A"), obj=F.agent("B"))}, {"S1": 1}, None)
        world = {("Q1", 0): F.full_page("a", 3, 200), ("Q1", 200): F.full_page("b", 3, 400), ("Q1", 400): small,
                 ("Q2", 0): F.full_page("c", 3, 200), ("Q2", 200): F.full_page("d", 1, 400),
                 ("Q3", 0): F.full_page("e", 3, 200), ("Q3", 200): F.full_page("f", 2, 400), ("Q3", 400): small,
                 ("Q4", 0): small}
        stops = {("Q3", 200): ["day cap 1000 reached"], ("Q3", 400): ["HTTP 429; stopped"]}

        def fake_get_page(q, off):
            if stops.get((q, off)):
                raise net_p2b.DayStop(stops[(q, off)].pop(0))
            return world[(q, off)], {"status": 200}
        r2_indra.get_page = fake_get_page
        seen = []

        def sleep(_s):
            with open(r2_complete.RECORD, encoding="utf-8") as f:
                seen.append({r["query"]: r["stop"] for r in json.load(f)["queries"]})
        recs = {r["query"]: r for r in r2_complete.fetch(sleep=sleep)}
        check(recs["Q1"]["stop"] == "END" and recs["Q1"]["new_pages"] == 2, "END: a page with fewer than 200 statements")
        check(recs["Q2"]["stop"] == "LOW_EVIDENCE_TAIL" and recs["Q2"]["new_pages"] == 1, "LOW_EVIDENCE_TAIL: no statement at evidence_counts >= 2")
        check([s.get("Q3") for s in seen] == ["DAY_CAP", "429"], "DAY_CAP and 429 recorded while paused")
        check(recs["Q3"]["stop"] == "END" and [p["reason"] for p in recs["Q3"]["pauses"]] == ["DAY_CAP", "429"]
              and recs["Q3"]["new_pages"] == 2, "a paused query resumes at the same page and finishes")
        check("Q4" not in recs, "a query P2 completed is not continued")
        cr = r2_complete.completion_records()
        p2 = r2_complete.p2_records()
        n_all = sum(1 for _ in r2_complete.walk_v2("Q1", p2["Q1"], cr["Q1"]))
        n_p2 = sum(1 for _ in r2_complete.walk_v2("Q1", p2["Q1"], cr["Q1"], "p2"))
        n_c = sum(1 for _ in r2_complete.walk_v2("Q1", p2["Q1"], cr["Q1"], "cont"))
        check((n_all, n_p2, n_c) == (3, 1, 2), "walk_v2 reads the P2 pages then exactly the recorded continuation pages")
    finally:
        (r2_complete.P2_RECORD, r2_complete.RECORD, r2_complete.HEART, r2_complete.LOG, r2_complete.WORK, r2_indra.get_page) = saved
        shutil.rmtree(tmp, ignore_errors=True)


# ---------------------------------------------------------------- 3. ChEBI
def test_chebi():
    with temp_net():
        put(net.CACHE, chebi_mod.V1 + "9001", F.v1_term("fixturol", 0))
        put(net.CACHE, chebi_mod.V1 + "9002", F.v1_term("fixturate(1-)", -1, conj=True))
        put(net.CACHE, chebi_mod.V1 + "9003", F.v1_term("fixturic acid", 0))
        put(net_p2b.CACHE_P2B, chebi_mod.url("9002"), F.v2_entity("fixturate(1-)", -1, conj_base_of="9003"))
        put(net_p2b.CACHE_P2B, chebi_mod.url("9004"), F.v2_entity("fixturide(2-)", -2, conj_base_of="9005"))
        put(net_p2b.CACHE_P2B, chebi_mod.url("9005"), F.v2_entity("fixturide(1-)", -1))
        put(net_p2b.CACHE_P2B, chebi_mod.url("9006"), F.v2_entity("fixturyl", 0, parents=["9003"]))
        ch = chebi_mod.Chebi()
        check(ch.normalise("chebi:9001") == "chebi:9001", "a neutral id is kept with no request (no v2 record exists)")
        check(ch.normalise("CHEBI:9002") == "chebi:9003", "a conjugate base maps one step to its neutral parent")
        check(ch.normalise("9004") == "chebi:9004", "a charged partner is not a neutral parent: kept")
        check(ch.direct_parents("chebi:9006") == ["chebi:9003"], "direct is_a parents from the v2 record")
        check(ch.trivial("chebi:15377") and ch.trivial("CHEBI:15378") and not ch.trivial("chebi:9003"), "water and hydron are the trivial participants")

        class Stub:
            @staticmethod
            def normalise(x):
                return x

            @staticmethod
            def trivial(x):
                return chebi_mod.Chebi.trivial(x)
        conv = {"indra_type": "Conversion", "s_id": "uniprot:PFIX01", "o_id": "chebi:15377", "reasons": []}
        other = {"indra_type": "IncreaseAmount", "s_id": "uniprot:PFIX01", "o_id": "chebi:15377", "reasons": []}
        import collections
        st = collections.Counter()
        store_v2.normalise(None, Stub, conv, st)
        store_v2.normalise(None, Stub, other, st)
        check(conv.get("drop") and not other.get("drop"), "a water Conversion participant is dropped; another relation's is not")


# ---------------------------------------------------------------- 4. UniProt catalytic activity
def test_uniprot_ca():
    with temp_net():
        for n, lab, chg, conj in (("9101", "fixturol", 0, None), ("9102", "fixturone(1-)", -1, "9103"), ("9103", "fixturone", 0, None),
                                  ("9199", "unrelatium", 0, None), ("15377", "water", 0, None), ("15378", "hydron", 1, None)):
            put(net_p2b.CACHE_P2B, chebi_mod.url(n), F.v2_entity(lab, chg, conj_base_of=conj, synonyms=(["H2O"] if n == "15377" else [])))
        eq = "fixturol + H2O = fixturone + H(+)"
        put(net_p2b.CACHE_P2B, r1_uniprot_ca.url("PFIXCA"), F.ca_entry("PFIXCA", [
            (eq, ["9101", "15377", "9102", "15378"], ["1"], []),
            (eq, ["9101", "15377", "9102", "15378"], ["2"], ["right-to-left"]),
            (eq, ["9101", "15377", "9102", "15378"], ["3"], ["left-to-right"]),
            (eq, ["9101", "15377", "9102", "15378"], ["4"], ["left-to-right", "right-to-left"]),
            (eq, ["9101", "15377", "9102", "15378"], [], []),
            ("fixturol = fixturone", ["9101", "9199"], ["5"], [])]))
        seeds = {"rows": [{"check": "OK", "id": "uniprot:PFIXCA"}]}
        rows = r1_uniprot_ca.reactions(seeds, chebi_mod.Chebi())
        o = [(r["outcome"], r["direction"], r["substrates"], r["products"]) for r in rows]
        check(o[0] == ("USED", "AS_WRITTEN", ["chebi:9101"], ["chebi:9103"]), "no physiological direction: as written; product normalised; water and H+ dropped")
        check(o[1] == ("USED", "PHYSIOLOGICAL_R2L", ["chebi:9103"], ["chebi:9101"]), "physiological right-to-left swaps the sides")
        check(o[2][:2] == ("USED", "PHYSIOLOGICAL_L2R") and o[3][:2] == ("USED", "AS_WRITTEN"), "left-to-right kept; both directions: as written")
        check(o[4][0] == "NO_PUBMED" and o[5][0] == "UNPLACED", "no PubMed evidence skipped; an unplaceable participant skips the reaction")
        cands = r1_uniprot_ca.candidates(seeds, chebi_mod.Chebi(), "fixture")
        rels = sorted((c["relation"], c["obj"]["id"]) for c in cands if c["pmid_candidates"] == ["1"])
        check(rels == [("CATALYZES_CONVERSION", "chebi:9101"), ("INCREASES_AMOUNT", "chebi:9103")], "CATALYZES_CONVERSION per substrate, INCREASES_AMOUNT per product")
        check(all(c["locus"] == "DATABASE" and c["verification"] == "V3" and c["species_fixed"] == "HUMAN" for c in cands), "evidence fields per P4")


# ---------------------------------------------------------------- 5-6. ACTIVE_FORM and Conversion
def test_active_form_and_conversion():
    def af(mods, active=True):
        s = F.stmt("ActiveForm", "AFH", [F.ev("10")], agent=F.agent("GENEA", up="PFIX01", mods=mods), activity="activity", is_active=active)
        return cands_v2.make_active_form(s, "AFH", s["evidence"][0], "fixture")[0]
    c = af([F.mod()])
    check(c["relation"] == "ACTIVE_FORM" and c["sign"] == "+1" and c["map_reason"] is None and "mods" not in c["obj"]["agent"], "INDRA ActiveForm is_active true: +1, object without the modification")
    check(af([F.mod()], False)["sign"] == "-1", "INDRA ActiveForm is_active false: -1")
    check(af([])["map_reason"] == "NO_SITE" and af([F.mod(pos=None)])["map_reason"] == "NO_SITE", "no modification or no position: NO_SITE (no ACTIVE_FORM)")
    check(af([F.mod(), F.mod(pos="75")])["map_reason"] == "MULTI_MOD", "two modifications: MULTI_MOD")
    check(af([F.mod(mt="ubiquitination")])["map_reason"] == "UNMAPPED" and af([F.mod()], None)["map_reason"] == "UNMAPPED", "another modification type, or no is_active: UNMAPPED")
    check(af([F.mod()])["relation"] == "ACTIVE_FORM" and af([])["relation"] is None, "a mapping-level reason leaves the relation empty (as r2_indra.make)")
    maps = {"signor_active_form": F.SIGNOR_ACTIVE_FORM}
    rows = [F.signor_cand("F1", "up-regulates activity", "phosphorylation", "T34"),
            F.signor_cand("F2", "down-regulates activity", "phosphorylation", "S97"),
            F.signor_cand("F3", "up-regulates activity", "dephosphorylation", "T75"),
            F.signor_cand("F4", "down-regulates activity", "dephosphorylation", "Y15"),
            F.signor_cand("F5", "up-regulates activity", "phosphorylation", None),
            F.signor_cand("F6", "up-regulates", "phosphorylation", "T34"),
            F.signor_cand("F7", "up-regulates activity", "phosphorylation", "T34", direct="f")]
    out = {a["ref"].split(":")[1]: a for a in cands_v2.signor_active_form(rows, maps)}
    check([out[k]["sign"] for k in ("F1", "F2", "F3", "F4")] == ["+1", "-1", "-1", "+1"], "SIGNOR sign = (phospho +1 / dephospho -1) x (up +1 / down -1)")
    check("F5" not in out and "F6" not in out, "no site, or no activity effect: no ACTIVE_FORM")
    check(out["F7"]["map_reason"] == "INDIRECT_EFFECT" and out["F1"]["map_reason"] is None, "DIRECT f is inherited as INDIRECT_EFFECT")
    check(out["F1"]["subj"] == {"src": "signor_state", "base": rows[0]["obj"], "site": "T34"} and out["F1"]["obj"] == rows[0]["obj"], "subject is the substrate's state at the row's site, object the substrate")
    s = F.stmt("Conversion", "CVH", [F.ev("20")], subj=F.agent("GENEC", up="PFIX03"),
               obj_from=[F.agent("fixturol"), F.agent("water")], obj_to=[F.agent("fixturone")])
    cs = cands_v2.make_conversion(s, "CVH", s["evidence"][0], "fixture")
    check(sorted(c["relation"] for c in cs) == ["CATALYZES_CONVERSION", "CATALYZES_CONVERSION", "INCREASES_AMOUNT"] and len({c["ref"] for c in cs}) == 3,
          "Conversion: CATALYZES_CONVERSION per obj_from, INCREASES_AMOUNT per obj_to, one ref each")
    s2 = F.stmt("Conversion", "CVH2", [F.ev("21")], obj_from=[F.agent("fixturol")], obj_to=[])
    check(cands_v2.make_conversion(s2, "CVH2", s2["evidence"][0], "fixture")[0]["map_reason"] == "NO_SUBJECT", "Conversion without a subject: NO_SUBJECT")
    s3 = F.stmt("Conversion", "CVH3", [F.ev("22")], subj=F.agent("GENEC"), obj_from=[], obj_to=[])
    check(cands_v2.make_conversion(s3, "CVH3", s3["evidence"][0], "fixture")[0]["map_reason"] == "UNMAPPED", "Conversion with no participants: UNMAPPED")
    mk = cands_v2.make_v2(s, "CVH", s["evidence"][0], "fixture", {}, F.INDRA_V2_TYPES)
    check(all(c["extraction"]["indra_hash"] == "CVH" for c in mk), "every R2 candidate carries extraction.indra_hash")


# ---------------------------------------------------------------- 7. admission
def test_admission():
    class StubChebi:
        @staticmethod
        def direct_parents(eid):
            return {"chebi:9201": ["chebi:16356"]}.get(eid, [])

    def R(sid, h, pm, obj="uniprot:PFIX02", route="R2"):
        return {"stmt_id": sid, "extraction": {"route": route, "indra_hash": h}, "evidence": {"pmid": pm},
                "subject": {"id": "uniprot:PFIX01"}, "object": {"id": obj}}
    recs = [R("S-a", "H1", "1"), R("S-b", "H2", "2", "chebi:16356"), R("S-c", "H2", "3", "chebi:16356"),
            R("S-d", "H3", "4", "chebi:9999"), R("S-e", "H3", "5", "chebi:9999"), R("S-f", "H4", "6", "chebi:9201"),
            R("S-g", "H4", "7", "chebi:9201"), R("S-h", "H5", "8"), R("S-i", "H5", "8"), R("S-r1", None, "9", route="R1")]
    rows = {r["stmt_id"]: r for r in admission.compute(recs, StubChebi)}
    check(rows["S-a"]["reason"] == "MIN_PMIDS" and rows["S-h"]["reason"] == rows["S-i"]["reason"] == "MIN_PMIDS", "MIN_PMIDS: one PMID, or one PMID twice")
    check(rows["S-b"]["reason"] == "ADMITTED" and rows["S-b"]["admitted"], "ADMITTED: two PMIDs, a listed small molecule")
    check(rows["S-d"]["reason"] == "SMALL_MOLECULE" and not rows["S-d"]["admitted"], "SMALL_MOLECULE: an unlisted chebi endpoint")
    check(rows["S-f"]["reason"] == "ADMITTED", "a direct is_a child of a listed id is admitted")
    check("S-r1" not in rows, "R1 records are not in the sidecar")
    check(admission.admitted_for_use(recs[-1], rows) and admission.admitted_for_use(recs[1], rows) and not admission.admitted_for_use(recs[0], rows),
          "admitted for use: R1, or R2 ADMITTED")
    check([r["stmt_id"] for r in admission.compute(recs, StubChebi)] == sorted(rows), "sidecar sorted by stmt_id")


# ---------------------------------------------------------------- 8. full-text fallback order
def test_fulltext():
    tmp = tempfile.mkdtemp(prefix="mm-selftest-p2b-ft-")
    saved = (net.post, net.get, passb_p2b.PMC_BATCH, passb_p2b.RECORD)
    asked = {"post": [], "get": []}
    art = ('<article><front><article-meta><article-id pub-id-type="pmc">{n}</article-id></article-meta>'
           '<permissions><license xmlns:xlink="http://www.w3.org/1999/xlink" xlink:href="https://fixture/licence"/></permissions></front>{body}</article>')

    def fake_post(url, body, **kw):
        ids = dict(x.split("=", 1) for x in body.split("&"))["id"].replace("%2C", ",").split(",")
        asked["post"].append(ids)
        xs = []
        if "1" in ids:
            xs.append(art.format(n="PMC1", body="<body><p>FIXTURE: GENEA activates GENEB.</p></body>"))
        if "2" in ids:
            xs.append(art.format(n="2", body=""))
        return {"status": 200, "body": "<pmc-articleset>" + "".join(xs) + "</pmc-articleset>"}

    def fake_get(url, **kw):
        asked["get"].append(url)
        if "PMC2/" in url:
            return {"status": 200, "body": '<article><body><p>FIXTURE: GENEC inhibits GENED.</p></body></article>'}
        if "PMC3/" in url:
            return {"status": 500, "body": "", "final_failure": True}
        raise net_p2b.DayStop("www.ebi.ac.uk: day cap 2000 reached")
    try:
        net.post, net.get = fake_post, fake_get
        passb_p2b.PMC_BATCH, passb_p2b.RECORD = 2, os.path.join(tmp, "fulltext-retry.json")
        rec = passb_p2b.retry(["PMC5", "4", "PMC3", "PMC2", "PMC1"], log=lambda m: None)
        check(rec["pmc_batches"] == [["PMC1", "PMC2"], ["PMC3", "PMC4"], ["PMC5"]], "PMC first, sorted batches of at most the batch size")
        check(rec["epmc_asked"] == ["PMC2", "PMC3"] and not any("PMC1/" in u for u in asked["get"]), "Europe PMC only for PMCIDs PMC returned without a body")
        check(rec["outcomes"] == {"PMC1": "PMC_BODY", "PMC2": "EPMC_BODY", "PMC3": "FAILED_TWICE", "PMC4": "NOT_ATTEMPTED", "PMC5": "NOT_ATTEMPTED"},
              "outcomes: PMC body, Europe PMC body, failed twice, not attempted after a day stop")
        seen = {}
        failed, fw = passb_p2b.replay(rec, on_text=lambda p, body, lic, src: seen.__setitem__(p, (src, lic, "GENE" in body)))
        check(seen == {"PMC1": ("PMC", "https://fixture/licence", True), "PMC2": ("EPMC", None, True)} and failed == {"PMC3"} and fw == 0,
              "replay streams the bodies (source, licence) and returns the failed set from the recorded requests")
        bad = dict(rec, outcomes=dict(rec["outcomes"], PMC2="FAILED_TWICE"))
        check(isinstance(raises(lambda: passb_p2b.replay(bad), net.ToolFailure), net.ToolFailure), "a replay that disagrees with the record is an error")
    finally:
        net.post, net.get, passb_p2b.PMC_BATCH, passb_p2b.RECORD = saved
        shutil.rmtree(tmp, ignore_errors=True)


def test_apply_p7():
    """store_v2.apply_p7 on synthetic admitted records: V2 with licence, V4 by quote, V4 failed twice, untouched."""
    import collections
    from mmlib import stmt_id

    def rec(q):
        r = {"subject": {"id": "uniprot:PFIX01"}, "relation": "ACTIVATES", "object": {"id": "uniprot:PFIX02"},
             "context": {"scope": "IN_SCOPE"}, "system_state": {"state": "GENERIC"},
             "evidence": {"pmid": "1", "quote": q, "locus": "OA_FULLTEXT", "verification": "V0", "pmcid": "PMC1"}}
        r["stmt_id"] = stmt_id(r)
        return r
    recs = [rec("FIXTURE: GENEA activates GENEB"), rec("FIXTURE: GENEC is absent"), rec("FIXTURE: in a failed article"), rec("FIXTURE: never asked")]
    admit = {r["stmt_id"]: json.dumps(r, sort_keys=True) for r in recs}
    p7 = [(recs[0]["stmt_id"], "PMC1"), (recs[1]["stmt_id"], "PMC1"), (recs[2]["stmt_id"], "PMC2"), (recs[3]["stmt_id"], "PMC9")]

    def replay(on_text):
        on_text("PMC1", "Intro. fixture: GENEA activates GENEB, as shown. More text.", "https://fixture/licence", "PMC")
        return {"PMC2"}, 1
    st = collections.Counter()
    store_v2.apply_p7(admit, p7, replay, st)
    got = [json.loads(admit[r["stmt_id"]])["evidence"] for r in recs]
    check(got[0]["verification"] == "V2" and got[0].get("licence") == "https://fixture/licence", "P7: a passing quote is V2 with the article's licence")
    check(got[1]["verification"] == "V4" and "licence" not in got[1], "P7: a failing quote is V4")
    check(got[2]["verification"] == "V4" and got[3]["verification"] == "V0", "P7: failed twice is V4; an article not asked is left as it was")
    check(dict(st) == {"p7_v2": 1, "p7_v4_quote": 1, "p7_v4_failed_twice": 1, "p7_fulltexts_with_firewall_term": 1}
          and all(json.loads(admit[r["stmt_id"]])["stmt_id"] == r["stmt_id"] for r in recs), "P7 counters; stmt_ids unchanged")


# ---------------------------------------------------------------- 9. calibration v2 frame tests
def test_calibration_frame():
    a, b = ["GENEA", "fixA-syn"], ["GENEB"]
    t, why = iv.calibration_text("FIXTURE: nothing here | FIXTURE: GENEB is phosphorylated by fixA-syn at Thr-34", a, b, "T34")
    check(why is None and t.count(" | ") == 1, "a part naming both (a UniProt synonym counts) and Thr-34 passes; TEXT keeps every part")
    check(iv.calibration_text("FIXTURE: GENEA binds GENEB at Ser-10", a, b, "T34")[1] == "SITE", "a site row whose part names no residue of its type fails SITE")
    check(iv.calibration_text("FIXTURE: GENEA acts | FIXTURE: GENEB acts", a, b, None)[1] == "NAMES", "no single part names both: NAMES")
    check(iv.calibration_text("FIXTURE: GENEA phosphorylates GENEB (pT34)", a, b, "T34")[1] is None, "pT34 names the residue")
    check(not iv.named("AR", "FIXTURE: ARGININE and PARK") and iv.named("AR", "FIXTURE: the AR-dependent effect"), "names are bounded by non-alphanumerics")
    check(not iv.named("A", "FIXTURE: A binds"), "one-character names are not used")
    check(iv.fresh("S-new", "777", {"S-old"}, {"111"}) and not iv.fresh("S-old", "777", {"S-old"}, {"111"})
          and not iv.fresh("S-new", "111", {"S-old"}, {"111"}), "fresh: neither a judged statement nor a judged PMID")
    s = {"stmt_id": "S-fixture", "subject": {"id": "uniprot:PFIX01"}, "object": {"id": "uniprot:PFIX02"}, "relation": "PHOSPHORYLATES",
         "mechanism": {"site": "T34"}, "evidence": {"quote": "FIXTURE GENEA GENEB Thr34 and 35"}}
    cc = cal.corrupt(s, "SITE", 1, {})
    check(cc and cc["site"][0] == "T" and cc["site"] not in ("T34", "T35"), "SITE corruption keeps the residue type and avoids written positions")


# ---------------------------------------------------------------- 10. V-B v2
def test_vb_v2():
    saved = vb.VOCAB
    vb.VOCAB = load_registry("vocab-v3.json")
    try:
        ents = {"fam:FPLX:FIXFAM": {"id": "fam:FPLX:FIXFAM", "kind": "FAMILY", "members": ["uniprot:PFIX04", "uniprot:PFIX05"]}}

        def S(sid, s, rel, o, sign=None, ver="V3"):
            return {"stmt_id": sid, "subject": {"id": s}, "relation": rel, "object": {"id": o}, "sign": sign or vb.sign_of(rel),
                    "mechanism": {"site": None}, "evidence": {"verification": ver}, "labels": {"claim_type": "FINDING"},
                    "system_state": {"state": "GENERIC"}, "context": {"scope": "NOT_ASSESSED"}, "side": "B",
                    "extraction": {"route": "R1", "tool": "fixture"}}
        link = {"links": [{"id": "C1", "composition": [
            {"subject": "uniprot:PFIX01@T34:p", "object": "uniprot:PFIX01", "relations": ["ACTIVE_FORM"], "sign": "+1"},
            {"subject": "uniprot:PFIX01", "object": "fam:FPLX:FIXFAM", "relations": ["INHIBITS"]}]},
            {"id": "CH", "subject": "uniprot:PFIX03", "object": "chebi:16356", "relations": ["CATALYZES_CONVERSION"]}]}
        af, inh = S("S-af", "uniprot:PFIX01@T34:p", "ACTIVE_FORM", "uniprot:PFIX01", "+1"), S("S-in", "uniprot:PFIX01", "INHIBITS", "uniprot:PFIX04")
        st = lambda xs: {r["id"]: r for r in vb.evaluate_v2(xs, ents, link)}  # noqa: E731
        r = st([af, inh])
        check(r["C1"]["status"] == "FOUND" and r["C1"]["match_level"] == "COMPOSITION", "both composition parts (a family member counts): FOUND")
        check(st([af])["C1"]["status"] == "PARTIAL", "one part only: PARTIAL")
        check(st([S("S-af-", "uniprot:PFIX01@T34:p", "ACTIVE_FORM", "uniprot:PFIX01", "-1"), inh])["C1"]["status"] == "PARTIAL", "an ACTIVE_FORM of the other sign does not meet the +1 part")
        check(st([S("S-one", "uniprot:PFIX01@T34:p", "INHIBITS", "fam:FPLX:FIXFAM")])["C1"]["match_level"] == "SINGLE_STATEMENT", "the also_found_if single statement: FOUND")
        check(st([S("S-g", "uniprot:PFIX03", "CATALYZES_CONVERSION", "chebi:17345")])["CH"]["status"] == "MISSING"
              and st([S("S-c", "uniprot:PFIX03", "CATALYZES_CONVERSION", "chebi:16356")])["CH"]["status"] == "FOUND", "a chebi endpoint matches only itself")
        check(st([S("S-v4", "uniprot:PFIX03", "CATALYZES_CONVERSION", "chebi:16356", ver="V4")])["CH"]["status"] == "MISSING", "an untraversable (V4) statement does not count")
    finally:
        vb.VOCAB = saved


# ---------------------------------------------------------------- 11. TEXT slot and STATEMENT
def test_text_slot():
    t, k, i = iv.signor_text("FIXTURE: GENEA acts | FIXTURE: GENEA phosphorylates GENEB", ["GENEA"], ["GENEB"], None, "FIXTURE title", "FIXTURE abstract")
    check(k == "SENTENCE" and i == 1 and t.startswith("FIXTURE: GENEA acts | "), "a part naming both: every part, joined with ' | '")
    t, k, i = iv.signor_text("FIXTURE: a screen of many kinases", ["GENEA"], ["GENEB"], None, "FIXTURE title", "FIXTURE abstract")
    check(k == "ABSTRACT_FALLBACK" and t == "FIXTURE title FIXTURE abstract" and i is None, "no part names both: title and abstract")
    ents = {"uniprot:PFIX01": {"kind": "PROTEIN", "label": "GENEA"}}
    check(iv.statement_text("uniprot:PFIX01@T34:p", "ACTIVE_FORM", "uniprot:PFIX01", None, ents, "+1")
          == "GENEA phosphorylated at T34 (threonine, human numbering) —ACTIVE_FORM (+1)→ GENEA", "ACTIVE_FORM line with the residue type and human numbering")
    check(iv.statement_text("uniprot:PFIX09", "PHOSPHORYLATES", "uniprot:PFIX01", "S97", ents).endswith("; site S97 (serine, human numbering)"), "a site keeps P13's suffix, with its residue type")


# ---------------------------------------------------------------- 12. ChEMBL check
def test_chembl_check():
    class Lk:
        @staticmethod
        def document(d):
            return {"DOC1": {"year": 2000, "pubmed_id": "222"}}.get(d)

    class Res:
        entities = {"uniprot:PFIXT": {"kind": "PROTEIN", "label": "GENET"}}
        lk = Lk()

        @staticmethod
        def chembl_target(tid):
            return {"id": "uniprot:PFIXT"}, "HUMAN"

        @staticmethod
        def drug_or_chebi(mid, *a):
            return {"id": "chembl:" + mid}
    saved = (r1_chembl.mechanisms, r1_chembl.affinity_lines)
    try:
        r1_chembl.mechanisms = lambda d: [{"mec_id": 1, "target_chembl_id": "CHEMBLT1", "action_type": "ANTAGONIST",
                                           "mechanism_refs": [{"ref_type": "PubMed", "ref_id": "111"}]}]
        r1_chembl.affinity_lines = lambda drugs: [{"chembl": "CHEMBLFIXD", "target_chembl_id": "CHEMBLT1", "document_chembl_ids": ["DOC1"]}]

        def S(sid, rel, pm, dbr):
            return {"stmt_id": sid, "relation": rel, "subject": {"id": "chembl:CHEMBLFIXD"}, "object": {"id": "uniprot:PFIXT"},
                    "evidence": {"pmid": pm, "db_record": dbr}, "extraction": {"tool": "chembl_rest"}}
        stmts = [S("S-m1", "ANTAGONIZES", "111", "chembl_mechanism:1"), S("S-m2", "AGONIZES", "111", "chembl_mechanism:1"),
                 S("S-b1", "BINDS", "222", "chembl_document:DOC1"), S("S-b2", "BINDS", "999", "chembl_document:DOC1"),
                 S("S-x", "ANTAGONIZES", "111", "chembl_mechanism:404")]
        seeds = {"rows": [{"source": "A_SEED_DRUG", "id": "chembl:CHEMBLFIXD"}]}
        c, bad = chembl_check.check_statements(stmts, Res(), seeds, load_registry("mappings-v1.json"))
        check(c["MECHANISM|CONFIRMED"] == 1 and c["AFFINITY|CONFIRMED"] == 1, "matching statements are confirmed")
        got = sorted((b["stmt_id"], b["check"]) for b in bad)
        check(got == [("S-b2", "reference"), ("S-m2", "relation"), ("S-x", "source")], "planted mismatches are reported by id and check")
    finally:
        r1_chembl.mechanisms, r1_chembl.affinity_lines = saved


def test_validator_and_panel():
    check(validate_v3.selftest() == 0, "validate_v3 fixtures (v2 set under v3, and the v3 set)")
    env = dict(os.environ, MM_RUN="P2B")
    r = subprocess.run(["node", os.path.join(HERE, "panel", "selftest-p2b.mjs")], capture_output=True, text=True, env=env, encoding="utf-8")
    check(r.returncode == 0 and "selftest PASS" in r.stdout, "panel statement-check-v2 self-test: " + (r.stdout.strip().splitlines() or ["(no output)"])[-1])


def main():
    test_net_p2b()
    test_indra_stops()
    test_chebi()
    test_uniprot_ca()
    test_active_form_and_conversion()
    test_admission()
    test_fulltext()
    test_apply_p7()
    test_calibration_frame()
    test_vb_v2()
    test_text_slot()
    test_chembl_check()
    test_validator_and_panel()
    print(f"{N[0] - len(FAILS)} checks passed, {len(FAILS)} failed")
    print("selftest PASS" if not FAILS else f"selftest FAIL ({len(FAILS)})")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
