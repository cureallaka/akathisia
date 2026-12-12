"""RSI-8b yields (HANDOFF-2026-10-19 §7 T3 step 2): the realised yield of the mark-keyed correction (store/rsi8b) written
into registry/targets.json for STORE_SUBTYPE_DROP and STORE_SUBTYPE_PAREN, basis CYCLE. Counts and statement ids only;
offline; runs under tools/rsi5_guard.py installed with no URL (no network).

    py -B discovery/mechmap/tools/rsi8b_yields.py [--check]   # writes targets.json; --check rebuilds and compares

The base is targets.json as committed at 2f3dfc1 (rsi7_yields.py's write, read with git show, sha256 pinned), so --check
is stable after the write. The input is runs/RSI-8b/metrics.json as built at 31e3d1d (sha256 pinned): hits are M3's
removed statements by reason (SUBTYPE_DROPPED_BY_MARK -> STORE_SUBTYPE_DROP, SUBTYPE_PAREN -> STORE_SUBTYPE_PAREN), and
the tool exits unless their ids equal the entry's stmt_rows, M3 explains every removal and the marks check (D-051) left
no statement NOT_CONFIRMED. Only the two entries' yield changes: an earlier yield (STORE_SUBTYPE_DROP's AUDIT record) is
kept as the CYCLE yield's supersedes.AUDIT, and its by_class and by_origin must equal the realised ones. expected_rows
stays null, as RSI-7 set it: a precision target removes statements, it admits none, so no entry moves in the list.
This is a dated data correction of known statements keyed on the audit's own marks (D-045), not a rule.
"""
import collections
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi5_guard as G  # noqa: E402

G.install(urls=())

MM = os.path.normpath(os.path.join(HERE, ".."))
ROOT = os.path.normpath(os.path.join(MM, "..", ".."))
TARGETS = os.path.join(MM, "registry", "targets.json")
BASE = {"commit": "2f3dfc1", "path": "discovery/mechmap/registry/targets.json",
        "sha256": "05e470b3181d24bbdfd702c8bd8df195e9494938bea495bfabff29d4202e9091"}
METRICS = "runs/RSI-8b/metrics.json"
METRICS_SHA256 = "8ab53d21af3d6195d420b413becb47282f62470be6e2eb1a4e4890f3a3aba308"
CYCLE_SHA = "31e3d1d"  # the commit store/rsi8b and metrics.json were built at (T2)
DATE = "2026-10-19"
BRIEF = "discovery/mechmap/HANDOFF-2026-10-19.md"
TOOL = "py -B discovery/mechmap/tools/rsi8b_yields.py --check"
STORE_CHECK = "py -B discovery/mechmap/tools/rsi8b_store.py --check"
OF = {"SUBTYPE_DROPPED_BY_MARK": "STORE_SUBTYPE_DROP", "SUBTYPE_PAREN": "STORE_SUBTYPE_PAREN"}
FIX = "MARK_KEYED_QUARANTINE: the statement leaves store/rsi8b by the store-precision audit's own per-statement mark " \
      "(P5), quarantined with reason {reason} and never re-resolved (P1)"


def dump(d):
    return json.dumps(d, indent=1, ensure_ascii=True) + "\n"


def base_targets():
    raw = subprocess.run(["git", "show", f"{BASE['commit']}:{BASE['path']}"], cwd=ROOT, capture_output=True,
                         check=True).stdout
    if hashlib.sha256(raw).hexdigest() != BASE["sha256"]:
        sys.exit("rsi8b_yields: base targets.json does not match its pinned sha256")
    d = json.loads(raw.decode("utf-8"))
    if dump(d) != raw.decode("utf-8"):
        sys.exit("rsi8b_yields: the base does not round-trip through this tool's format")
    return d


def metrics():
    with open(os.path.join(MM, METRICS), "rb") as f:
        raw = f.read().replace(b"\r\n", b"\n")
    got = hashlib.sha256(raw).hexdigest()
    if got != METRICS_SHA256:
        sys.exit(f"rsi8b_yields: {METRICS} sha256 {got} is not the pinned {METRICS_SHA256} (built at {CYCLE_SHA})")
    m = json.loads(raw.decode("utf-8"))
    M3, rul = m["M3"], m["marks_check"]["ruling"]
    if M3["unexplained"] or not M3["explained"] == M3["missing_from_rsi8b"] == len(M3["removed"]) \
            or M3["extra_or_changed_lines"] or M3["removal_ids_still_present"] or rul["not_confirmed"] \
            or rul["gate"] != "PASS":
        sys.exit("rsi8b_yields: metrics.json M3 or the marks-check ruling does not hold")
    return m


def mark_class(mark):
    """The AUDIT yield's by_class key: the real statement's class, else its verdict; the PAREN mark is its rule."""
    if mark["rule"] == "R-SUBTYPE-PAREN":
        return "R-SUBTYPE-PAREN"
    return mark["class"] or mark["verdict"]


def cycle(m):
    """target -> RSI-8b's realised yield (basis CYCLE) and its statement ids, from metrics.json M3.removed."""
    rows = collections.defaultdict(list)
    for x in m["M3"]["removed"]:
        rows[OF[x["reason"]]].append(x)
    out = {}
    for reason, t in OF.items():
        xs = rows[t]
        h = len(xs)
        out[t] = ({"basis": "CYCLE", "cycle": "RSI-8b", "hits": h, "rows_est": h, "fix": FIX.format(reason=reason),
                   "unit": "store/rsi6 statements (one per stmt_id) quarantined in store/rsi8b: hits are realised removals",
                   "hits_basis": f"metrics.json M3.removed with reason {reason}; its stmt_ids equal this entry's "
                                 "stmt_rows; expected_rows stays null (a precision target removes statements)",
                   "by_class": dict(sorted(collections.Counter(mark_class(x["mark"]) for x in xs).items())),
                   "by_origin": dict(sorted(collections.Counter(x["origin"] for x in xs).items())),
                   "marks_check": dict(sorted(collections.Counter(x["marks_check"] for x in xs).items())),
                   "marks_check_ruling": f"{m['marks_check']['ruling']['decision']}: gate "
                                         f"{m['marks_check']['ruling']['gate']}, NOT_CONFIRMED none",
                   "command": TOOL + "; " + STORE_CHECK, "sha": CYCLE_SHA, "date": DATE,
                   "inputs_sha256_16": {METRICS: METRICS_SHA256[:16]},
                   "note": "realised by RSI-8b (inert store, unwired), built at " + CYCLE_SHA + " and re-checked by the "
                           "orchestrator with its own code (D-052); a dated data correction of known statements keyed on "
                           "the audit's own marks (D-045), not a rule: a future build is not covered by it"},
                  sorted(x["stmt_id"] for x in xs))
    return out


def build():
    d0 = base_targets()
    cy = cycle(metrics())
    targets, seen = [], set()
    for t in d0["targets"]:
        if t["target"] in cy:
            v, ids = cy[t["target"]]
            # STORE_SUBTYPE_DROP lists bare ids; STORE_SUBTYPE_PAREN lists objects carrying stmt_id (rsi6_yields.py)
            have = sorted(r if isinstance(r, str) else r["stmt_id"] for r in t["stmt_rows"])
            if have != ids or t["rows"] != v["hits"]:
                sys.exit(f"rsi8b_yields: {t['target']} stmt_rows/rows differ from metrics.json M3.removed")
            v = dict(v, n=t["rows"])
            if "yield" in t:
                old = t["yield"]
                if old["by_class"] != v["by_class"] or {k: n for k, n in old["by_origin"].items() if n} != v["by_origin"]:
                    sys.exit(f"rsi8b_yields: {t['target']} realised by_class/by_origin differ from its AUDIT yield")
                v["supersedes"] = {"AUDIT": old}
            new = {}
            for k, x in t.items():
                if k == "stmt_rows" and "yield" not in t:
                    new["yield"] = v
                new[k] = v if k == "yield" else x
            seen.add(t["target"])
            t = new
        targets.append(t)
    if seen != set(cy):
        sys.exit(f"rsi8b_yields: targets not in targets.json: {sorted(set(cy) - seen)}")
    out = {}
    for k, v in d0.items():
        if k == "targets":
            out["yields_rsi8b"] = {
                "built": f"{DATE}, RSI-8b T3 ({BRIEF}); $0, offline", "command": TOOL, "base": BASE,
                "cycle": {"built": f"{DATE}, RSI-8b T3 (S3), from the build at {CYCLE_SHA}, re-checked by the orchestrator "
                                   "(D-052); $0, offline",
                          "targets": sorted(cy), "inputs": [METRICS], "inputs_sha256": {METRICS: METRICS_SHA256}},
                "unchanged": "every other entry and every other field; in the two entries only yield changes",
                "expected_rows": "null for both, as RSI-7 set it: a precision target removes statements, it admits none; "
                                 "an earlier yield is kept as the CYCLE yield's supersedes.AUDIT"}
        out[k] = v
    out["targets"] = targets
    for k in d0:
        if k != "targets" and out[k] != d0[k]:
            sys.exit(f"rsi8b_yields: base field {k} changed")
    for a, b in zip(d0["targets"], targets):
        if {k: x for k, x in a.items() if k != "yield"} != {k: x for k, x in b.items() if k != "yield"} \
                or (a.get("yield") != b.get("yield") and a["target"] not in cy):
            sys.exit(f"rsi8b_yields: {a['target']} changed beyond its yield")
    if len(d0["targets"]) != len(targets) or set(out) - set(d0) != {"yields_rsi8b"}:
        sys.exit("rsi8b_yields: the entry list or the top-level fields changed")
    return dump(out), [t for t in targets if t["target"] in cy]


def main():
    text, new = build()
    for t in new:
        v = t["yield"]
        print(f"{t['target']}: rows {t['rows']} basis {v['basis']} cycle {v['cycle']} hits {v['hits']} "
              f"by_class {v['by_class']} by_origin {v['by_origin']} marks_check {v['marks_check']} "
              f"expected_rows {t['expected_rows']} supersedes {sorted(v.get('supersedes', {}))}")
    if "--check" in sys.argv[1:]:
        with open(TARGETS, encoding="utf-8") as f:
            ok = f.read().replace("\r\n", "\n") == text
        print("rsi8b_yields --check: " + ("identical" if ok else "DIFFERENT"))
        sys.exit(0 if ok else 1)
    with open(TARGETS, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("rsi8b_yields: wrote discovery/mechmap/registry/targets.json")


if __name__ == "__main__":
    main()
