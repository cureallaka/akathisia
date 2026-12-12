"""B2 readout (discovery/mechmap/HANDOFF-2026-10-20d T3, pinned rule P5): the unchanged readout rule's verdicts on RSI-2's
review set (runs/RSI-2/review-items.jsonl: 3559 items, 512 phrases, 711 rows), counted per phrase x construct and by
rows-per-phrase band, by the registered rule registry/b2-readout-v1.json. Offline: no model call and no request of any kind.
It reads ids, enums, counts and costs, writes runs/B2/readout.json and nothing else, and never writes a store (P6) or
re-decides a verdict (P1). A phrase is held in memory only to join an item to its phrase's row count; it is never printed
or written (a phrase is named by its rank in P3's order and its first item id).

    py -B discovery/mechmap/tools/b2_readout.py           # T5: runs/B2/readout.json
    py -B discovery/mechmap/tools/b2_readout.py --check   # writes nothing (below)

Inputs: runs/RSI-2/review-items.jsonl (the tracked set: item_id, phrase, construct, in P3's order) and, read by key,
runs/RSI-2/inventory.json (the TO_REVIEW phrases' state, rows and constructs_to_judge: the band), both held to the rule's
pinned sha256; runs/B2/review/verdicts.jsonl (tools/panel/panel-b2.mjs: final_state ENTERED or NOT_ENTERED, direction, seat
rows j1, j2, s), runs/B2/review/run.json (the run's final status) and runs/B2/ledger.json (spend at seat prices, and billed).
States (readout_v3.py entered_pairs): ENTERED and NOT_ENTERED as the row's final_state; an item with no verdict row is
NOT_JUDGED:CAP when the run stopped CAP_REACHED, else NOT_JUDGED:NOT_REACHED. Abstained (P5: J2's answer a content-filter
abstention and S not entering) is a sub-count of NOT_ENTERED, beside it. Counts only: no test, no threshold, no outcome (P5).
The write refuses while run.json is absent (the run has not ended), when an input is not the pinned file, when
registry/REGISTRATION-B2.json is absent, is not stage B2 or does not list exactly the rule's thirteen files, or when any
file it lists has changed since (P4).
--check runs, in order: (1) the synthetic fixture (in memory: both states and both directions, S standing in, every
abstention case, J1 and J2 abstentions that are not P5's, a row whose final_state is not the rule's, a gap and a tail
under each stop, three bands, out-of-vocabulary answers and problems, spend, and the refused inputs); (2) the rule file
against P5 and its `run` block against the disk (seat files, driver and preflight constants, the prompt's sha256, the
pinned inputs, the items' ids, P3 order, constructs and bands, the thirteen files); (3) the registration, when it exists;
(4) the readout recomputed from the run's files: identical to runs/B2/readout.json, or, before the run (no verdicts yet and
no readout), the counts it would report. Exit 1 on any failure.
"""
import hashlib
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
ROOT = os.path.normpath(os.path.join(MM, "..", ".."))
RULE_FILE = os.path.join(MM, "registry", "b2-readout-v1.json")
REGISTRATION = os.path.join(MM, "registry", "REGISTRATION-B2.json")
RUNS_B2 = os.path.join(MM, "runs", "B2")
TRACKED = os.path.join(MM, "runs", "RSI-2", "review-items.jsonl")
INVENTORY = os.path.join(MM, "runs", "RSI-2", "inventory.json")
VERDICTS = os.path.join(RUNS_B2, "review", "verdicts.jsonl")
RUN_JSON = os.path.join(RUNS_B2, "review", "run.json")
LEDGER = os.path.join(RUNS_B2, "ledger.json")
OUT = os.path.join(RUNS_B2, "readout.json")
PROMPT = os.path.join(MM, "registry", "prompts", "readout-review-v2.txt")
BRIEF = "discovery/mechmap/HANDOFF-2026-10-20d.md"
# P5 as the brief states it (§4), and ruling 1 and T3's run block (§1, §5); the rule file must say the same.
STATES = ("ENTERED", "NOT_ENTERED", "NOT_JUDGED:CAP", "NOT_JUDGED:NOT_REACHED")
P5 = {"states": list(STATES), "abstained": "J2_FILTERED_NOT_ENTERED", "per": ["phrase", "construct"], "band": "rows_per_phrase"}
RULINGS = {"box_usd": 10, "cap_usd": 10.00, "concurrency": 4, "n_items": 3559}
# T3's thirteen files, as register.py writes them (relative to the cureallaka root); panel-b2.mjs MUST_REGISTER.
MUST_REGISTER = [f"discovery/mechmap/{p}" for p in (
    "registry/seats-v1.json", "registry/seats-v2.json", "registry/bridge-v1.json", "registry/prompts/readout-review-v2.txt",
    "tools/readout_v5.py", "tools/readout_v3.py", "tools/rsi2_readout.py", "tools/panel/panel-b2.mjs",
    "tools/panel/preflight_b2.mjs", "tools/panel/b2_guard.mjs", "tools/b2_readout.py", "registry/b2-readout-v1.json",
    "runs/RSI-2/review-items.jsonl")]
TASK = "readout-review-v2"
RULE = "readout-v2"
COUNTS = ("items",) + STATES + ("abstained",)
SEATS = ("j1", "j2", "s")
DIRECTIONS = ("SAME_DIRECTION", "OPPOSITE_DIRECTION")
# The task's verdicts and its problem enum (p3blib.mjs TASKS["readout-review-v2"]); anything else is counted as out of vocabulary.
VOCAB = DIRECTIONS + ("NOT_A_MEASURE", "CANNOT_DETERMINE")
PROBLEMS = ("NONE", "TOO_BROAD", "DIFFERENT_PHENOMENON", "OTHER")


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
    """A seat row's answer as the readout counts it: FILTERED, UNPARSEABLE, else its raw verdict when it is one of the
    task's, else OUT_OF_VOCABULARY (None: no row, the seat was not called)."""
    if not seat:
        return None
    if seat.get("filtered"):
        return "FILTERED"
    if seat.get("unparseable"):
        return "UNPARSEABLE"
    return seat.get("raw") if seat.get("raw") in VOCAB else "OUT_OF_VOCABULARY"


def problem(seat):
    p = seat.get("problem")
    return p if p in PROBLEMS else "NOT_GIVEN" if p is None else "OUT_OF_VOCABULARY"


def entered(v):
    """The readout rule recomputed from the seats (readout_v2.py entered; p3blib.mjs enteredDirection): J1's raw verdict a
    direction and J2's the same, or J2's answer a content-filter abstention and S's the same. The readout only counts a
    difference from the row's direction, never corrects it."""
    d1 = (v.get("j1") or {}).get("raw")
    if d1 not in DIRECTIONS:
        return None
    j2 = v.get("j2") or {}
    if j2.get("filtered"):
        return d1 if (v.get("s") or {}).get("raw") == d1 else None
    return d1 if j2.get("raw") == d1 else None


def abstained(v):
    """P5: NOT_ENTERED while J2's answer was a content-filter abstention, so S stood in and did not enter it (S not
    called, filtered, unparseable, or answering otherwise). J1's abstentions and J2's unparseable answers are not P5's
    (S is never called for them, P1); they stay NOT_ENTERED and show in the seats' answers."""
    return v["final_state"] == "NOT_ENTERED" and bool((v.get("j2") or {}).get("filtered"))


def readout_doc(rule, tracked, rows_of, verdicts, run_status=None, ledger=None, shas=None):
    """The readout (pure). Refuses (ValueError) a tracked row repeating an item id or a (phrase, construct) pair, a phrase
    whose items are not together (P3) or that has no row count, and a verdict row that is not one tracked item's, repeats
    one, or whose task, rule, final_state or direction is outside the rule."""
    ids, pairs, phrases, seen = set(), set(), [], set()
    for t in tracked:
        if t["item_id"] in ids or (t["phrase"], t["construct"]) in pairs:
            raise ValueError(f"{t['item_id']}: item id or (phrase, construct) repeated")
        ids.add(t["item_id"])
        pairs.add((t["phrase"], t["construct"]))
        if not phrases or phrases[-1] != t["phrase"]:
            if t["phrase"] in seen:
                raise ValueError(f"{t['item_id']}: its phrase's items are not together (P3)")
            phrases.append(t["phrase"])
            seen.add(t["phrase"])
    for i, p in enumerate(phrases, 1):
        r = rows_of.get(p)
        if type(r) is not int or r < 1:
            raise ValueError(f"phrase rank {i}: no row count ({r!r})")
    rows = {}
    for v in verdicts:
        iid = v.get("item_id")
        if iid not in ids:
            raise ValueError(f"verdict row {iid}: not a tracked item")
        if iid in rows:
            raise ValueError(f"verdict row {iid}: repeated")
        if v.get("task") != TASK or v.get("rule") != RULE:
            raise ValueError(f"verdict row {iid}: task {v.get('task')}, rule {v.get('rule')}")
        fs, d = v.get("final_state"), v.get("direction")
        if fs not in ("ENTERED", "NOT_ENTERED") or (d in DIRECTIONS) != (fs == "ENTERED") or (fs == "NOT_ENTERED" and d is not None):
            raise ValueError(f"verdict row {iid}: final_state {fs}, direction {d}")
        rows[iid] = v
    cap_stop = run_status == "CAP_REACHED"
    last = max((i for i, t in enumerate(tracked) if t["item_id"] in rows), default=-1)
    constructs = list(dict.fromkeys(t["construct"] for t in tracked))
    blank = lambda: dict.fromkeys(COUNTS, 0)  # noqa: E731
    totals, by_construct = blank(), {c: blank() for c in constructs}
    by_band = {str(r): {"phrases": 0, "rows": 0, **blank()} for r in sorted({rows_of[p] for p in phrases})}
    for p in phrases:
        by_band[str(rows_of[p])]["phrases"] += 1
        by_band[str(rows_of[p])]["rows"] += rows_of[p]
    rank = {p: i for i, p in enumerate(phrases)}
    by_phrase = [{"rank": i + 1, "rows": rows_of[p], "first_item": None, "cells": {}} for i, p in enumerate(phrases)]
    directions = dict.fromkeys(DIRECTIONS, 0)
    seats = {s: Counter() for s in SEATS}
    problems = {s: Counter() for s in SEATS}
    abst_s = Counter()
    s_called = differs = cap_gap = 0
    for i, t in enumerate(tracked):
        v = rows.get(t["item_id"])
        ab = False
        if v is None:
            state = "NOT_JUDGED:CAP" if cap_stop else "NOT_JUDGED:NOT_REACHED"
            cap_gap += cap_stop and i < last
            cell = state
        else:
            state, ab = v["final_state"], abstained(v)
            cell = f"ENTERED:{v['direction']}" if state == "ENTERED" else "NOT_ENTERED:ABSTAINED" if ab else "NOT_ENTERED"
            if state == "ENTERED":
                directions[v["direction"]] += 1
            differs += entered(v) != v["direction"]
            for s in SEATS:
                if v.get(s):
                    seats[s][answer(v[s])] += 1
                    problems[s][problem(v[s])] += 1
            s_called += bool(v.get("s"))
            if ab:
                abst_s[answer(v.get("s")) or "NOT_CALLED"] += 1
        for c in (totals, by_band[str(rows_of[t["phrase"]])], by_construct[t["construct"]]):
            c["items"] += 1
            c[state] += 1
            c["abstained"] += ab
        ph = by_phrase[rank[t["phrase"]]]
        ph["first_item"] = ph["first_item"] or t["item_id"]
        ph["cells"][t["construct"]] = cell
    spend = None
    if ledger is not None:
        phases = ledger.get("phases", {})
        seat_usd = sum(ph.get("costUsd", 0) for ph in phases.values())
        spend = {"seat_price_usd": num(seat_usd), "billed_usd": num(sum(ph.get("openrouter_cost_usd", 0) for ph in phases.values())),
                 "calls": sum(ph.get("calls", 0) for ph in phases.values()),
                 "void_calls": sum(ph.get("void_calls", 0) for ph in phases.values()), "cap_usd": rule["run"]["cap_usd"],
                 "box_usd": rule["run"]["box_usd"], "within_cap": seat_usd <= rule["run"]["cap_usd"]}
    shas = shas or {}
    return {
        "schema": "mechmap/b2-readout-result/v1",
        "brief": f"{BRIEF} T5 (rule written in T3)",
        "rule": "registry/b2-readout-v1.json",
        "rule_sha256_lf": shas.get("rule"),
        "inputs": {"review_items": {"file": rel(TRACKED), "sha256_lf": shas.get("review_items")},
                   "inventory": {"file": rel(INVENTORY), "sha256_lf": shas.get("inventory")}},
        "run_status": run_status,
        "spend": spend,
        "test": "none (P5): counts only; no share, rate, threshold, outcome or ranking",
        "items": {"tracked": len(tracked), "phrases": len(phrases), "rows": sum(rows_of[p] for p in phrases),
                  "constructs": len(constructs), "verdict_rows": len(rows), "no_verdict": len(tracked) - len(rows),
                  "not_judged_cap_before_last_verdict": cap_gap},
        "totals": totals,
        "entered_by_direction": directions,
        "by_band": by_band,
        "by_construct": by_construct,
        "by_phrase": by_phrase,
        "abstained_by_s_answer": dict(sorted(abst_s.items())),
        "seats": {**{s: dict(sorted(seats[s].items())) for s in SEATS}, "s_called": s_called},
        "seat_problems": {s: dict(sorted(problems[s].items())) for s in SEATS},
        "rule_recompute_differs": differs,
    }


# ---------------- --check (1): the synthetic fixture ----------------

def seat(a, prob="NONE"):
    if a is None:
        return None
    if a in ("FILTERED", "UNPARSEABLE"):
        return {"verdict": "CANNOT_DETERMINE", "raw": None, "filtered": a == "FILTERED", "unparseable": a == "UNPARSEABLE",
                "problem": None, "cost_usd": 0.0001}
    return {"verdict": a, "raw": a, "filtered": False, "unparseable": False, "problem": prob, "cost_usd": 0.0001}


def synth(spec):
    """spec: (phrase, rows, construct, seats or None[, final_state as written[, J1 problem, J2 problem]]), seats = (j1, j2, s).
    Tracked rows (ids F-<n>), the row counts and the verdict rows (final_state the rule's unless given)."""
    tracked, rows_of, verdicts = [], {}, []
    for i, x in enumerate(spec):
        phrase, nrows, construct, sts = x[:4]
        tracked.append({"item_id": f"F-{i}", "phrase": phrase, "construct": construct})
        rows_of[phrase] = nrows
        if sts:
            p1, p2 = (x[5], x[6]) if len(x) > 5 else ("NONE", "NONE")
            v = {"item_id": f"F-{i}", "task": TASK, "rule": RULE, "j1": seat(sts[0], p1), "j2": seat(sts[1], p2),
                 "s": seat(sts[2]), "cost_usd": 0.0003}
            fs = x[4] if len(x) > 4 and x[4] else ("ENTERED" if entered(v) else "NOT_ENTERED")
            verdicts.append({**v, "final_state": fs, "direction": (entered(v) or sts[0]) if fs == "ENTERED" else None})
    return tracked, rows_of, verdicts


SAME, OPP, NAM, FIL, UNP = "SAME_DIRECTION", "OPPOSITE_DIRECTION", "NOT_A_MEASURE", "FILTERED", "UNPARSEABLE"
FIXTURE = [
    ("ph-0", 3, "c:a", (SAME, SAME, None)),                       # 0 ENTERED:SAME
    ("ph-0", 3, "c:b", (OPP, OPP, None)),                         # 1 ENTERED:OPP
    ("ph-0", 3, "c:c", (NAM, None, None), None, "TOO_BROAD", "NONE"),  # 2 NOT_ENTERED (J2 not called)
    ("ph-1", 2, "c:a", (SAME, FIL, SAME)),                        # 3 ENTERED:SAME (S stands in for J2)
    ("ph-1", 2, "c:b", (SAME, FIL, OPP)),                         # 4 abstained (S answered otherwise)
    ("ph-1", 2, "c:c", (OPP, FIL, FIL)),                          # 5 abstained (S filtered)
    ("ph-2", 2, "c:a", (SAME, FIL, UNP)),                         # 6 abstained (S unparseable)
    ("ph-2", 2, "c:b", (OPP, FIL, None)),                         # 7 abstained (S not called)
    ("ph-2", 2, "c:c", None),                                     # 8 no row before the last verdict row (a gap)
    ("ph-3", 1, "c:a", (SAME, OPP, None), None, "NONE", "WEIRD"),   # 9 NOT_ENTERED (J2 disagrees); J2 problem out of vocabulary
    ("ph-3", 1, "c:b", ("MAYBE", None, None)),                    # 10 NOT_ENTERED; J1 answer out of vocabulary
    ("ph-3", 1, "c:c", (FIL, None, None)),                        # 11 NOT_ENTERED (J1 filtered: not P5's abstained)
    ("ph-4", 1, "c:a", (UNP, None, None)),                        # 12 NOT_ENTERED (J1 unparseable)
    ("ph-4", 1, "c:b", (SAME, UNP, None)),                        # 13 NOT_ENTERED, not abstained (J2 unparseable is no filter)
    ("ph-4", 1, "c:c", (SAME, NAM, None), "ENTERED"),             # 14 ENTERED as written, not the rule's: counted, kept
    ("ph-5", 1, "c:a", None),                                     # 15 the tail
    ("ph-6", 1, "c:a", None),                                     # 16
    ("ph-6", 1, "c:b", None),                                     # 17
]


def fixture_failures(rule):
    out = []
    expect = lambda cond, what: out.append(what) if not cond else None  # noqa: E731
    tracked, rows_of, verdicts = synth(FIXTURE)
    got = readout_doc(rule, tracked, rows_of, verdicts, "CAP_REACHED")
    c = lambda items, en, ne, cap, nr, ab: {"items": items, "ENTERED": en, "NOT_ENTERED": ne, "NOT_JUDGED:CAP": cap,  # noqa: E731
                                            "NOT_JUDGED:NOT_REACHED": nr, "abstained": ab}
    expect(got["totals"] == c(18, 4, 10, 4, 0, 4), f"fixture totals {got['totals']}")
    expect(got["entered_by_direction"] == {SAME: 3, OPP: 1}, f"fixture directions {got['entered_by_direction']}")
    expect(got["items"] == {"tracked": 18, "phrases": 7, "rows": 11, "constructs": 3, "verdict_rows": 14, "no_verdict": 4,
                            "not_judged_cap_before_last_verdict": 1}, f"fixture items {got['items']}")
    expect(got["by_band"] == {"3": {"phrases": 1, "rows": 3, **c(3, 2, 1, 0, 0, 0)}, "2": {"phrases": 2, "rows": 4, **c(6, 1, 4, 1, 0, 4)},
                              "1": {"phrases": 4, "rows": 4, **c(9, 1, 5, 3, 0, 0)}}, f"fixture bands {got['by_band']}")
    expect(got["by_construct"] == {"c:a": c(7, 2, 3, 2, 0, 1), "c:b": c(6, 1, 4, 1, 0, 2), "c:c": c(5, 1, 3, 1, 0, 1)},
           f"fixture constructs {got['by_construct']}")
    expect(got["by_phrase"][1] == {"rank": 2, "rows": 2, "first_item": "F-3", "cells": {
        "c:a": "ENTERED:SAME_DIRECTION", "c:b": "NOT_ENTERED:ABSTAINED", "c:c": "NOT_ENTERED:ABSTAINED"}}, "fixture phrase rank 2")
    expect(got["by_phrase"][2]["cells"]["c:c"] == "NOT_JUDGED:CAP" and got["by_phrase"][6]["cells"] == {
        "c:a": "NOT_JUDGED:CAP", "c:b": "NOT_JUDGED:CAP"} and got["by_phrase"][4]["cells"]["c:c"] == "ENTERED:SAME_DIRECTION",
        "fixture cells (gap, tail, as written)")
    expect(got["abstained_by_s_answer"] == {"FILTERED": 1, "NOT_CALLED": 1, OPP: 1, "UNPARSEABLE": 1},
           f"fixture abstained by S {got['abstained_by_s_answer']}")
    expect(got["seats"] == {"j1": {FIL: 1, NAM: 1, OPP: 3, "OUT_OF_VOCABULARY": 1, SAME: 7, UNP: 1},
                            "j2": {FIL: 5, NAM: 1, OPP: 2, SAME: 1, UNP: 1}, "s": {FIL: 1, OPP: 1, SAME: 1, UNP: 1}, "s_called": 4},
           f"fixture seats {got['seats']}")
    expect(got["seat_problems"] == {"j1": {"NONE": 11, "NOT_GIVEN": 2, "TOO_BROAD": 1}, "j2": {"NONE": 3, "NOT_GIVEN": 6,
                                    "OUT_OF_VOCABULARY": 1}, "s": {"NONE": 2, "NOT_GIVEN": 2}}, f"fixture problems {got['seat_problems']}")
    expect(got["rule_recompute_differs"] == 1, f"fixture recompute differs {got['rule_recompute_differs']}")
    for status in (None, "COMPLETE", "INCOMPLETE", "BLOCKED_PARAMETER"):
        g = readout_doc(rule, tracked, rows_of, verdicts, status)
        expect(g["totals"] == c(18, 4, 10, 0, 4, 4) and g["items"]["not_judged_cap_before_last_verdict"] == 0
               and g["by_phrase"][2]["cells"]["c:c"] == "NOT_JUDGED:NOT_REACHED", f"fixture run_status {status}: NOT_REACHED")
    g = readout_doc(rule, tracked, rows_of, [], None)
    expect(g["totals"] == c(18, 0, 0, 0, 18, 0) and g["seats"]["s_called"] == 0, "fixture: no verdicts yet")
    led = lambda usd: {"phases": {"review": {"costUsd": usd, "openrouter_cost_usd": 1.2, "calls": 20, "void_calls": 1}}}  # noqa: E731
    g = readout_doc(rule, tracked, rows_of, verdicts, "CAP_REACHED", led(1.5))
    expect(g["spend"] == {"seat_price_usd": 1.5, "billed_usd": 1.2, "calls": 20, "void_calls": 1, "cap_usd": 10.0, "box_usd": 10,
                          "within_cap": True}, f"fixture spend {g['spend']}")
    expect(readout_doc(rule, tracked, rows_of, verdicts, "CAP_REACHED", led(10.01))["spend"]["within_cap"] is False,
           "fixture spend over C")
    bad = [("verdict row for an unknown item", lambda t, r, v: v.append({**v[0], "item_id": "F-999"})),
           ("repeated verdict row", lambda t, r, v: v.append(dict(v[0]))),
           ("final_state INSUFFICIENT", lambda t, r, v: v.__setitem__(0, {**v[0], "final_state": "INSUFFICIENT"})),
           ("ENTERED without a direction", lambda t, r, v: v.__setitem__(0, {**v[0], "direction": None})),
           ("ENTERED with direction NOT_A_MEASURE", lambda t, r, v: v.__setitem__(0, {**v[0], "direction": NAM})),
           ("NOT_ENTERED with a direction", lambda t, r, v: v.__setitem__(2, {**v[2], "direction": SAME})),
           ("another task", lambda t, r, v: v.__setitem__(0, {**v[0], "task": "readout-review-v1"})),
           ("another rule", lambda t, r, v: v.__setitem__(0, {**v[0], "rule": "both-judges-s"})),
           ("a tracked item id repeated", lambda t, r, v: t.__setitem__(1, {**t[1], "item_id": "F-0"})),
           ("a (phrase, construct) repeated", lambda t, r, v: t.__setitem__(1, {**t[1], "construct": "c:a"})),
           ("a phrase's items apart (P3)", lambda t, r, v: t.append(t.pop(0))),
           ("a phrase without a row count", lambda t, r, v: r.pop("ph-3")),
           ("a row count 0", lambda t, r, v: r.__setitem__("ph-3", 0))]
    for label, edit in bad:
        tt, rr, vv = [dict(x) for x in tracked], dict(rows_of), [dict(x) for x in verdicts]
        edit(tt, rr, vv)
        try:
            readout_doc(rule, tt, rr, vv, "CAP_REACHED")
            out.append(f"fixture refuses {label}: accepted")
        except ValueError:
            pass
    return out, len(FIXTURE), len(bad)


# ---------------- --check (2), (3): the rule against P5 and the disk; the registration ----------------

def rows_from(inventory):
    """The TO_REVIEW phrases in the inventory's order: [(phrase, rows, constructs_to_judge)] (held in memory only)."""
    return [(x["phrase"], x["rows"], x["constructs_to_judge"]) for x in inventory["phrases"] if x["state"] == "TO_REVIEW"]


def batch_of(tracked, review):
    """The tracked set's counts and ids, as the rule's run.batch states them (no phrase text)."""
    rows_of = {p: r for p, r, _c in review}
    phrases = list(dict.fromkeys(t["phrase"] for t in tracked))
    per = Counter(t["phrase"] for t in tracked)
    bands = {}
    for p in phrases:
        b = bands.setdefault(str(rows_of.get(p)), {"phrases": 0, "rows": 0, "items": 0})
        b["phrases"] += 1
        b["rows"] += rows_of.get(p) or 0
        b["items"] += per[p]
    return {"items": len(tracked), "phrases": len(phrases), "rows": sum(rows_of.get(p) or 0 for p in phrases),
            "constructs": list(dict.fromkeys(t["construct"] for t in tracked)),
            "items_by_construct": dict(sorted(Counter(t["construct"] for t in tracked).items())),
            "items_by_constructs_per_phrase": dict(sorted(Counter(str(n) for n in per.values()).items())),
            "bands": dict(sorted(bands.items())), "first_item": tracked[0]["item_id"] if tracked else None,
            "last_item": tracked[-1]["item_id"] if tracked else None}


def rule_failures(rule, tracked, inventory):
    out = []
    ro, run = rule["readout"], rule["run"]
    if list(ro["states"]) != P5["states"] or ro["abstained"]["key"] != P5["abstained"] or list(ro["per"]) != P5["per"] \
            or ro["band"]["key"] != P5["band"] or not ro["test"].startswith("none"):
        out.append("rule readout states, abstained, per, band or test are not P5's")
    for k, want in RULINGS.items():
        have = run["batch"]["items"] if k == "n_items" else run[k]
        if have != want:
            out.append(f"run.{k} {have} != {want} (ruling 1, T3)")
    seats1 = read_json(os.path.join(MM, "registry", "seats-v1.json"))["seats"]
    gate_s = read_json(os.path.join(MM, "runs", "P3B", "seat-gate.json"))["selected"]
    for k, have in (("j1", seats1["j1"]["model"]), ("j2", seats1["j2"]["model"]), ("s", gate_s)):
        if run["seats"][k] != have:
            out.append(f"run.seats.{k} {run['seats'][k]} != disk {have}")
    if any("fable" in m.lower() for m in run["seats"].values()):
        out.append("run.seats: a Fable model")
    if run["prompt"] != rel(PROMPT) or run["prompt_sha256_lf"] != sha_lf(PROMPT):
        out.append(f"run.prompt or its sha256 is not {rel(PROMPT)} as on disk")
    want = {"tools/panel/panel-b2.mjs": (
                f"export const BOX_B2 = {run['box_usd']};", f"export const CAP = {run['cap_usd']:.2f};",
                f"export const PLAN_RATE = {run['planning_rate_usd_per_item']:.6f};",
                f"export const CONCURRENCY = {run['concurrency']};", f"export const N_ITEMS = {run['batch']['items']};",
                f'export const TASK = "{run["task"]}";', f'export const RUN = "{run["phase"]}";', f'export const RULE = "{run["rule"]}";',
                "export const SEATS_F3 = { " + ", ".join(f'{k}: "{run["seats"][k]}"' for k in SEATS) + " };",
                'export const RUNS_B2 = path.join(MM, "runs", "B2");', 'export const LEDGER_B2 = path.join(RUNS_B2, "ledger.json");',
                'verdicts: path.join(OUT_DIR, "verdicts.jsonl"), runJson: path.join(OUT_DIR, "run.json")',
                'export const TRACKED_FILE = path.join(MM, "runs", "RSI-2", "review-items.jsonl");',
                'export const PID_FILE = path.join(WORK, "panel-b2.pid");',
                'export const HB_FILE = path.join(WORK, "b2", `${RUN}.heartbeat.json`);',
                'export const RAW_BASE = path.join(RAW_DIR, "b2");',
                'export const REGISTRATION = path.join(REGISTRY, "REGISTRATION-B2.json");',
                *(f'"{p[len("discovery/mechmap/"):]}"' for p in MUST_REGISTER)),
            "tools/panel/preflight_b2.mjs": (f"export const CAP_USD = {run['cap_usd']:.2f};",)}
    for f, lines in want.items():
        with open(os.path.join(MM, f), encoding="utf-8") as fh:
            src = fh.read()
        out += [f"{f} lacks `{x}`" for x in lines if x not in src]
    paths = {"run_dir": RUNS_B2, "ledger": LEDGER, "verdicts": VERDICTS, "run_json": RUN_JSON}
    out += [f"run.{k} {run[k]} != {rel(p)}" for k, p in paths.items() if run[k] != rel(p)]
    if rule["readout"]["output"] != rel(OUT):
        out.append(f"readout.output {rule['readout']['output']} != {rel(OUT)}")
    if list(rule["registration"]["files"]) != MUST_REGISTER or rule["registration"]["stage"] != "B2":
        out.append("rule registration is not stage B2 with T3's thirteen files")
    for k, f in (("review_items", TRACKED), ("inventory", INVENTORY)):
        pin = rule["inputs"][k]
        if pin["file"] != rel(f) or pin["sha256_lf"] != sha_lf(f):
            out.append(f"{rel(f)} is not the pinned file (inputs.{k})")
    review = rows_from(inventory)
    have = batch_of(tracked, review)
    b = run["batch"]
    for k, v in have.items():
        if b[k] != v:
            out.append(f"run.batch.{k} {b[k]} != disk {v}")
    if b["items_file"] != rel(TRACKED):
        out.append(f"run.batch.items_file {b['items_file']} != {rel(TRACKED)}")
    phrases = list(dict.fromkeys(t["phrase"] for t in tracked))
    if phrases != [p for p, _r, _c in review] or review != sorted(review, key=lambda x: (-x[1], x[0])):
        out.append("review-items.jsonl's phrases are not the inventory's TO_REVIEW phrases in P3's order (rows descending, ties by phrase)")
    cons = {p: c for p, _r, c in review}
    by = {}
    for t in tracked:
        by.setdefault(t["phrase"], []).append(t["construct"])
    order = have["constructs"]
    if any(sorted(by.get(p, [])) != sorted(c) or by.get(p) != [x for x in order if x in c] for p, c in cons.items()):
        out.append("a phrase's items are not its constructs_to_judge in the constructs' order")
    if order != list(b["constructs"]):
        out.append("constructs differ from run.batch.constructs")
    ids = [t["item_id"] for t in tracked]
    if any(t["item_id"] != "RR6-" + hashlib.sha256(f"{t['construct']}|{t['phrase']}".encode("utf-8")).hexdigest()[:10] for t in tracked) \
            or len(set(ids)) != len(ids):
        out.append("an item id is not rsi2_readout.py's RR6- id of its (construct, phrase), or ids repeat")
    return out


def registration_problems(rule):
    if not os.path.exists(REGISTRATION):
        return None
    rec = read_json(REGISTRATION)
    out = [] if rec.get("stage") == "B2" else [f"stage {rec.get('stage')}"]
    files = rec.get("files", {})
    want = list(rule["registration"]["files"])
    out += [f"{p} is not registered" for p in want if p not in files]
    out += [f"{p} is registered but is not one of T3's thirteen" for p in files if p not in want]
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
    tracked, inventory = read_jsonl(TRACKED), read_json(INVENTORY)
    rows_of = {p: r for p, r, _c in rows_from(inventory)}
    verdicts = read_jsonl(VERDICTS) if os.path.exists(VERDICTS) else []
    run_status = read_json(RUN_JSON).get("status") if os.path.exists(RUN_JSON) else None
    ledger = read_json(LEDGER) if os.path.exists(LEDGER) else None
    shas = {"rule": sha_lf(RULE_FILE), "review_items": sha_lf(TRACKED), "inventory": sha_lf(INVENTORY)}
    return tracked, inventory, readout_doc(rule, tracked, rows_of, verdicts, run_status, ledger, shas)


def main():
    a = sys.argv[1:]
    if a not in ([], ["--check"]):
        sys.exit(__doc__)
    rule = read_json(RULE_FILE)
    tracked, inventory, doc = compute(rule)
    reg = registration_problems(rule)
    if a == []:
        if not os.path.exists(RUN_JSON):
            sys.exit(f"refusing: {rel(RUN_JSON)} absent (the run has not ended)")
        for k in ("review_items", "inventory"):
            if doc["inputs"][k]["sha256_lf"] != rule["inputs"][k]["sha256_lf"]:
                sys.exit(f"refusing: {doc['inputs'][k]['file']} is not the pinned file (inputs.{k})")
        if reg is None or reg:
            sys.exit(f"refusing: REGISTRATION-B2 {'absent' if reg is None else '; '.join(reg)} (P4)")
        with open(OUT, "w", encoding="utf-8", newline="\n") as f:
            f.write(dump(doc))
        print(f"wrote {rel(OUT)}: totals {doc['totals']}; run_status {doc['run_status']}")
        return
    fails, ncases, nbad = fixture_failures(rule)
    print(f"b2 readout --check fixture: {'OK' if not fails else 'FAILED'} ({ncases} rows: both states and directions, S standing "
          f"in, every abstention case, J1/J2 abstentions not P5's, a row not the rule's, a gap and a tail under each stop, "
          f"3 bands, spend; {nbad} refusals)")
    rf = rule_failures(rule, tracked, inventory)
    print(f"b2 readout --check rule and run block: {'OK' if not rf else 'FAILED'}")
    fails += rf
    if reg is None:
        print("b2 readout --check registration: absent (T3 registers it before any request)")
    else:
        print(f"b2 readout --check registration: {'OK' if not reg else 'FAILED'}")
        fails += reg
    i, t = doc["items"], doc["totals"]
    print(f"b2 readout --check run files: tracked {i['tracked']} phrases {i['phrases']} rows {i['rows']} constructs "
          f"{i['constructs']}; verdict rows {i['verdict_rows']} no_verdict {i['no_verdict']} run_status {doc['run_status']}; "
          f"totals {t}; items by band {({b: x['items'] for b, x in doc['by_band'].items()})}; "
          f"recompute differs {doc['rule_recompute_differs']}")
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
