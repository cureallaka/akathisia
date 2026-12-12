"""P5p validation layer self-test on SYNTHETIC worlds (engine/val1/fixtures/cases.json and engine v5's to v8's fixtures;
HANDOFF-2026-10-11 T2). No network, no store read, no real-graph result; the registered rules come from
registry/vocab-v3.json and templates-v3.json; writes only to a temp dir.

    py -B discovery/mechmap/engine/val1/selftest.py      # -> "selftest PASS (n checks)", else the failed checks and exit 1

Covers: the statistic equal to full enumeration (engine v8's count_stratum on every stratum) on every world - cycles,
the hop cap, a context-rule exclusion, a state rule, several lanes; roles (precedence, MIXED_EVIDENCE on both sides);
E_neg; N1 (degrees per class, fixed L0 -> L1 edges, no self-loop or duplicate, same seed same network); N2 (within
bins, reproducible); N3 (window widening, recorded width); percentiles (ties against the candidate); gates G1, G3,
G4, G5, G6, G10 and G11 each PASS, FAIL and UNASSESSABLE on some world, G2 and G9 always UNASSESSABLE, G8 never FAIL;
the shortlist (BRIDGE_STABLE, BRIDGE_DEPENDENT, NO_CANDIDATE); the time slice (cutoff, undated counted, held-out start
steps kept); V-A (frame equal to enumeration, same seed same sample); the stop line (each criterion alone); the report.
P5o (validation-amendment-1, HANDOFF-2026-10-11b P2): OTHER classes never count for G5 or the two-class criterion; N1 in
seed order under the wall-time guard (the late network discarded, N1_INFEASIBLE below the minimum, a resumed process
keeps the stop, a cut cache line rebuilt from its seed); each network's UNVERIFIED count; the registered build
reproducible and its --check finding a changed network; the slice metric and its nulls; slice roles (I9-17); the
counts read from the registered counts file only.
"""
import collections
import json
import os
import random
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import val1path  # noqa: E402  (first: the import path)
import graph8  # noqa: E402
from graph import node_kind  # noqa: E402
from levels2 import Levels2  # noqa: E402
from search import INF  # noqa: E402
from starts3 import Start3  # noqa: E402
import vstat as V  # noqa: E402
import nulls as NU  # noqa: E402
import gates as G  # noqa: E402
import tslice as TS  # noqa: E402
import roles as RO  # noqa: E402

st8 = val1path.load("selftest8", os.path.join(val1path.V8, "selftest.py"))
st5 = st8.st5
VOCAB, TEMPL = st5.VOCAB, st5.TEMPL
CASES = json.load(open(os.path.join(HERE, "fixtures", "cases.json"), encoding="utf-8"))
VAL_WORLDS = [k for k in CASES if not k.startswith("_")]
for _k in VAL_WORLDS:
    st5.V5[_k] = dict(CASES[_k], bridge=CASES["_bridge"])
BRIDGE = CASES["_bridge"]
ENDS_VAL = val1path.run2.ends_of(BRIDGE)
FAILED = []
N = [0]


def ok(cond, msg):
    N[0] += 1
    if not cond:
        FAILED.append(msg)


def eq(a, b, msg):
    ok(a == b, f"{msg}: got {a!r}, expected {b!r}")


# ---------------------------------------------------------------- worlds
def world(name):
    inp = st5.world(name)
    for c, rec in zip(st5.V5[name]["statements"], inp.records):
        if c.get("onset"):
            rec["timescale"]["onset"] = c["onset"]
        if c.get("pub"):
            rec["evidence"]["published"] = c["pub"]
    return inp


def build(name, rule=None, pass_no=None, classes=None):
    """(searcher, graph, levels, starts, ends) for a val world or an engine world."""
    if name in VAL_WORLDS:
        inp = world(name)
        g = graph8.Graph8(inp, pass_no or 2, classes or {})
        ends = ENDS_VAL
        starts = [Start3(q, s, d, 0, binds={}) for d, q, s in CASES[name]["starts"]]
    else:
        inp = st5.world(name)
        g = graph8.Graph8(inp, pass_no or 1, classes if classes is not None else (st8.V7_CLASSES if name == "v7_ts" else {}))
        ends = st8.WORLDS[name][1]
        starts = [st5.drug_start(d) for d in st8.WORLDS[name][0]]
    lv = Levels2(VOCAB, TEMPL)
    sr = V.Searcher9(g, lv, set(ends), rule=rule)
    return sr, g, lv, starts, ends


def static_candidate(node):
    k = node_kind(node)
    if k == "VAR":
        return Levels2(VOCAB, TEMPL).var_level(node) in (3, 4)
    return k in V.CAND_KINDS


def enumerate_facts(sr, st):
    """Full enumeration: every stratum's simple paths by engine v8's count_stratum (must finish). Returns
    (node facts {(node, end, net class): min hops}, lanes {(node, end, net class): lanes}, end facts, stmt_ids)."""
    nf, lanes, ef, sids = {}, collections.defaultdict(set), {}, set()
    if st.node in sr.ends:
        return nf, lanes, ef, sids
    pg = sr.product(st)
    for key in pg.keys:
        rem, _ = sr.to_key(pg, key)
        if rem.get(0, INF) > sr.hop_cap:
            continue
        groups, finished, _n = sr.count_stratum(st, pg, key, rem)
        assert finished, "enumeration past the bound on a synthetic world"
        end, _cls, net, lane = key
        nc = V.net_class(net)
        for mk, (hops, seq) in groups.items():
            ef[(end, nc)] = min(ef.get((end, nc), INF), hops)
            for s in seq:
                sids.update(x for x in s.split(",") if x)
            for v in mk[0][:-1]:
                if static_candidate(v) and not (v == st.node and st.level == 0):
                    k = (v, end, nc)
                    nf[k] = min(nf.get(k, INF), hops)
                    lanes[k].add(lane)
    return nf, lanes, ef, sids


def stat_facts(r):
    nf = {(v, e, n): w[0] for v, per in r.nodes.items() for (e, n), w in per.items()}
    lanes = {k: set(v) for k, v in r.lanes.items() if v}
    ef = {k: w[0] for k, w in r.ends.items()}
    return nf, lanes, ef


ENGINE_WORLDS = ["v5_bare", "v5_region", "v5_sn", "v6_ladder", "v6_via", "v7_ts", "v8_ctx"]


def check_statistic():
    worlds = [(w, None) for w in ENGINE_WORLDS + VAL_WORLDS] + [("v8_ctx", "RULE")]
    seen_lanes, cyc, excluded = set(), 0, 0
    for name, rk in worlds:
        rule = st8.fixture_rule() if rk else None
        sr, g, lv, starts, ends = build(name, rule=rule)
        for st in starts:
            nf, lanes, ef, _s = enumerate_facts(sr, st)
            r = V.reach_start(sr, st)
            snf, slanes, sef = stat_facts(r)
            tag = f"{name}{'+rule' if rk else ''} {st.node} {st.state}"
            eq(sorted(snf), sorted(nf), f"statistic = enumeration (node, end, sign) on {tag}")
            eq(snf, nf, f"statistic = enumeration shortest hops on {tag}")
            eq({k: sorted(v) for k, v in slanes.items()}, {k: sorted(v) for k, v in lanes.items()},
               f"statistic = enumeration lanes on {tag}")
            eq(sef, ef, f"statistic = enumeration end reach on {tag}")
            eq(len(r.unverified), 0, f"no unverified node on {tag}")
            seen_lanes |= {la for v in lanes.values() for la in v}
            cyc += r.searches
        if rk:
            sr0, *_rest = build(name)
            n_with = sum(len(V.reach_start(sr, s).nodes) for s in starts)
            n_without = sum(len(V.reach_start(sr0, s).nodes) for s in starts)
            excluded = n_without - n_with
    ok(len(seen_lanes) >= 2, f"two or more lanes seen across the worlds: {sorted(seen_lanes)}")
    ok(cyc > 0, "a fallback search ran (a shortest walk revisited a node) on some world")
    ok(excluded > 0, "the context rule removes some candidate on v8_ctx")
    # the hop cap: no node of the long chain beyond the cap is a candidate
    sr, g, lv, starts, ends = build("val_long")
    r = V.reach_start(sr, starts[0])
    eq(sorted(v for v in r.nodes if v.startswith("uniprot:T-L")), ["uniprot:T-L1", "uniprot:T-L2"],
       "hop cap: only L1 and L2 of the long chain reach a construct (through MS)")
    # the cycle: P2 is reached and is a candidate
    sr, g, lv, starts, ends = build("val_cycle")
    r = V.reach_start(sr, starts[0])
    ok("uniprot:T-P2" in r.nodes and "uniprot:T-P1" in r.nodes, "cycle: P1 and P2 are candidates")


# ---------------------------------------------------------------- a val world's context
def ctx_of(name, rule=None):
    sr, g, lv, starts, ends = build(name, rule=rule)
    reaches = [V.reach_start(sr, st) for st in starts]
    case = CASES[name]
    labels = {d: set(r) for d, r in case["labels"].items()}
    trig = case["trig"]
    msets = V.mapping_sets(BRIDGE)
    cands = V.candidates_of(reaches, msets)
    R = V.per_drug(reaches)
    comps = V.components(R, labels, trig, msets, cands)
    c = G.Ctx(reaches, labels, trig, msets, cands, comps, g, lv, sr, rule, case["class_members"])
    return c, R


H, Q, KR, D2, R2, H3 = "uniprot:T-H", "uniprot:T-Q", "uniprot:T-KR", "uniprot:P14416", "uniprot:T-R2", "uniprot:T-H3"
M, NN, P = "var:CL:T-M|CL:T-M|activity", "var:CL:T-N|CL:T-N|activity", "var:CL:T-P|CL:T-P|activity"
C1, C2, TR, TR2, TR3, K, A = ("chembl:T-C1", "chembl:T-C2", "chembl:T-TR", "chembl:T-TR2", "chembl:T-TR3", "chembl:T-K",
                              "chembl:T-A")


def check_roles_and_components():
    roles, kept, out, flags = RO.precedence({"CONTROL_CAUSE"}, {("CAUSE", "CHEBI:48561")})
    eq((roles, out), ({"CONTROL_CAUSE"}, {("CAUSE", "CHEBI:48561")}), "precedence: a drug-level control outranks its class")
    roles, kept, out, flags = RO.precedence({"TREAT"}, {("CAUSE", "CHEBI:48561"), ("CONTROL_TREAT", "CHEBI:48873")})
    eq((roles, len(out)), ({"TREAT"}, 2), "precedence: a drug-level TREAT outranks both class roles")
    roles, kept, out, flags = RO.precedence(set(), {("CAUSE", "CHEBI:48561")})
    eq(roles, {"CAUSE"}, "precedence: a class member with no fact of its own takes the class role")
    roles, kept, out, flags = RO.precedence({"CAUSE"}, {("CAUSE", "CHEBI:48561")})
    eq((roles, out, kept), ({"CAUSE"}, set(), {("CAUSE", "CHEBI:48561")}), "precedence: an agreeing class role is kept")
    roles, kept, out, flags = RO.precedence({"TREAT", "CONTROL_TREAT"}, ())
    eq((roles, flags), ({"TREAT", "CONTROL_TREAT"}, ["MIXED_EVIDENCE"]), "MIXED_EVIDENCE: both roles kept, flagged")
    roles, kept, out, flags = RO.precedence(set(), {("CAUSE", "a"), ("CONTROL_TREAT", "b")})
    eq((roles, flags), ({"CAUSE", "CONTROL_TREAT"}, ["MULTI_CLASS_ROLE"]), "two class roles both kept")
    c, R = ctx_of("val_g")
    eq(sorted(c.cands), sorted([D2, R2, H, H3, Q, KR, M, NN, P]), "val_g candidates")
    row = c.comps[(H, "ALL_M1")]
    eq((row["E_cause"], row["E_cause_drugs"], row["E_cause_classes"], row["E_cause_two_class_breadth"]),
       (2, [C1, C2], ["X1", "X2"], True), "E_cause at H: two drugs, two classes")
    eq(row["E_cause_by_c_term"], {"c:objective-restless-movement": 2, "c:relief-by-movement": 0, "c:subjective-restlessness": 2},
       "E_cause at H by C-term")
    eq((row["E_treat_drugs"], row["E_neg_drugs"], row["treat_control_drugs"]), ([TR], [K], [A, TR]),
       "E_treat, E_neg (a control reaching H with the causal sign), treat_control at H")
    ok(TR in row["E_treat_drugs"] and TR in row["treat_control_drugs"], "MIXED_EVIDENCE drug counted on both sides")
    eq((row["E_cause_unsigned"], row["ambiguity_drugs"]), (2, [C1]), "unsigned (NECESSARY_FOR to relief) and ambiguity at H")
    rq = c.comps[(Q, "ALL_M1")]
    eq((rq["E_cause_drugs"], rq["E_cause_classes"], rq["E_cause_two_class_breadth"], rq["E_treat_drugs"]),
       ([C2], ["X2"], False, [TR]), "Q: one CAUSE drug (ACUTE X2, EARLY_WITHDRAWAL NONE), TR treats through it")
    rk = c.comps[(KR, "ALL_M1")]
    eq((rk["E_cause"], rk["E_neg"]), (0, 1), "KR: E_neg only")
    eq(c.comps[(H, "relief:M2")]["E_cause_unsigned"], 0, "the unsigned step reaches relief M1 only")
    ex = V.exemplars(c.sr, c.reaches, c.labels, c.msets, {H: "PROTEIN"}, c.graph)
    e = ex[(H, "ALL_M1")]["E_cause"]["drugs"]
    eq(sorted(e), [C1, C2], "exemplars: one per supporting drug")
    ok(all(H in x["nodes"] and x["end"] in ("construct:T-S1", "construct:T-O1") for x in e.values()), "exemplars pass H")
    eq(e[C1]["state_profile"]["states"], ["ACUTE"], "C1's causal support at H is ACUTE only")
    ok(V.two_class_breadth({(C1, "X1"), (C2, "X2")}) and not V.two_class_breadth({(C1, "X1"), (C1, "X2")})
       and V.two_class_breadth({(C1, "X1"), (C1, "X2"), (C2, "X1")}) and not V.two_class_breadth({(C1, "X1"), (C2, "NONE")}),
       "two-class breadth needs two distinct drugs (I9-9)")


def check_nulls():
    sr, g, lv, starts, ends = build("val_g")
    keys0 = sorted(NU.distinct_edges(g))
    sig0 = NU.degree_signature(g, lv)
    _gr, cls, fixed = NU.classes_of(g, lv)
    g2, info = NU.rewired_graph(g, lv, NU.rng_for(NU.N1_SEED, 0))
    eq(sorted(NU.distinct_edges(g)), keys0, "N1: the original graph is unchanged")
    eq(NU.degree_signature(g2, lv), sig0, "N1: degree sequences preserved per class (val_g)")
    k2 = set(NU.distinct_edges(g2))
    ok(fixed <= k2, "N1: L0 -> L1 edges fixed")
    ok(all(a != b for a, b, _r in k2), "N1: no self-loop")
    eq(len(k2), len(keys0), "N1: no duplicate (subject, object, relation)")
    spec = {"0>1|-1": 30, "0>2|+1": 10, "2>2|+1": 120, "2>2|-1": 80, "2>3|+1": 60, "3>3|+1": 40, "3>4|-1": 30, "3>6|+1": 25,
            "4>6|+1": 20}
    sg = NU.synthetic_graph(lv, spec, {"D": 15, "P": 60, "C": 25, "R": 12, "W": 2, "K": 6}, seed=1)
    sig = NU.degree_signature(sg, lv)
    _gr, scls, sfixed = NU.classes_of(sg, lv)
    r1, i1 = NU.rewired_graph(sg, lv, NU.rng_for(NU.N1_SEED, 3))
    r2, i2 = NU.rewired_graph(sg, lv, NU.rng_for(NU.N1_SEED, 3))
    r3, _i3 = NU.rewired_graph(sg, lv, NU.rng_for(NU.N1_SEED, 4))
    eq(NU.degree_signature(r1, lv), sig, "N1: degree sequences preserved per class (synthetic graph)")
    ok(sfixed <= set(NU.distinct_edges(r1)), "N1: L0 -> L1 edges fixed (synthetic graph)")
    ok(all(a != b for a, b, _r in NU.distinct_edges(r1)), "N1: no self-loop (synthetic graph)")
    eq(len(NU.distinct_edges(r1)), len(NU.distinct_edges(sg)), "N1: no duplicate (synthetic graph)")
    eq(sorted(NU.distinct_edges(r1)), sorted(NU.distinct_edges(r2)), "N1: the same seed gives the same network")
    ok(sorted(NU.distinct_edges(r1)) != sorted(NU.distinct_edges(r3)), "N1: another network differs")
    eq(i1["successful_swaps"], i1["target_swaps"], "N1: 10 x edges successful swaps reached on the synthetic graph")
    ok(i1["edges_moved"] > 0, "N1: edges moved")
    # N2
    sbd = collections.defaultdict(list)
    for st in starts:
        sbd[st.node].append(st)
    bins = NU.drug_bins(g, lv, sbd)
    eq(bins[C1], "1", "N2: C1's target count bin")
    labels = {d: set(CASES["val_g"]["labels"].get(d, ())) for d in bins}
    pool = [{"CAUSE"}, {"TREAT"}, set(), {"CONTROL_CAUSE"}, {"CONTROL_TREAT", "TREAT"}]
    big = {f"chembl:S-D{i:02d}": pool[i % 5] for i in range(40)}
    bbins = {d: ["1", "2-3", "4-7", "8+"][i % 4] for i, d in enumerate(sorted(big))}
    p1 = NU.permute(big, bbins, NU.rng_for(NU.N2_SEED, 0))
    p2 = NU.permute(big, bbins, NU.rng_for(NU.N2_SEED, 0))
    p3 = NU.permute(big, bbins, NU.rng_for(NU.N2_SEED, 1))
    eq(p1, p2, "N2: reproducible from the seed")
    ok(p1 != p3, "N2: another permutation differs")
    for b in sorted(set(bbins.values())):
        ds = [d for d in big if bbins[d] == b]
        eq(sorted(tuple(sorted(big[d])) for d in ds), sorted(tuple(sorted(p1[d])) for d in ds), f"N2: labels stay in bin {b}")
    ok(set(NU.permute(labels, bins, NU.rng_for(NU.N2_SEED, 0))) == set(bins), "N2: every drug start keeps a label")
    # N3
    kind = {f"x{i}": "PROTEIN" for i in range(40)}
    counts = {f"x{i}": 100 + i for i in range(30)}
    counts.update({f"x{i}": 10 ** (3 + i - 30) for i in range(30, 39)})
    counts["x39"] = None
    comp, w = NU.n3_comparators("x0", kind, counts)
    eq((len(comp) >= 20, w), (True, 0.25), "N3: twenty comparators within +/-0.25")
    comp, w = NU.n3_comparators("x35", kind, counts)
    ok(len(comp) >= 20 and w > 0.25, f"N3: the window widens and its width is recorded (width {w})")
    ok(abs(round(w / 0.05) * 0.05 - w) < 1e-9, "N3: the width moves in 0.05 steps")
    eq(NU.n3_percentile("x39", {}, kind, counts)["status"], "NO_LABEL", "N3: a candidate with no count is NO_LABEL")
    # percentiles
    eq(NU.p_upper(3, [1, 3, 3, 5]), 0.8, "p_upper: ties count against the candidate")
    eq(NU.p_upper(5, [1, 2]), 1 / 3, "p_upper: (1 + 0) / (n + 1)")
    eq(NU.p_upper(0, []), 1.0, "p_upper with no null value")


def check_gates():
    c, _R = ctx_of("val_g")
    prof, cal, extra = G.gate_profiles(c)

    def vg(v, m="ALL_M1"):
        return prof[(v, m)]["verdicts"]
    c2, _ = ctx_of("val_g2")
    prof2, _cal2, extra2 = G.gate_profiles(c2)
    c3, _ = ctx_of("val_cycle")
    prof3, _cal3, _x3 = G.gate_profiles(c3)
    Z, M9 = "uniprot:T-Z", "var:CL:T-M9|CL:T-M9|activity"
    eq((vg(H)["G1"], vg(D2)["G1"], vg(Q)["G1"], vg(R2)["G1"], prof2[(Z, "ALL_M1")]["verdicts"]["G1"]),
       ("FAIL", "FAIL", "PASS", "PASS", "UNASSESSABLE"), "G1 FAIL, PASS, UNASSESSABLE")
    eq((vg(Q)["G3"], vg(H)["G3"], vg(R2)["G3"]), ("PASS", "FAIL", "UNASSESSABLE"), "G3 PASS, FAIL, UNASSESSABLE")
    eq((vg(H)["G4"], vg(H, "subjective:M2")["G4"], vg(M, "subjective:M2")["G4"]), ("FAIL", "PASS", "UNASSESSABLE"),
       "G4 FAIL, PASS, UNASSESSABLE")
    eq((vg(H)["G5"], vg(D2)["G5"], vg(KR)["G5"]), ("PASS", "FAIL", "UNASSESSABLE"), "G5 PASS, FAIL, UNASSESSABLE")
    eq((vg(H)["G6"], vg(NN)["G6"], vg(Q)["G6"]), ("PASS", "FAIL", "UNASSESSABLE"), "G6 PASS, FAIL, UNASSESSABLE")
    eq((vg(D2)["G10"], vg(H)["G10"], vg(NN)["G10"], prof2[(Z, "ALL_M1")]["verdicts"]["G10"]),
       ("PASS", "FAIL", "FAIL", "UNASSESSABLE"), "G10 PASS, FAIL, UNASSESSABLE")
    eq((vg(H)["G11"], vg(M)["G11"], prof2[(Z, "ALL_M1")]["verdicts"]["G11"], prof2[(M9, "ALL_M1")]["verdicts"]["G11"],
        prof3[("uniprot:T-P1", "ALL_M1")]["verdicts"]["G11"]),
       ("PASS", "PASS", "FAIL", "FAIL", "UNASSESSABLE"), "G11 PASS, FAIL, UNASSESSABLE")
    allp = list(prof.values()) + list(prof2.values()) + list(prof3.values())
    ok(all(p["verdicts"]["G2"] == "UNASSESSABLE" and p["verdicts"]["G9"] == "UNASSESSABLE" for p in allp),
       "G2 and G9 always UNASSESSABLE")
    ok(all(p["verdicts"]["G8"] in ("PRESENT", "ABSENT", "UNASSESSABLE") for p in allp), "G8 never FAIL")
    eq((vg(H)["G8"], vg(R2)["G8"], prof2[(Z, "ALL_M1")]["verdicts"]["G8"]), ("PRESENT", "ABSENT", "UNASSESSABLE"),
       "G8 PRESENT, ABSENT, UNASSESSABLE")
    eq(extra["iron_nodes"], ["chebi:18248"], "the iron node of val_g")
    eq(cal["ALL_M1"], {TR: "REACHED", TR2: "NO_START", TR3: "NOT_REACHED"}, "calibration REACHED, NOT_REACHED, NO_START")


def check_shortlist_and_stop():
    msets = V.mapping_sets(BRIDGE)
    S_, O_, RL_ = "c:subjective-restlessness", "c:objective-restless-movement", "c:relief-by-movement"

    def row(br=True, neg=0, subj=1):
        return {"E_cause_two_class_breadth": br, "E_neg": neg, "E_cause_by_c_term": {S_: subj, O_: 0, RL_: 0}}
    cands = {"a": "PROTEIN", "b": "PROTEIN", "c": "PROTEIN", "d": "PROTEIN"}
    comps, prof, p1, p2 = {}, {}, {}, {}
    for m in msets:
        for v in cands:
            comps[(v, m)] = row()
            prof[(v, m)] = {"verdicts": {g: "PASS" for g in G.GATES}}
            good = {"a": True, "b": m == "ALL_M1", "c": False, "d": m in ("subjective:M2", "objective:M2")}[v]
            p1[(v, m)] = 0.01 if good else 0.5
            p2[(v, m)] = 0.01
    sl = G.shortlist(cands, msets, comps, prof, p1, p2, BRIDGE)
    eq(sl["status"], {"a": "BRIDGE_STABLE", "b": "BRIDGE_DEPENDENT", "d": "NOT_BRIDGE_STABLE"},
       "shortlist: a bridge-stable, a BRIDGE_DEPENDENT and a not bridge-stable candidate")
    eq(sl["answer"], ["a"], "shortlist answer: alphabetical bridge-stable candidates")
    eq(sl["failing"]["ALL_M1"]["c"], ["N1"], "a failing candidate is listed with its failing criteria")
    sl0 = G.shortlist({"c": "PROTEIN"}, msets, comps, prof, p1, p2, BRIDGE)
    eq(sl0["answer"], "NO_CANDIDATE", "NO_CANDIDATE when none qualifies")
    s1 = G.stop_line(cands, msets, comps, prof, p1, p2, BRIDGE, vb_failed=True)
    eq(s1["criteria"], {"1_vb_fails": "HOLDS", "2_no_bridge_stable_null_clearing_two_class_candidate": "NOT_HELD",
                        "3_every_null_clearing_candidate_fails_a_gate": "NOT_HELD"}, "stop line: criterion 1 alone")
    eq(s1["decision"], "STOP", "stop line: any criterion stops")
    s2 = G.stop_line({"b": "PROTEIN"}, msets, comps, prof, p1, p2, BRIDGE, vb_failed=False)
    eq(s2["criteria"], {"1_vb_fails": "NOT_HELD", "2_no_bridge_stable_null_clearing_two_class_candidate": "HOLDS",
                        "3_every_null_clearing_candidate_fails_a_gate": "NOT_HELD"}, "stop line: criterion 2 alone")
    prof3 = {k: {"verdicts": dict(v["verdicts"], G1="FAIL")} for k, v in prof.items()}
    s3 = G.stop_line({"a": "PROTEIN"}, msets, comps, prof3, p1, p2, BRIDGE, vb_failed=False)
    eq(s3["criteria"], {"1_vb_fails": "NOT_HELD", "2_no_bridge_stable_null_clearing_two_class_candidate": "NOT_HELD",
                        "3_every_null_clearing_candidate_fails_a_gate": "HOLDS"}, "stop line: criterion 3 alone")
    s0 = G.stop_line({"a": "PROTEIN"}, msets, comps, prof, p1, p2, BRIDGE, vb_failed=False)
    eq(s0["decision"], "CONTINUE", "stop line: no criterion, continue")


def check_slice_and_va():
    sr, g, lv, starts, ends = build("val_g")
    inp = world("val_g")
    sin, counts = TS.slice_inputs(inp, lv, "2006-01-01", held_out_drugs={C2})
    eq((counts["kept_dated_before_cutoff"], counts["kept_held_out_start_step"], counts["after_cutoff"], counts["undated"]),
       (16, 2, 7, 1), "time slice: kept, held-out start steps, after the cutoff, undated (counted)")
    gs = graph8.Graph8(sin, 2, {})
    eq(sorted(e.stmt_id for e in gs.edges_from(C2)), ["S-g02", "S-g20"], "time slice: the held-out drug's start steps kept")
    ok(not gs.edges_from("uniprot:T-H3"), "time slice: a post-cutoff statement is gone")
    eq(len(inp.records), 26, "time slice: the input is unchanged")
    facts = [{"fact_id": "F1", "effect": "CAUSE", "role_full_run": "SEED_CAUSE", "perturbation": {"id": C2, "kind": "DRUG"},
              "time_slices": {"2006-01-01": {"role": "HELD_OUT"}}},
             {"fact_id": "F2", "effect": "TREAT", "role_full_run": "SEED_TREAT", "perturbation": {"id": TR, "kind": "DRUG"},
              "time_slices": {"2006-01-01": {"role": "HELD_OUT"}}},
             {"fact_id": "F3", "effect": "CAUSE", "role_full_run": "SEED_CAUSE", "perturbation": {"id": C1, "kind": "DRUG"},
              "time_slices": {"2006-01-01": {"role": "IN_SLICE"}}},
             {"fact_id": "F4", "effect": "CAUSE", "role_full_run": "SEED_CAUSE", "perturbation": {"id": K, "kind": "DRUG"},
              "time_slices": {"2006-01-01": {"role": "HELD_OUT"}}}]
    newd = [{"chembl": "T-NE", "new_for": ["2006-01-01"], "verdict": "ELEVATED"},
            {"chembl": "T-NM", "new_for": ["2006-01-01"], "verdict": "MIXED"},
            {"chembl": "T-NL", "new_for": ["2011-01-01"], "verdict": "ELEVATED"}]
    units = TS.held_out_units(facts, newd, "2006-01-01", control_cause={K})
    eq([(u["unit"], u["sign"], u["in_share"]) for u in units],
       [("F1", "+1", True), ("F2", "-1", True), ("NEW:T-NE", "+1", True), ("NEW:T-NM", "+1", False)],
       "held-out units: facts, new drugs, a control never held out, MIXED outside the share")
    eq(TS.slice_roles(facts, "2006-01-01"), {C1: ["SEED_CAUSE"]}, "slice roles: only IN_SLICE facts seed")
    reaches = [V.reach_start(sr, st) for st in starts]
    byd = collections.defaultdict(list)
    for r in reaches:
        byd[r.start.node].append(r)
    m = TS.slice_metric(units, byd, [H])
    eq((m["in_share"], m["reached"]), (3, 2), "slice metric: C2 (+1) and TR (-1) reach through H; the new drug has no start")
    for name, rk in (("val_g", None), ("val_cycle", None), ("v6_via", None), ("v8_ctx", "RULE")):
        rule = st8.fixture_rule() if rk else None
        sr, g, lv, starts, ends = build(name, rule=rule)
        got, want = set(), set()
        for st in starts:
            got |= TS.statements_on_paths(sr, st)
            want |= enumerate_facts(sr, st)[3]
        eq(sorted(got), sorted(want), f"V-A frame = enumeration's statements on {name}")
    frame = {"R1-ChEMBL": [f"S-{i:03d}" for i in range(100)], "R3": [f"T-{i:03d}" for i in range(40)]}
    a, b = TS.va_sample(frame), TS.va_sample(frame)
    eq(a, b, "V-A: the same seed draws the same sample")
    eq((len(a["R1-ChEMBL"]), len(a["R3"])), (60, 40), "V-A: 60 per route, all of a route with 60 or fewer")
    ok(TS.va_sample(frame, seed=1) != a, "V-A: another seed draws another sample")


def check_validation_run():
    RUN = val1path.load("run_val1", os.path.join(HERE, "run.py"))
    sr, g, lv, starts, ends = build("val_g")
    case = CASES["val_g"]
    labels = {d: set(r) for d, r in case["labels"].items()}
    msets = V.mapping_sets(BRIDGE)
    a = RUN.validation_run(None, sr, starts, labels, case["trig"], case["class_members"], msets, BRIDGE, 3, 5)
    sr, g, lv, starts, ends = build("val_g")
    b = RUN.validation_run(None, sr, starts, labels, case["trig"], case["class_members"], msets, BRIDGE, 3, 5)
    eq(json.dumps({str(k): v for k, v in a["percentiles"].items()}, sort_keys=True),
       json.dumps({str(k): v for k, v in b["percentiles"].items()}, sort_keys=True),
       "validation run: null percentiles reproducible from the seeds")
    eq(a["shortlist"], b["shortlist"], "validation run: the shortlist is reproducible")
    ok(all(0 < x["E_cause"]["N1"] <= 1 and 0 < x["E_cause"]["N2"] <= 1 for x in a["percentiles"].values()),
       "validation run: every E_cause percentile is a p_upper in (0, 1]")
    ok(a["stop_line"]["decision"] in ("STOP", "CONTINUE"), "validation run: a stop-line decision")
    eq(set(a["gates"]), {(v, m) for v in a["candidates"] for m in msets}, "validation run: a gate profile per candidate and set")
    t = {"t_rewire_synth": {"median_s": 1.0}, "t_stat_real": {"median_s": 100.0}, "t_permutation": {"median_s": 2.0}}
    p = RUN.proposed(t)
    eq((p["n_N1"], p["n_N1_status"], p["n_N2"]), (213, "PROPOSED", 1000), "proposed counts: the file's rule")
    t["t_stat_real"]["median_s"] = 150.0
    p = RUN.proposed(t)
    eq((p["n_N1_rule"], p["n_N1"], p["n_N1_status"]), (143, 200, "PROPOSED_MINIMUM_200"), "below 200: 200 when it fits 43200 s")
    t["t_stat_real"]["median_s"] = 300.0
    eq(RUN.proposed(t)["n_N1_status"], "N1_INFEASIBLE", "N1_INFEASIBLE when 200 x t_network > 43200 s")
    t["t_permutation"]["median_s"] = 9.0
    eq(RUN.proposed(t)["n_N2"], 800, "n_N2 = floor(7200 / t_permutation)")


def check_report(tmp):
    RP = val1path.load("report_val1", os.path.join(HERE, "report.py"))
    RP.RUN_DIR = tmp
    roles = {"counts": {"role_drugs_by_role_and_start_status": {"CAUSE|START": 2}, "unresolved": [], "mixed_evidence": ["x"],
                        "outranked": [], "class_members": {"CHEBI:1": 1}, "trigger_class_members_by_state": {"ACUTE|X1": 1}}}
    starts = {"counts": {"total": 3, "added": 1}}
    cov = {"counts": {"CAUSE|ACUTE|NONE": 1}}
    for name, doc in (("roles.json", roles), ("starts.json", starts), ("coverage.json", cov)):
        with open(os.path.join(tmp, name), "w", encoding="utf-8", newline=chr(10)) as f:
            json.dump(doc, f)
    st = {"val1": {"status": "PASS", "checks": 1, "exit": 0}}
    m1, m2 = RP.metrics(st), RP.metrics(st)
    eq(m1, m2, "report: metrics regenerate identically")
    ok(m1["candidates"] is None and m1["coverage"] == cov["counts"], "report: a missing input is None, a present one read")
    blk = RP.block(m1)
    ok(blk.startswith(RP.BEGIN) and blk.rstrip().endswith(RP.END), "report: the generated block has its markers")
    old = "# T" + chr(10) * 2 + "prose line" + chr(10) * 2 + blk + "after" + chr(10)
    new = RP.report_text(old, RP.block(m1))
    eq(new, old, "report: an unchanged block leaves REPORT.md byte-identical, prose kept")
    ok("prose line" in RP.report_text(old, "X" if False else blk) and "after" in new, "report: prose outside the block kept")


def check_parallel():
    import par
    with par.Workers(2) as w:
        for name in ("val_g", "v6_via"):
            sr, g, lv, starts, ends = build(name)
            ser = [stat_facts(V.reach_start(sr, st)) for st in starts]
            got = [stat_facts(r) for r in w.reaches(("world", name), starts)]
            eq(got, ser, f"worker processes give the serial witness reach on {name}")
            want = set()
            for st in starts:
                want |= TS.statements_on_paths(sr, st)
            eq(w.statements(("world", name), len(starts)), want, f"worker processes give the serial V-A statements on {name}")


# ---------------------------------------------------------------- P5o: the amendment and the registered run's wiring
class FakeWorkers:
    """Serial stand-in for par.Workers on a SYNTHETIC world: ("w", name) the world, ("w_n1", name, k) its N1 network k;
    `bound` forces bound hits (UNVERIFIED triples). Counts its calls."""

    def __init__(self, bound=None):
        self.calls, self.bound = 0, bound

    def reaches(self, spec, starts):
        self.calls += 1
        sr, g, lv, _st, ends = build(spec[1])
        if spec[0] == "w_n1":
            g2, _i = NU.rewired_graph(g, lv, NU.rng_for(NU.N1_SEED, spec[2]))
            sr = V.Searcher9(g2, lv, set(ends))
        kw = {"bound": self.bound} if self.bound is not None else {}
        return [V.reach_start(sr, st, **kw) for st in starts]


class Clock:
    """A fake clock: every network takes `step` seconds (two reads per network)."""

    def __init__(self, step):
        self.t, self.step, self.n = 0.0, step, 0

    def __call__(self):
        self.n += 1
        if self.n % 2 == 0:
            self.t += self.step
        return self.t


def check_p5o(tmp):
    import regrun as RR
    # OTHER classes (validation-amendment-1 other_classes)
    ok(not V.two_class_breadth({(C1, "X1"), (C2, "OTHER:CHEMBL9")}) and not V.two_class_breadth({(C1, "OTHER:A"), (C2, "OTHER:B")})
       and V.two_class_breadth({(C1, "X1"), (C2, "X2"), (C2, "OTHER:B")}), "OTHER classes never count for two-class breadth")
    sr, g, lv, starts, ends = build("val_g")
    case = CASES["val_g"]
    labels = {d: set(r) for d, r in case["labels"].items()}
    trig = json.loads(json.dumps(case["trig"]).replace('"X2"', '"OTHER:T-C2"'))
    msets = V.mapping_sets(BRIDGE)
    reaches = [V.reach_start(sr, st) for st in starts]
    cands = V.candidates_of(reaches, msets)
    comps = V.components(V.per_drug(reaches), labels, trig, msets, cands)
    row = comps[(H, "ALL_M1")]
    eq((row["E_cause"], row["E_cause_classes"], row["E_cause_counted_classes"], row["E_cause_two_class_breadth"], G.g5(row)),
       (2, ["OTHER:T-C2", "X1"], ["X1"], False, "FAIL"), "an OTHER class is reported, never counted: G5 FAILs at H")
    eq(G.criteria(row, {}, 0.01, 0.01)[:1], ["TRIGGER_CLASSES"], "an OTHER class fails the shortlist's two-class criterion")
    # N1 in seed order under the wall-time guard; UNVERIFIED per network; resume from the cache
    keys = RR.keys_of(cands, msets)
    cnt = {"n_N1": 6, "n_N2": 4, "n1_wall_time_guard_s": 35, "n1_min": 2, "workers": 2}
    fw = FakeWorkers()
    spec = lambda k: ("w_n1", "val_g", k)  # noqa: E731
    d1 = os.path.join(tmp, "guard1")
    rows, st = RR.run_n1("t", spec, starts, fw, labels, case["trig"], msets, cands, keys, cnt, RR.NoBeat(), clock=Clock(10),
                         cache_dir=d1)
    eq((len(rows), st, [r["k"] for r in rows]), (3, "GUARD_REACHED", [0, 1, 2]),
       "N1 guard: networks end at 10, 20, 30 s; the one ending at 40 s >= 35 s is discarded; seed order")
    lines = open(os.path.join(d1, "n1-t.jsonl"), encoding="utf-8").read().splitlines()
    eq((len(lines), json.loads(lines[-1]).get("guard_stop")), (4, True), "N1 guard: the late network is recorded, never used")
    rows2, st2 = RR.run_n1("t", spec, starts, fw, labels, case["trig"], msets, cands, keys, cnt, RR.NoBeat(), clock=Clock(10),
                           cache_dir=d1)
    eq((len(rows2), st2, fw.calls), (3, "GUARD_REACHED", 4), "N1 guard: a resumed process keeps the stop and builds nothing")
    rows, st = RR.run_n1("t", spec, starts, fw, labels, case["trig"], msets, cands, keys, dict(cnt, n1_min=4), RR.NoBeat(),
                         clock=Clock(10), cache_dir=os.path.join(tmp, "guard2"))
    eq((len(rows), st), (3, "N1_INFEASIBLE"), "N1 guard: fewer than n1_min complete networks is N1_INFEASIBLE")
    d3 = os.path.join(tmp, "guard3")
    full, st = RR.run_n1("t", spec, starts, FakeWorkers(), labels, case["trig"], msets, cands, keys,
                         dict(cnt, n1_wall_time_guard_s=10 ** 9), RR.NoBeat(), clock=Clock(10), cache_dir=d3)
    eq((len(full), st), (6, "COMPLETE"), "N1: every registered network when the guard is not reached")
    p3 = os.path.join(d3, "n1-t.jsonl")
    keep = open(p3, encoding="utf-8").read().splitlines()[:2]
    with open(p3, "w", encoding="utf-8", newline=chr(10)) as f:
        f.write(chr(10).join(keep) + chr(10) + keep[0][:20])
    fw4 = FakeWorkers()
    again, st = RR.run_n1("t", spec, starts, fw4, labels, case["trig"], msets, cands, keys,
                          dict(cnt, n1_wall_time_guard_s=10 ** 9), RR.NoBeat(), clock=Clock(10), cache_dir=d3)
    eq(([r["values"] for r in again], fw4.calls), ([r["values"] for r in full], 4),
       "N1 resume: a cut line is dropped and the rest rebuilt from their seeds, the same values")
    fwb = FakeWorkers(bound=1)
    srb, _gb, _lb, startsb, _eb = build("val_cycle")
    specb = lambda k: ("w_n1", "val_cycle", k)  # noqa: E731
    candsb = V.candidates_of([V.reach_start(srb, x) for x in startsb], msets)
    rb, _st = RR.run_n1("t", specb, startsb, fwb, labels, case["trig"], msets, candsb, RR.keys_of(candsb, msets), cnt,
                        RR.NoBeat(), clock=Clock(1), cache_dir=os.path.join(tmp, "guard4"))
    want = [sum(len(r.unverified) for r in fwb.reaches(specb(k), startsb)) for k in range(len(rb))]
    eq([r["unverified"] for r in rb], want, "each network's UNVERIFIED (bound-hit) count is recorded")
    ok(sum(want) > 0, "a step bound of 1 leaves UNVERIFIED triples on some network of a cyclic world")
    # the build: reproducible; --check re-derives networks and finds a difference when there is one
    big = dict(cnt, n1_wall_time_guard_s=10 ** 9)
    res = RR.build_run("w", sr, starts, labels, case["trig"], case["class_members"], msets, BRIDGE, FakeWorkers(),
                       ("w", "val_g"), spec, big, RR.NoBeat(), held=[C2, TR],
                       n1kw={"clock": Clock(10), "cache_dir": os.path.join(tmp, "b1")})
    res2 = RR.build_run("w", sr, starts, labels, case["trig"], case["class_members"], msets, BRIDGE, FakeWorkers(),
                        ("w", "val_g"), spec, big, RR.NoBeat(), held=[C2, TR],
                        n1kw={"clock": Clock(10), "cache_dir": os.path.join(tmp, "b2")})
    eq((res["pct"], res["shortlist"], res["n1_status"]), (res2["pct"], res2["shortlist"], res2["n1_status"]),
       "registered build: percentiles and shortlist reproducible from the seeds")
    chk = RR.build_run("w", sr, starts, labels, case["trig"], case["class_members"], msets, BRIDGE, FakeWorkers(),
                       ("w", "val_g"), spec, big, RR.NoBeat(), held=[C2, TR],
                       check={"n1_rows": res["rows"], "n1_status": res["n1_status"], "ks": [0, 5]})
    eq((chk["n1_diff"], chk["pct"]), ([], res["pct"]), "--check: re-derived networks equal the cache, the outputs equal")
    bad = [dict(r) for r in res["rows"]]
    bad[5] = dict(bad[5], unverified=bad[5]["unverified"] + 1)
    chk = RR.build_run("w", sr, starts, labels, case["trig"], case["class_members"], msets, BRIDGE, FakeWorkers(),
                       ("w", "val_g"), spec, big, RR.NoBeat(), held=[C2, TR],
                       check={"n1_rows": bad, "n1_status": res["n1_status"], "ks": [0, 5]})
    eq(chk["n1_diff"], [5], "--check: a cached network that differs from its seed is found")
    eq(sorted(res["pct"][(H, "ALL_M1")]), sorted(RR.NUMERIC), "a percentile for every numeric component")
    # the slice metric agrees with tslice.slice_metric; its nulls give one share per network and permutation
    units = [{"unit": "F1", "perturbation": C2, "sign": "+1", "in_share": True},
             {"unit": "F2", "perturbation": TR, "sign": "-1", "in_share": True},
             {"unit": "NEW:X", "perturbation": "chembl:T-NONE", "sign": "+1", "in_share": True}]
    S = [H]
    res["shortlist"] = dict(res["shortlist"], bridge_stable=S)
    m = RR.slice_metric_doc(res, units, lambda p: p, labels, 7)
    byd = collections.defaultdict(list)
    for r in res["reaches"]:
        byd[r.start.node].append(r)
    tm = TS.slice_metric(units, byd, S)
    eq((m["in_share"], m["reached"]), (tm["in_share"], tm["reached"]), "slice metric = tslice.slice_metric on the same shortlist")
    eq((m["N1"]["networks"], m["N2"]["permutations"], m["held_out_units_without_a_start_drug"]), (6, 7, 1),
       "slice metric: one share per N1 network and N2 permutation; a unit with no start counted")
    ok(0 < m["N1"]["p_upper"] <= 1 and 0 < m["N2"]["p_upper"] <= 1, "slice metric percentiles are p_upper values")
    # slice roles (I9-17): IN_SLICE facts only, CONTROL_CAUSE always, no class role for a held-out or excluded drug
    class F:
        pass
    fr = F()
    fr.roles = {"drugs": {C1: {"via": [["CAUSE", "CHEBI:1"]]}, C2: {"via": [["CAUSE", "CHEBI:1"], ["TREAT", C2]]},
                          K: {"via": [["CONTROL_CAUSE", K]]}, TR: {"via": [["TREAT", "compound/tr"]]}},
                "perturbations": [{"id": "CHEBI:1", "resolution": "CLASS", "resolved": "CLASS"},
                                  {"id": "compound/tr", "resolution": "DRUG", "resolved": TR}]}
    fr.facts = [{"fact_id": "a", "role_full_run": "SEED_CAUSE", "perturbation": {"id": "CHEBI:1"},
                 "time_slices": {"2011-01-01": {"role": "IN_SLICE"}}},
                {"fact_id": "b", "role_full_run": "SEED_TREAT", "perturbation": {"id": C2},
                 "time_slices": {"2011-01-01": {"role": "EXCLUDED_PRIOR_MENTION"}}},
                {"fact_id": "c", "role_full_run": "SEED_TREAT", "perturbation": {"id": "compound/tr"},
                 "time_slices": {"2011-01-01": {"role": "IN_SLICE"}}}]
    fr.resolve = lambda p: {"compound/tr": TR, C2: C2}.get(p)
    lab, blocked = RR.slice_labels(fr, "2011-01-01", held=[TR])
    eq(lab, {C1: {"CAUSE"}, K: {"CONTROL_CAUSE"}, TR: {"TREAT"}},
       "slice roles: a class role, CONTROL_CAUSE, a held-out drug's own IN_SLICE fact; an excluded drug loses its class role")
    eq(sorted(blocked), [C2, TR], "slice roles: the excluded and the held-out drugs take no class role")
    # the counts come from the registration only
    saved = dict(COUNTS_FILE=RR.COUNTS_FILE, REG_FILE=RR.REG_FILE, ROOT=RR.ROOT)
    try:
        RR.ROOT = tmp
        RR.COUNTS_FILE = os.path.join(tmp, "counts.json")
        RR.REG_FILE = os.path.join(tmp, "REG.json")
        body = {"n_N1": 519, "n_N2": 1000, "n1_wall_time_guard_s": 86400, "n1_min": 200, "workers": 16,
                "cutoffs": ["2011-01-01"], "check_networks": [0, 1, -1]}
        with open(RR.COUNTS_FILE, "w", encoding="utf-8", newline=chr(10)) as f:
            json.dump(body, f)
        try:
            RR.registered_counts()
            ok(False, "counts without a registration are refused")
        except RR.Blocked:
            ok(True, "counts without a registration are refused")
        with open(RR.REG_FILE, "w", encoding="utf-8") as f:
            json.dump({"files": {"counts.json": RR.sha_lf(RR.COUNTS_FILE)}}, f)
        c = RR.registered_counts()
        eq((c["n_N1"], c["n_N2"], c["workers"], c["n1_wall_time_guard_s"]), (519, 1000, 16, 86400),
           "the run reads n_N1, n_N2, the guard and the workers from the registered counts file")
        with open(RR.COUNTS_FILE, "w", encoding="utf-8", newline=chr(10)) as f:
            json.dump(dict(body, n_N1=520), f)
        try:
            RR.registered_counts()
            ok(False, "a changed counts file is refused")
        except RR.Blocked:
            ok(True, "a changed counts file is refused")
    finally:
        for k, v in saved.items():
            setattr(RR, k, v)


def check_report_p5o(tmp):
    import report_p5o as RP
    import va as VA
    d = os.path.join(tmp, "p5o-report")
    os.makedirs(os.path.join(d, "slice-2011"), exist_ok=True)
    row = {"E_cause": 2, "E_cause_two_class_breadth": True, "null_percentiles": {"E_cause": {"N1": 0.01, "N2": 0.2}},
           "N3": {"status": "OK", "p_upper": 0.04}}
    docs = {"candidates.json": {"candidates": 1, "by_kind": {"PROTEIN": 1}, "per_set": {"ALL_M1": {"uniprot:X": row}}},
            "nulls.json": {"n_N1_registered": 519, "n_N1_used": 519, "n1_status": "COMPLETE", "n_N2": 1000, "unverified_real": 0,
                           "unverified_total_networks": 3, "n1_cache": None},
            "shortlist.json": {"answer": "NO_CANDIDATE", "bridge_stable": [], "bridge_dependent": [],
                               "failure_reasons_by_criterion": {"ALL_M1": {"N2": 1}}},
            "stop-line.json": {"criteria": {"1_vb_fails": "NOT_HELD"}, "decision": "STOP"},
            "gates.json": {"verdict_counts": {"ALL_M1|G1|UNASSESSABLE": 1}, "calibration": {"ALL_M1": {"d": "REACHED"}},
                           "controls": {"ALL_M1": {"uniprot:X": {"E_neg": 0, "treat_control": 1}}}},
            "gaps.json": {"unassessable_by_gate": {"G1": 1}, "role_drugs_no_start": []}}
    for n, doc in docs.items():
        for sub in ("", "slice-2011"):
            with open(os.path.join(d, sub, n), "w", encoding="utf-8", newline=chr(10)) as f:
                json.dump(doc, f)
    with open(os.path.join(d, "slice-2011", "slice-metric.json"), "w", encoding="utf-8", newline=chr(10)) as f:
        json.dump({"cutoff": "2011-01-01", "primary": True, "in_share": 4, "reached": 1, "share": 0.25,
                   "N1": {"networks": 519, "p_upper": 0.5}, "N2": {"permutations": 1000, "p_upper": 0.4}, "mixed_units": 0,
                   "mixed_reached_with_plus_sign": 0, "held_out_units_without_a_start_drug": 1,
                   "shortlist_used": "NO_CANDIDATE", "starts": 9, "role_drugs": 5, "held_out_units": 4}, f)
    st = {"val1": {"status": "PASS", "checks": 1, "exit": 0}}
    m1, m2 = RP.metrics(st, d), RP.metrics(st, d)
    eq(m1, m2, "registered report: metrics regenerate identically")
    eq((m1["full"]["null_standing"]["ALL_M1"]["E_cause_p_N1_le_0.05"], m1["full"]["null_standing"]["ALL_M1"]["E_cause_both_nulls"],
        m1["full"]["null_standing"]["ALL_M1"]["N3_p_le_0.05"]), (1, 0, 1), "registered report: null standing in aggregate")
    ok(m1["va"] is None and m1["slices"]["slice-2011"]["metric"]["share"] == 0.25, "registered report: a missing input is None")
    blk = RP.block(m1)
    ok(blk.startswith(RP.BEGIN) and blk.rstrip().endswith(RP.END) and "NO_CANDIDATE" in blk and "Decision: STOP" in blk,
       "registered report: the block has its markers, the answer and the decision")
    old = "# T" + chr(10) * 2 + "prose" + chr(10) * 2 + blk + "after" + chr(10)
    eq(RP.report_text(old, RP.block(m1)), old, "registered report: an unchanged block leaves REPORT.md byte-identical")
    # V-A outcomes, precision, Wilson interval and the floors
    eq(VA.wilson(0, 0), None, "Wilson: no denominator, no interval")
    lo, hi = VA.wilson(54, 60)
    ok(0.79 < lo < 0.80 and 0.95 < hi < 0.96, "Wilson 95% interval of 54/60")
    f = {"filtered": True, "verdict": "CANNOT_DETERMINE"}
    s_ = {"filtered": False, "verdict": "SUPPORTED"}
    n_ = {"filtered": False, "verdict": "NOT_SUPPORTED"}
    eq(VA.g0_outcome({"j1": f, "j2": f, "arbiter_called": False, "final_state": "INSUFFICIENT"}), "ABSTAINED",
       "G0: every seat filtered is ABSTAINED")
    eq(VA.g0_outcome({"j1": s_, "j2": f, "arbiter": s_, "arbiter_called": True, "final_state": "CLEARED"}), "CLEARED",
       "G0: a J2 abstention cleared by the arbiter is CLEARED")
    eq(VA.r3_outcome({"j1": s_, "j2": f, "s": n_, "s_called": True, "final_state": "NOT_CLEARED"}), "REJECTED",
       "R3: S in J2's place said NOT_SUPPORTED: REJECTED")
    eq(VA.r3_outcome({"j1": f, "j2": f, "s": f, "s_called": True, "final_state": "NOT_CLEARED"}), "ABSTAINED",
       "R3: every seat filtered is ABSTAINED")
    eq(VA.r3_outcome({"j1": {"filtered": False, "verdict": "CANNOT_DETERMINE"}, "j2": s_, "s": None, "s_called": False,
                      "final_state": "NOT_CLEARED"}), "INSUFFICIENT", "R3: no NOT_SUPPORTED and not cleared: INSUFFICIENT")
    r = VA.route_row("R2", {"a": "CLEARED", "b": "REJECTED", "c": "ABSTAINED", "d": "CLEARED"}, 5, "RE_CLEARANCE_RATE")
    eq((r["judged"], r["ABSTAINED"], r["NOT_JUDGED"], r["precision"], r["floor"], r["floor_verdict"], r["consequence"]),
       (4, 1, 1, round(2 / 3, 6), 0.7, "BELOW_FLOOR", "DROPPED"), "V-A: precision CLEARED / (judged - abstained), floor 0.70")
    r = VA.route_row("R3", {}, 3, "RE_CLEARANCE_RATE")
    eq((r["precision"], r["floor_verdict"], r["consequence"]), (None, "NO_ESTIMATE", "KEPT"), "V-A: no estimate keeps the route")
    r = VA.db_row("R1-ChEMBL", [{"result": "MATCH"}] * 9 + [{"result": "MISMATCH"}] + [{"result": "NOT_CHECKED"}], 11)
    eq((r["checked"], r["precision"], r["floor"], r["consequence"]), (10, 0.9, 0.9, "KEPT"),
       "V-A database route: MATCH / checked against the R1 floor 0.90 (at the floor is kept)")


def check_outputs_p5o(tmp):
    """The registered run's output writers on a SYNTHETIC build (every document builds, writes and --checks)."""
    import regrun as RR
    sr, g, lv, starts, ends = build("val_g")
    case = CASES["val_g"]
    labels = {d: set(r) for d, r in case["labels"].items()}
    msets = V.mapping_sets(BRIDGE)
    cnt = {"n_N1": 4, "n_N2": 5, "n1_wall_time_guard_s": 10 ** 9, "n1_min": 2, "workers": 2}
    spec = lambda k: ("w_n1", "val_g", k)  # noqa: E731
    res = RR.build_run("w", sr, starts, labels, case["trig"], case["class_members"], msets, BRIDGE, FakeWorkers(),
                       ("w", "val_g"), spec, cnt, RR.NoBeat(), n3=({H: "PROTEIN"}, {H: 10}),
                       n1kw={"clock": Clock(1), "cache_dir": os.path.join(tmp, "out-n1")})

    class F:
        pass
    fr = F()
    fr.msets = msets
    fr.roles = {"drugs": {d: {"roles": sorted(r), "start_status": "START"} for d, r in labels.items()}}
    saved = (RR.RUN_DIR, RR.WORK_DIR)
    try:
        RR.RUN_DIR, RR.WORK_DIR = os.path.join(tmp, "runs-out"), os.path.join(tmp, "work-out")
        written, stale = {}, []
        RR.outputs(fr, res, "w", None, cnt, False, written, False, stale, "w")
        RR.write_doc("coverage.json", RR.coverage_doc(fr, res, "w"), None, written, False, stale)
        eq(sorted(os.path.basename(k) for k in written), sorted(["candidates.json", "exemplars.json", "gates.json", "nulls.json",
                                                                 "shortlist.json", "stop-line.json", "gaps.json", "coverage.json"]),
           "registered outputs: every document is written")
        written2, stale2 = {}, []
        RR.outputs(fr, res, "w", None, cnt, False, written2, True, stale2, "w")
        RR.write_doc("coverage.json", RR.coverage_doc(fr, res, "w"), None, written2, True, stale2)
        eq((stale2, written2), ([], written), "registered outputs: --check finds every document identical")
        RR.MAX_TRACKED = 10
        w3 = {}
        p = RR.write_doc("big.json", {"x": "y" * 20}, None, w3, False, [])
        ok(p.startswith(RR.WORK_DIR) and not list(w3.values())[0]["tracked"], "an output over the size limit goes to work/")
    finally:
        RR.RUN_DIR, RR.WORK_DIR = saved
        RR.MAX_TRACKED = 20_000_000
    nd = RR.nulls_doc(res, "w", cnt, "w")
    eq((nd["n_N1_used"], nd["n1_status"], len(nd["unverified_per_network"])), (4, "COMPLETE", 4), "nulls.json: counts used")

    class P:
        pass
    fake = F()
    fake.drop = ()
    fake.pl = P()
    fake.pl.graph = P()
    fake.pl.graph.usable = {}
    fake.pl.inp = P()
    fake.pl.inp.entities = {}
    vb = RR.vb_doc(fake)
    eq((vb["pass"], len(vb["links"]), vb["found"]), (False, 10, 0), "V-B on an empty pool: ten links, none found, a failure")


def main():
    tmp = tempfile.mkdtemp(prefix="val1-selftest-")
    try:
        check_statistic()
        check_roles_and_components()
        check_nulls()
        check_gates()
        check_shortlist_and_stop()
        check_slice_and_va()
        check_validation_run()
        check_report(tmp)
        check_parallel()
        check_p5o(tmp)
        check_report_p5o(tmp)
        check_outputs_p5o(tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if FAILED:
        for f in FAILED:
            print("FAIL", f)
        print(f"selftest FAIL ({len(FAILED)} of {N[0]} checks)")
        return 1
    print(f"selftest PASS ({N[0]} checks)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
