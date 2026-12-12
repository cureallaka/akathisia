"""RSI-6 yields (HANDOFF-2026-10-14 §7 T0 step 7, R8-21): the counts-only audits' measured yields written back to
registry/targets.json. Counts only; offline; runs under tools/rsi5_guard.py installed with no URL (no network).

    py -B discovery/mechmap/tools/rsi6_yields.py [--check]   # writes targets.json; --check rebuilds and compares

The base is targets.json as committed at 09901f0 (read with git show, sha256 pinned), so --check is stable after the
write. The five audits are read from the loop's audits folder, each pinned by sha256: a changed audit makes --check fail.
- blocked-1, blocked-2: each audited target gains the audit's own yield record (basis AUDIT) plus audit and audit_sha256;
  PLACE_CLASS:NON_ANATOMICAL takes blocked-2's bounded record with its subclasses (counts only), blocked-1's
  INVALID_RESPONSE kept as supersedes.
- r1-proteins: a new entry R1_COVERAGE_PROTEINS (lane 1) with the audit's total, 0, and its per-source records.
- complex-group: R1_COMPLEX_GROUP_TARGETS gains the audit's yield; small-bundle: SITE_UNPARSED, PLACE_AMBIGUOUS,
  PLACE_RESOLVES_ON_REPLAY, VARIABLE_WITHOUT_PLACE and NAME_GUARD gain rows_est and rows_est_conservative.
- A yield an entry already had moves to yield_superseded, unchanged. NAME_GUARD gains rsi6_excluded (§3).
- expected_rows of a written entry is the audit's own rows_est (a bound's low end), never recomputed from hits/n.
No other field of an existing entry changes; the list is re-sorted by expected_rows (ties keep the base order).

T3 (S4; D-037 adopted RSI-6's build at 0a91acc): the cycle's realised yields. SITE_UNPARSED, VARIABLE_WITHOUT_PLACE,
PLACE_AMBIGUOUS, PLACE_RESOLVES_ON_REPLAY (fixes a-d, store/rsi6) and R1_COMPLEX_GROUP_TARGETS (fix e, store/r1cg) take
a yield with basis CYCLE read from runs/RSI-6/metrics.json and new-pairs.json: hits = the fix's new statements (a
statement counts once, under its pair-list fix), rows_est = expected_rows = hits. The T0 AUDIT record moves, unchanged,
into the CYCLE yield's supersedes.AUDIT; an older yield_superseded stays. STORE_SUBTYPE_PAREN is unchanged.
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
BASE = {"commit": "09901f0", "path": "discovery/mechmap/registry/targets.json",
        "sha256": "714d5c998c8a5096bfeb8aa32978ccbbe1840bd7fbd7f267177d7948a923a504"}
DATE = "2026-10-14"
TOOL = "py -B discovery/mechmap/tools/rsi6_yields.py --check"
AUDITS = "<work>/audits/"
PINS = {"blocked-1": "3417143e6eea26a282115dd4ae6456c4bd6b4d2933be1f684bd48f8dec3ee080",
        "blocked-2": "c6bfc447806723be038548ac1ab367e99415e2c8a922cb9895a6e5892619371e",
        "r1-proteins": "82c304a982616bc37d3545ecd562bd410d01eb98416fb1a673377c6ee3948d00",
        "complex-group": "4ed92806de3e480add0cb85cb02bc690303f1c037f35b414aebaa91d03556b8e",
        "small-bundle": "46c3cf45f379e32b36efc6ba8af3112c100bd78c3e22c1e77713c4583ac55383"}
SMALL = ("SITE_UNPARSED", "PLACE_AMBIGUOUS", "PLACE_RESOLVES_ON_REPLAY", "VARIABLE_WITHOUT_PLACE", "NAME_GUARD")
NAME_GUARD_WHY = ("excluded from RSI-6 (HANDOFF-2026-10-14 §3): short names with no defining quote are the 'FLI' "
                  "precision class; the yield is recorded, not pursued")
RUN = os.path.join(MM, "runs", "RSI-6")
CYCLE_SHA = "0a91acc"  # the commit store/rsi6, store/r1cg, metrics.json and new-pairs.json were built at (D-037)
STORE_CHECK = "py -B discovery/mechmap/tools/rsi6_store.py --check"
HELD = ("SUBTYPE_PAREN", "SUBTYPE_DROPPED")  # rsi6_store.HELD (not imported: it loads the R3 chain)
R1CG_QUARANTINE = {"NO_QUANT": "no human Ki/Kd affinity line for the (drug, target) (D-035 ruling 2)",
                   "UNMAPPED_RELATION": "a line without a relation (ruling 2)",
                   "NO_FAMILY_WITH_IDENTICAL_MEMBER_SET": "only a superset family covers the components; never used"}


def audit(name):
    p = AUDITS + name + "/audit.json"
    with open(p, "rb") as f:
        raw = f.read()
    got = hashlib.sha256(raw).hexdigest()
    if got != PINS[name]:
        sys.exit(f"rsi6_yields: {p} sha256 {got} is not the pinned {PINS[name]} (the audit changed since T0 read it)")
    return json.loads(raw.decode("utf-8")), p


def base_targets():
    raw = subprocess.run(["git", "show", f"{BASE['commit']}:{BASE['path']}"], cwd=ROOT, capture_output=True,
                         check=True).stdout
    if hashlib.sha256(raw).hexdigest() != BASE["sha256"]:
        sys.exit("rsi6_yields: base targets.json does not match its pinned sha256")
    d = json.loads(raw.decode("utf-8"))
    if dump(d) != raw.decode("utf-8"):
        sys.exit("rsi6_yields: the base does not round-trip through this tool's format")
    return d


def dump(d):
    return json.dumps(d, indent=1, ensure_ascii=True) + "\n"


def low(v):
    return v["low"] if isinstance(v, dict) else v


def with_src(y, name, path):
    return dict(y, audit=path, audit_sha256=PINS[name])


def measure():
    """target -> (yield record, extra fields); plus the new entry."""
    y, extra = {}, {}
    for name in ("blocked-1", "blocked-2"):
        a, p = audit(name)
        for t, v in a["targets"].items():
            y[t] = with_src(v["yield"], name, p)
    b1, p1 = audit("blocked-1")
    na = "PLACE_CLASS:NON_ANATOMICAL"
    b2 = audit("blocked-2")[0]["targets"][na]
    y[na]["by_subclass"] = {k: {f: s[f] for f in ("admits_to", "rows", "hits", "other_end", "rows_est",
                                                  "rows_est_if_a_variable_needs_a_region", "status")}
                            for k, s in b2["by_subclass"].items()}
    y[na]["supersedes"] = {"audit": p1, "audit_sha256": PINS["blocked-1"],
                           "status": b1["targets"][na]["yield"]["status"]}
    cg, p = audit("complex-group")
    y["R1_COMPLEX_GROUP_TARGETS"] = with_src(cg["yield"], "complex-group", p)
    sb, p = audit("small-bundle")
    for t in SMALL:
        v = sb["targets"][t]
        if not v["rows_match_targets_json"]:
            sys.exit(f"rsi6_yields: small-bundle {t} rows do not match targets.json")
        y[t] = with_src({"basis": "AUDIT", "n": v["rows"], "rows_est": v["rows_est"],
                         "rows_est_conservative": v["rows_est_conservative"], "unit": v["unit"], "excluded": v["excluded"],
                         "counting": sb["counting"],
                         "command": "py -B -I audit.py  (cwd <work>/audits/small-bundle)",
                         "sha": sb["commit"][:7], "date": DATE}, "small-bundle", p)
    extra["NAME_GUARD"] = {"rsi6_excluded": NAME_GUARD_WHY}
    rp, p = audit("r1-proteins")
    s = rp["sections"]
    tot = s["yield"]["yield"]["total"]
    n = sum(s["frame"]["frame_by_kind"].values())
    new = {"rank": None, "target": "R1_COVERAGE_PROTEINS", "family": "R1_COVERAGE", "diagnosis_scope": "STORE_COVERAGE",
           "lane": 1, "rows": n,
           "rows_unit": "frame entities (uniprot:/fam: ends of store/rsi4 statements with no R1 end in store/v3 or "
                        "store/r1cov); expected_rows is in rows: new R1 edges whose both ends are store entities",
           "rows_basis": s["frame"]["rule"],
           "yield": with_src(dict(tot, n=n, hits=0, by_source={k: v for k, v in s["yield"]["yield"].items()
                                                                if k != "total"}), "r1-proteins", p)}
    return y, extra, new


def run_json(name):
    with open(os.path.join(RUN, name), "rb") as f:
        raw = f.read().replace(b"\r\n", b"\n")
    return json.loads(raw.decode("utf-8")), hashlib.sha256(raw).hexdigest()[:16]


def cycle(R6):
    """target -> RSI-6's realised yield (basis CYCLE), from the adopted build's metrics and precision list."""
    m, ms = run_json("metrics.json")
    np_, ns = run_json("new-pairs.json")
    m1 = m["M1"]
    by_fix = dict(m1["rsi6_by_fix"], e=m1["r1cg_new_statements"])
    if np_["summary"]["admitted_by_fix"] != by_fix:
        sys.exit(f"rsi6_yields: new-pairs.json admitted_by_fix {np_['summary']['admitted_by_fix']} is not metrics' {by_fix}")
    adm, held, rest, listed = (collections.defaultdict(collections.Counter) for _ in range(4))
    for p in np_["pairs"]:
        listed[p["fix"]]["rows"] += 1
        if p["admitted"]:
            adm[p["fix"]][p["verdict"]] += 1
        for q in p["quarantine"]:
            (held if q in HELD else rest)[p["fix"]][q] += 1
    out = {}
    for f, t in R6.TARGET_OF.items():
        h = by_fix.get(f, 0)
        v = {"basis": "CYCLE", "cycle": "RSI-6", "hits": h, "rows_est": h, "fix": R6.FIX_NAMES[f],
             "unit": ("pairs: each admitted pair is one R1CG_CANDIDATE statement in store/r1cg, family-level"
                      if f == "e" else "quarantined rows (one statement each): hits are the fix's new RSI6_CANDIDATE "
                                       "statements in store/rsi6"),
             "hits_basis": "metrics.json M1 (" + ("r1cg_new_statements" if f == "e" else f"rsi6_by_fix.{f}")
                           + "), equal to new-pairs.json summary.admitted_by_fix; expected_rows = hits (realised)",
             "pair_list_rows": listed[f]["rows"], "verdicts_on_admitted": dict(sorted(adm[f].items())),
             "held_by_ruling": dict(sorted(held[f].items())),
             "not_admitted_in_pair_list_by_reason": dict(sorted(rest[f].items())),
             "command": TOOL + "; " + STORE_CHECK, "sha": CYCLE_SHA, "date": DATE,
             "inputs_sha256_16": {"runs/RSI-6/metrics.json": ms, "runs/RSI-6/new-pairs.json": ns},
             "note": "realised by RSI-6 (inert store, unwired), adopted by the orchestrator (D-037) after its own re-run "
                     "of every --check and the self-test; verdicts are the hand check's (new-pairs-verdicts.json)"}
        if f == "e":
            q = m1["quarantined_by_ruling"]["r1cg"]
            v.update(quarantined=dict(sorted(q.items())), quarantined_meaning=R1CG_QUARANTINE,
                     by_family=m1["r1cg_by_family"], accounted=h + sum(q.values()))
        out[t] = v
    return out


def build():
    d = base_targets()
    y, extra, new = measure()
    targets, seen = [], set()
    for t in d["targets"]:
        if t["target"] in y:
            v = y[t["target"]]
            if t["target"] not in SMALL and v["n"] != t["rows"]:
                v = dict(v, n_differs_from_rows=f"the audit's frame n {v['n']} is not this entry's rows {t['rows']}")
            add = {"yield": v, "expected_rows": low(v["rows_est"])}
            if "yield" in t:
                add["yield_superseded"] = t["yield"]
            t = dict(t, **add, **extra.get(t["target"], {}))
            seen.add(t["target"])
        targets.append(t)
    missing = sorted(set(y) - seen)
    if missing:
        sys.exit(f"rsi6_yields: audited targets not in targets.json: {missing}")
    targets.append(dict(new, expected_rows=low(new["yield"]["rows_est"])))
    import rsi6_rules as R6   # T2 (S3), D-034 ruling 1: a correction target, counted from store/rsi4, not changed
    sp, unnamed = R6.store_subtype_paren()
    targets.append({"rank": None, "target": "STORE_SUBTYPE_PAREN", "family": "STORE_PRECISION",
                    "diagnosis_scope": "STORE_PRECISION", "rows": len(sp),
                    "rows_unit": "store/rsi4 statements with an end R-SUBTYPE-PAREN quarantines",
                    "rows_basis": ("rsi6_rules.store_subtype_paren (" + R6.SUBTYPE_PAREN_VERSION + "): a mention '<name>(<one capital "
                                   "or digit>)', no space, resolved to chebi:; end names from work/rsi4/build mentions; "
                                   f"{unnamed} store rows without a mention row; " + TOOL),
                    "ruling": "D-034 ruling 1 (R-SUBTYPE-PAREN); RSI-6 does not change store/rsi4, a later cycle "
                              "corrects these rows", "stmt_rows": sp, "expected_rows": None})
    cy = cycle(R6)   # T3 (S4): the realised yields of the adopted build
    for i, t in enumerate(targets):
        if t["target"] in cy:
            v = dict(cy[t["target"]], n=t["rows"], supersedes={"AUDIT": t["yield"]})
            if "accounted" in v:
                v["accounts_for_rows"] = v["accounted"] == t["rows"]
            targets[i] = dict(t, **{"yield": v, "expected_rows": v["hits"]})
    missing = sorted(set(cy) - {t["target"] for t in targets if t.get("yield", {}).get("cycle") == "RSI-6"})
    if missing:
        sys.exit(f"rsi6_yields: cycle targets not written: {missing}")
    measured = sorted((t for t in targets if t.get("expected_rows") is not None), key=lambda t: -t["expected_rows"])
    rest = [t for t in targets if t.get("expected_rows") is None]
    out = {}
    for k, v in d.items():
        if k == "targets":
            out["yields_rsi6"] = {
                "built": f"{DATE}, RSI-6 T0 (discovery/mechmap/HANDOFF-2026-10-14.md); $0, offline", "command": TOOL,
                "base": BASE, "external_audits_sha256": {AUDITS + n + "/audit.json": s for n, s in PINS.items()},
                "expected_rows": "for entries this tool writes: the audit's own rows_est (a bound's low end), not "
                                 "rows x hits / n; an earlier yield of the entry is kept as yield_superseded",
                "cycle": {"built": f"{DATE}, RSI-6 T3 (S4), from the build adopted at {CYCLE_SHA} (D-037); $0, offline",
                          "targets": sorted(cy), "inputs": ["runs/RSI-6/metrics.json", "runs/RSI-6/new-pairs.json"],
                          "expected_rows": "realised: hits (the fix's new statements; pairs for fix e); the T0 AUDIT "
                                           "record is kept as the CYCLE yield's supersedes.AUDIT"}}
        out[k] = v
    out["targets"] = measured + rest
    return dump(out), out


def main():
    text, out = build()
    for t in out["targets"]:
        v = t.get("yield", {})
        if v.get("cycle") == "RSI-6":
            print(f"{t['target']}: rows {t['rows']} basis {v['basis']} hits {v['hits']} expected_rows {t['expected_rows']} "
                  f"verdicts {v['verdicts_on_admitted']} held {v['held_by_ruling']} "
                  f"supersedes AUDIT rows_est {v['supersedes']['AUDIT']['rows_est']}"
                  + (f" quarantined {v['quarantined']} accounts_for_rows {v['accounts_for_rows']}" if "accounted" in v else ""))
        elif "audit_sha256" in v:
            print(f"{t['target']}: rows {t['rows']} basis {v['basis']} n {v.get('n')} hits {v.get('hits')} "
                  f"rows_est {v['rows_est']} expected_rows {t['expected_rows']}")
    if "--check" in sys.argv[1:]:
        with open(TARGETS, encoding="utf-8") as f:
            ok = f.read().replace("\r\n", "\n") == text
        print("rsi6_yields --check: " + ("identical" if ok else "DIFFERENT"))
        sys.exit(0 if ok else 1)
    with open(TARGETS, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("rsi6_yields: wrote discovery/mechmap/registry/targets.json")


if __name__ == "__main__":
    main()
