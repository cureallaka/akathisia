"""RSI-7 yields (HANDOFF-2026-10-14b §7 T0 step 6): the store-precision audit's per-case marks written into
registry/targets.json as two new STORE_PRECISION entries. Counts and statement ids only; offline; runs under
tools/rsi5_guard.py installed with no URL (no network).

    py -B discovery/mechmap/tools/rsi7_yields.py [--check]   # writes targets.json; --check rebuilds and compares

The base is targets.json as committed at bd93ec7 (RSI-6 adopted, read with git show, sha256 pinned), so --check is stable
after the write. The audit is read from the loop's audits folder, pinned by sha256: a changed audit makes --check fail.
Each statement takes its worst mention (REAL_SUBTYPE_LOST, then OTHER_RESOLUTION_ERROR, then FALSE_POSITIVE) and a real
statement its class (named class if any real mention carries a reason other than subregion or subset; else subset only
if any carries subset; else subregion only), as the audit counts them; the tool exits if its recount differs.
- STORE_SUBTYPE_DROP (D-038): the real cell-subtype cases, named class + subset only + OTHER_RESOLUTION_ERROR; basis AUDIT.
- GRANULARITY_SUBREGION (D-038): the subregion-only cases; blocked on the next registration's slice design, not a cycle.
- STORE_SUBTYPE_PAREN is unchanged. No other field of any entry changes; the two entries are appended (expected_rows
  null, as STORE_SUBTYPE_PAREN: a precision target removes statements, it admits none), and yields_rsi7 records the run.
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
BASE = {"commit": "bd93ec7", "path": "discovery/mechmap/registry/targets.json",
        "sha256": "8bca2caa377ab0aad0f572159867c0ffdae88e8cd2265c661a811639a03ab109"}
DATE = "2026-10-14"
TOOL = "py -B discovery/mechmap/tools/rsi7_yields.py --check"
AUDIT = "<work>/audits/store-precision/audit.json"
AUDIT_SHA256 = "89846a8bc28ff93645e36f2862b4570db74cad93b211061bc7ede1ecb5a8c3ca"
AUDIT_COMMAND = "py -B -I audit.py  (cwd <work>/audits/store-precision)"
REAL, OTHER, FP = "REAL_SUBTYPE_LOST", "OTHER_RESOLUTION_ERROR", "FALSE_POSITIVE"
RANK = {REAL: 0, OTHER: 1, FP: 2}
SUBREGION, SUBSET = "subregion", "activity- or function-defined subset"
NAMED_CLS = "named class (patch/matrix, cell class, pathway, lesion state)"
SUBSET_CLS, SUBREGION_CLS = "subset only", "subregion only"
NEW = ("STORE_SUBTYPE_DROP", "GRANULARITY_SUBREGION")


def dump(d):
    return json.dumps(d, indent=1, ensure_ascii=True) + "\n"


def base_targets():
    raw = subprocess.run(["git", "show", f"{BASE['commit']}:{BASE['path']}"], cwd=ROOT, capture_output=True,
                         check=True).stdout
    if hashlib.sha256(raw).hexdigest() != BASE["sha256"]:
        sys.exit("rsi7_yields: base targets.json does not match its pinned sha256")
    d = json.loads(raw.decode("utf-8"))
    if dump(d) != raw.decode("utf-8"):
        sys.exit("rsi7_yields: the base does not round-trip through this tool's format")
    return d


def audit():
    with open(AUDIT, "rb") as f:
        raw = f.read()
    got = hashlib.sha256(raw).hexdigest()
    if got != AUDIT_SHA256:
        sys.exit(f"rsi7_yields: {AUDIT} sha256 {got} is not the pinned {AUDIT_SHA256} (the audit changed since T0 read it)")
    return json.loads(raw.decode("utf-8"))


def classify(a):
    """stmt_id -> (verdict, class or None, origin), recounted from the audit's per-mention cases."""
    d = a["R-SUBTYPE-DROP"]
    worst, origin, reasons = {}, {}, collections.defaultdict(set)
    for x in d["cases"]:
        s = x["stmt_id"]
        if s not in worst or RANK[x["verdict"]] < RANK[worst[s]]:
            worst[s] = x["verdict"]
        origin[s] = x["origin"]
        if x["verdict"] == REAL:
            reasons[s].update(x["reasons"])
    out = {}
    for s, v in worst.items():
        cls = None
        if v == REAL:
            r = reasons[s]
            cls = NAMED_CLS if r - {SUBREGION, SUBSET} else SUBSET_CLS if SUBSET in r else SUBREGION_CLS
        out[s] = (v, cls, origin[s])
    by_v = collections.Counter(v for v, _, _ in out.values())
    by_c = collections.Counter(c for _, c, _ in out.values() if c)
    if len(out) != d["statements_refused"] or any(by_v[k] != n for k, n in d["statements_by_verdict"].items()) \
            or dict(by_c) != d["real_statements_by_class"]:
        sys.exit(f"rsi7_yields: recount {dict(by_v)} {dict(by_c)} differs from the audit's "
                 f"{d['statements_by_verdict']} {d['real_statements_by_class']}")
    return out, d


def entry(target, rows_unit, ruling, sel, by_class, cls, d, **extra):
    ids = sorted(sel)
    by_origin = collections.Counter(cls[s][2] for s in ids)
    y = {"basis": "AUDIT", "n": d["statements_refused"], "hits": len(ids), "rows_est": len(ids),
         "unit": "store/rsi4 statements (one per stmt_id); n is the statements the RSI-6 token test refuses",
         "by_class": by_class, "by_origin": {o: by_origin.get(o, 0) for o in d["by_origin"]},
         "counting": "a statement takes its worst mention (" + d["verdict_rules"].split(";")[0] + "); class as audit.py "
                     "real_statements_by_class; recounted from the audit's cases and checked against its totals",
         "command": AUDIT_COMMAND, "sha": BASE["commit"], "date": DATE, "audit": AUDIT, "audit_sha256": AUDIT_SHA256}
    return {"rank": None, "target": target, "family": "STORE_PRECISION", "diagnosis_scope": "STORE_PRECISION",
            "rows": len(ids), "rows_unit": rows_unit,
            "rows_basis": "R-SUBTYPE-DROP (" + d["function"] + ", rsi6-rules/v1.4) over store/rsi4, per-case marks of the "
                          "store-precision audit; " + TOOL,
            "ruling": ruling, **extra, "yield": y, "stmt_rows": ids, "expected_rows": None}


def build():
    d0 = base_targets()
    cls, d = classify(audit())
    drop = {s for s, (v, c, _) in cls.items() if v == OTHER or c in (NAMED_CLS, SUBSET_CLS)}
    sub = {s for s, (v, c, _) in cls.items() if c == SUBREGION_CLS}
    cnt = collections.Counter(c or v for s, (v, c, _) in cls.items() if s in drop)
    new = [
        entry("STORE_SUBTYPE_DROP",
              "store/rsi4 statements whose worst R-SUBTYPE-DROP mention the audit marks a real cell-subtype loss "
              "(a named class or an activity-defined subset, not subregion only) or another resolution error",
              "D-038: the real cell-subtype losses and OTHER_RESOLUTION_ERROR rows are corrected by quarantine in the inert "
              "store/rsi7 (RSI-7) under a refined test (R-SUBTYPE-DROP-v2), never by re-resolving; store/rsi4 is unchanged",
              drop, {NAMED_CLS: cnt[NAMED_CLS], SUBSET_CLS: cnt[SUBSET_CLS], OTHER: cnt[OTHER]}, cls, d),
        entry("GRANULARITY_SUBREGION",
              "store/rsi4 statements whose only real loss the audit marks is a subregion (REAL_SUBTYPE_LOST, subregion only)",
              "D-038: subregion-only loss is a known granularity limit of the registered region slice (r3-slice-v1); "
              "not corrected by RSI-7",
              sub, {SUBREGION_CLS: len(sub)}, cls, d,
              blocked_on="the next registration's slice design (region granularity of the registered slice), not a cycle"),
    ]
    old = d0["targets"]
    have = {t["target"] for t in old}
    if have & set(NEW):
        sys.exit(f"rsi7_yields: base already holds {sorted(have & set(NEW))}")
    if "STORE_SUBTYPE_PAREN" not in have:
        sys.exit("rsi7_yields: STORE_SUBTYPE_PAREN missing from the base")
    out = {}
    for k, v in d0.items():
        if k == "targets":
            out["yields_rsi7"] = {
                "built": f"{DATE}, RSI-7 T0 (discovery/mechmap/HANDOFF-2026-10-14b.md); $0, offline", "command": TOOL,
                "base": BASE, "external_audits_sha256": {AUDIT: AUDIT_SHA256}, "targets": list(NEW),
                "unchanged": "every other entry, STORE_SUBTYPE_PAREN included, and every other field",
                "expected_rows": "null for both: precision targets remove statements, as STORE_SUBTYPE_PAREN"}
        out[k] = v
    out["targets"] = old + new
    if any(out[k] != d0[k] for k in d0 if k != "targets") or out["targets"][:len(old)] != old:
        sys.exit("rsi7_yields: a base field changed")
    return dump(out), new


def main():
    text, new = build()
    for t in new:
        y = t["yield"]
        print(f"{t['target']}: rows {t['rows']} basis {y['basis']} n {y['n']} by_class {y['by_class']} "
              f"by_origin {y['by_origin']}" + (f" blocked_on '{t['blocked_on']}'" if "blocked_on" in t else ""))
    if "--check" in sys.argv[1:]:
        with open(TARGETS, encoding="utf-8") as f:
            ok = f.read().replace("\r\n", "\n") == text
        print("rsi7_yields --check: " + ("identical" if ok else "DIFFERENT"))
        sys.exit(0 if ok else 1)
    with open(TARGETS, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("rsi7_yields: wrote discovery/mechmap/registry/targets.json")


if __name__ == "__main__":
    main()
