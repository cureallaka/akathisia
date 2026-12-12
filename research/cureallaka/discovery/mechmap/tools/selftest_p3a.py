"""Offline self-test for the P3a tools (HANDOFF-2026-10-06b T1 s2) on the SYNTHETIC fixtures in tests/p3a/.

    py -B discovery/mechmap/tools/selftest_p3a.py      # -> "selftest PASS"

Covers: net_p3a (read order p3a -> p2d -> p2c -> p2b -> p2, earlier cap markers read as misses, writes only to http-p3a,
the per-run and UTC-day caps, the host list, net_p2d.install keeping P3A); the mature-chain equivalents (the Signal
feature parse, the position, the rendering, the SITE corruption avoiding mature positions) and the position rule; the
calibration v5 frame (SIGNOR-derived ACTIVE_FORM retired, fresh papers, the position rule in the walk, the mature-chain
STATEMENT, the draw); gate-v2's open and closed branches and routes-v4; the selection order and de-duplication and the
routing outcomes; extraction parsing (statement shape, the quote rule, P6's reversal table, sites, regimens); every
resolution path (seed names and the seed receptor form, UniProt names under the guard, families, compounds, regions
and cell populations with abbreviations, plurals and longest match, readouts, UNRESOLVED, AMBIGUOUS); the records
(variables, readout signs, UNMAPPED_READOUT, STATE_WITHOUT_REGIMEN, NO_SITE, VARIABLE_WITHOUT_PLACE, validation
codes, PROPOSAL, the projection); the R3 rendering, the judging order and gate.jsonl; the diagnostic's corruptions and
draw; the readout-review items; the P3a panel and extractor self-test (node). The network is never used: requests are
served from temporary caches or fakes, and the real caches are not touched.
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
sys.path.insert(0, os.path.join(MM, "tests", "p3a"))
import net  # noqa: E402

net.set_offline(True)
import fixtures_p3a as F  # noqa: E402
import items_v3 as iv3  # noqa: E402
import items_v4 as iv4  # noqa: E402
import items_v5 as iv5  # noqa: E402
import names as nm  # noqa: E402
import net_p2b  # noqa: E402
import net_p2c  # noqa: E402
import net_p2d  # noqa: E402
import net_p3a  # noqa: E402
import p3a_report  # noqa: E402
import r3_diag as rd  # noqa: E402
import r3_gate as rg  # noqa: E402
import r3_resolve as rr  # noqa: E402
import r3_select as sel  # noqa: E402
import r3_store as rs  # noqa: E402
import readout_review as rv  # noqa: E402
import sites_v5 as s5  # noqa: E402
import validate_v3  # noqa: E402
from mmlib import load_registry  # noqa: E402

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


# ---------------------------------------------------------------- 1. net_p3a
@contextlib.contextmanager
def temp_net():
    tmp = tempfile.mkdtemp(prefix="mm-selftest-p3a-")
    saved = (net.WORK, net.CACHE, net.COUNTS, net.LOCK, net.OFFLINE, net_p2b.CACHE_P2B, net_p2c.CACHE_P2C,
             net_p2d.CACHE_P2D, net_p3a.CACHE_P3A, net_p3a.COUNTS_P3A, net_p3a.LOCK_P3A, net_p3a.ROOTS_READ)
    try:
        net.WORK, net.CACHE = tmp, os.path.join(tmp, "cache-p2")
        net.COUNTS, net.LOCK = os.path.join(tmp, "counts-p2.json"), os.path.join(tmp, "counts-p2.json.lock")
        net_p2b.CACHE_P2B = os.path.join(tmp, "cache-p2b")
        net_p2c.CACHE_P2C = os.path.join(tmp, "cache-p2c")
        net_p2d.CACHE_P2D = os.path.join(tmp, "cache-p2d")
        net_p3a.CACHE_P3A = os.path.join(tmp, "cache-p3a")
        net_p3a.COUNTS_P3A, net_p3a.LOCK_P3A = os.path.join(tmp, "counts-p3a.json"), os.path.join(tmp, "counts-p3a.json.lock")
        net_p3a.ROOTS_READ = (net_p3a.CACHE_P3A, net_p2d.CACHE_P2D, net_p2c.CACHE_P2C, net_p2b.CACHE_P2B, net.CACHE)
        net_p3a.install()
        net.OFFLINE = True
        yield tmp
    finally:
        (net.WORK, net.CACHE, net.COUNTS, net.LOCK, net.OFFLINE, net_p2b.CACHE_P2B, net_p2c.CACHE_P2C,
         net_p2d.CACHE_P2D, net_p3a.CACHE_P3A, net_p3a.COUNTS_P3A, net_p3a.LOCK_P3A, net_p3a.ROOTS_READ) = saved
        net_p3a.uninstall()
        shutil.rmtree(tmp, ignore_errors=True)


def put(root, url, body, status=200, method="GET", req_body="", **extra):
    p = net_p3a._root_path(root, method, url, req_body)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    rec = {"method": method, "url": url, "request_body": req_body, "status": status, "body": body, "charset": "utf-8"}
    rec.update(extra)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(rec, f)
    return p


@contextlib.contextmanager
def fake_urlopen(status=200, body=b"{}"):
    saved = net_p3a.urllib.request.urlopen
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
    net_p3a.urllib.request.urlopen = fake
    try:
        yield seen
    finally:
        net_p3a.urllib.request.urlopen = saved


def test_net_p3a():
    with temp_net():
        a = "https://rest.uniprot.org/uniprotkb/FIXA.json?fields=ft_signal"
        put(net_p2d.CACHE_P2D, a, "from-p2d")
        check(net.get(a)["body"] == "from-p2d", "an earlier root (P2d) is read")
        put(net_p3a.CACHE_P3A, a, "from-p3a")
        check(net.get(a)["body"] == "from-p3a", "the P3a root is read first")
        b = "https://rest.uniprot.org/uniprotkb/FIXB.json?fields=ft_signal"
        put(net_p2d.CACHE_P2D, b, "", status=0, cap_reached=True, final_failure=True)
        check(isinstance(raises(lambda: net.get(b), net.CacheMiss), net.CacheMiss), "an earlier cap marker reads as a miss (offline)")
        net.OFFLINE = False
        with fake_urlopen(200, b'{"ok": 1}') as seen:
            r = net.get(b)
        check(r["status"] == 200 and len(seen) == 1 and os.path.exists(net_p3a.cache_path("GET", b)),
              "a live request is written to http-p3a")
        check(net_p3a.counts().get("rest.uniprot.org") == 1, "live requests are counted per host")
        with open(net_p3a.COUNTS_P3A, "w", encoding="utf-8") as f:
            json.dump({"requests": {"rest.uniprot.org": 1200}, "last": {}}, f)
        c = "https://rest.uniprot.org/uniprotkb/FIXC.json?fields=ft_signal"
        check(isinstance(raises(lambda: net.get(c), net.CapReached), net.CapReached), "the UniProt cap of 1,200 stops")
        check(json.load(open(net_p3a.cache_path("GET", c), encoding="utf-8")).get("cap_reached"), "a cap marker is cached")
        day = net_p3a.utc_day()
        with open(net_p3a.COUNTS_P3A, "w", encoding="utf-8") as f:
            json.dump({"requests": {}, "last": {}, "by_day": {"www.ebi.ac.uk": {day: 500}}}, f)
        d = "https://www.ebi.ac.uk/ols4/api/ontologies/cl/terms?obo_id=CL:9000001"
        check(isinstance(raises(lambda: net.get(d), net_p3a.DayStop), net_p3a.DayStop), "the OLS4 day cap of 500 stops")
        check(not os.path.exists(net_p3a.cache_path("GET", d)), "a day stop caches nothing")
        e = "https://signor.uniroma2.it/x"
        check(isinstance(raises(lambda: net.get(e), ValueError), ValueError), "a host outside §1.3 is refused")
        net_p2d.install()
        check(net.request is net_p3a.request, "net_p2d.install() keeps the P3A profile")
        net_p2c.install()
        check(net.request is net_p3a.request, "net_p2c.install() keeps the P3A profile")
        check(net_p3a.HOSTS["eutils.ncbi.nlm.nih.gov"] == (2.5, 400) and net_p3a.HOSTS["rest.uniprot.org"] == (1.0, 1200)
              and net_p3a.DAY_CAPS == {"www.ebi.ac.uk": 500}, "spacing and caps as §1.3")


# ---------------------------------------------------------------- 2. mature chain and the position rule
class FixtureSites(s5.SitesV5):
    """SitesV5 on the fixture sequence: human canonical P0FIX2 = F.SEQ, no isoform, no orthologue; Signal from F.SIG_*."""

    def __init__(self, signal_body):
        super().__init__()
        self.signal_body = signal_body

    def human_seqs(self, acc):
        return [("P0FIX2", F.SEQ)]

    def species_seqs(self, symbol, taxon):
        return []

    def signal_length(self, acc):
        if acc not in self.signals:
            self.signals[acc] = s5.parse_signal(self.signal_body)
        return self.signals[acc]


def test_sites_v5():
    check(s5.parse_signal(F.SIG_ONE) == 24, "one exact Signal feature 1-24 -> 24")
    check(s5.parse_signal(F.SIG_TWO) is None and s5.parse_signal(F.SIG_FUZZY) is None and s5.parse_signal(F.SIG_NONE) is None
          and s5.parse_signal("not json") is None, "two features, a fuzzy end, none or no JSON -> no signal")
    check(s5.mature_position("Y1016", 24) == 992 and s5.mature_position("S9", 24) is None and s5.mature_position("S9", None) is None,
          "mature position = position - signal length, only past the signal")
    sx = FixtureSites(F.SIG_ONE)
    eq = sx.equivalents("P0FIX2", "Y30", "FIXB")
    pos = [(p["position"], p.get("numbering")) for p in eq["positions"]]
    check(eq["state"] == "VERIFIED" and (30, None) in pos and (6, s5.MATURE) in pos, "equivalents gain the mature-chain position")
    check(s5.render("Y30", eq) == "Y30 (also Y6 in mature chain P0FIX2)", "the rendering labels the mature chain: " + s5.render("Y30", eq))
    check(s5.position_named("Y30", eq, "Tyr-6 was phosphorylated") and s5.position_named("Y30", eq, "pY30 rose")
          and s5.position_named("Y30", eq, "tyrosine 30") and not s5.position_named("Y30", eq, "Tyr40 and Y54 rose")
          and not s5.position_named("Y30", eq, "phospho-tyrosine levels"), "the position rule: own or listed position, residue type")
    check(s5.position_named("S9", None, "Ser-9") and not s5.position_named("S9", None, "Thr9"), "the position rule without equivalents")
    got = sx.corrupt_site(eq, "FIXB", "Tyr30 was phosphorylated", 5, "S-X")
    check(got is not None and got[0] == "Y40", "the SITE corruption avoids the mature chain: Y54 (mature 30) is excluded, Y40 chosen")
    sx0 = FixtureSites(F.SIG_NONE)
    eq0 = sx0.equivalents("P0FIX2", "Y30", "FIXB")
    check(all(p.get("numbering") is None for p in eq0["positions"]) and s5.render("Y30", eq0) == "Y30",
          "no Signal feature -> no mature-chain position")


# ---------------------------------------------------------------- 3. calibration v5
def names_obj():
    x = nm.Names(F.ENTS, guard_file=None, uniprot_file=None)
    x.uni = {k: (list(v[0]), list(v[1])) for k, v in F.UNI.items()}
    x.owners = {k: list(v) for k, v in F.OWNERS.items()}
    return x


class FakeSitesCal:
    """Every site VERIFIED with its own and a mouse position, plus the mature chain from F.SIGNAL."""

    def __init__(self):
        self.failed, self.signal_failed = set(), set()

    def equivalents(self, acc, site, symbol, signor_sequence=None):
        n = int(site[1:])
        pos = [{"sequence": acc, "species": "HUMAN", "residue": site[0], "position": n, "mismatches": 0},
               {"sequence": "Q0FIXM", "species": "MOUSE", "residue": site[0], "position": n + 2, "mismatches": 0}]
        m = s5.mature_position(site, F.SIGNAL.get(acc))
        if m:
            pos.append({"sequence": acc, "species": "HUMAN", "residue": site[0], "position": m, "mismatches": 0, "numbering": s5.MATURE})
        return {"protein": acc, "site": site, "peptide_source": "CANONICAL", "positions": pos, "state": "VERIFIED", "reason": None}

    def corrupt_site(self, eq, symbol, text, seed, stmt_id):
        new = eq["site"][0] + str(int(eq["site"][1:]) + 50)
        return new, self.equivalents(eq["protein"], new, symbol)


def test_calibration_v5():
    va = load_registry("va-v5.json")
    va = dict(va, calibration=dict(va["calibration"], seed=11, pos=3, neg_per_type=1, types=["DIR", "SIGN", "SITE"],
                                   minimum_distinct_pmids=6), panel_shuffle_seed=12)
    rows_by = {r["SIGNOR_ID"]: r for r in F.ROWS}
    recs = {r["stmt_id"]: r for r in F.RECS}
    book = iv5.SiteBookV5(F.ENTS, rows_by, sites=FakeSitesCal())
    titles = {r["PMID"]: "FIXTURE title" for r in F.ROWS}
    out, items, doc, eqr = iv5.build_calibration(F.ROWS, recs, F.idx(), F.ENTS, titles, F.JUDGED, names_obj(), va=va, book=book)
    st = doc["steps"]
    want = {"rows": 10, "1_pmid_at_most_3_rows": 10, "2_statement_admitted_not_signor_active_form": 10,
            "2x_signor_active_form_excluded": 1, "3_fresh_pmid": 9, "4_V3": 9, "5_prefilter_hedge_free_parts_verb": 9,
            "6_kind1": 9, "7_kind1_text_verb_no_hedge": 9, "8_site_residue_type_named": 9, "8_with_site": 3,
            "diagnostic_own_position_named": 1, "frame_distinct_pmids": 9}
    check(all(st.get(k) == v for k, v in want.items()), "calibration v5 frame steps: " + json.dumps({k: st.get(k) for k in want}))
    ids = {o["stmt_id"] for o in out}
    check("S-G6A" not in ids and not any(o["source_claim"] for o in out), "a SIGNOR-derived ACTIVE_FORM is never drawn or shown")
    check("S-G5" not in ids, "a site named only at an unlisted position is never drawn")
    check(("S-G5" in doc["walk_excluded_stmt_ids"]) == (st["walk_excluded_position_not_named"] == 1)
          and st["walk_excluded"] == st["walk_excluded_position_not_named"] + st["walk_excluded_site_unverified"],
          "the walk counts its position-rule exclusions")
    check("S-G7" not in ids, "a judged PMID is never drawn")
    pos = [o for o in out if o["label"] == "POS"]
    neg = [o for o in out if o["label"] == "NEG"]
    check(len(pos) == 3 and len({o["pmid"] for o in out}) == len(out) and not ({o["pmid"] for o in neg} & {o["pmid"] for o in pos}),
          "three POS; every item a distinct PMID; no NEG shares a POS PMID")
    check(st["state"] == ("AS_REGISTERED" if len(neg) == 3 and len(out) >= 6 else "UNDERPOWERED"), "frame state")
    by = {i["item_id"]: i for i in items}
    check(all(i["task"] == "statement-check-v5" for i in items), "items carry task statement-check-v5")
    for o in out:
        if o["stmt_id"] in ("S-G4", "S-G6"):
            check(o["site_position_named"] is True, "a drawn site statement names a listed position: " + o["item_id"])
        if o["stmt_id"] == "S-G4" and o["type"] != "SITE":
            check("Y992 in mature chain P0FIX2" in by[o["item_id"]]["slots"]["STATEMENT"], "the STATEMENT lists the mature-chain position")
    r = recs["S-G4"]
    en = iv4.Ends(recs, F.idx(), F.ENTS, rows_by).of(r)
    stmt = iv5.statement_v5(r, en, {}, F.ENTS, iv3.site_map(r, book), {})
    check(stmt.endswith("; site Y1016 (also Y1018 in mouse Q0FIXM, Y992 in mature chain P0FIX2)"), "statement_v5 renders the mature chain: " + stmt)
    check(isinstance(raises(lambda: iv5.statement_v5(r, dict(en, claim=True), {}, F.ENTS, {}, {}), ValueError), ValueError),
          "a source claim reaching v5 is an error")
    sites_drawn = {o["item_id"] for o in out if iv3.site_of(recs[o["stmt_id"]])}
    check({x["item_id"] for x in eqr if x["role"] == "STATEMENT"} == sites_drawn, "one equivalents row per drawn site statement")
    check(all(x["role"] != "CORRUPTED_SITE" or by[x["item_id"]]["type"] == "SITE" for x in eqr), "corrupted-site rows belong to SITE items")
    check(book.eligible(recs["S-G4"], "FIXA phosphorylates FIXB at Tyr-992.") and not book.eligible(recs["S-G5"], "FIXA phosphorylates FIXC at Ser40."),
          "SiteBookV5.eligible: a mature-chain position passes, an unlisted one fails")
    judged = iv5.judged_pmids(files=["runs/P2D/calibration-sc-v4.jsonl"])
    check(len(judged) > 0 and len(iv5.judged_files()) == 8, "fresh papers: the eight registered files")


# ---------------------------------------------------------------- 4. the gate (gate-v2)
def cal(tf1=0.5, tf2=0.9, per=0.6667, n=6, complete=True, state="AS_REGISTERED"):
    return {"TF1": tf1, "TF2": tf2, "complete": complete, "frame_state": state,
            "catch_per_type": {t: {"n": n, "fraction": per} for t in ("DIR", "ENT", "SIGN", "SITE")}}


def test_gate():
    g = load_registry("gate-v2.json")
    check(p3a_report.gate_state(cal(), g)[0] == "OPEN", "gate-v2 opens at the bars exactly")
    for what, c in (("TF1 below 0.50", cal(tf1=0.4999)), ("TF2 below 0.90", cal(tf2=0.8999)), ("a type below 2/3", cal(per=0.5)),
                    ("an empty type", cal(n=0)), ("incomplete", cal(complete=False)), ("underpowered", cal(state="UNDERPOWERED")),
                    ("no TF1", cal(tf1=None))):
        check(p3a_report.gate_state(c, g)[0] == "CLOSED", "gate-v2 stays CLOSED: " + what)
    gd = {"state": "OPEN", "checks": {"x": True}, "calibration_v5": dict(cal(), catch_per_type={"DIR": {"fraction": 1.0}}),
          "inputs_sha256": {"a": "b"}}
    rd4 = p3a_report.routes_doc(gd)
    v3 = load_registry("routes-v3.json")
    check(rd4["routes"] == v3["routes"] and rd4["gate"]["state"] == "OPEN" and rd4["gate"]["basis_file"] == "runs/P3A/gate.json"
          and rd4["supersedes"] == "routes-v3.json", "routes-v4 = routes-v3's routes plus the gate and its basis")


# ---------------------------------------------------------------- 5. selection
def test_selection():
    caps = {"QA_circuit": 3, "QB_adaptation": 2, "QC_a2a": 2}
    got = sel.take({"QA_circuit": ["1", "2", "3", "4"], "QB_adaptation": ["3", "5", "6"], "QC_a2a": ["5", "7"]}, caps)
    check(got["QA_circuit"] == (["1", "2", "3"], []) and got["QB_adaptation"] == (["5"], ["3"]) and got["QC_a2a"] == (["7"], ["5"]),
          "each list cut to its cap first, then duplicates dropped, the first query winning")
    check(sel.parse_esearch(F.ESEARCH) == (["910101", "910102", "910103"], 1234) and sel.parse_esearch("x") is None,
          "esearch JSON parsed in relevance order")
    recs = {"1": {"title": "Fix study", "abstract": "Abstract.", "mesh": []},
            "2": {"title": "Akathisia after fixadol", "abstract": "Abstract.", "mesh": []},
            "3": {"title": "Fix study", "abstract": "", "mesh": []},
            "7": {"title": "Fix study", "abstract": "Abstract.", "mesh": ["Akathisia, Drug-Induced"]}}
    rt = sel.route(["1", "2", "3", "5", "7"], recs)
    check(rt == {"1": "B", "2": "C", "3": "NO_ABSTRACT", "5": "NO_RECORD", "7": "C"}, "routing: B, C (title or MeSH), NO_ABSTRACT, NO_RECORD")
    sl = {"selection": {"queries": {q: {"cap": caps[q], "term": "fix " + q} for q in caps}}}
    lists = {"QA_circuit": ["1", "2", "3", "4"], "QB_adaptation": ["3", "5", "6"], "QC_a2a": ["5", "7"]}

    def get(url):
        for q in caps:
            if "fix+" + q in url or "fix%20" + q in url:
                return {"status": 200, "body": json.dumps({"esearchresult": {"count": "9", "idlist": lists[q]}}), "fetched": "2026-10-06"}
        return {"status": 404, "body": ""}
    doc, items = sel.build(sl, get, lambda pm, st: {p: recs[p] for p in pm if p in recs})
    check(doc["selected_for_extraction"] == ["1"] and doc["total_kept"] == 5 and [i["pmid"] for i in items] == ["1"]
          and doc["routing_counts"] == {"B": 1, "C": 2, "NO_RECORD": 1, "NO_ABSTRACT": 1},
          "selection record: kept, routed, only B papers are read: " + json.dumps(doc["routing_counts"]))
    check(sel.interleave([["a1", "a2", "a3"], ["b1"], ["c1", "c2"]]) == ["a1", "b1", "c1", "a2", "c2", "a3"] and sel.interleave([]) == [],
          "the extraction order: round-robin over the queries, each in relevance order")
    check("esearch.fcgi?" in sel.esearch_url("x", 5) and "sort=relevance" in sel.esearch_url("x", 5) and "retmax=5" in sel.esearch_url("x", 5),
          "esearch sorted by relevance, retmax = cap")


# ---------------------------------------------------------------- 6. extraction parsing
def test_extraction():
    good = F.stmt(F.ent("fixadol", "DRUG"), "INCREASES_AMOUNT", F.ent("fixamine", "SMALL_MOLECULE", "fixal striatum", "release"),
                  "Fixadol increased fixamine release in the fixal striatum.", "ACUTE", F.REG_ACUTE)
    check(rs.well_formed(good), "a statement of the prompt's shape is well formed")
    for what, bad in (("not an object", "x"), ("no name", dict(good, subject={"kind": "DRUG"})),
                      ("unknown kind", dict(good, subject=dict(good["subject"], kind="GENE"))),
                      ("unknown relation", dict(good, relation="CAUSES")), ("unknown state", dict(good, state="CHRONIC")),
                      ("unknown polarity", dict(good, polarity="YES")), ("unknown claim type", dict(good, claim_type="BACKGROUND")),
                      ("no quote", dict(good, quote=None))):
        check(not rs.well_formed(bad), "EXTRACTION_MALFORMED: " + what)
    check(rs.quote_ok(good["quote"], F.TITLE, F.ABSTRACT) and rs.quote_ok("Fixadol and the fixal striatum", F.TITLE, F.ABSTRACT),
          "the quote rule passes against the abstract or the title")
    check(not rs.quote_ok("Fixadol decreased fixamine release.", F.TITLE, F.ABSTRACT) and not rs.quote_ok("", F.TITLE, F.ABSTRACT),
          "EXTRACTION_QUOTE_INVALID: a quote not in the text, or empty")
    for text, want in (("irreversible after 6 months", "IRREVERSIBLE_REPORTED"), ("permanent", "IRREVERSIBLE_REPORTED"),
                       ("did not recover by 1 year", "IRREVERSIBLE_REPORTED"), ("persisted for 3 months", "MONTHS_PLUS"),
                       ("2 years", "MONTHS_PLUS"), ("recovered within 2 weeks", "WEEKS"), ("4 days", "DAYS"),
                       ("24 hours", "HOURS"), ("returned to baseline", "UNKNOWN"), ("", "UNKNOWN"), (None, "UNKNOWN")):
        check(rs.reversal_class(text) == want, f"reversal table: {text!r} -> {want}")
    for text, want in (("Thr34", "T34"), ("Thr-34", "T34"), ("pThr34", "T34"), ("T34", "T34"), ("pT34", "T34"),
                       ("threonine 34", "T34"), ("Ser(P)-133", "S133"), ("Tyr 1016", "Y1016"), ("Ser845 and Ser831", None),
                       ("unknown", None), ("", None)):
        check(rs.parse_site(text) == want, f"site {text!r} -> {want}")
    check(rs.regimen_of({"drug": "fixadol", "dose": "", "duration": None}) == {"drug": "fixadol", "dose": None, "duration": None, "route": None}
          and rs.regimen_of({"drug": "", "dose": " "}) is None and rs.regimen_of(None) is None, "regimen as written; empty -> none")
    check(rs.regimen_text(F.REG_ACUTE and rs.regimen_of(F.REG_ACUTE)) == "fixadol, 1 mg/kg, i.p.", "regimen text in field order")


# ---------------------------------------------------------------- 7. resolution
def pools():
    return rr.Pools(F.SEEDS, F.PROTEIN_NAMES, F.FAMILIES, F.COMPOUNDS, F.REGIONS, F.CELLS, F.READOUTS, F.guard)


def test_resolution():
    p = pools()
    R = lambda n, k: p.resolve(n, k)  # noqa: E731
    o = R("FixAlpha", "PROTEIN")
    check(o.state == "RESOLVED" and o.id == "uniprot:P0FIX1", "a UniProt name -> its protein")
    check(R("fixalpha", "PROTEIN_FAMILY_OR_COMPLEX").id == "uniprot:P0FIX1", "case-insensitive; either protein kind")
    check(R("FIXAs", "PROTEIN").id == "uniprot:P0FIX1", "a plural resolves through its singular")
    o = R("FA1 receptors", "PROTEIN")
    check(o.id == "uniprot:P0FIX1" and o.via == "SEED_RECEPTOR_FORM", "the seed receptor form: 'FA1 receptors' -> seed FA1")
    check(R("FA1R", "PROTEIN").id == "uniprot:P0FIX1" and R("dopamine FA1 receptor", "PROTEIN").id == "uniprot:P0FIX1",
          "the seed receptor form: '<name>R' and a leading transmitter")
    check(R("FA1", "PROTEIN").id == "uniprot:P0FIX1", "a curated seed name shorter than 3 characters is not guarded")
    check(R("FIXZ9", "PROTEIN").state == "UNRESOLVED", "UNRESOLVED: a UniProt name the guard drops")
    o = R("fixtin", "PROTEIN")
    check(o.state == "AMBIGUOUS" and o.cands == ("uniprot:P0FIX7", "uniprot:P0FIX8"), "AMBIGUOUS: one name, two seeds")
    check(R("Fix_family", "PROTEIN_FAMILY_OR_COMPLEX").id == "fam:FPLX:FIXFAM", "a family name -> the family")
    check(R("fixer kinase C", "PROTEIN").id == "uniprot:P0FIX3" and R("fixer-kinase C", "PROTEIN").id == "uniprot:P0FIX3",
          "a protein name; hyphens read as spaces")
    check(R("Fixadol", "SMALL_MOLECULE").id == "chembl:CHEMBL0FIX" and R("fixamine", "DRUG").id == "chebi:99999",
          "compounds: drugs and small molecules in one pool")
    check(R("fixamol", "DRUG").state == "UNRESOLVED", "UNRESOLVED: a compound in no list")
    check(R("fixal striatum", "REGION").id == "UBERON:9000001", "longest match: 'fixal striatum' is not also the striatum")
    check(R("FS", "REGION").id == "UBERON:9000001" and R("FXe", "REGION").id == "UBERON:9000003", "region abbreviations")
    check(R("internal fixum", "REGION").id == "UBERON:9000004", "a longer name wins over a name inside it")
    check(R("the fixum and the internal fixum", "REGION").state == "AMBIGUOUS", "AMBIGUOUS: two places in one mention")
    check(R("D2-FNs", "CELL_POPULATION").id == "CL:9000001" and R("iFN", "CELL_POPULATION").id == "CL:9000001"
          and R("D2 FNs", "CELL_POPULATION").id == "CL:9000001" and R("iFNs", "CELL_POPULATION").id == "CL:9000001",
          "cell populations: abbreviations, hyphens and plurals (short ones too)")
    check(R("fixal striatum", "CELL_POPULATION").state == "UNRESOLVED", "a region name is not a cell population")
    check(R("FS neurons", "CELL_POPULATION").state == "UNRESOLVED", "UNRESOLVED: a cell mention naming no registered cell population")
    check(p.place("the FS").id == "UBERON:9000001" and p.place("iFNs").id == "CL:9000001", "places: regions and cell populations")
    check(p.place("").state == "UNRESOLVED" and p.place("nowhere").state == "UNRESOLVED", "UNRESOLVED place")
    check(p.readout("Fixomotion").id == "construct:fix-hyperactivity", "a cleared readout phrase -> its construct")
    check(p.readout("fix stereotypy").state == "UNRESOLVED" and len(p.readout("fix stereotypy").cands) == 2,
          "a phrase in two constructs is unmapped")
    check(p.readout("fix grooming").state == "UNRESOLVED", "a phrase in no list is unmapped")
    check(rr.seed_names(F.SEEDS[0]) == ["FA1", "FIXA"] and rr.seed_names({"name": "X: Y states", "source": "SPEC_6_2"}) == ["X"]
          and rr.seed_names({"name": "Q: DARP states", "source": "SPEC_6_2", "symbol": "PPP"}) == ["Q", "PPP"],
          "seed names: the hand-list label (parenthesis and ' states' removed) and the symbol")
    check("FIXZ9" in p.guard_names([("FIXZ9", "PROTEIN"), ("fixamine", "DRUG")]), "the guard questions are batched from the mentions")


# ---------------------------------------------------------------- 8. records
P10 = load_registry("mappings-v2.json")["p10"]


def build_one(s, pmid="910201"):
    b = rs.Builder(pools(), P10, None)
    try:
        return b.record(s, pmid, "2001-02-03", [], F.PCLASS), None
    except rs.Q as q:
        return None, q.reason


def test_records():
    s1 = F.stmt(F.ent("fixadol", "DRUG"), "INCREASES_AMOUNT", F.ent("fixamine", "SMALL_MOLECULE", "fixal striatum", "release"),
                "Fixadol increased fixamine release in the fixal striatum.", "ACUTE", F.REG_ACUTE)
    r, why = build_one(s1)
    check(r is not None and r["object"]["id"] == "var:chebi:99999|UBERON:9000001|release" and r["subject"]["id"] == "chembl:CHEMBL0FIX"
          and r["context"]["region"] == "UBERON:9000001" and r["sign"] == "+1", "a variable: var:<entity>|<place>|<measure>; region in context")
    check(r is not None and not validate_v3.check(r) and r["stmt_id"].startswith("S-") and r["extraction"] == {
        "route": "R3", "tool": "r3_extract", "tool_version": "r3-extract-v1", "run_id": "P3A"} and r["evidence"]["verification"] == "V1"
        and r["evidence"]["locus"] == "ABSTRACT" and r["side"] == "B" and r["timescale"] == {"onset": "UNKNOWN", "reversal": "UNKNOWN"}
        and r["system_state"]["regimen"]["dose"] == "1 mg/kg" and r["labels"]["tier"] == "T1", "the record follows SPEC §4.2 and validates: " + str(why))
    p = rs.projection(r)
    check("quote" not in p["evidence"] and len(p["evidence"]["quote_sha256"]) == 64 and p["system_state"]["regimen"]["stated"] == ["drug", "dose", "route"]
          and len(p["system_state"]["regimen"]["text_sha256"]) == 64 and not validate_v3.check(p, projection=True),
          "the projection carries hashes, no quote and no regimen text, and validates")
    s2 = F.stmt(F.ent("iFN", "CELL_POPULATION", measure="firing_rate"), "INCREASES_AMOUNT", F.ent("fixomotion", "BEHAVIOUR_MEASURE"),
                "Fixadol increased fixomotion.")
    r2, _ = build_one(s2)
    check(r2 is not None and r2["relation"] == "CONTRIBUTES_TO" and r2["sign"] == "+1" and r2["object"]["id"] == "construct:fix-hyperactivity"
          and r2["subject"]["id"] == "var:CL:9000001|CL:9000001|firing_rate" and r2["context"]["cell_population"] == "CL:9000001",
          "INCREASES_AMOUNT of a cleared readout -> CONTRIBUTES_TO (+1); a cell population is its own place")
    r3, _ = build_one(dict(s2, relation="DECREASES_AMOUNT"))
    check(r3 is not None and r3["relation"] == "INHIBITS" and r3["sign"] == "-1" and r3["object"]["id"] == "construct:fix-hyperactivity",
          "DECREASES_AMOUNT of a cleared readout -> INHIBITS (-1)")
    for what, s, want in (
            ("readout in two constructs", dict(s2, object=F.ent("fix stereotypy", "BEHAVIOUR_MEASURE")), "UNMAPPED_READOUT"),
            ("readout with another relation", dict(s2, relation="ACTIVATES"), "UNMAPPED_READOUT"),
            ("readout as subject", dict(s2, subject=F.ent("fixomotion", "BEHAVIOUR_MEASURE"), object=F.ent("FIXA", "PROTEIN")), "UNMAPPED_READOUT"),
            ("guarded name", dict(s1, subject=F.ent("FIXZ9", "PROTEIN")), "UNRESOLVED_SUBJECT"),
            ("two seeds", dict(s1, subject=F.ent("fixtin", "PROTEIN")), "AMBIGUOUS_SUBJECT"),
            ("object in no list", dict(s1, object=F.ent("fixamol", "SMALL_MOLECULE")), "UNRESOLVED_OBJECT"),
            ("unknown place", dict(s1, object=F.ent("fixamine", "SMALL_MOLECULE", "nowhere", "release")), "UNRESOLVED_OBJECT_PLACE"),
            ("two places", dict(s1, object=F.ent("fixamine", "SMALL_MOLECULE", "fixum and internal fixum", "release")), "AMBIGUOUS_OBJECT_PLACE"),
            ("molecule measured nowhere", dict(s1, object=F.ent("fixamine", "SMALL_MOLECULE", None, "release")), "VARIABLE_WITHOUT_PLACE"),
            ("unknown measure", dict(s1, object=F.ent("fixamine", "SMALL_MOLECULE", "FS", "turnover")), "MEASURE_NOT_IN_LIST"),
            ("no regimen", dict(s1, regimen=None), "STATE_WITHOUT_REGIMEN"),
            ("empty regimen", dict(s1, state="ADAPTED", regimen={"drug": "", "dose": ""}), "STATE_WITHOUT_REGIMEN"),
            ("phosphorylation without a site", F.stmt(F.ent("FIXA", "PROTEIN"), "PHOSPHORYLATES", F.ent("FIXB", "PROTEIN"),
                                                      "FIXA phosphorylates FIXB at Thr-34."), "NO_SITE"),
            ("two sites", F.stmt(F.ent("FIXA", "PROTEIN"), "PHOSPHORYLATES", F.ent("FIXB", "PROTEIN", site="Thr34 and Ser9"),
                                 "FIXA phosphorylates FIXB at Thr-34."), "SITE_UNPARSED"),
            ("a site on a molecule", dict(s1, object=F.ent("fixamine", "SMALL_MOLECULE", "FS", "release", site="Ser9")), "SITE_ON_NON_PROTEIN"),
            ("binding without quant", F.stmt(F.ent("fixadol", "DRUG"), "BINDS", F.ent("FIXA", "PROTEIN"),
                                             "Fixadol increased fixamine release in the fixal striatum."), "VALIDATION_M05"),
            ("ACTIVE_FORM has no sign", F.stmt(F.ent("FIXB", "PROTEIN", site="Thr34"), "ACTIVE_FORM", F.ent("FIXB", "PROTEIN"),
                                               "FIXA phosphorylates FIXB at Thr-34."), "VALIDATION_M03"),
            ("ADAPTS_UP when acute", F.stmt(F.ent("fixadol", "DRUG"), "ADAPTS_UP", F.ent("FIXB", "PROTEIN", "FS", "density"),
                                            "Fixadol increased fixomotion.", "ACUTE", F.REG_ACUTE), "VALIDATION_M16")):
        r_, why = build_one(s)
        check(r_ is None and why == want, f"{want}: {what} (got {why})")
    sp = F.stmt(F.ent("FIXA", "PROTEIN"), "PHOSPHORYLATES", F.ent("FIXB", "PROTEIN", site="Thr-34"), "FIXA phosphorylates FIXB at Thr-34.")
    r4, why = build_one(sp)
    check(r4 is not None and r4["mechanism"]["site"] == "T34" and r4["object"]["id"] == "uniprot:P0FIX2", "a phosphorylation site -> mechanism.site: " + str(why))
    sa = F.stmt(F.ent("fixadol", "DRUG"), "ADAPTS_UP", F.ent("FIXB", "PROTEIN", "FS", "density"),
                "Chronic fixadol for 21 days up-regulated FIXB density in the FS; the change recovered within 2 weeks.",
                "ADAPTED", F.REG_CHRONIC, "recovered within 2 weeks")
    r5, why = build_one(sa)
    check(r5 is not None and r5["timescale"]["reversal"] == "WEEKS" and r5["object"]["id"] == "var:uniprot:P0FIX2|UBERON:9000001|density",
          "ADAPTS_UP with a regimen and a reversal: " + str(why))
    r6, why = build_one(dict(s1, claim_type="PROPOSAL"))
    check(r6 is not None and r6["labels"]["epistemic"] == "SPECULATIVE" and r6["labels"]["claim_type"] == "PROPOSAL",
          "a PROPOSAL is kept, SPECULATIVE: " + str(why))
    r7, _ = build_one(dict(s1, state="GENERIC"))
    check(r7 is not None and r7["system_state"]["regimen"] is None, "GENERIC states carry no regimen")
    check(rs.level_of("chembl:X") == "L0" and rs.level_of("uniprot:P0FIX1@T34:p") == "L1" and rs.level_of("chebi:1") == "L2"
          and rs.level_of("var:chebi:1|CL:9000001|release") == "L3" and rs.level_of("var:chebi:1|UBERON:9000001|release") == "L4"
          and rs.level_of("construct:fix-x") == "L6" and rs.stmt_level(r2) == "L6", "levels by id (templates-v3)")
    rows = rs.entity_rows({"var:chebi:99999|UBERON:9000001|release", "construct:fix-hyperactivity", "uniprot:P0FIX2@T34:p"},
                          {"uniprot:P0FIX2": {"kind": "PROTEIN", "label": "FIXB"}},
                          {"resolution": {"regions": F.REGIONS, "cell_populations": F.CELLS}},
                          {"readouts": [{"construct": "construct:fix-hyperactivity"}]})
    by = {x["id"]: x for x in rows}
    check(by["var:chebi:99999|UBERON:9000001|release"]["kind"] == "VARIABLE" and by["construct:fix-hyperactivity"]["kind"] == "CONSTRUCT"
          and by["uniprot:P0FIX2@T34:p"]["label"] == "FIXB phosphorylated at T34", "entity rows for variables, constructs and states")


# ---------------------------------------------------------------- 9. rendering, order, gate.jsonl
class FakeNames:
    def find(self, eid, text):
        return {"shown": "fixamine" if eid == "chebi:99999" and "fixamine" in text else None}

    def names_in_text_unguarded(self, eid, texts):
        return set()

    def prefetch_guard(self, names):
        return None


SL = {"resolution": {"regions": F.REGIONS, "cell_populations": F.CELLS}}
BRIDGE = {"c_terms": [{"mappings": {"M1": {"construct": "construct:fix-hyperactivity", "definition": "more fix movement"}}}],
          "separability_endpoints": [{"construct": "construct:fix-dyskinesia", "definition": "fix chewing"}]}
ENTS_R3 = {"chembl:CHEMBL0FIX": {"kind": "DRUG", "label": "FIXADOL"}, "chebi:99999": {"kind": "SMALL_MOLECULE", "label": "fixamine"},
           "UBERON:9000001": {"kind": "REGION", "label": "fixal striatum"}, "CL:9000001": {"kind": "CELL_POPULATION", "label": "indirect fix neuron"},
           "uniprot:P0FIX2": {"kind": "PROTEIN", "label": "FIXB"}, "fam:FPLX:FIXFAM": {"kind": "FAMILY", "label": "FIXFAM"}}


def test_render():
    text = F.TITLE + " " + F.ABSTRACT
    rnd = rg.Render(ENTS_R3, FakeNames(), sl=SL, bridge=BRIDGE)
    r, _ = build_one(F.stmt(F.ent("fixadol", "DRUG"), "INCREASES_AMOUNT", F.ent("fixamine", "SMALL_MOLECULE", "fixal striatum", "release"),
                            "Fixadol increased fixamine release in the fixal striatum.", "ACUTE", F.REG_ACUTE))
    st = rnd.statement(r, text)
    check(st == 'FIXADOL —INCREASES_AMOUNT→ fixamine ("fixamine") release in fixal striatum ("fixal striatum"); in state ACUTE (fixadol, 1 mg/kg, i.p.)',
          "variable, place name as written, state with regimen: " + st)
    r2, _ = build_one(F.stmt(F.ent("iFN", "CELL_POPULATION", measure="firing_rate"), "INCREASES_AMOUNT", F.ent("fixomotion", "BEHAVIOUR_MEASURE"),
                             "Fixadol increased fixomotion.", polarity="NULL_RESULT"))
    st2 = rnd.statement(r2, text)
    check(st2 == 'indirect fix neuron ("iFN") firing rate in indirect fix neuron ("iFN") —CONTRIBUTES_TO→ fix hyperactivity (more fix movement); '
          'the paper reports that this was looked for and not found', "construct with its definition; a NULL_RESULT is stated: " + st2)
    r3, _ = build_one(F.stmt(F.ent("FIXA", "PROTEIN"), "PHOSPHORYLATES", F.ent("FIXB", "PROTEIN", site="Thr-34"),
                             "FIXA phosphorylates FIXB at Thr-34.", "NAIVE"))
    st3 = rnd.statement(r3, text)
    check(st3.endswith("—PHOSPHORYLATES→ FIXB; site T34; in state NAIVE"), "site and NAIVE: " + st3)
    check(rnd.label("fam:FPLX:FIXFAM") == "FIXFAM (protein family)", "a family is shown as a family")
    rp, _ = build_one(F.stmt(F.ent("FIXA", "PROTEIN"), "ACTIVATES", F.ent("FIXB", "PROTEIN"), "FIXA phosphorylates FIXB at Thr-34.",
                             claim="PROPOSAL"))
    rows = [r3, rp, r, r2]
    order = rg.judging_order(rows)
    check([x["stmt_id"] for x in order] == sorted([r["stmt_id"], r2["stmt_id"]]) + [r3["stmt_id"]] and rp not in order,
          "P7 order: variables, constructs and ADAPTS first, then the rest, each by stmt_id; no PROPOSAL")
    tracked = [{"stmt_id": x["stmt_id"], "item_id": rg.item_id(x["stmt_id"])} for x in order]
    verdicts = [{"item_id": rg.item_id(r["stmt_id"]), "final_state": "CLEARED", "problems": ["NONE", "NONE"],
                 "j1": {"raw": "SUPPORTED"}, "j2": {"raw": "SUPPORTED"}},
                {"item_id": rg.item_id(r2["stmt_id"]), "final_state": "NOT_CLEARED", "problems": ["NONE", "WRONG_PLACE_OR_MEASURE"],
                 "j1": {"raw": "SUPPORTED"}, "j2": {"raw": "NOT_SUPPORTED"}}]
    g = {x["stmt_id"]: x for x in rg.gate_rows(rows, tracked, verdicts)}
    check(g[r["stmt_id"]]["outcome"] == "CLEARED" and g[r2["stmt_id"]]["outcome"] == "NOT_CLEARED"
          and g[r2["stmt_id"]]["problems"] == ["NONE", "WRONG_PLACE_OR_MEASURE"]
          and (g[r3["stmt_id"]]["outcome"], g[r3["stmt_id"]]["reason"]) == ("NOT_JUDGED", "NOT_REACHED")
          and (g[rp["stmt_id"]]["outcome"], g[rp["stmt_id"]]["reason"]) == ("NOT_JUDGED", "PROPOSAL") and len(g) == 4,
          "gate.jsonl: every statement has an outcome")


# ---------------------------------------------------------------- 10. the diagnostic
def test_diag():
    text = F.TITLE + " " + F.ABSTRACT
    r, _ = build_one(F.stmt(F.ent("fixadol", "DRUG"), "INCREASES_AMOUNT", F.ent("fixamine", "SMALL_MOLECULE", "fixal striatum", "release"),
                            "Fixadol increased fixamine release in the fixal striatum.", "ACUTE", F.REG_ACUTE), "910301")
    places = [(x["id"], "UBERON", [x["label"]] + x["names"]) for x in F.REGIONS] + [(x["id"], "CL", [x["label"]] + x["names"]) for x in F.CELLS]
    c = rd.corrupt_place(r, text, places, 20261059)
    check(c is not None and c["object"]["id"] in ("var:chebi:99999|UBERON:9000003|release", "var:chebi:99999|UBERON:9000004|release"),
          "PLACE: another region of the same kind, not named (the striatum is named inside 'fixal striatum')")
    check(c == rd.corrupt_place(r, text, places, 20261059), "PLACE: the choice is seeded")
    check(rd.corrupt_place(r, text + " fixum FXi", places, 20261059) is None, "PLACE: nothing applies when every other place is named")
    check(rd.nested("UBERON:0002435", "UBERON:0005382") and rd.nested("CL:4030052", "CL:4023029") and not rd.nested("UBERON:0012170", "UBERON:0012171"),
          "NEST: a part and its whole are excluded, siblings are not")
    s = rd.corrupt_state(r)
    check(s["system_state"]["state"] == "ADAPTED" and s["system_state"]["regimen"] == r["system_state"]["regimen"], "STATE: ACUTE -> ADAPTED, regimen kept")
    r_naive = dict(r, system_state={"state": "NAIVE", "regimen": None})
    check(rd.corrupt_state(r_naive)["system_state"]["state"] == "ADAPTED" and rd.corrupt_state(dict(r, system_state={"state": "GENERIC", "regimen": None})) is None,
          "STATE: NAIVE -> ADAPTED; GENERIC does not apply")
    check(rd.corrupt_sign(r)["relation"] == "DECREASES_AMOUNT" and rd.corrupt_sign(dict(r, relation="EXCITES"))["relation"] == "INHIBITS_FIRING"
          and rd.corrupt_sign(dict(r, relation="BINDS")) is None, "SIGN: opposite relations")
    rc = dict(r, relation="CONTRIBUTES_TO", object={"id": "construct:fix-hyperactivity"})
    check(rd.corrupt_sign(rc)["relation"] == "INHIBITS" and rd.corrupt_sign(dict(rc, relation="INHIBITS"))["relation"] == "CONTRIBUTES_TO",
          "SIGN: CONTRIBUTES_TO and INHIBITS for a construct object")
    pb = {"SMALL_MOLECULE": [("chebi:99998", ["fixidine"]), ("chebi:99999", ["fixamine"])],
          "CONSTRUCT": [("construct:fix-dyskinesia", ["fix dyskinesia", "fix chewing"]), ("construct:fix-hyperactivity", ["fixomotion"])]}
    kind_of = lambda e: {"chebi:99999": "SMALL_MOLECULE", "chebi:99998": "SMALL_MOLECULE"}.get(e, "CONSTRUCT" if e.startswith("construct:") else None)  # noqa: E731
    e = rd.corrupt_ent(r, text, pb, kind_of, 20261059)
    check(e is not None and e["object"]["id"] == "var:chebi:99998|UBERON:9000001|release", "ENT: the variable's entity replaced, place kept")
    e2 = rd.corrupt_ent(rc, text, pb, kind_of, 20261059)
    check(e2 is not None and e2["object"]["id"] == "construct:fix-dyskinesia", "ENT: another construct not named")
    check(rd.corrupt_ent(r, text + " fixidine", pb, kind_of, 20261059) is None, "ENT: nothing applies when the replacement is named")
    rows = []
    for i in range(8):
        x, _ = build_one(F.stmt(F.ent("fixadol", "DRUG"), "INCREASES_AMOUNT", F.ent("fixamine", "SMALL_MOLECULE", "fixal striatum", "release"),
                                "Fixadol increased fixamine release in the fixal striatum.", "ACUTE", F.REG_ACUTE), f"91040{i}")
        rows.append(x)
    texts = {x["evidence"]["pmid"]: text for x in rows}
    drawn = rd.draw(rows, texts, places, pb, kind_of, 20261059, n_per_type=2)
    check(len(drawn) == 8 and len({d[1]["evidence"]["pmid"] for d in drawn}) == 8
          and collections.Counter(d[0] for d in drawn) == {"PLACE": 2, "STATE": 2, "SIGN": 2, "ENT": 2}, "the draw: per type, distinct PMIDs")
    check(rd.diff(r, c) == {"object": c["object"]["id"]} and rd.diff(r, s) == {"state": "ADAPTED"}, "the tracked corruption record: ids and enums only")


# ---------------------------------------------------------------- 11. readout review items
def test_readout_items():
    items, tracked = rv.build_items()
    check(len(items) == 37 and len({i["item_id"] for i in items}) == 37, "37 readout items, one per (phrase, construct)")
    check(all(set(i["slots"]) == {"MEASURE", "CONSTRUCT_NAME", "CONSTRUCT_DEFINITION"} and all(i["slots"].values()) for i in items),
          "every item fills MEASURE, CONSTRUCT_NAME and CONSTRUCT_DEFINITION")
    v = [{"item_id": tracked[0]["item_id"], "final_state": "CLEARED"}, {"item_id": tracked[1]["item_id"], "final_state": "REJECTED"}]
    doc = rv.cleared_doc(tracked[:3], v)
    check(doc["cleared"] == {tracked[0]["construct"]: [tracked[0]["phrase"]]} and doc["counts"] == {"items": 3, "cleared": 1, "not_cleared": 2}
          and doc["not_used"][1]["final_state"] == "NOT_JUDGED", "only CLEARED phrases are used; the rest go to the gap register")
    check(isinstance(raises(lambda: rv.build_items(readouts={"readouts": [{"construct": "construct:none", "phrases": ["x"]}]}), ValueError), ValueError),
          "a construct without a bridge definition stops the build")


# ---------------------------------------------------------------- 12. panel and extractor (node)
def test_panel():
    env = dict(os.environ, MM_RUN="P3A")
    r = subprocess.run(["node", os.path.join(HERE, "panel", "selftest-p3a.mjs")], capture_output=True, text=True, env=env, encoding="utf-8")
    check(r.returncode == 0 and "selftest PASS" in r.stdout, "panel and extractor self-test: " + (r.stdout.strip().splitlines() or ["(no output)"])[-1])


def main():
    test_net_p3a()
    test_sites_v5()
    test_calibration_v5()
    test_gate()
    test_selection()
    test_extraction()
    test_resolution()
    test_records()
    test_render()
    test_diag()
    test_readout_items()
    test_panel()
    print(f"{N[0] - len(FAILS)} checks passed, {len(FAILS)} failed")
    print("selftest PASS" if not FAILS else f"selftest FAIL ({len(FAILS)})")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
