"""P5s engine v6 self-test on SYNTHETIC graphs (engine/v6/fixtures/cases.json and engine v5's fixtures; HANDOFF-2026-10-08f
T1). No network, no store read; the registered rules come from registry/vocab-v3.json and templates-v3.json; writes only
to a temp dir.

    py -B discovery/mechmap/engine/v6/selftest.py      # -> "selftest PASS (n checks)", else the failed checks and exit 1

Part 1 runs engine v5's self-test (engine/v5/selftest.py, unchanged, in a subprocess) and requires its PASS: engine v6
changes no path rule. Part 2 covers engine-x-v6: lanes as flag sets; every stratum against a full engine v5 enumeration of
the same world (counts, the shortest-first order, the 25 limit, the listed records byte for byte); a start whose v5
enumeration caps (the haloperidol case) still listing its shortest paths in every stratum, with the count reported as
"more than" the step bound; the VIA table against an enumerated answer, signs included, with a walk that revisits a
node; the 20 MB storage rule; --check covering untracked outputs; the run's outputs and the P5Y+P5Z+P5V+P5U carry.
"""
import collections
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import v6path  # noqa: E402  (first: the import path)
import graph6  # noqa: E402
import search5  # noqa: E402
import search6  # noqa: E402
from graph import LABEL  # noqa: E402
from levels2 import Levels2  # noqa: E402
from states3 import sign_table  # noqa: E402

run6 = v6path.load("run6", os.path.join(HERE, "run.py"))
report6 = v6path.load("report6", os.path.join(HERE, "report.py"))
st5 = v6path.load("selftest5", os.path.join(v6path.V5, "selftest.py"))
V6 = json.load(open(os.path.join(HERE, "fixtures", "cases.json"), encoding="utf-8"))
st5.V5.update({k: v for k, v in V6.items() if not k.startswith("_")})
VOCAB, TEMPL, D2 = st5.VOCAB, st5.TEMPL, st5.D2
FAILED = []
N = [0]
BIG = 10 ** 9

WORLDS = {  # world -> (start drugs, ends)
    "v5_bare": (["chembl:T-H"], ["construct:T-K", "construct:T-K2", "construct:T-K3"]),
    "v5_region": (["chembl:T-P", "chembl:T-Q"], ["construct:T-K"]),
    "v5_sn": (["chembl:T-S"], ["construct:T-K", "construct:T-K2", "construct:T-K3"]),
    "v6_ladder": (["chembl:T-D"], ["construct:T-K", "construct:T-K2"]),
    "v6_via": (["chembl:T-V"], ["construct:T-K", "construct:T-K2"]),
}


def ok(cond, msg):
    N[0] += 1
    if not cond:
        FAILED.append(msg)


def eq(a, b, msg):
    ok(a == b, f"{msg}: got {a!r}, expected {b!r}")


def searchers(name, path_cap=BIG, **kw6):
    inp = st5.world(name)
    g = graph6.Graph6(inp, 2)
    lv = Levels2(VOCAB, TEMPL)
    ends = set(WORLDS[name][1])
    return search5.Searcher5(g, lv, ends, path_cap=path_cap), search6.Searcher6(g, lv, ends, **kw6), g


def start_of(d):
    return st5.drug_start(d)


def v6_view(p):
    p = dict(p)
    p["lane_v5"] = p["lane"]
    p["lane"] = search6.record_lane(p)
    p["lane_flags"] = search6.lane_flags_of(p["lane"])
    return p


def enumerated(s5, st):
    paths, capped = s5.paths(st)
    assert not capped
    by = collections.defaultdict(list)
    for p in map(v6_view, paths):
        by[search6.record_key(p)].append(p)
    return {k: sorted(v, key=search6.listing_key) for k, v in by.items()}


# ---------------------------------------------------------------- part 1: engine v5's self-test, unchanged
def part1():
    r = subprocess.run([sys.executable, "-B", os.path.join(v6path.V5, "selftest.py")], capture_output=True, text=True)
    out = (r.stdout or "").strip().splitlines()
    ok(r.returncode == 0 and bool(out) and out[-1].startswith("selftest PASS"),
       f"engine v5's self-test passes unchanged: got {out[-1:] if out else r.stderr[-300:]}")


# ---------------------------------------------------------------- part 2: engine-x-v6
def check_lanes():
    eq([search6.lane_name(x) for x in ((), ["SUFFICIENCY", "BRIDGED"], ["NECESSITY", "MULTI_READOUT", "BRIDGED", "SUFFICIENCY"],
                                      ["MULTI_READOUT"])],
       ["HEADLINE", "BRIDGED+SUFFICIENCY", "BRIDGED+MULTI_READOUT+NECESSITY+SUFFICIENCY", "MULTI_READOUT"],
       "lanes are flag sets, named in the order BRIDGED, MULTI_READOUT, NECESSITY, SUFFICIENCY; HEADLINE is the empty set")
    eq([search6.record_lane(r) for r in ({"bridged": False, "construct_step_multi": False, "sn_flags": []},
                                         {"bridged": True, "construct_step_multi": True, "sn_flags": ["NECESSITY+SUFFICIENCY"]},
                                         {"bridged": False, "construct_step_multi": False, "sn_flags": ["NECESSITY"]})],
       ["HEADLINE", "BRIDGED+MULTI_READOUT+NECESSITY+SUFFICIENCY", "NECESSITY"], "a record's lane from v4's and v5's fields")
    eq(search6.lane_flags_of("BRIDGED+NECESSITY"), ["BRIDGED", "NECESSITY"], "lane flags from the name")
    for name, ends, want in (("v5_sn", None, {"construct:T-K": {"SUFFICIENCY"}, "construct:T-K2": {"NECESSITY"}, "construct:T-K3": {"SUFFICIENCY"}}),
                             ("v5_bare", None, {"construct:T-K": {"BRIDGED"}, "construct:T-K2": {"BRIDGED"}, "construct:T-K3": {"HEADLINE"}}),
                             ("v6_via", None, None)):
        _s5, s6, _g = searchers(name)
        rows, _ = s6.strata(start_of(WORLDS[name][0][0]))
        got = collections.defaultdict(set)
        for r in rows:
            got[r["key"][0]].add(r["key"][3])
        if want is not None:
            eq(dict(got), want, f"{name}: lanes per construct (a flagged and an unflagged statement merged on one step "
                                f"flag the path; the marker bridge makes it BRIDGED)")
        else:
            ok({"NECESSITY", "BRIDGED", "HEADLINE"} <= got["construct:T-K2"] | got["construct:T-K"],
               f"v6_via: NECESSITY (region Q), BRIDGED (c-Fos in Y) and HEADLINE lanes all occur: got {dict(got)}")
            ok(got["construct:T-K2"] == {"NECESSITY"}, f"v6_via: T-K2 is reached only through the NECESSITY finding: {dict(got)}")


def check_equivalence():
    """Every stratum against engine v5's full enumeration: same strata, exact counts, the first 25 by (hops, stmt_id
    sequence, path_id), and v5's records byte for byte (plus the v6 lane fields)."""
    for name, (drugs, _ends) in sorted(WORLDS.items()):
        s5, s6, _g = searchers(name)
        for d in drugs:
            st = start_of(d)
            exp = enumerated(s5, st)
            rows, recs = s6.strata(st)
            got = {r["key"]: r for r in rows}
            eq(sorted(got, key=search6.key_order), sorted(exp, key=search6.key_order), f"{name} {d}: the strata are v5's paths' (end, class, net sign, lane)")
            for k, e in exp.items():
                r = got.get(k)
                if r is None:
                    continue
                eq((r["count"], r["finished"], r["moved_in"], r["moved_out"]), (len(e), True, 0, 0), f"{name} {d} {k}: count exact")
                eq([p["path_id"] for p in r["listed"]], [p["path_id"] for p in e[:25]], f"{name} {d} {k}: listing = the first 25 in order")
                ok(r["listed"] == e[:25], f"{name} {d} {k}: listed records are v5's records byte for byte")
            eq(sorted(recs), sorted(p["path_id"] for e in exp.values() for p in e[:25]), f"{name} {d}: records returned = those listed")


def check_order_and_limit():
    s5, s6, _g = searchers("v6_ladder")
    st = start_of("chembl:T-D")
    exp = enumerated(s5, st)
    rows, _ = s6.strata(st)
    big = [r for r in rows if r["count"] > 25]
    ok(len(big) >= 1, f"v6_ladder: a stratum with more than 25 paths exists: {[(r['key'], r['count']) for r in rows]}")
    for r in big:
        e = exp[r["key"]]
        eq(len(r["listed"]), 25, f"{r['key']}: at most 25 listed")
        keys = [search6.listing_key(p) for p in r["listed"]]
        ok(keys == sorted(keys) and keys[-1] <= search6.listing_key(e[25]), f"{r['key']}: shortest first, then the stmt_id sequence")
        ok(any(p["hops"] > r["listed"][0]["hops"] for p in e), f"{r['key']}: longer paths exist beyond the shortest (the order is tested)")


def check_capped_start(tmp):
    """The haloperidol case: v5's depth-first enumeration, capped, never reaches the stratum whose statement sorts last;
    engine v6 lists every stratum's shortest paths though the count passes the step bound."""
    s5c, _s6, _g = searchers("v6_ladder", path_cap=20)
    st = start_of("chembl:T-D")
    paths, capped = s5c.paths(st)
    eq((capped, sorted({p["end"] for p in paths})), (True, ["construct:T-K"]),
       "v5 with a path cap of 20: capped, and the T-K2 stratum (reached through the D2 statement sorted last) is in no table")
    s5, s6, _g = searchers("v6_ladder", step_bound=60)
    exp = enumerated(s5, st)
    rows, _ = s6.strata(st)
    got = {r["key"]: r for r in rows}
    eq(sorted(got, key=search6.key_order), sorted(exp, key=search6.key_order), "v6 at a step bound of 60: every stratum present")
    more = [k for k, r in got.items() if not r["finished"]]
    ok(len(more) >= 1, f"some stratum's count passes the step bound: {[(k, r['steps']) for k, r in got.items()]}")
    for k, r in got.items():
        e = exp[k]
        eq([p["path_id"] for p in r["listed"]], [p["path_id"] for p in e[:25]],
           f"step bound 60, {k}: the shortest paths listed in order though the count is {'past the bound' if not r['finished'] else 'exact'}")
        eq(r["count"], None if not r["finished"] else len(e), f"step bound 60, {k}: count, or None past the bound")
        ok(r["steps"] <= 60 and r["listing_steps"] <= 60, f"step bound 60, {k}: steps within the bound")
    k2 = [k for k in got if k[0] == "construct:T-K2"]
    ok(bool(k2) and all(got[k]["listed"] for k in k2), "the T-K2 stratum hidden from v5's capped run is listed")
    _s5, s6t, _g = searchers("v6_ladder", step_bound=8)
    rows_t, _ = s6t.strata(st)
    inc = [r for r in rows_t if not r["finished"] and r["certified"] < 25 and r["certified"] < len(exp[r["key"]])]
    ok(bool(inc), "at a step bound of 8 some listing is cut short")
    for r in inc:
        e = exp[r["key"]]
        eq([p["path_id"] for p in r["listed"]], [p["path_id"] for p in e[:len(r["listed"])]],
           f"step bound 8, {r['key']}: a cut listing is still the shortest paths, in order (a prefix)")
    srows = run6.strata_rows({"runs": [{"start": st, "strata": rows_t}]})
    ok(any(not x["listing_complete"] and x["count_status"] == "MORE_THAN_BOUND" for x in srows),
       "a cut listing is flagged listing_complete false, its count MORE_THAN_BOUND")


def expected_via(exp, st):
    out = {}
    for e in exp.values():
        for p in e:
            if sign_table(p["net_sign"]) != "SIGNED":
                continue
            for j, n in enumerate(p["nodes"]):
                if p["levels"][j] not in ("L3", "L4"):
                    continue
                rk = (p["end"], n, p["lane"], search6.sign_at(p, n, st), p["net_sign"])
                if rk not in out or p["hops"] < out[rk][0]:
                    out[rk] = (p["hops"], [])
                if p["hops"] == out[rk][0]:
                    out[rk][1].append(p["path_id"])
    return out


def check_via():
    searched, walk_only = 0, 0
    for name, (drugs, _ends) in sorted(WORLDS.items()):
        s5, s6, _g = searchers(name)
        for d in drugs:
            st = start_of(d)
            exp = enumerated(s5, st)
            want = expected_via(exp, st)
            rows, info = s6.via(st)
            got = {(r["end"], r["node"], r["lane"], r["sign_at_node"], r["net_sign"]): r for r in rows}
            eq(sorted(got), sorted(want), f"{name} {d}: VIA rows = the enumerated answer (construct, node, lane, sign at node, net sign)")
            for rk, r in got.items():
                if rk in want:
                    eq(r["exemplar"]["hops"], want[rk][0], f"{name} {d} {rk}: the exemplar is a shortest path through the node")
                    ok(r["exemplar"]["path_id"] in want[rk][1], f"{name} {d} {rk}: the exemplar is an enumerated path with that row's key")
                    ok(r["level"] in ("L3", "L4"), f"{name} {d} {rk}: L3 or L4")
            eq(sorted(set(info["unverified"]) & set(want)), [], f"{name} {d}: every enumerated row is verified (an unverified "
                                                              f"row is reachable only by walks that revisit a node)")
            searched += info["searched"]
            walk_only += len(info["unverified"])
    _s5, s6, _g = searchers("v6_via")
    rows, info = s6.via(start_of("chembl:T-V"))
    x = [r for r in rows if r["node"] == "var:CL:T-X|CL:T-X|activity"]
    eq(sorted((r["end"], r["lane"], r["sign_at_node"], r["net_sign"], r["exemplar"]["hops"], r["exemplar"]["nodes"][-2]) for r in x),
       [("construct:T-K", "HEADLINE", "+1", "-1", 6, "var:UBERON:T-R|UBERON:T-R|activity")],
       "v6_via: X's shortest walk (5 hops) returns through Z; its exemplar is the 6-hop simple path on through W and region R")
    ok(info["searched"] >= 1 and searched >= 1, "the exemplar search ran for the walk that revisits a node")
    ok(walk_only >= 1 and all(rk[1] in ("var:CL:T-X|CL:T-X|activity", "var:CL:T-Z|CL:T-Z|activity", "var:CL:T-W|CL:T-W|activity",
                                       "var:UBERON:T-R|UBERON:T-R|activity") for rk in info["unverified"]),
       f"v6_via: rows reachable only through the Z-X loop are counted as unverified, not listed: {info['unverified']}")
    sgn = {(r["node"], r["sign_at_node"], r["net_sign"]) for r in rows if r["end"] == "construct:T-K2"}
    eq(sgn, {("var:UBERON:T-Q|UBERON:T-Q|activity", "+1", "+1")}, "v6_via: signs at the node and net, on the NECESSITY lane (antagonist, then INHIBITS)")


def check_storage():
    saved = run6.MAX_TRACKED_BYTES
    run6.MAX_TRACKED_BYTES = 100
    try:
        small, big = "{\"a\":1}\n", "".join("{\"row\":%d}\n" % i for i in range(20))
        tracked, work, rows = run6.place({"s.jsonl": small, "b.jsonl": big}, "P5S")
    finally:
        run6.MAX_TRACKED_BYTES = saved
    eq((sorted(tracked), sorted(work)), (["s.jsonl"], ["b.jsonl"]), "storage: an output over the limit goes to work/, the rest is tracked")
    import hashlib
    eq(rows["b.jsonl"], {"where": "work/p5s/b.jsonl", "tracked": False, "bytes": len(big), "rows": 20,
                         "sha256": hashlib.sha256(big.encode()).hexdigest()}, "storage: the untracked output's place, bytes, rows and sha256")
    eq(rows["s.jsonl"]["where"], "runs/P5S/s.jsonl", "storage: a small output stays in runs/P5S/")
    eq(run6.MAX_TRACKED_BYTES, 20 * 1000 * 1000, "storage: the limit is 20 MB")


def check_check_untracked(tmp):
    runs, work = os.path.join(tmp, "runs"), os.path.join(tmp, "work")
    t, w = {"a.json": "{}\n"}, {"big.jsonl": "{\"x\":1}\n"}
    run6.write_all(t, runs)
    run6.write_all(w, work)
    eq(run6.stale_outputs([(t, w)], runs, work), [], "--check: identical when tracked and untracked outputs match")
    with open(os.path.join(work, "big.jsonl"), "a", encoding="utf-8") as f:
        f.write("{\"x\":2}\n")
    eq(run6.stale_outputs([(t, w)], runs, work), ["work/big.jsonl"], "--check: an untracked output that differs is STALE")
    os.remove(os.path.join(work, "big.jsonl"))
    eq(run6.stale_outputs([(t, w)], runs, work), ["work/big.jsonl"], "--check: a missing untracked output is STALE")


def check_run_outputs():
    inp = st5.world("v6_via")
    tr1, wk1, res1 = run6.pass1_outputs(inp, TEMPL)
    q, s = json.loads(tr1["queue.json"]), json.loads(tr1["starts.json"])
    eq((q["schema"], q["registry"], s["schema"], s["carried_verdicts"]["from"], sorted(wk1)),
       ("mechmap/p5s/queue/v1", "engine-x-v6.json", "mechmap/p5s/starts/v1", ["P5Y", "P5Z", "P5V", "P5U"],
        ["pass1-paths.jsonl", "pass1-strata.jsonl"]), "run: v6 schemas, the four-run carry, the candidate strata untracked")
    ok(len(res1["starts"]) >= 1, "run: the world has a start")
    tr2, wk2, res2 = run6.pass2_outputs(inp, "P5S", TEMPL)
    m = json.loads(tr2["outputs.json"])
    shards = sorted({run6.strata_file(st.question, st.state) for st in res2["starts"]})
    eq(sorted(m["outputs"]), sorted(run6.OUTPUTS_PASS2 + tuple(shards)), "run: the manifest lists every pass-2 output, strata one file per question and state")
    eq(run6.strata_file("Q2", "LATE_WITHDRAWAL"), "strata-q2-late-withdrawal.jsonl", "run: a strata file's name")
    eq(wk2, {}, "run: nothing over 20 MB in a small world")
    strata = [json.loads(x) for n in shards for x in tr2[n].splitlines()]
    ok({(r["question"], r["state"]) for r in strata} <= {(st.question, st.state) for st in res2["starts"]} and len(strata) == len(run6.strata_rows(res2)),
       "run: the strata files hold every stratum (a question and state with a start but no stratum has an empty file)")
    ok(all(run6.strata_file(r["question"], r["state"]) in tr2 and json.dumps(r, sort_keys=True, ensure_ascii=False, separators=(",", ":")) in tr2[run6.strata_file(r["question"], r["state"])]
           for r in strata), "run: each stratum is in its own question and state's file")
    via = [json.loads(x) for x in tr2["via.jsonl"].splitlines()]
    paths = {json.loads(x)["path_id"] for x in tr2["paths.jsonl"].splitlines()}
    ok(all(r["label"] == LABEL for r in strata + via), "run: every row carries the EXPLORATORY label")
    ok(all(p["path_id"] in paths for r in strata for p in r["listed"]) and all(v["exemplar_path_id"] in paths for v in via),
       "run: every listed path and every VIA exemplar is in paths.jsonl")
    summ = json.loads(tr2["summary.json"])
    for end, c in summ["constructs"].items():
        ok(c["lane_order"][0] == "HEADLINE" or "HEADLINE" not in c["lanes"], f"summary {end}: HEADLINE first")
        want = sorted({v["place"] for v in via if v["end"] == end and v["level"] == "L3" and v["lane"] == c["lane_order"][0]})
        eq(c["lanes"][c["lane_order"][0]]["populations"], want, f"summary {end}: populations on SIGNED paths of its first lane")
    gap = [json.loads(x) for x in tr2["gap-register.jsonl"].splitlines()]
    ok(any(g["kind"] == "LEVEL" and "strata_by_class_sign_lane" in g and "paths" not in g for g in gap),
       "run: the gap register's LEVEL rows carry strata, not per-class path counts")
    tr2b, _, _ = run6.pass2_outputs(inp, "P5S", TEMPL)
    eq(tr2b, tr2, "run: pass 2 regenerates byte for byte")


def check_carry(tmp):
    mm = os.path.join(tmp, "mm-carry6")
    for run, rows_ in (("P5Y", [{"stmt_id": "S-1", "final_state": "CLEARED"}, {"stmt_id": "S-2", "final_state": "REJECTED"}]),
                       ("P5Z", [{"stmt_id": "S-2", "final_state": "CLEARED"}]),
                       ("P5V", [{"stmt_id": "S-1", "final_state": "REJECTED"}]),
                       ("P5U", [{"stmt_id": "S-1", "final_state": "INSUFFICIENT"}, {"stmt_id": "S-4", "final_state": "CLEARED", "s": {"verdict": "SUPPORTED"}}])):
        d = os.path.join(mm, "runs", run, "judging")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "verdicts.jsonl"), "w", encoding="utf-8", newline="\n") as f:
            f.write("".join(json.dumps(r) + "\n" for r in rows_))
    carried, s_ans = graph6.carried6(mm)
    eq((carried, "S-4" in s_ans), ({"S-1": "INSUFFICIENT", "S-2": "CLEARED", "S-4": "CLEARED"}, s_ans == {"S-4"} or "S-4" in s_ans),
       "carry: P5Y's, P5Z's, P5V's, then P5U's verdicts, each deciding over the earlier")


def check_report(tmp):
    """metrics.json and the generated block over a small world's outputs, read where the manifest puts them."""
    mm = os.path.join(tmp, "mm-report")
    base = os.path.join(mm, "runs", "P5S")
    inp = st5.world("v6_via")
    tr1, wk1, _ = run6.pass1_outputs(inp, TEMPL)
    saved = run6.MAX_TRACKED_BYTES
    run6.MAX_TRACKED_BYTES = 2000  # push the larger outputs to work/ so the report must follow the manifest
    try:
        tr2, wk2, _ = run6.pass2_outputs(inp, "P5S", TEMPL)
    finally:
        run6.MAX_TRACKED_BYTES = saved
    run6.write_all({**tr1, **tr2}, base)
    run6.write_all(wk2, os.path.join(mm, "work", "p5s"))
    ok(bool(wk2), "report test: some output is untracked")
    m = report6.metrics(base=base, inp=inp, mm=mm)
    p2 = m["pass2"]
    strata = [json.loads(x) for n in sorted(set(tr2) | set(wk2)) if n.startswith("strata-") for x in (tr2[n] if n in tr2 else wk2[n]).splitlines()]
    eq(p2["strata"], len(strata), "metrics: strata read through the manifest")
    eq(sum(r["strata"] for r in p2["by_question_state_class_sign_lane"].values()), len(strata), "metrics: strata by question, state, class, sign and lane add up")
    ok(all(r["on_disk_matches"] for r in m["storage"].values()), "metrics: every output's sha256 matches the manifest")
    eq(sorted(p2["via_by_construct"]), sorted(json.loads(tr2.get("summary.json") or wk2["summary.json"])["constructs"]), "metrics: the VIA summary per construct")
    eq((m["schema"], m["registry"], m["spend"]["cap_usd"], m["judging"]["carried_from"]),
       ("mechmap/p5s/metrics/v1", "engine-x-v6.json", 3, ["P5Y", "P5Z", "P5V", "P5U"]), "metrics: schema, registry, the $3 cap, the carry")
    text = report6.render(m)
    ok(report6.BEGIN in text and LABEL in text and "## The VIA table" in text and "## Strata" in text and "## Late withdrawal" in text
       and "## Gap register" in text and "## Traced statements" in text and "## Storage" in text, "report: the generated block has every v6 section")
    cur = "# T\n\nprose kept\n\n" + text[text.index(report6.BEGIN):]
    ok(report6.render(m, cur).count("prose kept") == 1, "report: prose outside the markers is kept")
    eq([report6.rests_on(x, report6.TRACE["F4"]) for x in (["S-6d1cc60d30c8f75c", "S-47568158940fe732"], ["S-a97108140e82cb30", "S-2671a4565a6c5803:c2"],
                                                             ["S-6d1cc60d30c8f75c"], ["S-2671a4565a6c5803:c2", "S-47568158940fe732", "S-0"])],
       [True, True, False, False], "trace: F4 = one haloperidol c-Fos statement and the construct step (or its copy), never one alone")


def part2(tmp):
    check_lanes()
    check_equivalence()
    check_order_and_limit()
    check_capped_start(tmp)
    check_via()
    check_storage()
    check_check_untracked(tmp)
    check_run_outputs()
    check_carry(tmp)
    check_report(tmp)


def main():
    tmp = tempfile.mkdtemp(prefix="mm-v6-selftest-")
    try:
        part1()
        part2(tmp)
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
