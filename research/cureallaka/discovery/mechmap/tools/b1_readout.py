"""B1 readout (discovery/mechmap/HANDOFF-2026-10-20c T2, pinned rule P5): the unchanged gate's verdicts on the 230 RSI-origin
candidates of store/rsi10, counted per origin, by the registered rule registry/b1-readout-v1.json. Offline: no model call
and no request of any kind. It reads ids, enums, counts and costs, writes runs/B1/readout.json and nothing else, and never
writes a store (P6) or re-decides a verdict (P1).

    py -B discovery/mechmap/tools/b1_readout.py           # T4: runs/B1/readout.json
    py -B discovery/mechmap/tools/b1_readout.py --check   # writes nothing (below)

Inputs: runs/B1/judging/items.jsonl (one tracked row per statement: origin = `group`, judged, not_judged, b3_item_id,
b3_guard), runs/B1/judging/verdicts.jsonl (tools/panel/panel-b1.mjs: final_state CLEARED or NOT_CLEARED, seat rows,
problems), runs/B1/judging/run.json (the run's final status), runs/B1/ledger.json (spend at seat prices, and billed) and,
read-only, B3's runs/B3/judging/verdicts.jsonl, held to the rule's pinned sha256 and joined by stmt_id to the JUDGED_IN_B3
items in a column of their own (P5). Counts only: no test, no threshold, no outcome (P5).
The write refuses while run.json is absent (the run has not ended), when B3's verdicts are not the pinned file, when
registry/REGISTRATION-B1.json is absent or does not list the rule, this tool and the items, or when any file it lists has
changed since (P4).
--check runs, in order: (1) the synthetic fixture (in memory: both states, every abstention case, both columns, every
not-judged reason, a guard DIFFERS item, the R3 recompute count and the refused inputs); (2) the rule file against P5 and
its `run` block against the disk (seat files, gate, driver and preflight constants, the batch's counts, guard and P3 order,
B3's pinned file); (3) the registration, when it exists; (4) the readout recomputed from the run's files: identical to
runs/B1/readout.json, or, before the run (no verdicts yet and no readout), the counts it would report. Exit 1 on any failure.
"""
import hashlib
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
ROOT = os.path.normpath(os.path.join(MM, "..", ".."))
RULE_FILE = os.path.join(MM, "registry", "b1-readout-v1.json")
REGISTRATION = os.path.join(MM, "registry", "REGISTRATION-B1.json")
RUNS_B1 = os.path.join(MM, "runs", "B1")
TRACKED = os.path.join(RUNS_B1, "judging", "items.jsonl")
VERDICTS = os.path.join(RUNS_B1, "judging", "verdicts.jsonl")
RUN_JSON = os.path.join(RUNS_B1, "judging", "run.json")
LEDGER = os.path.join(RUNS_B1, "ledger.json")
OUT = os.path.join(RUNS_B1, "readout.json")
B3_VERDICTS = os.path.join(MM, "runs", "B3", "judging", "verdicts.jsonl")
BRIEF = "discovery/mechmap/HANDOFF-2026-10-20c.md"
# P5 as the brief states it (§4), and rulings 1-2 (§1); the rule file must say the same.
P5 = {"origins": ["RSI-1", "RSI-3", "RSI-4", "RSI-6", "RSI-10"], "not_judged": {"PROPOSAL", "LABEL_EMPTY", "TEXT_EMPTY", "JUDGED_IN_B3"},
      "columns": ["b1", "b3"], "key": "stmt_id"}
RULINGS = {"box_usd": 5, "cap_usd": 4.40, "concurrency": 4, "batches": 1}
STATES = ("CLEARED", "NOT_CLEARED")
COLUMNS = ("b1", "b3")
SEATS = ("j1", "j2", "s")
# A seat that gave no answer: filtered, unparseable (p3blib.mjs abstainedS; panel-v2.mjs judgeSeat), S not called, no row.
ABSTAIN = ("FILTERED", "UNPARSEABLE", "NOT_CALLED", None)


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


def num(x, digits=6):
    return None if x is None else round(float(x), digits)


def answer(seat):
    """A seat row's answer as the readout counts it: FILTERED, UNPARSEABLE, else its parsed verdict (None: no row)."""
    if not seat:
        return None
    if seat.get("filtered"):
        return "FILTERED"
    if seat.get("unparseable"):
        return "UNPARSEABLE"
    return str(seat.get("verdict"))


def deciding(v):
    """J1's answer, and S's when J2's answer was a content-filter abstention, else J2's (p3blib.mjs bothJudgesS)."""
    if (v.get("j2") or {}).get("filtered"):
        return answer(v.get("j1")), answer(v.get("s")) or "NOT_CALLED"
    return answer(v.get("j1")), answer(v.get("j2"))


def r3(v):
    """gate-v2 R3 recomputed from the seats; the readout only counts a difference from final_state, never corrects it."""
    return "CLEARED" if deciding(v) == ("SUPPORTED", "SUPPORTED") else "NOT_CLEARED"


def abstained(v):
    """NOT_CLEARED resting on an abstention alone: a deciding seat abstained and no deciding seat answered otherwise
    than SUPPORTED (a parsed CANNOT_DETERMINE is an answer)."""
    ans = deciding(v)
    return (v["final_state"] == "NOT_CLEARED" and any(a in ABSTAIN for a in ans)
            and all(a in ABSTAIN or a == "SUPPORTED" for a in ans))


def readout_doc(rule, tracked, verdicts, b3_verdicts, run_status=None, ledger=None, rule_sha=None, b3_sha=None):
    """The readout (pure). Refuses (ValueError) a tracked row outside the rule, a B1 verdict row that is not one tracked
    judged item's or repeats one, and a B3 join that is not exactly one row per JUDGED_IN_B3 item."""
    origins, reasons = rule["readout"]["origins"], rule["readout"]["not_judged"]
    by_id = {t["item_id"]: t for t in tracked}
    by_stmt = {t["stmt_id"]: t for t in tracked}
    if len(by_id) != len(tracked) or len(by_stmt) != len(tracked):
        raise ValueError("tracked item ids or stmt_ids repeat")
    for t in tracked:
        if t.get("group") not in origins:
            raise ValueError(f"{t['item_id']}: origin {t.get('group')}")
        nj = t.get("not_judged")
        if (t.get("judged") is True) != (nj is None) or (nj is not None and nj not in reasons):
            raise ValueError(f"{t['item_id']}: judged {t.get('judged')}, not_judged {nj}")
        if t.get("not_judged") == "JUDGED_IN_B3" and (t.get("b3_guard") != "IDENTICAL" or not t.get("b3_item_id")):
            raise ValueError(f"{t['item_id']}: JUDGED_IN_B3 with guard {t.get('b3_guard')}, b3_item_id {t.get('b3_item_id')}")
    rows = {}
    for v in verdicts:
        t = by_id.get(v.get("item_id"))
        if t is None or t.get("judged") is not True:
            raise ValueError(f"B1 verdict row {v.get('item_id')}: not a tracked item judged in B1")
        if v["item_id"] in rows:
            raise ValueError(f"B1 verdict row {v['item_id']}: repeated")
        if v.get("final_state") not in STATES or v.get("stmt_id") != t["stmt_id"]:
            raise ValueError(f"B1 verdict row {v['item_id']}: final_state {v.get('final_state')}, stmt_id {v.get('stmt_id')}")
        rows[v["item_id"]] = v
    b3, b3_differs = {}, 0
    for v in b3_verdicts:
        t = by_stmt.get(v.get("stmt_id"))
        if t is None:
            continue
        if t.get("not_judged") != "JUDGED_IN_B3":
            if t.get("judged") is True and t.get("b3_guard") == "DIFFERS":
                b3_differs += 1  # ruling 1: its STATEMENT differs from B3's, so B1 judges it and B3's row is not joined
                continue
            raise ValueError(f"B3 verdict row for {t['item_id']} ({t.get('not_judged') or 'judged in B1'}): only JUDGED_IN_B3 joins")
        if t["item_id"] in b3:
            raise ValueError(f"B3 verdict rows repeat stmt_id {v['stmt_id']}")
        if v.get("item_id") != t["b3_item_id"] or v.get("final_state") not in STATES:
            raise ValueError(f"B3 verdict row {v.get('item_id')}: b3_item_id {t['b3_item_id']}, final_state {v.get('final_state')}")
        b3[t["item_id"]] = v
    missing = [t["item_id"] for t in tracked if t.get("not_judged") == "JUDGED_IN_B3" and t["item_id"] not in b3]
    if missing:
        raise ValueError(f"{len(missing)} JUDGED_IN_B3 item(s) with no B3 verdict row, e.g. {missing[0]}")
    blank = {"b1": ("judged", "CLEARED", "NOT_CLEARED", "abstained", "NO_VERDICT"), "b3": ("joined", "CLEARED", "NOT_CLEARED", "abstained")}
    per = {o: {"tracked": 0, **{c: dict.fromkeys(blank[c], 0) for c in COLUMNS}, "not_judged": dict.fromkeys(reasons, 0)}
           for o in origins}
    seats = {c: {o: {**{s: Counter() for s in SEATS}, "s_called": 0} for o in origins} for c in COLUMNS}
    problems = {c: {o: Counter() for o in origins} for c in COLUMNS}
    differs = dict.fromkeys(COLUMNS, 0)
    for t in tracked:
        o = t["group"]
        p = per[o]
        p["tracked"] += 1
        if t.get("judged") is True:
            col, v = "b1", rows.get(t["item_id"])
            p["b1"]["judged"] += 1
            if v is None:
                p["b1"]["NO_VERDICT"] += 1
                continue
        else:
            p["not_judged"][t["not_judged"]] += 1
            col, v = "b3", b3.get(t["item_id"])
            if v is None:
                continue
            p["b3"]["joined"] += 1
        p[col][v["final_state"]] += 1
        p[col]["abstained"] += abstained(v)
        differs[col] += r3(v) != v["final_state"]
        st = seats[col][o]
        for s in SEATS:
            if v.get(s):
                st[s][answer(v[s])] += 1
        st["s_called"] += bool(v.get("s_called"))
        if v["final_state"] == "NOT_CLEARED":
            problems[col][o].update(sorted({x for x in (v.get("problems") or []) if x}))
    totals = {"tracked": sum(per[o]["tracked"] for o in origins),
              **{c: {k: sum(per[o][c][k] for o in origins) for k in blank[c]} for c in COLUMNS},
              "not_judged": {r: sum(per[o]["not_judged"][r] for o in origins) for r in reasons}}
    spend = None
    if ledger is not None:
        phases = ledger.get("phases", {})
        seat_usd = sum(ph.get("costUsd", 0) for ph in phases.values())
        spend = {"seat_price_usd": num(seat_usd), "billed_usd": num(sum(ph.get("openrouter_cost_usd", 0) for ph in phases.values())),
                 "calls": sum(ph.get("calls", 0) for ph in phases.values()), "cap_usd": rule["run"]["cap_usd"],
                 "box_usd": rule["run"]["box_usd"], "within_cap": seat_usd <= rule["run"]["cap_usd"]}
    return {
        "schema": "mechmap/b1-readout-result/v1",
        "brief": f"{BRIEF} T4 (rule written in T2)",
        "rule": "registry/b1-readout-v1.json",
        "rule_sha256_lf": rule_sha,
        "b3_verdicts": {"file": rule["readout"]["b3_join"]["file"], "sha256_lf": b3_sha},
        "run_status": run_status,
        "spend": spend,
        "test": "none (P5): counts only; no share, rate, threshold, outcome or ranking",
        "items": {"tracked": len(tracked), "judged_in_b1": totals["b1"]["judged"], "b1_verdict_rows": len(rows),
                  "no_verdict": totals["b1"]["NO_VERDICT"], "b3_joined": len(b3), "b3_differs_not_joined": b3_differs},
        "by_origin": per,
        "totals": totals,
        "r3_recompute_differs": differs,
        "seats_by_origin": {c: {o: {**{s: dict(sorted(st[s].items())) for s in SEATS}, "s_called": st["s_called"]}
                                for o, st in seats[c].items()} for c in COLUMNS},
        "problems_not_cleared_by_origin": {c: {o: dict(sorted(pc.items())) for o, pc in problems[c].items()} for c in COLUMNS},
    }


# ---------------- --check (1): the synthetic fixture ----------------

def seat(a, problem="NONE"):
    if a is None:
        return None
    if a in ("FILTERED", "UNPARSEABLE"):
        return {"verdict": "CANNOT_DETERMINE", "filtered": a == "FILTERED", "unparseable": a == "UNPARSEABLE", "raw": None,
                "problem": None}
    return {"verdict": a, "filtered": False, "unparseable": False, "raw": a, "problem": problem}


def synth(spec):
    """spec: (origin, not_judged or None, b3_guard, B1 row or None, B3 row or None), a row = (final_state, j1, j2, s).
    Tracked rows (ids F-<n>, B3 ids G-<n>), B1 verdict rows and B3 verdict rows, plus one B3 row outside the frame."""
    tracked, b1, b3 = [], [], [{"item_id": "G-out", "stmt_id": "S-out", "final_state": "CLEARED", "j1": seat("SUPPORTED"),
                                "j2": seat("SUPPORTED"), "s": None, "s_called": False, "problems": ["NONE", "NONE"]}]
    for i, (origin, reason, guard, r1, r3_) in enumerate(spec):
        t = {"item_id": f"F-{i}", "stmt_id": f"S-{i:04d}", "group": origin, "order": i, "judged": reason is None,
             "not_judged": reason, "b3_guard": guard, "b3_item_id": f"G-{i}" if guard else None}
        tracked.append(t)
        for out, r, iid in ((b1, r1, t["item_id"]), (b3, r3_, t["b3_item_id"])):
            if r:
                state, j1, j2, s = r
                probs = ["NONE", "NONE"] if state == "CLEARED" else ["WRONG_SIGN", "NOT_IN_TEXT"]
                out.append({"item_id": iid, "stmt_id": t["stmt_id"], "group": origin, "final_state": state, "j1": seat(j1),
                            "j2": seat(j2), "s": seat(s), "s_called": s is not None, "problems": probs})
    return tracked, b1, b3


SUP, NOT, CD, FIL, UNP = "SUPPORTED", "NOT_SUPPORTED", "CANNOT_DETERMINE", "FILTERED", "UNPARSEABLE"
FIXTURE = [
    ("RSI-1", None, None, ("CLEARED", SUP, SUP, None), None),
    ("RSI-1", None, None, ("CLEARED", SUP, FIL, SUP), None),
    ("RSI-1", None, None, ("NOT_CLEARED", NOT, SUP, None), None),
    ("RSI-1", None, None, ("NOT_CLEARED", UNP, SUP, None), None),           # abstained (J1)
    ("RSI-3", None, None, ("NOT_CLEARED", SUP, FIL, FIL), None),            # abstained (S)
    ("RSI-3", None, None, ("NOT_CLEARED", NOT, FIL, UNP), None),            # J1 said no: not abstained
    ("RSI-4", None, None, ("NOT_CLEARED", CD, SUP, None), None),            # a parsed CANNOT_DETERMINE: not abstained
    ("RSI-4", None, None, ("NOT_CLEARED", SUP, FIL, None), None),           # abstained (S not called)
    ("RSI-6", None, None, ("NOT_CLEARED", UNP, FIL, SUP), None),            # abstained (J1)
    ("RSI-6", None, None, ("CLEARED", NOT, SUP, None), None),               # final_state is not R3's: counted, kept
    ("RSI-10", None, None, None, None),                                     # NO_VERDICT
    ("RSI-10", None, "DIFFERS", ("CLEARED", SUP, SUP, None), ("NOT_CLEARED", NOT, NOT, None)),
    ("RSI-1", "PROPOSAL", None, None, None),
    ("RSI-3", "LABEL_EMPTY", None, None, None),
    ("RSI-4", "TEXT_EMPTY", None, None, None),
    ("RSI-6", "DEFINITION_EMPTY", None, None, None),
    ("RSI-1", "JUDGED_IN_B3", "IDENTICAL", None, ("CLEARED", SUP, SUP, None)),
    ("RSI-4", "JUDGED_IN_B3", "IDENTICAL", None, ("NOT_CLEARED", SUP, FIL, FIL)),
]


def fixture_failures(rule):
    out = []
    expect = lambda cond, what: out.append(what) if not cond else None  # noqa: E731
    tracked, b1, b3 = synth(FIXTURE)
    got = readout_doc(rule, tracked, b1, b3)
    tot = got["totals"]
    expect(tot["b1"] == {"judged": 12, "CLEARED": 4, "NOT_CLEARED": 7, "abstained": 4, "NO_VERDICT": 1}, f"fixture b1 totals {tot['b1']}")
    expect(tot["b3"] == {"joined": 2, "CLEARED": 1, "NOT_CLEARED": 1, "abstained": 1}, f"fixture b3 totals {tot['b3']}")
    expect(tot["not_judged"] == {"PROPOSAL": 1, "LABEL_EMPTY": 1, "DEFINITION_EMPTY": 1, "TEXT_EMPTY": 1, "JUDGED_IN_B3": 2},
           f"fixture not_judged {tot['not_judged']}")
    bo = got["by_origin"]
    expect(bo["RSI-1"]["b1"] == {"judged": 4, "CLEARED": 2, "NOT_CLEARED": 2, "abstained": 1, "NO_VERDICT": 0}, "fixture RSI-1 b1")
    expect(bo["RSI-3"]["b1"]["abstained"] == 1 and bo["RSI-4"]["b1"]["abstained"] == 1 and bo["RSI-6"]["b1"]["abstained"] == 1,
           "fixture: abstained per origin (S filtered, S not called, J1 unparseable)")
    expect(bo["RSI-10"]["b1"] == {"judged": 2, "CLEARED": 1, "NOT_CLEARED": 0, "abstained": 0, "NO_VERDICT": 1}, "fixture RSI-10 b1")
    expect(bo["RSI-4"]["b3"] == {"joined": 1, "CLEARED": 0, "NOT_CLEARED": 1, "abstained": 1} and bo["RSI-4"]["tracked"] == 4,
           "fixture RSI-4 b3")
    expect(got["r3_recompute_differs"] == {"b1": 1, "b3": 0}, f"fixture r3 differs {got['r3_recompute_differs']}")
    expect(got["items"] == {"tracked": 18, "judged_in_b1": 12, "b1_verdict_rows": 11, "no_verdict": 1, "b3_joined": 2,
                            "b3_differs_not_joined": 1}, f"fixture items {got['items']}")
    expect(got["seats_by_origin"]["b1"]["RSI-3"] == {"j1": {NOT: 1, SUP: 1}, "j2": {FIL: 2}, "s": {FIL: 1, UNP: 1}, "s_called": 2},
           "fixture seats RSI-3")
    expect(got["problems_not_cleared_by_origin"]["b3"]["RSI-4"] == {"NOT_IN_TEXT": 1, "WRONG_SIGN": 1}, "fixture problems b3 RSI-4")
    bad = [("B1 row for an unknown item", lambda t, v, w: v.append({**v[0], "item_id": "F-999"})),
           ("repeated B1 row", lambda t, v, w: v.append(dict(v[0]))),
           ("B1 row for a PROPOSAL", lambda t, v, w: v.append({**v[0], "item_id": "F-12", "stmt_id": "S-0012"})),
           ("B1 row for a JUDGED_IN_B3 item", lambda t, v, w: v.append({**v[0], "item_id": "F-16", "stmt_id": "S-0016"})),
           ("B1 final_state INSUFFICIENT", lambda t, v, w: v.__setitem__(0, {**v[0], "final_state": "INSUFFICIENT"})),
           ("B1 row with another stmt_id", lambda t, v, w: v.__setitem__(0, {**v[0], "stmt_id": "S-0001"})),
           ("JUDGED_IN_B3 with no B3 row", lambda t, v, w: w.pop()),
           ("B3 rows repeating a stmt_id", lambda t, v, w: w.append(dict(w[-1]))),
           ("B3 row for an item judged in B1", lambda t, v, w: w.append({**w[-1], "item_id": "G-x", "stmt_id": "S-0000"})),
           ("B3 row for a PROPOSAL", lambda t, v, w: w.append({**w[-1], "item_id": "G-x", "stmt_id": "S-0012"})),
           ("B3 row with another item_id", lambda t, v, w: w.__setitem__(-1, {**w[-1], "item_id": "G-x"})),
           ("unknown origin", lambda t, v, w: t.__setitem__(0, {**t[0], "group": "RSI-2"})),
           ("unknown not_judged", lambda t, v, w: t.__setitem__(12, {**t[12], "not_judged": "OTHER"})),
           ("JUDGED_IN_B3 not IDENTICAL", lambda t, v, w: t.__setitem__(16, {**t[16], "b3_guard": "DIFFERS"}))]
    for label, edit in bad:
        tt, vv, ww = [dict(x) for x in tracked], [dict(x) for x in b1], [dict(x) for x in b3]
        edit(tt, vv, ww)
        try:
            readout_doc(rule, tt, vv, ww)
            out.append(f"fixture refuses {label}: accepted")
        except ValueError:
            pass
    return out, len(FIXTURE), len(bad)


# ---------------- --check (2), (3): the rule against P5 and the disk; the registration ----------------

def rule_failures(rule, tracked):
    out = []
    ro, run = rule["readout"], rule["run"]
    if ro["origins"] != P5["origins"] or not P5["not_judged"] <= set(ro["not_judged"]) or list(ro["columns"]) != P5["columns"]:
        out.append(f"rule readout origins, not_judged or columns are not P5's ({ro['origins']}, {ro['not_judged']}, {list(ro['columns'])})")
    if ro["b3_join"]["key"] != P5["key"] or not ro["test"].startswith("none"):
        out.append("rule: the B3 join is not by stmt_id, or the rule has a test (P5: no test, no threshold)")
    for k, want in RULINGS.items():
        have = run["batch"][k] if k == "batches" else run[k]
        if have != want:
            out.append(f"run.{k} {have} != {want} (rulings 1-2, D-081)")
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
    fit = run["fit"]
    want = {"tools/panel/panel-b1.mjs": (
                f"export const BOX_B1 = {run['box_usd']};", f"export const CAP = {run['cap_usd']:.2f};",
                f"export const HIGH_RATE = {fit['high_rate_usd_per_item']};", f"export const IN_FLIGHT = {fit['in_flight']};",
                f"export const CONCURRENCY = {run['concurrency']};", f'export const TASK = "{run["task"]}";',
                f'export const RUN = "{run["phase"]}";', f'export const RULE = "{run["rule"]}";',
                "export const SEATS_F3 = { " + ", ".join(f'{k}: "{run["seats"][k]}"' for k in SEATS) + " };"),
            "tools/panel/preflight_b1.mjs": (f"export const CAP_USD = {run['cap_usd']:.2f};",)}
    for f, lines in want.items():
        with open(os.path.join(MM, f), encoding="utf-8") as fh:
            src = fh.read()
        out += [f"{f} lacks `{x}`" for x in lines if x not in src]
    b = run["batch"]
    judged = [t for t in tracked if t.get("judged") is True]
    guard = Counter(t.get("b3_guard") for t in tracked if t.get("b3_guard"))
    have = {"tracked": len(tracked), "judged": len(judged),
            "not_judged": dict(sorted(Counter(t["not_judged"] for t in tracked if t.get("judged") is not True).items())),
            "tracked_by_origin": dict(sorted(Counter(t["group"] for t in tracked).items())),
            "judged_by_origin": dict(sorted(Counter(t["group"] for t in judged).items())),
            "judged_in_b3_guard": {"compared": sum(guard.values()), "identical": guard["IDENTICAL"], "differs": guard["DIFFERS"]},
            "first_item": judged[0]["item_id"], "last_item": judged[-1]["item_id"]}
    for k, v in have.items():
        if b[k] != v:
            out.append(f"run.batch.{k} {b[k]} != items.jsonl {v}")
    if b["items_file"] != rel(TRACKED):
        out.append(f"run.batch.items_file {b['items_file']} != {rel(TRACKED)}")
    if ([t["order"] for t in tracked] != list(range(len(tracked)))
            or tracked != sorted(tracked, key=lambda t: (P5["origins"].index(t["group"]), t["stmt_id"]))):
        out.append("items.jsonl is not in P3's order (origin RSI-1, RSI-3, RSI-4, RSI-6, RSI-10, each by stmt_id)")
    j = ro["b3_join"]
    if j["file"] != rel(B3_VERDICTS) or sha_lf(B3_VERDICTS) != j["sha256_lf"]:
        out.append(f"{rel(B3_VERDICTS)} is not the pinned file (b3_join)")
    return out


def registration_problems():
    if not os.path.exists(REGISTRATION):
        return None
    rec = read_json(REGISTRATION)
    out = [] if rec.get("stage") == "B1" else [f"stage {rec.get('stage')}"]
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
    return tracked, readout_doc(rule, tracked, verdicts, read_jsonl(B3_VERDICTS), run_status, ledger, sha_lf(RULE_FILE),
                                sha_lf(B3_VERDICTS))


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
        if doc["b3_verdicts"]["sha256_lf"] != rule["readout"]["b3_join"]["sha256_lf"]:
            sys.exit(f"refusing: {rel(B3_VERDICTS)} is not the pinned file (b3_join)")
        if reg is None or reg:
            sys.exit(f"refusing: REGISTRATION-B1 {'absent' if reg is None else '; '.join(reg)} (P4)")
        with open(OUT, "w", encoding="utf-8", newline="\n") as f:
            f.write(dump(doc))
        t = doc["totals"]
        print(f"wrote {rel(OUT)}: b1 {t['b1']}; b3 {t['b3']}; run_status {doc['run_status']}")
        return
    fails, ncases, nbad = fixture_failures(rule)
    print(f"b1 readout --check fixture: {'OK' if not fails else 'FAILED'} ({ncases} rows: states, abstentions, both columns, "
          f"every not-judged reason, a DIFFERS item, the R3 recompute; {nbad} refusals)")
    rf = rule_failures(rule, tracked)
    print(f"b1 readout --check rule and run block: {'OK' if not rf else 'FAILED'}")
    fails += rf
    if reg is None:
        print("b1 readout --check registration: absent (T2 registers it before any request)")
    else:
        print(f"b1 readout --check registration: {'OK' if not reg else 'FAILED'}")
        fails += reg
    i, t = doc["items"], doc["totals"]
    print(f"b1 readout --check run files: tracked {i['tracked']} judged in B1 {i['judged_in_b1']} B1 verdict rows "
          f"{i['b1_verdict_rows']} no_verdict {i['no_verdict']} run_status {doc['run_status']}; B3 joined {i['b3_joined']} "
          f"(CLEARED {t['b3']['CLEARED']}, NOT_CLEARED {t['b3']['NOT_CLEARED']}, abstained {t['b3']['abstained']}); "
          f"not judged {t['not_judged']}; R3 recompute differs {doc['r3_recompute_differs']}")
    if os.path.exists(OUT):
        with open(OUT, encoding="utf-8") as f:
            same = f.read().replace("\r\n", "\n") == dump(doc)
        print(f"{rel(OUT)} --check: {'OK' if same else 'STALE'}")
        fails += [] if same else [f"{rel(OUT)} stale"]
    elif i["b1_verdict_rows"] or doc["run_status"] is not None:
        fails.append(f"{rel(OUT)} absent although the run has verdicts or a status")
        print(f"{rel(OUT)} --check: ABSENT")
    else:
        print(f"{rel(OUT)} --check: not written yet (no verdicts yet): OK")
    for x in fails:
        print(f"  FAIL: {x}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
