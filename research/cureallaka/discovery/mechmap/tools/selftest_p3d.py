"""Offline self-test for the P3d tools (HANDOFF-2026-10-08 T1 s2) on the SYNTHETIC fixtures in tests/p3d/ (and P3a's,
P3b's and P3c's synthetic fixtures in tests/p3a/, tests/p3b/, tests/p3c/).

    py -B discovery/mechmap/tools/selftest_p3d.py      # -> "selftest PASS"

Covers: the hashed tools and existing panel files unchanged; net_p3d (read order p3d -> P3C's view, writes only to
http-p3d, hosts and caps, earlier profiles' install() keeping P3D, no C-side request); each place rule (WHOLE_BRAIN,
SLICE_OF_REGION, POPULATION_IN_REGION, LIST_SPLIT, with a list holding one unresolvable part, and pattern failures),
run only on v2's UNRESOLVED/AMBIGUOUS places; the builder (:p and :c suffixes, the shared parent id, MULTI_READOUT,
own directions and signs, the context region, a statement no rule touches identical to store r3c's builder, validation
of derived records); table v4 (multi-construct entries, the own-name rule, v3's single rows unchanged); the remaining
readout items; carry-over (identical, defect); the gate (groups, order, PROPOSAL, carried rows, cap stop); the S audit
(top-up from P3c, already-audited items excluded, never changing an outcome); the diagnostic's source filter; the report
block; the P3d panel driver's run specs and caps (node). The network is never used.
"""
import copy
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
ROOT = os.path.normpath(os.path.join(MM, "..", ".."))
sys.path.insert(0, HERE)
for d in ("p3a", "p3b", "p3c", "p3d"):
    sys.path.insert(0, os.path.join(MM, "tests", d))
import net  # noqa: E402

net.set_offline(True)
import fixtures_p3a as F3  # noqa: E402
import fixtures_p3b as FX  # noqa: E402
import fixtures_p3d as FD  # noqa: E402
import net_p3b  # noqa: E402
import net_p3c  # noqa: E402
import net_p3d  # noqa: E402
import p3d_audit as pa  # noqa: E402
import p3d_places as pr  # noqa: E402
import p3d_report as prep  # noqa: E402
import r3_resolve as rr  # noqa: E402
import r3_store as rs  # noqa: E402
import r3b_resolve as rb  # noqa: E402
import r3c_resolve as rc  # noqa: E402
import r3c_store as rcs  # noqa: E402
import r3d_gate as rdg  # noqa: E402
import r3d_store as rds  # noqa: E402
import readout_v4 as rv4  # noqa: E402
import s_audit as sa  # noqa: E402
from mmlib import load_registry, stmt_id  # noqa: E402

FAILS = []
N = [0]
REG = load_registry("r3-resolution-v2.json")
P10 = load_registry("mappings-v2.json")["p10"]


def check(cond, what):
    N[0] += 1
    if not cond:
        FAILS.append(what)
        print("FAIL:", what)


# ---------------------------------------------------------------- 0. hashed tools and panel files unchanged
def test_hashed():
    bad = []
    for d in sorted(os.listdir(os.path.join(MM, "store"))):
        man = rs.read_json(os.path.join(MM, "store", d, "manifest.json"))
        if not man or d == "r3d":
            continue
        for t, h in (man.get("tool_versions_sha256_16") or {}).items():
            p = os.path.join(HERE, t)
            if os.path.exists(p):
                with open(p, "rb") as f:
                    if hashlib.sha256(f.read()).hexdigest()[:16] != h:
                        bad.append(f"{d}:{t}")
    check(not bad, "every tool a store manifest hashes is unchanged: " + ",".join(bad))
    r3c = rs.read_json(os.path.join(MM, "store", "r3c", "manifest.json"))["tool_versions_sha256_16"]
    check(len(r3c) == 18 and {"r3c_resolve.py", "r3c_store.py", "net_p3c.py"} <= set(r3c), "store r3c hashes 18 tools")
    r = subprocess.run(["git", "diff", "--name-only", "HEAD", "--", "discovery/mechmap/tools"], cwd=ROOT, capture_output=True, text=True)
    changed = [x for x in r.stdout.split() if x]
    check(not changed, "no tracked tool or panel file modified: " + ",".join(changed))


# ---------------------------------------------------------------- 1. net_p3d
def test_net():
    check(net_p3d.HOSTS == {"www.ebi.ac.uk": (1.0, 500), "rest.uniprot.org": (1.0, 500)}, "P3D hosts: OLS4/ChEMBL and UniProt, 1/s, 500 each")
    check("eutils.ncbi.nlm.nih.gov" not in net_p3d.HOSTS, "no PubMed request (nothing is read anew)")
    tmp = tempfile.mkdtemp(prefix="mm-p3d-net-")
    saved = (net_p3d.CACHE_P3D, net_p3c.CACHE_P3C, net_p3c.ROOTS_READ)
    try:
        d3, c3, b3 = (os.path.join(tmp, x) for x in ("p3d", "p3c", "p3b"))
        net_p3d.CACHE_P3D, net_p3c.CACHE_P3C = d3, c3
        net_p3c.ROOTS_READ = (c3, b3)
        url = "https://www.ebi.ac.uk/ols4/api/search?q=fixtest"

        def put(root, rec):
            p = net_p3d._root_path(root, "GET", url, "")
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8") as f:
                json.dump(dict({"method": "GET", "url": url, "request_body": "", "body": "{}"}, **rec), f)
            return p

        pb = put(b3, {"status": 200})
        check(net_p3d.cached_path("GET", url) == pb, "an earlier run's answer is reused")
        os.remove(pb)
        put(b3, {"status": 500, "final_failure": True})
        check(net_p3d.cached_path("GET", url) is None, "an earlier root's failure is a miss, as profile P3C reads it")
        pc = put(c3, {"status": 500, "final_failure": True})
        check(net_p3d.cached_path("GET", url) == pc, "http-p3c is read as written (P3C's own view), so store r3c rebuilds")
        pd = put(d3, {"status": 200})
        check(net_p3d.cached_path("GET", url) == pd, "http-p3d is read first")
        check(net_p3d.cache_path("GET", url).startswith(d3), "P3D writes only to http-p3d")
    finally:
        net_p3d.CACHE_P3D, net_p3c.CACHE_P3C, net_p3c.ROOTS_READ = saved
        shutil.rmtree(tmp, ignore_errors=True)
    net_p3d.install()
    net_p3c.install()
    net_p3b.install()
    check(net.request is net_p3d.request and net_p3c.counts is net_p3d.counts, "earlier profiles' install() keeps P3D")
    try:
        net_p3d.request("GET", "https://www.ebi.ac.uk/x", cside=True)
        check(False, "a C-side request is refused")
    except ValueError:
        check(True, "a C-side request is refused")


# ---------------------------------------------------------------- 2. place rules
class FakeWebD(FX.FakeWeb):
    def __init__(self, brain=("brain", False)):
        super().__init__()
        self.brain = brain

    def ols_term(self, oid):
        return self.brain if oid == rb.BRAIN else super().ols_term(oid)


def v1_pools():
    return rr.Pools(F3.SEEDS, F3.PROTEIN_NAMES, F3.FAMILIES, F3.COMPOUNDS, F3.REGIONS, F3.CELLS, F3.READOUTS, F3.guard)


def tables():
    return rb.tables_for(FX.CHECK, reg=REG, v1_small=FX.R2_SMALL,
                         universe=rb.drug_universe_index(FX.UNIVERSE, salts=set(REG["drugs"]["salt_words_dropped"])))


def resolver(web=None):
    return rc.Resolver3(v1_pools(), tables(), web or FakeWebD(), REG, universe={})


def test_places():
    R = resolver()
    P = pr.PlaceRules(R)
    for t in FD.BRAIN_PLACES:
        check(R.place(t).state != "RESOLVED", f"v2 leaves {t!r} unresolved (fixture premise)")
        o = P.apply(t)
        check(o is not None and o.rule == "WHOLE_BRAIN" and o.id == rb.BRAIN, f"WHOLE_BRAIN: {t!r} -> brain")
    for t in FD.NOT_BRAIN:
        o = P.apply(t)
        check(o is None or o.rule != "WHOLE_BRAIN", f"WHOLE_BRAIN does not match {t!r}")
    P2 = pr.PlaceRules(resolver(FakeWebD(brain=("brain", True))))
    check(P2.apply("brain") is None and P2.pattern_failed["WHOLE_BRAIN"] == 1, "WHOLE_BRAIN: an obsolete OLS4 record resolves nothing")
    for t, want in FD.SLICE_PLACES.items():
        o = P.apply(t)
        check(o is not None and o.rule == "SLICE_OF_REGION" and o.id == want and o.region is None, f"SLICE_OF_REGION: {t!r} -> {want}")
    for t in FD.NOT_SLICE:
        o = P.apply(t)
        check(o is None or o.rule != "SLICE_OF_REGION", f"SLICE_OF_REGION never resolves {t!r}")
    for t, (cid, rid) in FD.POP_PLACES.items():
        o = P.apply(t)
        check(o is not None and o.rule == "POPULATION_IN_REGION" and (o.id, o.region) == (cid, rid),
              f"POPULATION_IN_REGION: {t!r} -> {cid} in {rid}: {o!r}")
    o = P.apply("NAcfix fix neurons", {"NAcfix": "fixal cortex"})
    check(o is not None and (o.id, o.region) == ("CL:9000002", "UBERON:9000010"), "POPULATION_IN_REGION reads the paper's abbreviation")
    for t in FD.NOT_POP:
        check(P.apply(t) is None, f"POPULATION_IN_REGION: a region that does not resolve leaves {t!r} as v2 left it")
    before = dict(P.parts)
    o = P.apply(FD.LIST_PLACE)
    check(o is not None and o.state == "SPLIT" and [(n, pid) for n, _t, pid in o.parts] == [(1, "UBERON:9000010"), (3, "UBERON:9000014")],
          "LIST_SPLIT: one statement per resolved part, numbered by listed position")
    check([t for _n, t, _p in o.parts] == ["fixal cortex", "fixal nucleus"], "LIST_SPLIT keeps each part as written")
    check(P.parts["UNRESOLVED"] - before.get("UNRESOLVED", 0) == 1 and P.parts["RESOLVED"] - before.get("RESOLVED", 0) == 2,
          "LIST_SPLIT counts the unresolved part")
    check(P.apply(FD.LIST_ALL_BAD) is None and P.pattern_failed["LIST_SPLIT"] >= 1, "a list whose every part fails stays unresolved")
    c = P.counts()
    check(set(c["hits"]) == set(pr.RULES) and c["hits"]["WHOLE_BRAIN"] == len(FD.BRAIN_PLACES), "counts per rule")
    n = c["hits"]["SLICE_OF_REGION"]
    P.apply("striatal slices")
    check(P.counts()["hits"]["SLICE_OF_REGION"] == n, "a mention is counted once (memoised)")


# ---------------------------------------------------------------- 3. the builder
def builder(doc=None, table=None):
    R = resolver()
    doc = doc or FD.multi_doc()
    single, multi, amb = rds.table_v4(doc)
    if table is not None:
        single = table
    return rds.Builder4(R.v1, R, P10, single, amb, {}, multi, pr.PlaceRules(R))


def recs(b, s, pmid="930201"):
    b.start(pmid, {})
    return b.records(s, pmid, "2001-02-03", [], F3.PCLASS)


def test_builder():
    s = F3.stmt(F3.ent("Fixadol", "DRUG"), "INCREASES_AMOUNT", F3.ent("fixamine", "SMALL_MOLECULE", FD.LIST_PLACE, "release"), "q")
    out = recs(builder(), s)
    ids = [r["stmt_id"] for _s, r, _n in out]
    par = rds.parent_id(s, "930201")
    check(ids == [par + ":p1", par + ":p3"], "LIST_SPLIT: ':p1' and ':p3' on the parent id: " + repr(ids))
    r1, r3 = out[0][1], out[1][1]
    check(r1["object"]["id"].endswith("|UBERON:9000010|release") and r3["object"]["id"].endswith("|UBERON:9000014|release"),
          "each part carries its own place")
    check(r1["derivation"]["parent"] == par and r1["derivation"]["suffix"] == ":p1" and r1["derivation"]["content_id"] == stmt_id(r1)
          and r1["derivation"]["place_rules"] == {"OBJECT": "LIST_SPLIT"} and not r1["derivation"]["multi_readout"],
          "a part's derivation: parent, suffix, content id, rule")
    check(out[0][2].get("OBJECT_PLACE") == "fixal cortex" and out[1][2].get("OBJECT_PLACE") == "fixal nucleus",
          "each part's names show its own place as written")
    check(not rds.check_record(r1) and not rds.check_record(rs.projection(r1), True), "a part validates (content hash checked)")
    bad = copy.deepcopy(r1)
    bad["stmt_id"] = par + ":p2"
    check(any(c == "P3D_ID" for c, _ in rds.check_record(bad)), "a wrong suffix is an error")
    bad = copy.deepcopy(r1)
    bad["derivation"]["content_id"] = "S-0000000000000000"
    check(any(c == "M15" for c, _ in rds.check_record(bad)), "a wrong content id is M15")
    # POPULATION_IN_REGION: the population is the place, the region the context
    s2 = F3.stmt(F3.ent("Fixadol", "DRUG"), "INCREASES_AMOUNT", F3.ent("fixamine", "SMALL_MOLECULE", "fixal striatum fix neurons", "release"), "q")
    (sfx, r, _n), = recs(builder(), s2)
    check(sfx == "" and r["object"]["id"].endswith("|CL:9000002|release") and r["context"]["region"] == "UBERON:9000001"
          and r["context"]["cell_population"] == "CL:9000002" and r["stmt_id"] == stmt_id(r) and not rds.check_record(r)
          and r["derivation"]["parent"] is None and r["derivation"]["place_rules"] == {"OBJECT": "POPULATION_IN_REGION"},
          "POPULATION_IN_REGION: context.region set, content id, no suffix")
    # multi readout
    s3 = F3.stmt(F3.ent("Fixadol", "DRUG"), "INCREASES_AMOUNT", F3.ent("Fix twitching", "BEHAVIOUR_MEASURE"), "q")
    out = recs(builder(), s3)
    par3 = rds.parent_id(s3, "930201")
    got = [(r["stmt_id"], r["object"]["id"], r["relation"], r["sign"], r.get("flags")) for _s, r, _n in out]
    check(got == [(par3 + ":c1", FD.A, "CONTRIBUTES_TO", "+1", ["MULTI_READOUT"]), (par3 + ":c2", FD.D, "INHIBITS", "-1", ["MULTI_READOUT"])],
          "MULTI_READOUT: one copy per construct, own direction, ':c<n>' in construct order: " + repr(got))
    check(all(not rds.check_record(r) for _s, r, _n in out) and all(r["derivation"]["multi_readout"] for _s, r, _n in out),
          "MULTI_READOUT copies validate")
    s4 = F3.stmt(F3.ent("Fixadol", "DRUG"), "INCREASES_AMOUNT", F3.ent("Fix orphan", "BEHAVIOUR_MEASURE"), "q")
    (_s, q, _n), = recs(builder(), s4)
    check(isinstance(q, rs.Q) and q.cause == "AMBIGUOUS_PHRASE", "an own-name phrase whose construct was not entered stays AMBIGUOUS_PHRASE")
    # both
    s5 = F3.stmt(F3.ent("Fixadol", "DRUG", FD.LIST_PLACE), "INCREASES_AMOUNT", F3.ent("Fix twitching", "BEHAVIOUR_MEASURE"), "q")
    out = sorted(recs(builder(), s5), key=lambda x: x[1]["stmt_id"])
    par5 = rds.parent_id(s5, "930201")
    check([r["stmt_id"] for _s, r, _n in out] == [par5 + x for x in (":p1:c1", ":p1:c2", ":p3:c1", ":p3:c2")]
          and [r["context"]["region"] for _s, r, _n in out] == ["UBERON:9000010", "UBERON:9000010", "UBERON:9000014", "UBERON:9000014"],
          "a split place and a multi phrase together: ':p<n>:c<m>'")
    # untouched statements: the same record as store r3c's builder
    plain = [F3.stmt(F3.ent("Fixadol", "DRUG"), "INCREASES_AMOUNT", F3.ent("fixamine", "SMALL_MOLECULE", "fixal striatum", "release"), "q"),
             F3.stmt(F3.ent("Fixadol", "DRUG"), "INCREASES_AMOUNT", F3.ent("Fix crawling", "BEHAVIOUR_MEASURE"), "q"),
             F3.stmt(F3.ent("Fixadol", "DRUG"), "INCREASES_AMOUNT", F3.ent("fixamine", "SMALL_MOLECULE", "fixal liver", "release"), "q")]
    t2 = rs.read_json  # noqa: F841
    single = {"fix crawling": (FD.H, "SAME_DIRECTION")}
    R = resolver()
    old = rcs.Builder3(R.v1, R, P10, "build", single, (), {})
    for s in plain:
        old.start("930201", {})
        try:
            ro = old.record(s, "930201", "2001-02-03", [], F3.PCLASS)
        except rs.Q as q:
            ro = q.reason
        (_s, rn, _n), = recs(builder(), s)
        rn = rn.reason if isinstance(rn, rs.Q) else rn
        check(ro == rn, "a statement no rule or copy touches is store r3c's record (or quarantine reason)")
    check("derivation" not in recs(builder(), plain[0])[0][1], "an untouched record carries no derivation")


# ---------------------------------------------------------------- 4. table v4 and the remaining items
def test_table():
    d = rv4.table_doc(FD.V1_CLEARED, FD.per_sources(), None, FD.CONSTRUCTS)
    rows = {r["phrase"]: r for r in d["table"]}
    check(rows["fixomotion"]["source"] == "v1" and rows["fix crawling"] == {"phrase": "fix crawling", "construct": FD.H,
                                                                          "direction": "SAME_DIRECTION", "source": "v2"},
          "single entries are table rows, as v3")
    check(rows["fix trembling"]["source"] == "v4", "a v4 entry joins the table")
    m = {x["phrase"]: x for x in d["multi"]}
    check(set(m) == {"fix twitching", "fix freezing"}, "phrases entered for two constructs are multi entries")
    check([(c["copy"], c["construct"], c["direction"], c["source"]) for c in m["fix twitching"]["constructs"]]
          == [("c1", FD.A, "SAME_DIRECTION", "v3"), ("c2", FD.D, "OPPOSITE_DIRECTION", "v2")],
          "copies in construct order, each with its own direction and source")
    check(rows["fix hyperactivity"]["construct"] == FD.H and rows["fix hyperactivity"].get("own_name")
          and "fix hyperactivity" not in m, "own-name rule: a construct's own name maps to that construct only")
    d2 = rv4.table_doc(FD.V1_CLEARED, [("v2", {"fix hyperactivity": {FD.A: "SAME_DIRECTION", FD.D: "SAME_DIRECTION"}})], None, FD.CONSTRUCTS)
    check(d2["own_name_unused"] and not d2["multi"] and not [r for r in d2["table"] if r["phrase"] == "fix hyperactivity"],
          "own name, construct not entered: listed unused, maps to nothing")
    mm = rv4.multi_map(d)
    check(mm["fix twitching"] == [("c1", FD.A, "SAME_DIRECTION"), ("c2", FD.D, "OPPOSITE_DIRECTION")], "multi_map")
    v3_tr = [{"item_id": f"RO-{i}", "phrase": f"p{i}", "construct": FD.H, "group": 3} for i in range(5)]
    work = [{"item_id": f"RO-{i}", "slots": {"MEASURE": f"p{i}"}} for i in range(5)]
    w, t = rv4.remaining(v3_tr, [{"item_id": "RO-1"}, {"item_id": "RO-3"}], work)
    check([x["item_id"] for x in t] == ["RO-0", "RO-2", "RO-4"] and [x["item_id"] for x in w] == ["RO-0", "RO-2", "RO-4"],
          "the remaining readout items: no v3 verdict, v3's order, ids and slots unchanged")


# ---------------------------------------------------------------- 5. carry-over
def test_carry():
    a = {"stmt_id": "S-a", "relation": "X"}
    b = {"stmt_id": "S-b", "relation": "Y"}
    co = rds.carry_doc([a, b, {"stmt_id": "S-a:p1"}], r3c_proj=[a, b])
    check(co["identical"] == 2 and co["defects"] == 0 and co["new_in_r3d"] == 1, "carry-over: every store r3c statement identical")
    co = rds.carry_doc([a, dict(b, relation="Z")], r3c_proj=[a, b])
    check(co["defects"] == 1 and co["defect_ids"] == ["S-b"], "a changed record is a defect")
    co = rds.carry_doc([a], r3c_proj=[a, b])
    check(co["defects"] == 1, "a missing record is a defect")


# ---------------------------------------------------------------- 6. the gate
def proj_rows():
    out = []
    for sid, rel, st, sub, obj, claim, rev in FD.gate_items():
        out.append({"stmt_id": sid, "relation": rel, "system_state": {"state": st, "regimen": None}, "subject": {"id": sub},
                    "object": {"id": obj}, "labels": {"claim_type": claim}, "timescale": {"onset": "UNKNOWN", "reversal": rev},
                    "evidence": {"pmid": "930501"}, "polarity": "SUPPORTS", "context": {}})
    return out


def test_gate():
    rows = proj_rows()
    held = {"S-p3c-held"}
    order = rdg.judging_order(rows, held)
    check([r["stmt_id"] for r in order] == ["S-g1-adapt:p1", "S-g1-rev", "S-g2-nodrug:c1", "S-g3-drug"],
          "items: FINDINGs store r3c does not hold, groups 1-3, stmt_id order")
    tracked = [{"item_id": rdg.item_id(r["stmt_id"]), "stmt_id": r["stmt_id"]} for r in order]
    r3c_gate = [{"stmt_id": "S-p3c-held", "source": "P3C", "outcome": "CLEARED", "reason": None, "problems": None, "verdicts": ["SUPPORTED"] * 3}]
    ver = [{"item_id": tracked[0]["item_id"], "final_state": "CLEARED", "problems": None,
            "j1": {"raw": "SUPPORTED"}, "j2": {"filtered": True}, "s": {"raw": "SUPPORTED"}},
           {"item_id": tracked[1]["item_id"], "final_state": "NOT_CLEARED", "problems": ["ENT", None],
            "j1": {"raw": "NOT_SUPPORTED"}, "j2": {"raw": "SUPPORTED"}}]
    g = {x["stmt_id"]: x for x in rdg.gate_rows(rows, r3c_gate, tracked, ver, "CAP_REACHED")}
    check(g["S-p3c-held"] == r3c_gate[0], "a store r3c statement carries its gate row unchanged")
    check(g["S-g1-adapt:p1"]["outcome"] == "CLEARED" and g["S-g1-adapt:p1"]["verdicts"] == ["SUPPORTED", "FILTERED", "SUPPORTED"]
          and prep.rule_of(g["S-g1-adapt:p1"]) == "J1_AND_S", "J1 and S where J2 was filtered")
    check(g["S-g1-rev"]["outcome"] == "NOT_CLEARED" and g["S-g1-rev"]["problems"] == ["ENT", None], "NOT_CLEARED with problem codes")
    check(g["S-g2-nodrug:c1"]["outcome"] == "NOT_JUDGED" and g["S-g2-nodrug:c1"]["reason"] == "CAP"
          and g["S-g3-drug"]["reason"] == "CAP", "the cap stop: the later items NOT_JUDGED:CAP")
    check(g["S-prop"]["reason"] == "PROPOSAL", "a PROPOSAL is not judged")
    g2 = {x["stmt_id"]: x for x in rdg.gate_rows(rows, r3c_gate, tracked, ver[:1], "INCOMPLETE")}
    check(g2["S-g1-rev"]["reason"] == "NOT_REACHED", "another stop: NOT_REACHED")
    # the audit never changes an outcome: gate rows do not read audit verdicts
    before = rdg.gate_rows(rows, r3c_gate, tracked, ver, "CAP_REACHED")
    audit = pa.audit_report([{"item_id": tracked[1]["item_id"], "stratum": "J2_SUPPORTED", "source": "P3D", "j1": "NOT_SUPPORTED", "j2": "SUPPORTED"}],
                            [{"item_id": tracked[1]["item_id"], "s": {"verdict": "SUPPORTED"}}], [], [])
    after = rdg.gate_rows(rows, r3c_gate, tracked, ver, "CAP_REACHED")
    check(before == after and audit["s_answered"] == 1, "the S audit changes no outcome")


# ---------------------------------------------------------------- 7. the S audit draw and the diagnostic filter
def pool_rows(prefix, n_sup, n_non, source):
    out = []
    for i in range(n_sup + n_non):
        v = {"item_id": f"{prefix}-{i:03d}", "j1": {"verdict": "SUPPORTED"}, "j2": {"verdict": "SUPPORTED" if i < n_sup else "NOT_SUPPORTED"},
             "final_state": "CLEARED" if i < n_sup else "NOT_CLEARED"}
        out.append((source, v, {"item_id": v["item_id"], "stmt_id": "S-" + v["item_id"], "pmid": "9", "task": "statement-check-v5"}))
    return out


def test_audit():
    d = pool_rows("D", 40, 12, "P3D")
    c = pool_rows("C", 40, 40, "P3C")
    already = {f"C-{i:03d}" for i in list(range(0, 20)) + list(range(40, 45))}
    sup, non = pa.draw(d, c, already)
    check(len(sup) == 30 and all(r[0] == "P3D" for r in sup), "J2 SUPPORTED: 30 from P3d's judging")
    check(len(non) == 30 and sum(r[0] == "P3D" for r in non) == 12 and sum(r[0] == "P3C" for r in non) == 18,
          "a short P3d stratum is topped up from P3c")
    check(not ({r[1]["item_id"] for r in non} & already), "items P3c's audit drew are never drawn again")
    sup2, non2 = pa.draw(d, c, already)
    check([r[1]["item_id"] for r in sup + non] == [r[1]["item_id"] for r in sup2 + non2], "the draw is seeded")
    items, tracked = sa.audit_items(sup, non)
    check(items[0] == sup[0][2], "each audit item is the judged item itself")
    gate = [{"stmt_id": "S-1", "outcome": "CLEARED", "source": "P3D"}, {"stmt_id": "S-2", "outcome": "CLEARED", "source": "P3C"},
            {"stmt_id": "S-3", "outcome": "NOT_CLEARED", "source": "P3D"}]
    got = pa.newly_cleared([{"stmt_id": "S-1"}, {"stmt_id": "S-2"}, {"stmt_id": "S-3"}], gate)
    check([r["stmt_id"] for r in got] == ["S-1"], "the diagnostic draws only from statements newly CLEARED in P3d")
    sl = load_registry("r3-slice-v3.json")
    check(f"seed {pa.AUDIT_SEED}" in sl["seat_s_audit"] and f"seed {pa.DIAG_SEED}" in sl["diagnostic"], "seeds as registered")


# ---------------------------------------------------------------- 8. the report block
def test_report():
    m = {"store_r3d": None, "table_v4": None, "gate": None, "s_audit": None, "diagnostic": None, "requests_per_host": {"www.ebi.ac.uk": 3},
         "spend": {"phases": {"r3d-judging": {"calls": 2, "cost_usd_seat_prices": 0.1, "by_seat": {"j1": {"calls": 1, "cost_usd": 0.05}}}},
                   "total_usd": 0.1}}
    b = prep.block(m)
    check(b.startswith(prep.BEGIN) and b.rstrip().endswith(prep.END) and "box A7 cap $10" in b, "the report block renders")
    r = {"flags": ["MULTI_READOUT"], "derivation": {"suffix": ":p1:c2", "place_rules": {"OBJECT": "LIST_SPLIT"}}}
    check(prep.kind(r) == "PLACE_PART+MULTI_READOUT" and prep.is_multi(r), "kinds of new statements")


# ---------------------------------------------------------------- 9. the panel driver (node)
def test_panel():
    js = ("import('./discovery/mechmap/tools/panel/panel-p3d.mjs').then(m => { const s = m.runSpecs(); "
          "console.log(JSON.stringify({names: Object.keys(s), caps: m.BOX_A7, pid: m.PID_FILE.endsWith('panel-p3d.pid'), "
          "audit: s['s-audit'].mode, judging: s['r3d-judging'].mode})); })")
    r = subprocess.run(["node", "-e", js], cwd=ROOT, capture_output=True, text=True, env=dict(os.environ, MM_RUN="P3D"))
    try:
        o = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        o = {}
    check(o.get("names") == ["readout-review-v4", "r3d-judging", "s-audit", "r3d-diagnostic"]
          and o.get("caps") == {"readout-review-v4": 1, "r3d-judging": 8, "s-audit": 0.5, "r3d-diagnostic": 0.5}
          and o.get("pid") and o.get("audit") == "s-only" and o.get("judging") == "both-s",
          "panel-p3d: runs, box A7 caps (checked against the registry), pid file, S alone in the audit: " + r.stderr[-200:])


def main():
    for t in (test_hashed, test_net, test_places, test_builder, test_table, test_carry, test_gate, test_audit, test_report, test_panel):
        t()
    print(f"{N[0] - len(FAILS)} checks passed, {len(FAILS)} failed")
    print("selftest PASS" if not FAILS else "selftest FAIL")
    sys.exit(0 if not FAILS else 1)


if __name__ == "__main__":
    main()
