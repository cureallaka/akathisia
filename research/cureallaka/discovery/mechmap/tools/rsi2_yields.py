"""RSI-2's write-back into registry/targets.json (D-192; D-177 item 13).

Rebuilds targets.json from the committed file at BASE (sha256 pinned) plus the four write-backs the orchestrator ruled
in D-192, and refuses any other change: every other target, every top-level key and the list order stay as they are;
each touched entry gains one key and keeps every base key, value and key position.

1. READOUT_REVIEW_RSI2 (rank 2): `yield`, RSI-2's realised yield in RSI-10's CYCLE shape. held_by_reason is
   store/rsi2/manifest.json counts.rows_held.by_reason (rows); listed is in rows (CHAIN10 2, MULTI_CONFLICT 2: the
   manifest's counts.listed counts the 4 MULTI_CONFLICT copies of those 2 rows). Every ruled count is checked against
   the manifest (sha256 pinned), and the review's sha256 against the committed file and the file on disk.
2. PLACE_CLASS:NON_ANATOMICAL (rank 11, RSI-10's C1): `yield_audit_c1_compartment`, beside its RSI-10 yield, which
   stays whole; the record names the RSI-10 rows_new_expected (57-67) it supersedes for briefing.
3. VARIABLE_WITHOUT_PLACE (rank 7): `yield_audit_2026_10_24`, beside its yield.
4. RSI2_UNRESOLVED_SUBJECT: a new target, appended last with the next free rank.

The audits' frames (32 C1_VARIABLE_NEEDS_PLACE and 252 VARIABLE_WITHOUT_PLACE rows) are checked against the store/rsi2
manifest's quarantine counts before RSI-2 (a3-1 run1 chain10, r3e + r3f). The c1-yield audit sits outside the repo: it
is hashed when present, never parsed; its other counts are the orchestrator's as ruled.
json only: no chain import, no network, no model.

Usage: py -B discovery/mechmap/tools/rsi2_yields.py write | --check
"""
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
ROOT = os.path.normpath(os.path.join(MM, "..", ".."))
TARGETS = os.path.join(MM, "registry", "targets.json")
MANIFEST = os.path.join(MM, "store", "rsi2", "manifest.json")
MANIFEST_SHA256 = "604a6318ec75048df51eefc361ef7f75a9560b36edaf812ed69b9d384b229ffe"
REVIEW = "registry/review-rsi-2-2026-10-24.json"
REVIEW_SHA256 = "40f2be7ff809a22d998a81f48857df1cc8444e08a95e126b62daf495066f81db"
BASE = {"commit": "f4ba0ef5ec36f18c6709f3c15a5f818f0e626ee7", "path": "discovery/mechmap/registry/targets.json",
        "sha256": "5f4d8c2c5775f4e9642fadf5b6f4b91ea933611538aa84e11b6b7da8a8c465c2"}
DECISION = "D-192"
AUDIT = {"basis": "AUDIT", "audit": "loop audits/c1-yield",
         "audit_sha256": "933c7e23e72434791feeb8e2beb7f12ee2cd64a3671787134394c27844ce877b",
         "source": "<work>/audits/c1-yield/audit.json", "date": "2026-10-24"}
FRAME_BUILD = "a3-1 run1 chain10"
FRAMES = {"C1_VARIABLE_NEEDS_PLACE": 32, "VARIABLE_WITHOUT_PLACE": 252}
C1_BASE = {"basis": "CYCLE", "cycle": "RSI-10", "item": "C1", "rows_new_expected": {"low": 57, "high": 67},
           "held_by_rule.C1_VARIABLE_NEEDS_PLACE": 32}
RULED = {"hits": 45, "rows_admitted": 40, "rows_est": 40, "rows_new_expected": {"low": 151, "high": 267},
         "listed": {"CHAIN10": 2, "MULTI_CONFLICT": 2}, "UNRESOLVED_SUBJECT": 197}
NEW = "RSI2_UNRESOLVED_SUBJECT"
NEXT_RANK = 39
# target -> (its base rank, the key written, the base key it follows; None: last)
SLOTS = {"READOUT_REVIEW_RSI2": (2, "yield", None),
         "VARIABLE_WITHOUT_PLACE": (7, "yield_audit_2026_10_24", "yield"),
         "PLACE_CLASS:NON_ANATOMICAL": (11, "yield_audit_c1_compartment", "yield")}


def dump(d):
    return json.dumps(d, indent=1, ensure_ascii=True) + "\n"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def git_show(path):
    return subprocess.run(["git", "show", f"{BASE['commit']}:{path}"], cwd=ROOT, capture_output=True,
                          check=True).stdout


def base_targets():
    raw = git_show(BASE["path"])
    if sha(raw) != BASE["sha256"]:
        sys.exit("rsi2_yields: base targets.json does not match its pinned sha256")
    d = json.loads(raw.decode("utf-8"))
    if dump(d) != raw.decode("utf-8"):
        sys.exit("rsi2_yields: the base does not round-trip through this tool's format")
    return d


def rsi2_held():
    """store/rsi2 manifest counts -> held_by_reason (rows), after every ruled count is checked against it."""
    with open(MANIFEST, "rb") as f:
        raw = f.read()
    if sha(raw) != MANIFEST_SHA256:
        sys.exit("rsi2_yields: store/rsi2/manifest.json does not match its pinned sha256")
    m = json.loads(raw.decode("utf-8"))
    c, mc = m["counts"], m["multi_conflict_rows"]
    held, by = c["rows_held"]["by_reason"], c["rows_by_outcome"]
    parts = m["quarantine"]["parts"]
    bad = [what for what, ok in (
        ("hits", c["new_statements"] == RULED["hits"]),
        ("rows_admitted", c["rows_admitted"] == by["ADMITTED"] == RULED["rows_admitted"]),
        ("held", sum(held.values()) == c["rows_held"]["n"] == by["HELD"]),
        ("listed CHAIN10", c["listed"]["CHAIN10"] == RULED["listed"]["CHAIN10"]),
        ("listed MULTI_CONFLICT rows", len(mc) == RULED["listed"]["MULTI_CONFLICT"]
         and all(r["outcome"] == "LISTED" for r in mc.values())),
        ("listed MULTI_CONFLICT copies", sum(len(r["listed"]) for r in mc.values()) == c["listed"]["MULTI_CONFLICT"]),
        ("listed rows", sum(RULED["listed"].values()) == by["LISTED"]),
        ("rows in scope", sum(by.values()) == c["rows_in_scope"]),
        ("UNRESOLVED_SUBJECT", held["UNRESOLVED_SUBJECT"] == RULED["UNRESOLVED_SUBJECT"]),
        ("frame build", m["quarantine"]["before"].startswith("work/a3/a3-1/run1/chain10")),
        ("frames", all(sum(parts[p]["by_reason"][r][0] for p in ("r3e", "r3f")) == n for r, n in FRAMES.items())),
    ) if not ok]
    if bad:
        sys.exit(f"rsi2_yields: the store/rsi2 manifest disagrees with the ruled counts: {bad}")
    return dict(held)


def check_inputs():
    """The review's sha256 (committed at BASE and on disk); the c1-yield audit's when the file is present."""
    with open(os.path.join(MM, REVIEW), "rb") as f:
        disk = f.read()
    if not sha(git_show("discovery/mechmap/" + REVIEW)) == sha(disk) == REVIEW_SHA256:
        sys.exit("rsi2_yields: the RSI-2 review does not match its pinned sha256")
    if not os.path.exists(AUDIT["source"]):
        return "absent here (sha256 kept as ruled)"
    with open(AUDIT["source"], "rb") as f:
        if sha(f.read()) != AUDIT["audit_sha256"]:
            sys.exit("rsi2_yields: the c1-yield audit does not match the ruled sha256")
    return "sha256 matches"


def records(held):
    return {
        "READOUT_REVIEW_RSI2": {
            "basis": "CYCLE", "cycle": "RSI-2", "hits": RULED["hits"], "rows_admitted": RULED["rows_admitted"],
            "rows_est": RULED["rows_est"], "rows_new_expected": dict(RULED["rows_new_expected"]),
            "held_by_reason": held, "listed": dict(RULED["listed"]),
            "unit": "quarantined rows (statements = rows \u00d7 entered constructs)",
            "hits_basis": "store/rsi2/manifest.json counts", "verdict": "ADOPTED (D-191)",
            "review": REVIEW, "review_sha256": REVIEW_SHA256, "ruled_by": DECISION},
        "PLACE_CLASS:NON_ANATOMICAL": dict(
            AUDIT, frame={"rows": FRAMES["C1_VARIABLE_NEEDS_PLACE"], "reason": "C1_VARIABLE_NEEDS_PLACE",
                          "build": FRAME_BUILD},
            upper_bound=29, firm=11, rows_est_orchestrator={"low": 11, "high": 16},
            verdict="NOT_BRIEFED: under the >= 20 rule (D-173)",
            supersedes_for_briefing={"yield.rows_new_expected": dict(C1_BASE["rows_new_expected"])},
            ruled_by=DECISION),
        "VARIABLE_WITHOUT_PLACE": dict(
            AUDIT, frame={"rows": FRAMES["VARIABLE_WITHOUT_PLACE"], "reason": "VARIABLE_WITHOUT_PLACE",
                          "build": FRAME_BUILD},
            rows_est=2, upper_bound_hypothesis=18, verdict="NOT A LANE (D-173)", ruled_by=DECISION),
    }


def new_target():
    n = RULED["UNRESOLVED_SUBJECT"]
    return {"rank": NEXT_RANK, "target": NEW, "family": "RESOLUTION", "quarantine_reasons": ["UNRESOLVED_SUBJECT"],
            "rows": n, "rows_basis": "RSI-2 store/rsi2 manifest held_by_reason (D-176)",
            "yield": {"basis": "BOUND", "n": n, "rows_est": None,
                      "note": "a counts-only audit of the distinct subject names comes first (R6-10)"},
            "status": "OPEN", "ruled_by": DECISION}


def insert(t, after, key, value):
    out = {}
    for k, v in t.items():
        out[k] = v
        if k == after:
            out[key] = value
    if after is None:
        out[key] = value
    return out


def build():
    d0 = base_targets()
    t0 = d0["targets"]
    ranks = [t["rank"] for t in t0 if t["rank"] is not None]
    if sorted(ranks) != list(range(1, len(ranks) + 1)) or len(ranks) + 1 != NEXT_RANK:
        sys.exit(f"rsi2_yields: the base ranks are not 1..{NEXT_RANK - 1}, so {NEXT_RANK} is not the next free rank")
    if NEW in {t["target"] for t in t0}:
        sys.exit(f"rsi2_yields: {NEW} is already a target at the base")
    c1 = next(t for t in t0 if t["target"] == "PLACE_CLASS:NON_ANATOMICAL")["yield"]
    if {k: (c1["held_by_rule"][k.split(".")[1]] if "." in k else c1[k]) for k in C1_BASE} != C1_BASE:
        sys.exit("rsi2_yields: PLACE_CLASS:NON_ANATOMICAL's base yield is not RSI-10's C1 yield the ruling names")
    audit_state = check_inputs()
    recs = records(rsi2_held())
    targets, seen = [], set()
    for t in t0:
        if t["target"] in SLOTS:
            rank, key, after = SLOTS[t["target"]]
            if t["rank"] != rank or key in t or (after is not None and after not in t):
                sys.exit(f"rsi2_yields: {t['target']} is not the base entry D-192 ruled on (rank {t['rank']}, "
                         f"keys {sorted(t)})")
            t = insert(t, after, key, recs[t["target"]])
            seen.add(t["target"])
        targets.append(t)
    if seen != set(SLOTS):
        sys.exit(f"rsi2_yields: targets not in targets.json: {sorted(set(SLOTS) - seen)}")
    targets.append(new_target())
    out = dict(d0, targets=targets)
    if list(out) != list(d0) or any(out[k] != d0[k] for k in d0 if k != "targets"):
        sys.exit("rsi2_yields: a top-level field changed")
    if len(targets) != len(t0) + 1 or targets[-1] != new_target():
        sys.exit("rsi2_yields: the entry list changed beyond the one appended target")
    for a, b in zip(t0, targets):
        key = SLOTS.get(a["target"], (None, None, None))[1]
        if a["target"] != b["target"] or (key is None and (b != a or list(b) != list(a))) or (key is not None and (
                {k: v for k, v in b.items() if k != key} != a or [k for k in b if k != key] != list(a)
                or b[key] != recs[a["target"]])):
            sys.exit(f"rsi2_yields: {a['target']} changed beyond its D-192 write-back")
    return dump(out), targets, audit_state


def main():
    args = sys.argv[1:]
    if args not in (["write"], ["--check"]):
        sys.exit("usage: py -B discovery/mechmap/tools/rsi2_yields.py write | --check")
    text, targets, audit_state = build()
    print(f"rsi2_yields: base {BASE['commit'][:7]} targets.json (sha256 {BASE['sha256'][:16]}), store/rsi2 manifest "
          f"and the RSI-2 review match their pins; c1-yield audit {audit_state}")
    for t in targets:
        if t["target"] in SLOTS:
            key = SLOTS[t["target"]][1]
            r = t[key]
            print(f"{t['target']} (rank {t['rank']}): {key} basis {r['basis']} verdict {r['verdict']}"
                  + (f" hits {r['hits']} rows_admitted {r['rows_admitted']} held {sum(r['held_by_reason'].values())}"
                     f" listed {sum(r['listed'].values())}" if r["basis"] == "CYCLE" else f" frame {r['frame']['rows']}"))
    t = targets[-1]
    print(f"{t['target']} (rank {t['rank']}, appended): rows {t['rows']} yield basis {t['yield']['basis']} "
          f"status {t['status']}; targets {len(targets)}")
    if args == ["--check"]:
        with open(TARGETS, "rb") as f:
            ok = f.read().replace(b"\r\n", b"\n") == text.encode("utf-8")
        print("rsi2_yields --check: " + ("identical" if ok else "DIFFERENT"))
        sys.exit(0 if ok else 1)
    with open(TARGETS, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(f"rsi2_yields: wrote discovery/mechmap/registry/targets.json (sha256 {sha(text.encode('utf-8'))[:16]})")


if __name__ == "__main__":
    main()
