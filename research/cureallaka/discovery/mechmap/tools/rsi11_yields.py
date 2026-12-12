"""mechmap RSI-11 targets write-back (discovery/mechmap/HANDOFF-2026-10-25.md T7; loop decision D-238), on the model of
rsi2_yields.py (RSI-2's write-back, D-192).

  py -B discovery/mechmap/tools/rsi11_yields.py write     rewrites registry/targets.json
  py -B discovery/mechmap/tools/rsi11_yields.py --check   rebuilds it in memory; exit 1 if the file differs

Base: registry/targets.json at 7b8c64f (RSI-2's write-back), read with `git show` and pinned by sha256. Six
write-backs, each a new key or a new value; any other change is refused:
1. VALIDATION_M05: `yield` (CYCLE RSI-11: rows admitted, statements and held rows by reason from
   store/rsi11/manifest.json, verdict ADOPTED (D-236), the review record's path and sha256); `status` CLOSED_BY_CYCLE.
2. RSI2_UNRESOLVED_SUBJECT: `yield_audit_2026_10_24` after its `yield` (loop audit us-yield, D-197); `status`
   OPEN -> NOT_A_LANE.
3. MARKER_ABBREVIATION_CELL: a new target appended at the next free rank (loop audit marker-yield, D-204).
4. READOUT:AS_SUBJECT: `yield_audit_2026_10_25` (BOUND, D-211).
5. RSI1_CANDIDATES_AWAITING_JUDGING: `note_2026_10_25` (D-211).
6. LOOKUP_STOP:LOOKUP_CAP: `yield_audit_2026_10_25` (BOUND, D-211).
The decision lines' counts are copied here as constants; the tool reads json only (the base, the store manifest and
the review record) and imports no chain module. Output as the base is written: indent 1, the base's key order,
ASCII escapes, LF, a final newline. Offline (rsi1_guard, network=False).
"""
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi1_guard  # noqa: E402

rsi1_guard.install(network=False)

MM = os.path.normpath(os.path.join(HERE, ".."))
ROOT = os.path.normpath(os.path.join(MM, "..", ".."))
TARGETS = os.path.join(MM, "registry", "targets.json")
BASE = {"commit": "7b8c64f7ad278fd6ada02ae91288b0ef0f7d383e", "path": "discovery/mechmap/registry/targets.json",
        "sha256": "e6358201f4b331761b5ccc456aa785bdc41db98a6a0fe27f46de3892debc9c8b", "targets": 47}
MANIFEST = "store/rsi11/manifest.json"
REVIEW = "registry/review-rsi-11-2026-10-26.json"
DECISION = "D-238"
ADMITTED = 342
HELD_REASONS = ["F2_HOLD", "F2_HOLD+TARGET_SHAPE_HOLD", "SUBUNIT_HOLD", "TARGET_SHAPE_HOLD"]
NEW = "MARKER_ABBREVIATION_CELL"
NEXT_RANK = 40

US_YIELD = {"basis": "AUDIT", "rows_est": 0, "upper": 10, "source": "loop audit us-yield, D-197"}
AS_SUBJECT = {"basis": "BOUND", "rows_est_upper": 18, "rows": 251,
              "note": "subject phrases known to the readout tables: locomotion 9, tardive dyskinesia 9",
              "source": "orchestrator, D-211"}
JUDGING_NOTE = ("not a distinct lane: every store statement is panel NOT_JUDGED; judging is the whole store's paid "
                "gate (D-211)")
LOOKUP_CAP = {"basis": "BOUND", "pending_lookups": 31, "pending_lookups_by_part": {"r3e": 1, "r3f": 30},
              "pending_lookups_at": "rsi2 run1", "rows_est_upper": 23, "status": "NOT_A_LANE",
              "status_basis": "D-107: no fetch lane", "source": "orchestrator, D-211"}


def dump(d):
    return (json.dumps(d, indent=1, ensure_ascii=True) + "\n").encode("ascii")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def read_lf(rel):
    with open(os.path.join(MM, rel), "rb") as f:
        b = f.read()
    if b"\r" in b:
        sys.exit(f"rsi11_yields: {rel} is not LF")
    return b


def base_targets():
    b = subprocess.run(["git", "show", f"{BASE['commit']}:{BASE['path']}"], cwd=ROOT, capture_output=True,
                       check=True).stdout
    if sha(b) != BASE["sha256"]:
        sys.exit(f"rsi11_yields: targets.json at {BASE['commit'][:7]} is not the pinned base")
    d = json.loads(b)
    if dump(d) != b or len(d["targets"]) != BASE["targets"]:
        sys.exit("rsi11_yields: the base does not round-trip as indent 1 in its own key order")
    return d, b


def m05_yield():
    mb, rb = read_lf(MANIFEST), read_lf(REVIEW)
    m, r = json.loads(mb), json.loads(rb)
    c = m["counts"]
    held = c["rows_held"]["by_reason"]
    if (m["schema"], m["base"]) != ("mechmap/rsi11-store/v1", "store/rsi2") or c["rows_admitted"] != ADMITTED \
            or c["new_statements"] != ADMITTED or sorted(held) != HELD_REASONS \
            or sum(held.values()) != c["rows_held"]["n"] or c["rows_in_scope"] != ADMITTED + c["rows_held"]["n"]:
        sys.exit(f"rsi11_yields: {MANIFEST} is not the store D-236 adopted")
    dec = r["decisions"][0]
    if (r["schema"], r["cycle"]) != ("mechmap/rsi-review/v1", "RSI-11") or not dec["decision"].startswith("ADOPTED") \
            or "D-236" not in dec["reason"]:
        sys.exit(f"rsi11_yields: {REVIEW} is not RSI-11's adoption record")
    return {"basis": "CYCLE", "cycle": "RSI-11", "rows_in_scope": c["rows_in_scope"],
            "rows_admitted": c["rows_admitted"], "statements": c["new_statements"],
            "held_by_reason": {k: held[k] for k in HELD_REASONS}, "source": MANIFEST, "source_sha256": sha(mb),
            "verdict": "ADOPTED (D-236)", "review": REVIEW, "review_sha256": sha(rb), "ruled_by": DECISION}


def new_target():
    return {"rank": NEXT_RANK, "target": NEW, "family": "ENTITY", "rows": 85,
            "rows_basis": "frame ends (loop audit marker-yield, D-204)",
            "yield": {"basis": "AUDIT", "rows_est": 5, "upper": 13, "firm": 2,
                      "source": "loop audit marker-yield, D-204"},
            "status": "NOT_BRIEFED", "ruled_by": DECISION}


def plan():
    """target -> (base rank, {new key: (value, the key it follows)}, {existing key: (old value, new value)})."""
    return {"VALIDATION_M05": (4, {"yield": (m05_yield(), "fix"), "status": ("CLOSED_BY_CYCLE", "yield")}, {}),
            "RSI2_UNRESOLVED_SUBJECT": (39, {"yield_audit_2026_10_24": (US_YIELD, "yield")},
                                        {"status": ("OPEN", "NOT_A_LANE")}),
            "READOUT:AS_SUBJECT": (6, {"yield_audit_2026_10_25": (AS_SUBJECT, "fix")}, {}),
            "RSI1_CANDIDATES_AWAITING_JUDGING": (13, {"note_2026_10_25": (JUDGING_NOTE, "notes")}, {}),
            "LOOKUP_STOP:LOOKUP_CAP": (21, {"yield_audit_2026_10_25": (LOOKUP_CAP, "notes")}, {})}


def write_back(t, add, change):
    out = {}
    for k, v in t.items():
        out[k] = change[k][1] if k in change else v
        follows = k
        while True:
            nxt = [a for a, (_, after) in add.items() if after == follows]
            if not nxt:
                break
            out[nxt[0]] = add[nxt[0]][0]
            follows = nxt[0]
    return out


def build():
    d0, b0 = base_targets()
    t0 = d0["targets"]
    ranks = [t["rank"] for t in t0 if t["rank"] is not None]
    if sorted(ranks) != list(range(1, NEXT_RANK)):
        sys.exit(f"rsi11_yields: the base ranks are not 1..{NEXT_RANK - 1}, so {NEXT_RANK} is not the next free rank")
    if NEW in {t["target"] for t in t0}:
        sys.exit(f"rsi11_yields: {NEW} is already a target at the base")
    p = plan()
    targets, seen = [], set()
    for t in t0:
        if t["target"] in p:
            rank, add, change = p[t["target"]]
            if t["rank"] != rank or any(k in t for k in add) \
                    or any(a not in t and a not in add for _, a in add.values()) \
                    or any(t.get(k) != old for k, (old, _) in change.items()):
                sys.exit(f"rsi11_yields: {t['target']} is not the base entry D-238 rules on (rank {t['rank']})")
            t = write_back(t, add, change)
            seen.add(t["target"])
        targets.append(t)
    if seen != set(p):
        sys.exit(f"rsi11_yields: targets not in targets.json: {sorted(set(p) - seen)}")
    targets.append(new_target())
    out = dict(d0, targets=targets)
    if list(out) != list(d0) or any(out[k] != d0[k] for k in d0 if k != "targets"):
        sys.exit("rsi11_yields: a top-level field changed")
    if len(targets) != len(t0) + 1 or targets[-1] != new_target():
        sys.exit("rsi11_yields: the entry list changed beyond the one appended target")
    for a, b in zip(t0, targets):
        _, add, change = p.get(a["target"], (None, {}, {}))
        if a["target"] != b["target"] or [k for k in b if k not in add] != list(a) \
                or any(b[k] != (change[k][1] if k in change else a[k]) for k in a) \
                or any(b[k] != v for k, (v, _) in add.items()) \
                or any(list(b).index(k) != list(b).index(after) + 1 for k, (_, after) in add.items()):
            sys.exit(f"rsi11_yields: {a['target']} changed beyond its D-238 write-back")
    return dump(out), b0, targets, p


def main():
    args = sys.argv[1:]
    if args not in (["write"], ["--check"]):
        sys.exit(__doc__)
    out, b0, targets, p = build()
    with open(TARGETS, "rb") as f:
        live = f.read()
    added = sum(len(add) for _, add, _ in p.values())
    changed = sum(len(change) for _, _, change in p.values())
    summary = (f"{len(targets)} targets (base {len(targets) - 1}, 1 appended: {NEW} rank {NEXT_RANK}); keys added "
               f"{added}, values changed {changed}; {len(out)} bytes, sha256 {sha(out)}")
    if args == ["--check"]:
        if live != out:
            print(f"rsi11_yields --check: registry/targets.json STALE (live sha256 {sha(live)}, rebuilt {sha(out)})")
            return 1
        print(f"rsi11_yields --check: OK, registry/targets.json identical: {summary}")
        return 0
    if live not in (b0, out):
        sys.exit("rsi11_yields write: registry/targets.json is neither the base nor this write-back; refused")
    with open(TARGETS, "wb") as f:
        f.write(out)
    print(f"rsi11_yields write: registry/targets.json {'unchanged' if live == out else 'written'}: {summary}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
