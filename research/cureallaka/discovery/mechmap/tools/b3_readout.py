"""B3 readout (discovery/mechmap/HANDOFF-2026-10-20 T2, pinned rule P5): the unchanged gate's verdicts on the 657
store-precision statements against their marks, by the registered rule registry/b3-readout-v1.json. Offline: no model
call and no request of any kind. It reads ids, enums, counts and costs, writes runs/B3/readout.json and nothing else,
and never writes a store (P6) or changes a mark (P5).

    py -B discovery/mechmap/tools/b3_readout.py           # T4: runs/B3/readout.json
    py -B discovery/mechmap/tools/b3_readout.py --check   # writes nothing (below)

Inputs: runs/B3/judging/items.jsonl (one tracked row per statement: mark = `group`, judged, not_judged, present_rsi9),
runs/B3/judging/verdicts.jsonl (tools/panel/panel-b3.mjs: final_state CLEARED or NOT_CLEARED, problems, seat rows),
runs/B3/judging/run.json (the run's final status) and runs/B3/ledger.json (spend at seat prices, and billed).
The rule's numbers are read from the rule file only; --check holds them to P5's.
The write refuses while run.json is absent (the run has not ended), when registry/REGISTRATION-B3.json is absent or does
not list the rule, this tool and the items, or when any file it lists has changed since (P4).
--check runs, in order: (1) the synthetic fixture (in memory: every outcome, P5's 0.30 boundary in exact arithmetic,
two Fisher p values known in closed form, the contested list and the refused inputs); (2) the rule file against P5 and
its `run` block against the disk (seat files, gate, driver constants, the batch's count and P3 order); (3) the
registration, when it exists; (4) the readout recomputed from the run's files: identical to runs/B3/readout.json, or,
before the run (no verdicts yet and no readout), the INSUFFICIENT outcome it would report. Exit 1 on any failure.
"""
import hashlib
import json
import math
import os
import sys
from collections import Counter
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
ROOT = os.path.normpath(os.path.join(MM, "..", ".."))
RULE_FILE = os.path.join(MM, "registry", "b3-readout-v1.json")
REGISTRATION = os.path.join(MM, "registry", "REGISTRATION-B3.json")
RUNS_B3 = os.path.join(MM, "runs", "B3")
TRACKED = os.path.join(RUNS_B3, "judging", "items.jsonl")
VERDICTS = os.path.join(RUNS_B3, "judging", "verdicts.jsonl")
RUN_JSON = os.path.join(RUNS_B3, "judging", "run.json")
LEDGER = os.path.join(RUNS_B3, "ledger.json")
OUT = os.path.join(RUNS_B3, "readout.json")
BRIEF = "discovery/mechmap/HANDOFF-2026-10-20.md"
# P5 as the brief states it (§4); the rule file must say the same.
P5 = {"real": ["NAMED", "SUBSET_ONLY"], "confirm_min_difference": Fraction("0.30"), "max_p": Fraction("0.01"),
      "blind_difference_below": Fraction("0.10"), "contested_cleared": {"NAMED", "SUBSET_ONLY", "OTHER"}, "contested_fp": "FP"}
MARKS = ("NAMED", "SUBSET_ONLY", "OTHER", "SUBREGION_ONLY", "FP")
STATES = ("CLEARED", "NOT_CLEARED")
OUTCOMES = ("INSUFFICIENT", "OVERTURNED_AS_CLASS", "CONFIRMED", "BLIND", "BETWEEN")


def rel(p):
    return os.path.relpath(p, MM).replace(os.sep, "/")


def sha_lf(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def dump(obj):
    return json.dumps(obj, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def share(k, n):
    return Fraction(k, n) if n else None


def num(x, digits=6):
    return None if x is None else round(float(x), digits)


def fisher_greater(a, b, c, d):
    """One-sided Fisher exact p for [[a, b], [c, d]] (rows FP, REAL; columns CLEARED, NOT_CLEARED), alternative: the first
    row clears more often. P(first row's CLEARED >= a) under the hypergeometric law with every margin fixed; exact."""
    n1, k, total = a + b, a + c, a + b + c + d
    hi = min(n1, k)
    return Fraction(sum(math.comb(k, x) * math.comb(total - k, n1 - x) for x in range(a, hi + 1)), math.comb(total, n1))


def rule_numbers(rule):
    r = rule["readout"]
    return {"real": list(r["real"]), "confirm_min_difference": Fraction(str(r["confirm"]["min_difference"])),
            "max_p": Fraction(str(r["confirm"]["max_p_exclusive"])), "blind_difference_below": Fraction(str(r["blind"]["difference_below"])),
            "blind_p_at_least": Fraction(str(r["blind"]["p_at_least"])), "entity": set(r["entity_type_problems"]),
            "contested_cleared": set(r["contested"]["cleared"]), "contested_fp": r["contested"]["not_cleared_with_entity_problem"],
            "precedence": list(r["precedence"])}


def cites(row, problems):
    return any(p in problems for p in (row.get("problems") or []) if p)


def decide(nums, sh, d, p, ent):
    """P5's outcome (pure). sh: mark-or-REAL -> (cleared, with_verdict); ent: FP/REAL -> (citing, not_cleared)."""
    if not sh["FP"][1] or not sh["REAL"][1]:
        return "INSUFFICIENT", "FP or REAL has no item with a verdict row: no share, no test (constraint 8)"
    c_fp, c_real = share(*sh["FP"]), share(*sh["REAL"])
    e_fp, e_real = share(*ent["FP"]), share(*ent["REAL"])
    if c_fp <= c_real and e_fp is not None and e_real is not None and e_fp > e_real:
        return "OVERTURNED_AS_CLASS", (f"c(FP) {float(c_fp):.4f} <= c(REAL) {float(c_real):.4f} and FP NOT_CLEARED items cite an "
                                       f"entity-type problem more often ({float(e_fp):.4f} > {float(e_real):.4f}); no single mark changes")
    if d >= nums["confirm_min_difference"] and p < nums["max_p"]:
        return "CONFIRMED", f"c(FP) - c(REAL) = {float(d):.4f} >= {float(nums['confirm_min_difference'])} and one-sided Fisher p {float(p):.3g} < {float(nums['max_p'])}"
    if d < nums["blind_difference_below"] or p >= nums["blind_p_at_least"]:
        why = [f"c(FP) - c(REAL) = {float(d):.4f} < {float(nums['blind_difference_below'])}"] if d < nums["blind_difference_below"] else []
        why += [f"one-sided Fisher p {float(p):.3g} >= {float(nums['blind_p_at_least'])} (not significant)"] if p >= nums["blind_p_at_least"] else []
        return "BLIND", "; ".join(why)
    return "BETWEEN", f"c(FP) - c(REAL) = {float(d):.4f} in [{float(nums['blind_difference_below'])}, {float(nums['confirm_min_difference'])}) with p {float(p):.3g}: no conclusion"


def readout_doc(rule, tracked, verdicts, run_status=None, ledger=None, rule_sha=None):
    """The readout (pure). Refuses (ValueError) a verdict row that is not one tracked judged item's, or repeats one."""
    nums = rule_numbers(rule)
    by_id = {t["item_id"]: t for t in tracked}
    if len(by_id) != len(tracked):
        raise ValueError("tracked item ids repeat")
    rows = {}
    for v in verdicts:
        t = by_id.get(v.get("item_id"))
        if t is None or t.get("judged") is not True:
            raise ValueError(f"verdict row {v.get('item_id')}: not a tracked judged item")
        if v["item_id"] in rows:
            raise ValueError(f"verdict row {v['item_id']}: repeated")
        if v.get("final_state") not in STATES or v.get("stmt_id") != t["stmt_id"]:
            raise ValueError(f"verdict row {v['item_id']}: final_state {v.get('final_state')}, stmt_id {v.get('stmt_id')}")
        rows[v["item_id"]] = v
    table, sh, ent = {}, {}, {"FP": [0, 0], "REAL": [0, 0]}
    seats, problems, contested = {}, {}, []
    for t in tracked:
        mark = t["group"]
        if mark not in MARKS:
            raise ValueError(f"{t['item_id']}: mark {mark}")
        v = rows.get(t["item_id"])
        state = v["final_state"] if v else ("NO_VERDICT" if t.get("judged") is True else "NOT_JUDGED")
        cell = table.setdefault(mark, {}).setdefault("present" if t["present_rsi9"] else "removed",
                                                      {"CLEARED": 0, "NOT_CLEARED": 0, "NO_VERDICT": 0, "NOT_JUDGED": 0})
        cell[state] += 1
        if not v:
            continue
        keys = [mark] + (["REAL"] if mark in nums["real"] else [])
        for k in keys:
            s = sh.setdefault(k, [0, 0])
            s[0] += state == "CLEARED"
            s[1] += 1
            if k in ent and state == "NOT_CLEARED":
                ent[k][0] += cites(v, nums["entity"])
                ent[k][1] += 1
        st = seats.setdefault(mark, {"j1": Counter(), "j2": Counter(), "s": Counter(), "s_called": 0})
        for seat in ("j1", "j2", "s"):
            if v.get(seat):
                st[seat]["FILTERED" if v[seat].get("filtered") else str(v[seat].get("verdict"))] += 1
        st["s_called"] += bool(v.get("s_called"))
        if state == "NOT_CLEARED":
            pc = problems.setdefault(mark, Counter())
            for p in sorted({p for p in (v.get("problems") or []) if p}):
                pc[p] += 1
        why = None
        if mark == nums["contested_fp"] and state == "NOT_CLEARED" and cites(v, nums["entity"]):
            why = f"{mark} NOT_CLEARED citing an entity-type problem"
        elif mark in nums["contested_cleared"] and state == "CLEARED":
            why = f"{mark} CLEARED"
        if why:
            contested.append({"item_id": t["item_id"], "stmt_id": t["stmt_id"], "pmid": t.get("pmid"), "mark": mark,
                              "present_rsi9": t["present_rsi9"], "final_state": state, "problems": v.get("problems"), "why": why})
    for k in MARKS + ("REAL",):
        sh.setdefault(k, [0, 0])
    d = p = None
    if sh["FP"][1] and sh["REAL"][1]:
        d = share(*sh["FP"]) - share(*sh["REAL"])
        a, c = sh["FP"][0], sh["REAL"][0]
        p = fisher_greater(a, sh["FP"][1] - a, c, sh["REAL"][1] - c)
    outcome, why = decide(nums, sh, d, p, ent)
    spend = None
    if ledger is not None:
        phases = ledger.get("phases", {})
        seat_usd = sum(ph.get("costUsd", 0) for ph in phases.values())
        spend = {"seat_price_usd": num(seat_usd), "billed_usd": num(sum(ph.get("openrouter_cost_usd", 0) for ph in phases.values())),
                 "calls": sum(ph.get("calls", 0) for ph in phases.values()), "cap_usd": rule["run"]["cap_usd"],
                 "within_cap": seat_usd <= rule["run"]["cap_usd"]}
    return {
        "schema": "mechmap/b3-readout-result/v1",
        "brief": f"{BRIEF} T4 (rule written in T2)",
        "rule": "registry/b3-readout-v1.json",
        "rule_sha256_lf": rule_sha,
        "run_status": run_status,
        "spend": spend,
        "items": {"tracked": len(tracked), "judged": sum(t.get("judged") is True for t in tracked), "verdict_rows": len(rows),
                  "no_verdict": sum(t.get("judged") is True and t["item_id"] not in rows for t in tracked),
                  "not_judged": dict(sorted(Counter(t.get("not_judged") for t in tracked if t.get("judged") is not True).items()))},
        "table": table,
        "shares": {k: {"cleared": sh[k][0], "with_verdict": sh[k][1], "c": num(share(*sh[k]))} for k in sh},
        "difference_fp_minus_real": num(d),
        "fisher": {"table": [[sh["FP"][0], sh["FP"][1] - sh["FP"][0]], [sh["REAL"][0], sh["REAL"][1] - sh["REAL"][0]]],
                   "rows": ["FP", "REAL"], "columns": list(STATES), "p_one_sided": None if p is None else float(f"{float(p):.6g}")},
        "entity_type": {k: {"citing": ent[k][0], "not_cleared": ent[k][1], "e": num(share(*ent[k]))} for k in ent},
        "outcome": outcome,
        "outcome_why": why,
        "contested": contested,
        "contested_by_mark": dict(sorted(Counter(x["mark"] for x in contested).items())),
        "seats_by_mark": {m: {**{s: dict(sorted(c.items())) for s, c in st.items() if s != "s_called"}, "s_called": st["s_called"]}
                          for m, st in sorted(seats.items())},
        "problems_not_cleared_by_mark": {m: dict(sorted(c.items())) for m, c in sorted(problems.items())},
    }


# ---------------- --check (1): the synthetic fixture ----------------

def synth(spec):
    """spec: (mark, n, judged, final_state or None, problems). Tracked and verdict rows, ids F-<n>."""
    tracked, verdicts = [], []
    for mark, n, judged, state, probs in spec:
        for _ in range(n):
            i = len(tracked)
            t = {"item_id": f"F-{i}", "stmt_id": f"S-{i:04d}", "pmid": str(1000 + i), "group": mark, "order": i,
                 "judged": judged, "not_judged": None if judged else "PROPOSAL", "present_rsi9": mark in ("FP", "SUBREGION_ONLY")}
            tracked.append(t)
            if state:
                seat = {"verdict": "SUPPORTED" if state == "CLEARED" else "NOT_SUPPORTED", "filtered": False}
                verdicts.append({"item_id": t["item_id"], "stmt_id": t["stmt_id"], "final_state": state, "j1": seat, "j2": seat,
                                 "s": None, "s_called": False, "problems": list(probs)})
    return tracked, verdicts


def mix(mark, cleared, not_cleared, entity=0, problem="WRONG_ENTITY"):
    return [(mark, cleared, True, "CLEARED", ["NONE", "NONE"]), (mark, entity, True, "NOT_CLEARED", [problem, "NONE"]),
            (mark, not_cleared - entity, True, "NOT_CLEARED", ["WRONG_SIGN", "NOT_IN_TEXT"])]


def fixture_failures(rule):
    out = []
    expect = lambda cond, what: out.append(what) if not cond else None  # noqa: E731
    expect(fisher_greater(3, 1, 1, 3) == Fraction(17, 70), "fisher [[3,1],[1,3]] != 17/70")
    expect(fisher_greater(8, 2, 1, 5) == Fraction(7, 286), "fisher [[8,2],[1,5]] != 7/286")
    expect(fisher_greater(0, 5, 0, 5) == 1, "fisher with no CLEARED != 1")
    cases = [
        ("no verdicts", [("FP", 5, True, None, []), ("NAMED", 3, True, None, []), ("FP", 1, False, None, [])], "INSUFFICIENT"),
        ("no REAL verdict", mix("FP", 9, 1) + [("NAMED", 3, True, None, [])], "INSUFFICIENT"),
        ("boundary 0.70 - 0.40 = 0.30 exactly", mix("FP", 70, 30) + mix("NAMED", 30, 50) + mix("SUBSET_ONLY", 10, 10), "CONFIRMED"),
        ("between", mix("FP", 300, 100) + mix("NAMED", 55, 45), "BETWEEN"),
        ("blind by difference", mix("FP", 90, 10) + mix("NAMED", 85, 15), "BLIND"),
        ("blind by p", mix("FP", 3, 0) + mix("NAMED", 1, 2), "BLIND"),
        ("overturned", mix("FP", 40, 60, 30) + mix("NAMED", 60, 40, 4, "WRONG_PLACE_OR_MEASURE"), "OVERTURNED_AS_CLASS"),
        ("c(FP) <= c(REAL), FP cites less", mix("FP", 40, 60, 6) + mix("NAMED", 60, 40, 20), "BLIND"),
        ("all CLEARED: e(REAL) undefined", mix("FP", 10, 0) + mix("SUBSET_ONLY", 5, 0), "BLIND"),
    ]
    for label, spec, want in cases:
        tracked, verdicts = synth(spec)
        got = readout_doc(rule, tracked, verdicts)
        expect(got["outcome"] == want, f"fixture '{label}': {got['outcome']} != {want} ({got['outcome_why']})")
    tracked, verdicts = synth(mix("FP", 70, 30) + mix("NAMED", 30, 50) + mix("SUBSET_ONLY", 10, 10))
    got = readout_doc(rule, tracked, verdicts)
    expect(got["difference_fp_minus_real"] == 0.3 and got["shares"]["REAL"] == {"cleared": 40, "with_verdict": 100, "c": 0.4},
           "fixture boundary: REAL = NAMED + SUBSET_ONLY, difference 0.3")
    tracked, verdicts = synth(mix("FP", 300, 100) + mix("NAMED", 55, 45))
    p = fisher_greater(300, 100, 55, 45)
    expect(p < Fraction(1, 100) and readout_doc(rule, tracked, verdicts)["fisher"]["p_one_sided"] == float(f"{float(p):.6g}"),
           "fixture between: p must be < 0.01 and reported")
    spec = [("FP", 1, True, "NOT_CLEARED", ["WRONG_ENTITY", "NONE"]), ("FP", 1, True, "NOT_CLEARED", ["WRONG_SIGN", "WRONG_SIGN"]),
            ("FP", 1, True, "NOT_CLEARED", ["WRONG_SIGN", "WRONG_PLACE_OR_MEASURE"]), ("FP", 1, True, "CLEARED", ["NONE", "NONE"]),
            ("FP", 1, True, "NOT_CLEARED", ["NOT_IN_TEXT", None]),
            ("NAMED", 1, True, "CLEARED", ["NONE", "NONE"]), ("NAMED", 1, True, "NOT_CLEARED", ["WRONG_ENTITY", "NONE"]),
            ("SUBSET_ONLY", 1, True, "CLEARED", ["NONE", "NONE"]), ("OTHER", 1, True, "CLEARED", ["NONE", "NONE"]),
            ("OTHER", 1, True, "NOT_CLEARED", ["WRONG_ENTITY", "NONE"]), ("SUBREGION_ONLY", 1, True, "CLEARED", ["NONE", "NONE"]),
            ("SUBREGION_ONLY", 1, True, "NOT_CLEARED", ["WRONG_ENTITY", "NONE"]), ("NAMED", 1, False, None, [])]
    tracked, verdicts = synth(spec)
    got = readout_doc(rule, tracked, verdicts)
    expect([x["item_id"] for x in got["contested"]] == ["F-0", "F-2", "F-5", "F-7", "F-8"],
           f"fixture contested: {[x['item_id'] for x in got['contested']]}")
    expect(got["items"] == {"tracked": 13, "judged": 12, "verdict_rows": 12, "no_verdict": 0, "not_judged": {"PROPOSAL": 1}},
           f"fixture items: {got['items']}")
    expect(got["table"]["NAMED"]["removed"] == {"CLEARED": 1, "NOT_CLEARED": 1, "NO_VERDICT": 0, "NOT_JUDGED": 1},
           "fixture table: NAMED removed")
    bad = [("unknown item", lambda v: v.append({**v[0], "item_id": "F-999"})),
           ("repeated row", lambda v: v.append(dict(v[0]))),
           ("row for a PROPOSAL", lambda v: v.append({**v[0], "item_id": "F-12", "stmt_id": "S-0012"})),
           ("final_state INSUFFICIENT", lambda v: v.__setitem__(0, {**v[0], "final_state": "INSUFFICIENT"}))]
    for label, edit in bad:
        vv = [dict(x) for x in verdicts]
        edit(vv)
        try:
            readout_doc(rule, tracked, vv)
            out.append(f"fixture refuses {label}: accepted")
        except ValueError:
            pass
    return out, len(cases)


# ---------------- --check (2), (3): the rule against P5 and the disk; the registration ----------------

def rule_failures(rule, tracked):
    out = []
    nums = rule_numbers(rule)
    for k in ("real", "confirm_min_difference", "max_p", "blind_difference_below", "contested_cleared", "contested_fp"):
        if nums[k] != P5[k]:
            out.append(f"rule {k} {nums[k]} != P5's {P5[k]}")
    if nums["blind_p_at_least"] != P5["max_p"]:
        out.append("rule: blind's p threshold is not confirm's (P5: 'not significant')")
    if nums["precedence"] != list(OUTCOMES):
        out.append(f"rule precedence {nums['precedence']} != {list(OUTCOMES)}")
    run = rule["run"]
    seats1 = read_json(os.path.join(MM, "registry", "seats-v1.json"))["seats"]
    gate_s = read_json(os.path.join(MM, "runs", "P3B", "seat-gate.json"))["selected"]
    for k, have in (("j1", seats1["j1"]["model"]), ("j2", seats1["j2"]["model"]), ("s", gate_s)):
        if run["seats"][k] != have:
            out.append(f"run.seats.{k} {run['seats'][k]} != disk {have}")
    if any("fable" in m.lower() for m in run["seats"].values()):
        out.append("run.seats: a Fable model")
    gate = read_json(os.path.join(MM, "registry", "gate-v2.json"))
    if "registry/" + gate["prompt"] != run["prompt"] or "R3" not in gate["clearance"]:
        out.append(f"run.prompt {run['prompt']} is not gate-v2's ({gate['prompt']}) or gate-v2 has no R3 clearance")
    with open(os.path.join(MM, "tools", "panel", "panel-b3.mjs"), encoding="utf-8") as f:
        drv = f.read()
    for line in (f"export const BOX_B3 = {run['cap_usd']};", f"export const CONCURRENCY = {run['concurrency']};",
                 f'export const TASK = "{run["task"]}";', f'export const RUN = "{run["phase"]}";', f'export const RULE = "{run["rule"]}";',
                 "export const SEATS_F3 = { " + ", ".join(f'{k}: "{run["seats"][k]}"' for k in ("j1", "j2", "s")) + " };"):
        if line not in drv:
            out.append(f"tools/panel/panel-b3.mjs lacks `{line}`")
    b = run["batch"]
    judged = [t for t in tracked if t.get("judged") is True]
    have = {"tracked": len(tracked), "judged": len(judged),
            "not_judged": dict(sorted(Counter(t["not_judged"] for t in tracked if t.get("judged") is not True).items())),
            "tracked_by_mark": dict(sorted(Counter(t["group"] for t in tracked).items())),
            "judged_by_mark": dict(sorted(Counter(t["group"] for t in judged).items())),
            "first_item": judged[0]["item_id"], "last_item": judged[-1]["item_id"]}
    for k, v in have.items():
        if b[k] != v:
            out.append(f"run.batch.{k} {b[k]} != items.jsonl {v}")
    removed = [t for t in tracked if not t["present_rsi9"]]
    blocks = [removed] + [[t for t in tracked if t["present_rsi9"] and t["group"] == g] for g in ("SUBREGION_ONLY", "FP")]
    if ([t["order"] for t in tracked] != list(range(len(tracked))) or sum(blocks, []) != tracked
            or any([t["stmt_id"] for t in bl] != sorted(t["stmt_id"] for t in bl) for bl in blocks)
            or {t["group"] for t in removed} != {"NAMED", "SUBSET_ONLY", "OTHER"} or len(removed) != b["removed"]):
        out.append("items.jsonl is not in P3's order (the removed by stmt_id, then SUBREGION_ONLY, then FP, each by stmt_id)")
    return out


def registration_problems():
    if not os.path.exists(REGISTRATION):
        return None
    rec = read_json(REGISTRATION)
    out = [] if rec.get("stage") == "B3" else [f"stage {rec.get('stage')}"]
    files = rec.get("files", {})
    for f in (RULE_FILE, os.path.abspath(__file__), TRACKED):
        p = os.path.relpath(f, ROOT).replace(os.sep, "/")
        if p not in files:
            out.append(f"{p} is not registered")
    for p, h in files.items():
        f = os.path.join(ROOT, p)
        if not os.path.isfile(f) or sha_lf(f) != h:
            out.append(f"{p} changed since registration")
    return out


def compute(rule):
    tracked = read_jsonl(TRACKED)
    verdicts = read_jsonl(VERDICTS) if os.path.exists(VERDICTS) else []
    run_status = read_json(RUN_JSON).get("status") if os.path.exists(RUN_JSON) else None
    ledger = read_json(LEDGER) if os.path.exists(LEDGER) else None
    return tracked, readout_doc(rule, tracked, verdicts, run_status, ledger, sha_lf(RULE_FILE))


def main():
    a = sys.argv[1:]
    if a not in ([], ["--check"]):
        sys.exit(__doc__)
    rule = read_json(RULE_FILE)
    tracked, doc = compute(rule)
    reg = registration_problems()
    if a == []:
        if not os.path.exists(RUN_JSON):
            sys.exit(f"refusing: {rel(RUN_JSON)} absent (the run has not ended)")
        if reg is None or reg:
            sys.exit(f"refusing: REGISTRATION-B3 {'absent' if reg is None else '; '.join(reg)} (P4)")
        with open(OUT, "w", encoding="utf-8", newline="\n") as f:
            f.write(dump(doc))
        print(f"wrote {rel(OUT)}: outcome {doc['outcome']}; {doc['outcome_why']}; contested {len(doc['contested'])}")
        return
    fails, ncases = fixture_failures(rule)
    print(f"b3 readout --check fixture: {'OK' if not fails else 'FAILED'} ({ncases} outcome cases, Fisher closed forms, contested, refusals)")
    rf = rule_failures(rule, tracked)
    print(f"b3 readout --check rule and run block: {'OK' if not rf else 'FAILED'}")
    fails += rf
    if reg is None:
        print("b3 readout --check registration: absent (T2 registers it before any request)")
    else:
        print(f"b3 readout --check registration: {'OK' if not reg else 'FAILED'}")
        fails += reg
    i = doc["items"]
    print(f"b3 readout --check run files: tracked {i['tracked']} judged {i['judged']} verdict rows {i['verdict_rows']} "
          f"no_verdict {i['no_verdict']} run_status {doc['run_status']}; outcome {doc['outcome']} ({doc['outcome_why']})")
    if os.path.exists(OUT):
        with open(OUT, encoding="utf-8") as f:
            same = f.read().replace("\r\n", "\n") == dump(doc)
        print(f"{rel(OUT)} --check: {'OK' if same else 'STALE'}")
        fails += [] if same else [f"{rel(OUT)} stale"]
    elif i["verdict_rows"] or doc["run_status"] is not None:
        fails.append(f"{rel(OUT)} absent although the run has verdicts or a status")
        print(f"{rel(OUT)} --check: ABSENT")
    else:
        print(f"{rel(OUT)} --check: not written yet (no verdicts yet): OK")
    for x in fails:
        print(f"  FAIL: {x}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
