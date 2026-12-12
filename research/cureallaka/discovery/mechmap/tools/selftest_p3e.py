"""Offline self-test for the P3e tools (HANDOFF-2026-10-08d T1 s2) on the SYNTHETIC fixtures in tests/p3e/ (and P3a's,
P3b's and P3d's synthetic fixtures in tests/p3a/, tests/p3b/, tests/p3d/, through tools/selftest_p3d.py's helpers).

    py -B discovery/mechmap/tools/selftest_p3e.py      # -> "selftest PASS"

Covers: the hashed tools and existing tracked tool and panel files unchanged; net_p3e (read order p3e -> P3D's view,
writes only to http-p3e, hosts and caps, earlier profiles' install() keeping P3E, no C-side request); the selection
(the rank window 126-375, P3a's and P3c's PMIDs dropped and counted, routing, C-routed papers dropped); the builder's
readout-relation rule in both directions (NECESSARY_FOR and SUFFICIENT_FOR; SAME_DIRECTION -> CONTRIBUTES_TO +1,
OPPOSITE_DIRECTION -> INHIBITS -1; a v1 phrase; a multi phrase; the flag and derivation; validation; other relations
still quarantined; an unflagged statement identical to store r3d's builder; the pre-store probe) and the duplicate rule;
carry-over (identical, defect, missing); the "activity of" rendering (bare ends, not FORMS_COMPLEX / EXPRESSED_IN, a
variable unchanged); the re-render selection; the gate (groups, order new then re-rendered, PROPOSAL, carried rows,
re-rendered rows keeping their store r3d verdicts, cap stop); the S audit (top-up, already-audited items excluded, never
changing an outcome) and the diagnostic's source filter; readout review v5 (candidate exclusions, seeded order, table v4
rebuilt, no table v4 entry changed); the report block; the P3e panel driver's run specs and caps and the extractor's
configuration (node). The network is never used.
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
sys.path.insert(0, os.path.join(MM, "tests", "p3e"))
import selftest_p3d as sd  # noqa: E402  (its helpers; its own checks do not run on import)
import net  # noqa: E402

net.set_offline(True)
import fixtures_p3e as FE  # noqa: E402
import net_p3c  # noqa: E402
import net_p3d  # noqa: E402
import net_p3e  # noqa: E402
import p3d_places as pr  # noqa: E402
import p3e_audit as pa  # noqa: E402
import p3e_report as prep  # noqa: E402
import passb  # noqa: E402
import r3_store as rs  # noqa: E402
import r3d_store as rds  # noqa: E402
import r3e_gate as reg  # noqa: E402
import r3e_select as rsel  # noqa: E402
import r3e_store as res  # noqa: E402
import readout_v4 as rv4  # noqa: E402
import readout_v5 as rv5  # noqa: E402
import s_audit as sa  # noqa: E402
from mmlib import Firewall, load_registry, stmt_id  # noqa: E402

F3, FD = sd.F3, sd.FD
FAILS = []
N = [0]


def check(cond, what):
    N[0] += 1
    if not cond:
        FAILS.append(what)
        print("FAIL:", what)


# ---------------------------------------------------------------- 0. nothing hashed or tracked changed
def test_hashed():
    bad = []
    for d in sorted(os.listdir(os.path.join(MM, "store"))):
        man = rs.read_json(os.path.join(MM, "store", d, "manifest.json"))
        if not man or d == "r3e":
            continue
        for t, h in (man.get("tool_versions_sha256_16") or {}).items():
            p = os.path.join(HERE, t)
            if os.path.exists(p):
                with open(p, "rb") as f:
                    if hashlib.sha256(f.read()).hexdigest()[:16] != h:
                        bad.append(f"{d}:{t}")
    check(not bad, "every tool a store manifest hashes is unchanged: " + ",".join(bad))
    r3d = rs.read_json(os.path.join(MM, "store", "r3d", "manifest.json"))["tool_versions_sha256_16"]
    check({"r3d_store.py", "p3d_places.py", "readout_v4.py", "net_p3d.py"} <= set(r3d), "store r3d hashes its four P3d tools")
    r = subprocess.run(["git", "diff", "--name-only", "HEAD", "--", "discovery/mechmap/tools"], cwd=ROOT, capture_output=True, text=True)
    changed = [x for x in r.stdout.split() if x]
    check(not changed, "no tracked tool or panel file modified: " + ",".join(changed))
    check(set(res.TOOLS) >= set(rds.TOOLS) and {"r3e_store.py", "net_p3e.py", "readout_v5.py"} <= set(res.TOOLS),
          "store r3e hashes store r3d's tools and its own")


# ---------------------------------------------------------------- 1. net_p3e
def test_net():
    check(net_p3e.HOSTS == {"eutils.ncbi.nlm.nih.gov": (2.5, 200), "www.ebi.ac.uk": (1.0, None), "rest.uniprot.org": (1.0, 1000)}
          and net_p3e.DAY_CAPS == {"www.ebi.ac.uk": 1500}, "hosts, spacing and caps as §1.3")
    check(issubclass(net_p3e.DayStop, net_p3d.DayStop), "a P3e DayStop is every earlier DayStop")
    tmp = tempfile.mkdtemp(prefix="mm-p3e-net-")
    saved = (net_p3e.CACHE_P3E, net_p3d.CACHE_P3D)
    try:
        net_p3e.CACHE_P3E, net_p3d.CACHE_P3D = os.path.join(tmp, "e"), os.path.join(tmp, "d")
        url = "https://www.ebi.ac.uk/fix/selftest-p3e"
        check(net_p3e.cached_path("GET", url) is None, "an uncached request has no record")
        pd = net_p3d.cache_path("GET", url)
        os.makedirs(os.path.dirname(pd), exist_ok=True)
        with open(pd, "w", encoding="utf-8") as f:
            json.dump({"status": 200, "body": "d"}, f)
        check(net_p3e.cached_path("GET", url) == pd, "P3D's view is read when http-p3e has nothing")
        pe = net_p3e.cache_path("GET", url)
        check(pe.startswith(os.path.join(tmp, "e")), "P3e writes only to http-p3e")
        os.makedirs(os.path.dirname(pe), exist_ok=True)
        with open(pe, "w", encoding="utf-8") as f:
            json.dump({"status": 200, "body": "e"}, f)
        check(net_p3e.cached_path("GET", url) == pe, "http-p3e is read first")
        net_p3e.install()
        net_p3c.install()
        net_p3d.install()
        check(net.request is net_p3e.request, "an earlier profile's install() keeps P3E")
        check(net.get(url)["body"] == "e", "net.get reads through profile P3E (offline)")
        try:
            net_p3e.request("GET", url, cside=True)
            check(False, "a C-side request is refused")
        except ValueError:
            check(True, "a C-side request is refused")
        try:
            net.get("https://www.ebi.ac.uk/fix/never-cached")
            check(False, "offline, a miss raises CacheMiss")
        except net.CacheMiss:
            check(True, "offline, a miss raises CacheMiss")
    finally:
        net_p3e.CACHE_P3E, net_p3d.CACHE_P3D = saved
        shutil.rmtree(tmp, ignore_errors=True)


# ---------------------------------------------------------------- 2. the selection
def test_selection():
    mesh_c = sorted(Firewall().mesh)[0]

    def records(pm, st):
        out = {}
        for p in pm:
            if p == FE.NO_RECORD:
                continue
            out[p] = {"title": "fix title " + p, "abstract": "" if p == FE.NO_ABSTRACT else "fix abstract", "mesh": [mesh_c] if p == FE.C_ROUTED else []}
        st["records"] = len(out)
        return out
    get = lambda u: {"status": 200, "body": FE.esearch_body(), "fetched": "2026-10-08"}  # noqa: E731
    doc, items = rsel.build(get=get, records=records, p3a_sel=FE.P3A_SEL, p3c_sel=FE.P3C_SEL)
    check(rsel.window([str(i) for i in range(1, 401)]) == [str(i) for i in range(126, 376)], "the window is ranks 126-375")
    check(doc["window"] == 250 and doc["p3a_dropped"] == ["130", "131", "200"] and doc["p3c_dropped"] == ["140", "150"],
          "P3a's PMIDs dropped first, then P3c's, counted: " + json.dumps([doc["p3a_dropped"], doc["p3c_dropped"]]))
    check(doc["kept"] == 245 and doc["kept_pmids"][0] == "126" and doc["kept_pmids"][-1] == "375" and "376" not in doc["kept_pmids"],
          "kept in window order, nothing outside the window")
    check(doc["routing_counts"] == {"B": 242, "C": 1, "NO_RECORD": 1, "NO_ABSTRACT": 1}, "routing: " + json.dumps(doc["routing_counts"]))
    check(doc["n_selected"] == 242 and FE.C_ROUTED not in doc["selected_for_extraction"] and FE.NO_RECORD not in doc["selected_for_extraction"],
          "C-routed, NO_RECORD and NO_ABSTRACT papers are not extracted")
    check(doc["ranks_1_to_125_in_p3c_qf"] == 3, "drift: P3c's QF PMIDs among today's ranks 1-125 (incl. its P3a-dropped)")
    check([x["pmid"] for x in items] == doc["selected_for_extraction"] and set(items[0]) == {"pmid", "title", "abstract"},
          "the extractor's items, in selection order")
    check(not any(k in json.dumps(doc) for k in ("fix title", "fix abstract")), "selection.json holds no text")


# ---------------------------------------------------------------- 3. the builder: readout relations
def builder5(doc=None, mode="build"):
    R = sd.resolver()
    single, multi, amb = rds.table_v4(doc or FE.ns_doc())
    return res.Builder5(R.v1, R, sd.P10, single, amb, {}, multi, pr.PlaceRules(R), mode)


def builder4(doc=None):
    R = sd.resolver()
    single, multi, amb = rds.table_v4(doc or FE.ns_doc())
    return rds.Builder4(R.v1, R, sd.P10, single, amb, {}, multi, pr.PlaceRules(R))


def recs(b, s, pmid="930201"):
    b.start(pmid, {})
    return b.records(s, pmid, "2001-02-03", [], F3.PCLASS)


def test_builder():
    pop = F3.ent("fix neuron", "CELL_POPULATION")
    cases = [("NECESSARY_FOR", "Fix crawling", FE.H, "CONTRIBUTES_TO", "+1", "NECESSITY"),
             ("SUFFICIENT_FOR", "Fix crawling", FE.H, "CONTRIBUTES_TO", "+1", "SUFFICIENCY"),
             ("NECESSARY_FOR", "Fix freezing", FE.D, "INHIBITS", "-1", "NECESSITY"),
             ("SUFFICIENT_FOR", "Fix freezing", FE.D, "INHIBITS", "-1", "SUFFICIENCY"),
             ("NECESSARY_FOR", "fixomotion", FE.H, "CONTRIBUTES_TO", "+1", "NECESSITY")]
    for rel, phrase, cons, want_rel, want_sign, flag in cases:
        s = F3.stmt(pop, rel, F3.ent(phrase, "BEHAVIOUR_MEASURE"), "q")
        out = recs(builder5(), s)
        check(len(out) == 1 and not isinstance(out[0][1], rs.Q), f"{rel} into {phrase!r} is admitted: {out!r}"[:200])
        if len(out) != 1 or isinstance(out[0][1], rs.Q):
            continue
        r = out[0][1]
        check((r["object"]["id"], r["relation"], r["sign"], r.get("flags")) == (cons, want_rel, want_sign, [flag]),
              f"{rel} into {phrase!r}: {r['object']['id']} {r['relation']} {r['sign']} {r.get('flags')}")
        check(r["subject"]["id"] == "CL:9000002", "the population subject resolves (fixture premise)")
        d = r["derivation"]
        check(d["readout_relation"] == rel and d["parent"] is None and d["suffix"] is None and d["content_id"] == r["stmt_id"] == stmt_id(r)
              and d["place_rules"] == {} and d["multi_readout"] is False, f"{rel}: derivation with readout_relation, content id")
        check(not rds.check_record(r) and not rds.check_record(rs.projection(r), True), f"{rel} into {phrase!r} validates")
    # a multi phrase: one copy per construct with its own direction, both flags
    s = F3.stmt(pop, "SUFFICIENT_FOR", F3.ent("Fix twitching", "BEHAVIOUR_MEASURE"), "q")
    out = recs(builder5(), s)
    par = rds.parent_id(s, "930201")
    got = [(r["stmt_id"], r["object"]["id"], r["relation"], r["sign"], r.get("flags")) for _s, r, _n in out]
    check(got == [(par + ":c1", FE.A, "CONTRIBUTES_TO", "+1", ["MULTI_READOUT", "SUFFICIENCY"]),
                  (par + ":c2", FE.D, "INHIBITS", "-1", ["MULTI_READOUT", "SUFFICIENCY"])], "SUFFICIENT_FOR into a multi phrase: " + repr(got))
    check(all(not rds.check_record(r) and r["derivation"]["readout_relation"] == "SUFFICIENT_FOR" for _s, r, _n in out), "multi copies validate")
    # other relations into a behaviour measure stay quarantined; unmapped phrases as before
    s = F3.stmt(pop, "ACTIVATES", F3.ent("Fix crawling", "BEHAVIOUR_MEASURE"), "q")
    (_s, q, _n), = recs(builder5(), s)
    check(isinstance(q, rs.Q) and q.cause == "RELATION", "ACTIVATES into a behaviour measure: RELATION quarantine")
    s = F3.stmt(pop, "NECESSARY_FOR", F3.ent("Fix sneezing", "BEHAVIOUR_MEASURE"), "q")
    (_s, q, _n), = recs(builder5(), s)
    check(isinstance(q, rs.Q) and q.cause == "NO_PHRASE" and q.candidate is None, "build: an unmapped phrase is NO_PHRASE")
    (_s, q, _n), = recs(builder5(mode="pre"), s)
    check(isinstance(q, rs.Q) and q.cause == "NO_PHRASE" and q.candidate == "fix sneezing", "pre: the phrase is probed and a candidate")
    # the same statements through store r3d's builder: quarantined for their relation
    (_s, q, _n), = recs(builder4(), F3.stmt(pop, "NECESSARY_FOR", F3.ent("Fix crawling", "BEHAVIOUR_MEASURE"), "q"))
    check(isinstance(q, rs.Q) and q.cause == "RELATION", "store r3d's builder quarantined them (premise)")
    # untouched statements: the same record as store r3d's builder
    plain = [F3.stmt(F3.ent("Fixadol", "DRUG"), "INCREASES_AMOUNT", F3.ent("Fix crawling", "BEHAVIOUR_MEASURE"), "q"),
             F3.stmt(F3.ent("Fixadol", "DRUG"), "INCREASES_AMOUNT", F3.ent("Fix twitching", "BEHAVIOUR_MEASURE"), "q"),
             F3.stmt(F3.ent("Fixadol", "DRUG"), "INCREASES_AMOUNT", F3.ent("fixamine", "SMALL_MOLECULE", FD.LIST_PLACE, "release"), "q"),
             F3.stmt(pop, "INHIBITS", F3.ent("fixamine", "SMALL_MOLECULE", "fixal striatum", "release"), "q")]
    for s in plain:
        a = [(sfx, r.reason if isinstance(r, rs.Q) else r, n) for sfx, r, n in recs(builder4(), s)]
        b = [(sfx, r.reason if isinstance(r, rs.Q) else r, n) for sfx, r, n in recs(builder5(), s)]
        check(a == b, "a statement the readout-relation rule does not touch is store r3d's record")
    # the duplicate rule
    flagged, plain_r = {"stmt_id": "S-x", "flags": ["NECESSITY"]}, {"stmt_id": "S-x"}
    check(res.admit_action(None, plain_r) == "ADMIT" and res.admit_action(plain_r, flagged) == "DROP"
          and res.admit_action(flagged, plain_r) == "REPLACE" and res.admit_action(plain_r, dict(plain_r)) == "DROP",
          "one stmt_id twice: a flagged statement never displaces an unflagged one")
    check(res.ns_signed("SAME_DIRECTION") == ("CONTRIBUTES_TO", "+1") and res.ns_signed("OPPOSITE_DIRECTION") == ("INHIBITS", "-1"),
          "C6: the signs")


# ---------------------------------------------------------------- 4. carry-over
def test_carry():
    a = {"stmt_id": "S-a", "relation": "X"}
    b = {"stmt_id": "S-b", "relation": "Y"}
    co = res.carry_doc([a, b, {"stmt_id": "S-new"}], r3d_proj=[a, b])
    check(co["identical"] == 2 and co["defects"] == 0 and co["new_in_r3e"] == 1, "carry-over: every store r3d statement identical")
    co = res.carry_doc([a, dict(b, flags=["NECESSITY"])], r3d_proj=[a, b])
    check(co["defects"] == 1 and co["defect_ids"] == ["S-b"], "a changed record is a defect")
    co = res.carry_doc([a], r3d_proj=[a, b])
    check(co["defects"] == 1, "a missing record is a defect")


# ---------------------------------------------------------------- 5. the rendering
def test_render():
    ents = {"CL:9000002": {"id": "CL:9000002", "kind": "CELL_POPULATION", "label": "fix neuron"},
            "UBERON:9000001": {"id": "UBERON:9000001", "kind": "REGION", "label": "fixal striatum"}}
    R = reg.Render3(ents, None)
    text = "Fix neurons in the fixal striatum drive fix crawling."

    def st(sub, rel, obj, names=None):
        r = FE.proj("S-r", sub, rel, obj)
        R.set_mentions(r, {"names": names or {}})
        return R.statement(r, text)
    s1 = st("CL:9000002", "CONTRIBUTES_TO", FE.H, {"SUBJECT": "Fix neurons"})
    check(s1.startswith('activity of fix neuron ("Fix neurons") —CONTRIBUTES_TO→ '), "a bare population subject reads 'activity of': " + s1)
    s2 = st("CL:9000002", "PROJECTS_TO", "UBERON:9000001")
    check(s2.startswith("activity of fix neuron") and "→ activity of fixal striatum" in s2, "both bare ends read 'activity of': " + s2)
    s3 = st("CL:9000002", "EXPRESSED_IN", "UBERON:9000001")
    check("activity of" not in s3, "EXPRESSED_IN keeps the bare names (C7): " + s3)
    s4 = st("CL:9000002", "FORMS_COMPLEX", "UBERON:9000001")
    check("activity of" not in s4, "FORMS_COMPLEX keeps the bare names (C7)")
    s5 = st("var:CL:9000002|UBERON:9000001|activity", "CONTRIBUTES_TO", FE.H)
    check(not s5.startswith("activity of") and " activity in " in s5, "a variable renders as before: " + s5)
    base = reg.rbg.Render2(ents, None)
    r = FE.proj("S-r", "construct:fix-aversion", "CONTRIBUTES_TO", FE.H)
    base.set_mentions(r, {"names": {}})
    R.set_mentions(r, {"names": {}})
    check(R.statement(r, text) == base.statement(r, text), "a statement with no bare end renders as P3c's")
    check(reg.shows_activity(FE.R3D[0]) and not reg.shows_activity(FE.R3D[4]) and not reg.shows_activity(FE.R3D[5]),
          "shows_activity: bare yes, EXPRESSED_IN no, variable no")


# ---------------------------------------------------------------- 6. the re-render selection and the gate
def test_gate():
    rr = reg.rerender_ids(FE.R3D, FE.R3D_GATE)
    check(rr == ["S-rr-sign", "S-rr-text"], "re-rendered: NOT_CLEARED with NOT_IN_TEXT or WRONG_SIGN and a changed rendering: " + repr(rr))
    groups = {r["stmt_id"]: reg.group_of(r) for r in FE.R3E_NEW}
    check(groups == {"S-n-drug": 3, "S-n-nodrug": 2, "S-n-pop": 1, "S-n-ns": 1, "S-n-prop": 1}, "groups: " + repr(groups))
    rows = FE.R3D + FE.R3E_NEW
    held = {r["stmt_id"] for r in FE.R3D}
    order = reg.judging_order(rows, held, rr)
    got = [(k, r["stmt_id"]) for k, r in order]
    check(got == [("NEW", "S-n-ns"), ("NEW", "S-n-pop"), ("NEW", "S-n-nodrug"), ("NEW", "S-n-drug"),
                  ("RERENDER", "S-rr-sign"), ("RERENDER", "S-rr-text")],
          "order: new FINDINGs by group and stmt_id, then the re-rendered by group and stmt_id: " + repr(got))
    try:
        reg.judging_order(FE.R3E_NEW, held, rr)
        check(False, "a re-rendered statement missing from store r3e is an error")
    except ValueError:
        check(True, "a re-rendered statement missing from store r3e is an error")
    tracked = [{"item_id": reg.item_id(r["stmt_id"]) if k == "NEW" else reg.rerender_item_id(r["stmt_id"]), "stmt_id": r["stmt_id"], "kind": k}
               for k, r in order]
    check(len({t["item_id"] for t in tracked}) == len(tracked) and tracked[-1]["item_id"].startswith("R3E-RR-"), "item ids distinct")
    ver = [{"item_id": tracked[0]["item_id"], "final_state": "CLEARED", "problems": ["NONE", "NONE"],
            "j1": {"raw": "SUPPORTED"}, "j2": {"filtered": True}, "s": {"raw": "SUPPORTED"}},
           {"item_id": tracked[1]["item_id"], "final_state": "NOT_CLEARED", "problems": ["WRONG_ENTITY", "NONE"],
            "j1": {"raw": "NOT_SUPPORTED"}, "j2": {"raw": "SUPPORTED"}},
           {"item_id": tracked[4]["item_id"], "final_state": "CLEARED", "problems": ["NONE", "NONE"],
            "j1": {"raw": "SUPPORTED"}, "j2": {"raw": "SUPPORTED"}}]
    g = {x["stmt_id"]: x for x in reg.gate_rows(rows, FE.R3D_GATE, tracked, ver, "CAP_REACHED")}
    old = {x["stmt_id"]: x for x in FE.R3D_GATE}
    check(all(g[s] == old[s] for s in ("S-rr-state", "S-rr-cleared", "S-rr-expr", "S-rr-var", "S-rr-prop")),
          "a store r3d statement not re-rendered carries its gate row unchanged")
    t = g["S-rr-sign"]
    check(t["source"] == "P3E_RERENDER" and t["outcome"] == "CLEARED" and t["verdicts"] == ["SUPPORTED", "SUPPORTED", None]
          and t["r3d_outcome"] == "NOT_CLEARED" and t["r3d_verdicts"] == old["S-rr-sign"]["verdicts"]
          and t["r3d_problems"] == old["S-rr-sign"]["problems"] and t["r3d_source"] == "P3D",
          "a re-rendered statement: the new verdicts decide; the earlier ones stay on record")
    check(g["S-rr-text"]["outcome"] == "NOT_JUDGED" and g["S-rr-text"]["reason"] == "CAP" and g["S-rr-text"]["r3d_outcome"] == "NOT_CLEARED"
          and g["S-rr-text"]["r3d_verdicts"] == old["S-rr-text"]["verdicts"],
          "a re-rendered statement the cap left: NOT_JUDGED:CAP, earlier outcome on record")
    check(g["S-n-ns"]["outcome"] == "CLEARED" and g["S-n-ns"]["verdicts"] == ["SUPPORTED", "FILTERED", "SUPPORTED"]
          and prep.rule_of(g["S-n-ns"]) == "J1_AND_S", "J1 and S where J2 was filtered")
    check(g["S-n-pop"]["outcome"] == "NOT_CLEARED" and g["S-n-drug"]["reason"] == "CAP" and g["S-n-nodrug"]["reason"] == "CAP",
          "NOT_CLEARED; the cap stop leaves the later items NOT_JUDGED:CAP")
    check(g["S-n-prop"]["reason"] == "PROPOSAL" and g["S-n-prop"]["source"] == "P3E", "a PROPOSAL is not judged")
    g2 = {x["stmt_id"]: x for x in reg.gate_rows(rows, FE.R3D_GATE, tracked, ver[:1], "INCOMPLETE")}
    check(g2["S-n-pop"]["reason"] == "NOT_REACHED" and g2["S-rr-text"]["reason"] == "NOT_REACHED", "another stop: NOT_REACHED")
    # the audit never changes an outcome
    before = reg.gate_rows(rows, FE.R3D_GATE, tracked, ver, "CAP_REACHED")
    audit = pa.audit_report([{"item_id": tracked[1]["item_id"], "stratum": "J2_SUPPORTED", "source": "P3E", "j1": "NOT_SUPPORTED", "j2": "SUPPORTED"}],
                            [{"item_id": tracked[1]["item_id"], "s": {"verdict": "SUPPORTED"}}], [([], [])])
    after = reg.gate_rows(rows, FE.R3D_GATE, tracked, ver, "CAP_REACHED")
    check(before == after and audit["s_answered"] == 1, "the S audit changes no outcome")
    check(pa.AUDIT_DIR != reg.RUN_DIR and os.path.basename(reg.RUN_DIR) == "r3-judging", "the gate reads only the judging run's verdicts")


# ---------------------------------------------------------------- 7. the S audit draw and the diagnostic filter
def test_audit():
    e = sd.pool_rows("E", 40, 10, "P3E")
    t = sd.pool_rows("D", 40, 40, "P3D")
    already = {f"D-{i:03d}" for i in list(range(0, 20)) + list(range(40, 50))}
    sup, non = pa.draw(e, t, already)
    check(len(sup) == 30 and all(r[0] == "P3E" for r in sup), "J2 SUPPORTED: 30 from P3e's judging")
    check(len(non) == 30 and sum(r[0] == "P3E" for r in non) == 10 and sum(r[0] == "P3D" for r in non) == 20,
          "a short P3e stratum is topped up from the earlier judging")
    check(not ({r[1]["item_id"] for r in non} & already), "items an earlier audit drew are never drawn again")
    sup2, non2 = pa.draw(e, t, already)
    check([r[1]["item_id"] for r in sup + non] == [r[1]["item_id"] for r in sup2 + non2], "the draw is seeded")
    items, _tr = sa.audit_items(sup, non)
    check(items[0] == sup[0][2], "each audit item is the judged item itself")
    gate = [{"stmt_id": "S-1", "outcome": "CLEARED", "source": "P3E"}, {"stmt_id": "S-2", "outcome": "CLEARED", "source": "P3D"},
            {"stmt_id": "S-3", "outcome": "NOT_CLEARED", "source": "P3E"}, {"stmt_id": "S-4", "outcome": "CLEARED", "source": "P3E_RERENDER"}]
    got = pa.newly_cleared([{"stmt_id": f"S-{i}"} for i in range(1, 5)], gate)
    check([r["stmt_id"] for r in got] == ["S-1", "S-4"], "the diagnostic draws only from statements newly CLEARED in P3e")
    check((pa.AUDIT_SEED, pa.DIAG_SEED) == (20261085, 20261086), "seeds as P7")


# ---------------------------------------------------------------- 8. readout review v5
def test_readouts():
    cons = rv5.rv3.constructs_order()
    c0, c1 = cons[0], cons[1]
    v2 = FE.review("V2", [("fix shaking", c0, "SAME_DIRECTION", True)] + [("fix rolling", c, None, True) for c in cons])
    v3 = FE.review("V3", [("fix pacing", c0, None, True), ("fix pacing", c1, None, False)])
    v4 = FE.review("V4", [("fix pacing", c1, None, True)])
    reviews = [("v2", *v2), ("v3", *v3), ("v4", *v4)]
    per = []
    for src, tr, ve in reviews:
        done = {v["item_id"] for v in ve}
        p, _ = rv5.rv3.entered_pairs([x for x in tr if x["item_id"] in done], ve)
        per.append((src, p))
    v4_doc = rv4.table_doc({}, per, None, cons)
    pre = [{"run": "P3E", "reason": "UNMAPPED_READOUT", "cause": "NO_PHRASE", "candidate": ph, "pmid": pm}
           for ph, pm in (("fix shaking", "1"), ("fix rolling", "1"), ("fix pacing", "2"), ("fix pacing", "3"),
                          ("fix wobbling", "4"), ("fix jumping", "5"))]
    pre.append({"run": "P3C", "reason": "UNMAPPED_READOUT", "cause": "NO_PHRASE", "candidate": "fix crouching", "pmid": "6"})
    pre.append({"run": "P3E", "reason": "UNMAPPED_READOUT", "cause": "NO_PHRASE", "candidate": None, "pmid": "7"})
    doc = rv5.candidates_doc(pre, reviews, v4_doc, {"ambiguous": []}, {"ambiguous": []}, fw=Firewall({"schema": "x", "patterns": [], "mesh_descriptors": []}))
    c = doc["counts"]
    phr = {x["phrase"]: x for x in doc["new"]}
    check(set(phr) == {"fix pacing", "fix wobbling", "fix jumping"}, "candidates: P3e's probed phrases only: " + repr(sorted(phr)))
    check(c["excluded_table_v4_or_ambiguous_phrase"] == 1 and c["excluded_judged_all_seven"] == 1, "exclusions counted: " + json.dumps(c))
    check(phr["fix pacing"]["constructs"] == cons[2:] and phr["fix pacing"]["judged_in_part_before"] and phr["fix pacing"]["statements"] == 2
          and phr["fix pacing"]["pmids"] == 2, "a phrase judged in part: only the constructs no review judged")
    check(phr["fix jumping"]["constructs"] == cons, "a new phrase: all seven constructs")
    doc2 = rv5.candidates_doc(pre, reviews, v4_doc, {"ambiguous": []}, {"ambiguous": []}, fw=Firewall({"schema": "x", "patterns": [], "mesh_descriptors": []}))
    check([x["phrase"] for x in doc["new"]] == [x["phrase"] for x in doc2["new"]], "the order is seeded")
    items, tracked = rv5.build_items(doc, fw=Firewall({"schema": "x", "patterns": [], "mesh_descriptors": []}))
    check(len(items) == c["new_items"] and items[0]["task"] == "readout-review-v2" and set(items[0]["slots"]) == {"MEASURE", "CONSTRUCT_NAME", "CONSTRUCT_DEFINITION"},
          "one item per (phrase, construct), task readout-review-v2")
    ph = [t["phrase"] for t in tracked]
    check(all(ph[i] == ph[i - 1] or ph[i] not in ph[:i] for i in range(1, len(ph))), "all items of a phrase together")
    # table v5: the v5 entries added, no v4 entry changed; a multi entry with the multi-construct rule
    v5_tr = [t for t in tracked if t["phrase"] in ("fix jumping", "fix wobbling")]
    v5_ve = []
    for t in v5_tr:
        if t["phrase"] == "fix jumping" and t["construct"] == c0:
            v5_ve.append({"item_id": t["item_id"], "j1": {"raw": "OPPOSITE_DIRECTION"}, "j2": {"raw": "OPPOSITE_DIRECTION"}})
        elif t["phrase"] == "fix wobbling" and t["construct"] in (c0, c1):
            v5_ve.append({"item_id": t["item_id"], "j1": {"raw": "SAME_DIRECTION"}, "j2": {"filtered": True}, "s": {"raw": "SAME_DIRECTION"}})
        else:
            v5_ve.append({"item_id": t["item_id"], "j1": {"raw": "UNRELATED"}, "j2": None})
    t5 = rv5.table_doc_v5(reviews, v5_tr, v5_ve, v4_doc, v1_cleared={}, constructs=cons)
    rows5 = {(r["phrase"], r["construct"], r["direction"], r["source"]) for r in t5["table"]}
    check(("fix jumping", c0, "OPPOSITE_DIRECTION", "v5") in rows5 and all((r["phrase"], r["construct"], r["direction"], r["source"]) in rows5 for r in v4_doc["table"]),
          "table v5: the v5 row added, every v4 row kept")
    m = [x for x in t5["multi"] if x["phrase"] == "fix wobbling"]
    check(len(m) == 1 and [y["construct"] for y in m[0]["constructs"]] == sorted([c0, c1]), "a v5 phrase entered twice is a multi entry")
    check(t5["counts"]["v5_pairs_entered"] == 3 and t5["counts"]["v5_rows"] == 1 and t5["counts"]["v5_multi_phrases"] == 1, "v5 counts")
    bad = copy.deepcopy(v4_doc)
    bad["table"].append({"phrase": "fix ghost", "construct": c0, "direction": "SAME_DIRECTION", "source": "v4"})
    try:
        rv5.table_doc_v5(reviews, v5_tr, v5_ve, bad, v1_cleared={}, constructs=cons)
        check(False, "a table v4 that the verdicts do not give is an error")
    except ValueError:
        check(True, "a table v4 that the verdicts do not give is an error")


# ---------------------------------------------------------------- 9. the report block
def test_report():
    m = {"selection": None, "readouts": None, "store_r3e": None, "gate": None, "s_audit": None, "diagnostic": None,
         "requests_per_host": {"eutils.ncbi.nlm.nih.gov": 3},
         "spend": {"phases": {"r3e-judging": {"calls": 2, "cost_usd_seat_prices": 0.1, "by_seat": {"j1": {"calls": 1, "cost_usd": 0.05}}}},
                   "panels_total_usd": 0.1, "extraction_usd": 1.0, "total_usd": 1.1}}
    b = prep.block(m)
    check(b.startswith(prep.BEGIN) and b.rstrip().endswith(prep.END) and "box A10 cap $9" in b and "box E5 cap $7" not in b.split("Spend, P3e")[0],
          "the report block renders")
    r = FE.proj("S-x", "CL:9000002", "CONTRIBUTES_TO", FE.H, flags=["MULTI_READOUT", "NECESSITY"])
    check(prep.is_multi(r) and prep.ns_flag(r) == "NECESSITY" and prep.activity_subject(r) == "BARE" and prep.transition(r) == "L3>L6",
          "kinds and the activity-into-construct subject")
    v = FE.proj("S-y", "var:CL:9000002|UBERON:9000001|activity", "CONTRIBUTES_TO", FE.H)
    check(prep.activity_subject(v) == "VAR" and prep.activity_subject(FE.proj("S-z", "uniprot:P9FIX1", "CONTRIBUTES_TO", FE.H)) is None,
          "a population's own activity variable; a protein is not")


# ---------------------------------------------------------------- 10. the panel driver and the extractor (node)
def test_node():
    js = ("Promise.all([import('./discovery/mechmap/tools/panel/panel-p3e.mjs'), import('./discovery/mechmap/tools/panel/r3e_extract.mjs')])"
          ".then(([m, x]) => { const s = m.runSpecs(); const c = x.extractorConfigE(); "
          "console.log(JSON.stringify({names: Object.keys(s), caps: m.BOX_A10, total: m.BOX_A10_TOTAL, pid: m.PID_FILE.endsWith('panel-p3e.pid'), "
          "audit: s['s-audit'].mode, judging: s['r3e-judging'].mode, readout: s['readout-review-v5'].task, "
          "seed: c.seed, model: c.model, cap: x.CAP_USD, xpid: x.PID_FILE.endsWith('extract-p3e.pid'), out: x.OUT_DIR.replace(/\\\\/g, '/').endsWith('work/p3e/extract')})); })")
    r = subprocess.run(["node", "-e", js], cwd=ROOT, capture_output=True, text=True, env=dict(os.environ, MM_RUN="P3E"))
    try:
        o = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        o = {}
    check(o.get("names") == ["readout-review-v5", "r3e-judging", "s-audit", "r3e-diagnostic"]
          and o.get("caps") == {"readout-review-v5": 2, "r3e-judging": 6, "s-audit": 0.5, "r3e-diagnostic": 0.5} and o.get("total") == 9
          and o.get("pid") and o.get("audit") == "s-only" and o.get("judging") == "both-s" and o.get("readout") == "readout-review-v2",
          "panel-p3e: runs, box A10 caps (checked against the registry), pid file, S alone in the audit: " + r.stderr[-300:])
    check(o.get("seed") == 20261081 and o.get("cap") == 7 and o.get("xpid") and o.get("out") and "fable" not in str(o.get("model")).lower(),
          "r3e_extract: seed 20261081, box E5 $7, its own pid and output directory, no Fable")


def main():
    for t in (test_hashed, test_net, test_selection, test_builder, test_carry, test_render, test_gate, test_audit, test_readouts,
              test_report, test_node):
        t()
    print(f"{N[0] - len(FAILS)} checks passed, {len(FAILS)} failed")
    print("selftest PASS" if not FAILS else "selftest FAIL")
    sys.exit(0 if not FAILS else 1)


if __name__ == "__main__":
    main()
