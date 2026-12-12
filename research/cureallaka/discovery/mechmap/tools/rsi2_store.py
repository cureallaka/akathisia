"""rsi2_store.py — RSI-2's store: B2's entered readouts admitted on store/a3/rsi10 ($0, offline; D-155 route C).

Brief discovery/mechmap/HANDOFF-2026-10-24.md T4; design runs/RSI-2/s3.md §4-§6 and R2-S's LOG lines (D-164, D-166).
P4 is closed for the whole process: a3_pool.install_hook("a3-1") runs at module level before any chain import, and the
one chain stage a process runs goes through this file's chain_modules, a copy of a3_store.chain_modules
(a3_store.py:282-287; the selftest compares the two by AST), called at most once per process (chain()).

Commands (from the repo root):
  py -B discovery/mechmap/tools/rsi2_store.py build --run K      one wrapped base build -> work/rsi2/runK/ (new only)
  py -B discovery/mechmap/tools/rsi2_store.py compose            run1 == run2 for every file -> store/rsi2/ (new only)
  py -B discovery/mechmap/tools/rsi2_store.py --check --run K    a fresh runK (K >= 3) == run1; compose == store/rsi2
  py -B discovery/mechmap/tools/rsi2_store.py metrics            runs/RSI-2/metrics.json + REPORT.md (new only)
  py -B discovery/mechmap/tools/rsi2_store.py metrics --check    both rebuilt in memory == the files, byte for byte

build (one process, s3.md §4): the pins of s3.md §5 on the inputs; install_guards; chain_modules; then, with
r3e_store.CLEARED_V5 = runs/RSI-2/readouts-rsi2-cleared.json, rsi10_store.keyed10 wrapped to log every output of the
267 rows in scope, and rsi10_store.STORE_RSI9 = store/a3/rsi10 (all restored on exit), under rsi5_scope:
rsi10_rules.audit("blocked-1"), admission_table, build_chain -> runK/chain10. Then P4's identity check against a3-1 run1
chain10 (the quarantines minus the 267 rows; the shape4 statements minus the new logged lines, byte for byte; the
entities a superset whose extra ids only the new lines use), the rsi2 block (D-164: a line sharing (pmid,
quote_sha256) with one of store/a3/rsi10's 47 RSI10_CANDIDATE lines is listed, not added), the entity lines
(rsi10_store.entity_lines), each row's outcome, and runK/rsi2/{statements-b.jsonl, entities.jsonl, build.json}
(no K, path or time inside, so run1 == run2 can hold for every file). A stop is recorded (status STOPS_RECORDED,
exit 3) and compose refuses it. Exit 0 OK, 1 refused, 2 usage, 3 stops recorded.
"""
import argparse
import collections
import contextlib
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import a3_pool as P  # noqa: E402  (installs nothing on import)

P.install_hook("a3-1")  # brief §0 rule 9: the P1 hook before any chain import (a3_adopt_selftest.py check 3)

import a3_store as A3  # noqa: E402  (installs nothing on import: install_guards, closed_modules_loaded)
import a3_m3 as M  # noqa: E402  (installs nothing on import: read_rows, compare_rows, drug_ids, cnt)
import rsi2_table as TB  # noqa: E402  (stdlib only: readout_norm, identity_keys, key_hits)

VERSION = "rsi2-store/v1.1"  # v1.1 (D-189): the MULTI_CONFLICT rule (D-186) changes outcomes (constraint 6)
SCHEMA = "mechmap/rsi2-store/v1"
BUILD_SCHEMA = "mechmap/rsi2-build/v1"
METRICS_SCHEMA = "mechmap/rsi2-metrics/v1"
VARIANT = "a3-1"
LABEL = "RSI2_CANDIDATE"
SOURCE = "rsi2-b2"
BRIEF = "discovery/mechmap/HANDOFF-2026-10-24.md"
DESIGN = "discovery/mechmap/runs/RSI-2/s3.md §4-§6"
MM = P.MM
PARTS = ("r3e", "r3f")
STORE_FILES = ("statements-b.jsonl", "entities.jsonl", "manifest.json")
STRIP = ("rsi4", "rsi3", "rsi1", "rsi6", "rsi10")  # rsi10_store.STRIP (rsi10_store.py:54); checked in-process and by ast
POOL_SHA = "c26d82f9d5706e11596032eb2c474d58df4b091154d0657c4a563f58d3d8da56"
REL = {"table": ("runs", "RSI-2", "readouts-rsi2-cleared.json"), "base": ("store", "a3", "rsi10"),
       "a3_manifest": ("store", "a3", "manifest.json"), "ref": ("work", "a3", "a3-1", "run1", "chain10"),
       "rsi4": ("work", "rsi4", "build"), "pool": ("registry", "drug-universe-v1.json"), "work": ("work", "rsi2"),
       "store": ("store", "rsi2"), "runs": ("runs", "RSI-2")}
SHAPE4 = "build-rsi4-shape"
INPUTS = ("store/a3/manifest.json", "store/a3/rsi10/statements-b.jsonl", "store/a3/rsi10/entities.jsonl",
          "store/a3/rsi10/manifest.json", "runs/RSI-2/readouts-rsi2-cleared.json",
          "work/a3/a3-1/run1/chain10/build/r3e/work/quarantine.jsonl",
          "work/a3/a3-1/run1/chain10/build/r3f/work/quarantine.jsonl",
          "work/a3/a3-1/run1/chain10/build-rsi4-shape/statements-b.jsonl",
          "work/a3/a3-1/run1/chain10/build-rsi4-shape/entities.jsonl",
          "work/a3/a3-1/run1/chain10/build-rsi4-shape/quarantine-counts.json",
          "work/rsi4/build/r3e/work/quarantine.jsonl", "work/rsi4/build/r3f/work/quarantine.jsonl",
          "registry/drug-universe-v1.json")
TOOLS = {"build": ("a3_pool.py", "a3_store.py", "rsi2_store.py"),
         "chain": ("rsi10_rules.py", "rsi10_store.py", "rsi6_rules.py", "rsi6_store.py")}
# s3.md §5, R2-S's step-1 probes and R2-T's table (Brief corrections: 124 multi copies, not 128)
PINS = {"rows": 267, "by_part": {"r3e": 263, "r3f": 4}, "by_run": {"P3A": 131, "P3C": 85, "P3E": 47, "P5N": 4},
        "single_rows": 189, "multi_rows": 78, "max_statements": 359, "table_rows": 136, "multi_entries": 56,
        "multi_copies": 124, "pairs": 260, "directions": {"OPPOSITE_DIRECTION": 51, "SAME_DIRECTION": 209},
        "base": {"statements": 2140, "entities": 824, "drug_entities": 163},
        "rsi10_lines": {"n": 47, "first": 2094, "last": 2140}, "rsi9_quote_rows": 13, "ref_shape4_lines": 2273}
# the first rsi10 line of the sentence, as rsi10_store.compose's quotes9 (setdefault); line 2130 (S-bf8d15b6edc20684)
# shares P3A:33372347:0's sentence too (R2-S3, selftest check 1)
QUOTE_ROWS = {"P3A:33372347:0": [2104, "S-22a5105666a855ea"], "P5N:40902679:4": [2112, "S-4d5895611906eeb5"]}
# D-189: the rows whose phrase D-186 holds (scope rows carrying multi_conflict); pin_errors checks them. A co-row that
# shares a logged statement with one of them also shows MULTI_CONFLICT (D-189 ruling 3) and is not pinned here.
MULTI_CONFLICT_ROWS = {"P3E:39257740:1", "P3E:40695735:1"}
# D-186: the orchestrator's blind M5 check found one WRONG pair, on a row whose phrase the table's multi enters for both
# constructs of this pair in one direction; the panel paired the two in opposite directions in 13 of the 14 new multi
# phrases that enter both (on disk; D-186 counted 12 of 13), and the table v5's 14 such entries all run opposite. A row
# whose phrase enters both in one direction (both SAME_DIRECTION or both
# OPPOSITE_DIRECTION) is listed MULTI_CONFLICT with every line it logged (block); opposite directions are untouched.
OPPOSED_CONSTRUCT_PAIRS = (("construct:drug-induced-parkinsonism", "construct:locomotor-hyperactivity"),)
RULING = {"D-155": "route C: one wrapped base build with r3e_store.CLEARED_V5 patched in-process to the RSI-2 table, "
                   "then a compose on store/a3/rsi10 into store/rsi2 (ruling 3); rows held for a second reason stay "
                   "quarantined (ruling 4)",
          "D-164": "option (b): the rsi2 block lists, does not add, a new statement whose (evidence.pmid, "
                   "evidence.quote_sha256) equals one of store/a3/rsi10's 47 RSI10_CANDIDATE lines' (rsi10_store "
                   "P4_RULE's QUOTE test against those lines only); rows sharing a sentence with a base (rsi9) line "
                   "are added",
          "D-166": "this tool carries its own copy of a3_store.chain_modules (a3_adopt_selftest.py check 3 wants a "
                   "literal patch_chain call), compared with the original by AST in the selftest; patch_chain runs "
                   "at most once per process"}
CHOICES = ["A logged line whose stmt_id is in a3-1 run1 chain10's shape4 is listed CHAIN10, one whose stmt_id is a "
           "base line's is listed BASE; neither is added.",
           "D-186: a logged line of a row whose phrase the table's multi enters for both constructs of an "
           "OPPOSED_CONSTRUCT_PAIRS pair in one direction is listed MULTI_CONFLICT (after the QUOTE test), not added; "
           "so is a line logged for such a row and another.",
           "A new line whose stmt_id or derivation.content_id equals a base line's stmt_id or content_id is added "
           "(as compose_rsi6 would add it; s3.md lists by stmt_id only) and named under content_shared.",
           "rsi2.rsi6_fixes is rsi6.fixes minus rule, from the logged output, else the shape4 line's (as "
           "rsi10_store.compose builds rsi10.rsi6_fixes).",
           "A row's outcome: ADMITTED (>= 1 added line), LISTED (lines, every one listed), HELD (no shape4 line; its "
           "quarantine lines by reason); anything else, or a row still UNMAPPED_READOUT:NO_PHRASE, is a stop.",
           "compose refuses unless run1 and run2 are OK with the same files and sha256, the inputs and tools unchanged "
           "and store/a3/rsi10 equal to store/a3/manifest.json stages.rsi10."]
INERT = ("RSI-2 P3: inert; no engine loads store/rsi2. New paths only (brief P1): the base lines are store/a3/rsi10's "
         "byte for byte, every new line carries rsi2.label RSI2_CANDIDATE and its row qkey.")
P4_CLOSED = ("[…] at module level, a3_store.install_guards, "
             "patch_chain through this file's chain_modules)")
PROSE = (
    "RSI-2 enters B2's judged readouts as a cleared table (runs/RSI-2/readouts-rsi2-cleared.json) and composes what",
    "the chain then admits on store/a3/rsi10 as an inert rsi2 block (D-155 route C, D-164). Every block line carries",
    "rsi2.label RSI2_CANDIDATE and its row qkey; no engine loads store/rsi2.",
    "",
    "M1 counts the composed store against its base; its quarantine rows compare a3-1 run1 chain10's build with this",
    "build. M2 grades the block's (subject, object, sign) against store/v3's R1 records beside the baseline share; it",
    "is reported, not a gate. M3 must be 0 lost and 0 changed, the gained ids being the block's. M4 is $0.",
    "Rows held for a second reason stay quarantined (D-155 ruling 4); store/rsi2/manifest.json lists every row's",
    "outcome. The new name -> id pairs (D-155 ruling 5) are checked blind by the orchestrator before adoption.",
)


class Stop(Exception):
    """A refusal: nothing more is written and the command exits 1."""


def path(mm, key, *more):
    return os.path.join(mm, *REL[key], *more)


def run_dir(mm, k):
    return path(mm, "work", f"run{k}")


def rel(mm, p):
    return os.path.relpath(p, mm).replace(os.sep, "/")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def read_bytes(p):
    with open(p, "rb") as f:
        return f.read()


def sha_lf(p):
    return sha(read_bytes(p).replace(b"\r\n", b"\n"))


def jbytes(doc):
    return (json.dumps(doc, sort_keys=True, indent=1, ensure_ascii=False) + "\n").encode("utf-8")


def write_new(p, b):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "xb") as f:
        f.write(b)


def tri(b, a):
    return [b, a, a - b]


def first_diff(a, b):
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return i
    return None if len(a) == len(b) else min(len(a), len(b))


# ---------------------------------------------------------------- copies (the selftest compares each by AST)
def raw_lines(path):
    with open(path, "rb") as f:
        b = f.read().replace(b"\r\n", b"\n")
    return [x + b"\n" for x in b.split(b"\n") if x]


def dumps(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False)


def qkey(q):
    return f"{q['run']}:{q['pmid']}:{q['index']}"


def chain_modules(variant):
    import rsi6_rules as R
    import r3_store as rs
    import r3_resolve as rr
    import net
    P.patch_chain(variant, R, rs, rr, net)
    return R, net


_CHAIN = {}


def chain():
    """The process's one chain stage: chain_modules once (patch_chain never runs twice); no P4-closed module loaded."""
    if "R" not in _CHAIN:
        _CHAIN["R"], _CHAIN["net"] = chain_modules(VARIANT)
    loaded = A3.closed_modules_loaded()
    if loaded:
        raise Stop(f"P4-closed modules loaded: {loaded}")
    return _CHAIN["R"], _CHAIN["net"]


# ---------------------------------------------------------------- inputs, scope and pins (json only)
def multi_conflict(cs):
    """D-186: {"pair", "direction"} of the first OPPOSED_CONSTRUCT_PAIRS pair a phrase's copies cs enter in one
    direction, else None."""
    d = {c["construct"]: c["direction"] for c in cs}
    for a, b in OPPOSED_CONSTRUCT_PAIRS:
        if a in d and b in d and d[a] == d[b]:
            return {"pair": [a, b], "direction": d[a]}
    return None


def table_new(mm):
    """{phrase: copies} of the RSI-2 table's added entries (source rsi2-b2), their counts, and {phrase: conflict} of
    the added phrases D-186 holds (multi_conflict)."""
    with open(path(mm, "table"), encoding="utf-8") as f:
        t = json.load(f)
    rows = [r for r in t["table"] if r.get("source") == SOURCE]
    multi = [e for e in t["multi"] if any(c.get("source") == SOURCE for c in e["constructs"])]
    new, dirs, conflicts = {}, collections.Counter(), {}
    for ph, cs in [(r["phrase"], [r]) for r in rows] + [(e["phrase"], e["constructs"]) for e in multi]:
        if ph in new or any(c.get("source") != SOURCE for c in cs):
            raise Stop(f"table: an added phrase twice or a multi entry mixing sources (rank order {len(new)})")
        new[ph] = len(cs)
        dirs.update(c["direction"] for c in cs)
        cf = multi_conflict(cs)
        if cf:
            conflicts[ph] = cf
    copies = sum(len(e["constructs"]) for e in multi)
    return new, {"table_rows": len(rows), "multi_entries": len(multi), "multi_copies": copies,
                 "pairs": len(rows) + copies, "directions": dict(sorted(dirs.items()))}, conflicts


def quarantine_lines(root, part):
    return [json.loads(x) for x in raw_lines(os.path.join(root, part, "work", "quarantine.jsonl"))]


def scope_rows(mm, new, conflicts=None):
    """The rows in scope (s3.md §5): the RSI-4 build's quarantine rows held UNMAPPED_READOUT:NO_PHRASE whose phrase
    (rsi2_table.readout_norm) is an added table phrase, in part and file order; a row whose phrase is in conflicts
    (table_new, D-186) carries its conflict as multi_conflict."""
    out = []
    for part in PARTS:
        for q in quarantine_lines(path(mm, "rsi4"), part):
            if q.get("reason") != "UNMAPPED_READOUT" or q.get("cause") != "NO_PHRASE" or q.get("phrase") is None:
                continue
            ph = TB.readout_norm(q["phrase"])
            if ph not in new:
                continue
            quote = (q.get("statement") or {}).get("quote")
            out.append({"qkey": qkey(q), "part": part, "run": q["run"], "pmid": str(q["pmid"]), "copies": new[ph],
                        "quote_sha256": sha(quote.encode("utf-8")) if isinstance(quote, str) else None})
            if ph in (conflicts or {}):
                out[-1]["multi_conflict"] = conflicts[ph]
    return out


def base_rows(mm):
    """store/a3/rsi10's statements: [(line number, raw LF line, record)]."""
    return [(i, b, json.loads(b)) for i, b in enumerate(raw_lines(path(mm, "base", "statements-b.jsonl")), 1)]


def entity_rows(p):
    """{id: (raw line, record)} of an entities file (a3_m3.read_rows' shape)."""
    return {json.loads(b)["id"]: (b, json.loads(b)) for b in raw_lines(p)}


def quote_key(r):
    ev = r.get("evidence") or {}
    return (str(ev.get("pmid")), ev.get("quote_sha256"))


def rsi10_quotes(base):
    """{(pmid, quote_sha256): [line, stmt_id]} of store/a3/rsi10's rsi10-block lines: D-164's QUOTE test, those only."""
    out = {}
    for i, _b, r in base:
        k = quote_key(r)
        if r.get("rsi10") and k[1]:
            out.setdefault(k, [i, r["stmt_id"]])
    return out


def scope_counts(mm):
    """(scope rows, the counts PINS names, {qkey: [base line, stmt_id]} of the rows whose sentence is an rsi10 line's)."""
    new, c, conflicts = table_new(mm)
    scope = scope_rows(mm, new, conflicts)
    base = base_rows(mm)
    ents = entity_rows(path(mm, "base", "entities.jsonl"))
    q10 = rsi10_quotes(base)
    q9 = {quote_key(r) for _i, _b, r in base if not r.get("rsi10") and quote_key(r)[1]}
    l10 = [i for i, _b, r in base if r.get("rsi10")]
    labels10 = {(r.get("rsi10") or {}).get("label") for _i, _b, r in base if r.get("rsi10")}
    c.update({"rows": len(scope), "by_part": M.cnt(s["part"] for s in scope), "by_run": M.cnt(s["run"] for s in scope),
              "single_rows": sum(1 for s in scope if s["copies"] == 1),
              "multi_rows": sum(1 for s in scope if s["copies"] > 1),
              "max_statements": sum(s["copies"] for s in scope),
              "base": {"statements": len(base), "entities": len(ents), "drug_entities": len(M.drug_ids(ents))},
              "rsi10_lines": {"n": len(l10), "first": min(l10) if l10 else None, "last": max(l10) if l10 else None}
              if labels10 <= {"RSI10_CANDIDATE"} else {"labels": sorted(map(str, labels10))},
              "rsi9_quote_rows": sum(1 for s in scope if (s["pmid"], s["quote_sha256"]) in q9),
              "ref_shape4_lines": len(raw_lines(path(mm, "ref", SHAPE4, "statements-b.jsonl"))),
              "multi_conflict_rows": sorted(s["qkey"] for s in scope if "multi_conflict" in s)})
    qrows = {s["qkey"]: q10[(s["pmid"], s["quote_sha256"])] for s in scope if (s["pmid"], s["quote_sha256"]) in q10}
    return scope, c, qrows


def pin_errors(c, qrows):
    errs = [f"{k} {c.get(k)!r} (pinned {v!r})" for k, v in PINS.items() if c.get(k) != v]
    if qrows != QUOTE_ROWS:
        errs.append(f"QUOTE rows {qrows!r} (pinned {QUOTE_ROWS!r})")
    if c.get("multi_conflict_rows") != sorted(MULTI_CONFLICT_ROWS):
        errs.append(f"MULTI_CONFLICT rows {c.get('multi_conflict_rows')!r} (pinned {sorted(MULTI_CONFLICT_ROWS)!r})")
    return errs


def base_verified(mm):
    """[] when store/a3/rsi10's three files equal store/a3/manifest.json stages.rsi10 (bytes, lines, sha256)."""
    with open(path(mm, "a3_manifest"), encoding="utf-8") as f:
        st = json.load(f)["stages"]["rsi10"]
    errs = [] if sorted(e["file"] for e in st) == sorted(STORE_FILES) else ["stages.rsi10 files"]
    for e in st:
        b = read_bytes(path(mm, "base", e["file"]))
        n = len(raw_lines(path(mm, "base", e["file"])))
        if sha(b) != e["sha256"] or len(b) != e["bytes"] or e.get("lines", n) != n:
            errs.append(f"store/a3/rsi10/{e['file']}")
    return errs


def pool(mm):
    with open(path(mm, "a3_manifest"), encoding="utf-8") as f:
        p = json.load(f)["pool"]
    if sha_lf(path(mm, "pool")) != p["sha256"]:
        raise Stop("pool U's sha256 is not store/a3/manifest.json's")
    return p


def inputs_sha256(mm):
    return {r: sha_lf(os.path.join(mm, *r.split("/"))) for r in INPUTS}


def tools_sha256():
    return {k: {n: sha_lf(os.path.join(HERE, n)) for n in v} for k, v in TOOLS.items()}


# ---------------------------------------------------------------- the patch and the log (s3.md §4 step 4)
@contextlib.contextmanager
def patched(T, r3e, table, store_rsi9, factory):
    """r3e_store.CLEARED_V5 -> the RSI-2 table, rsi10_store.keyed10 -> factory, rsi10_store.STORE_RSI9 -> store/a3/rsi10;
    each restored on exit, also on an error (as rsi2_readout.rsi2_patched)."""
    old = (r3e.CLEARED_V5, T.keyed10, T.STORE_RSI9)
    r3e.CLEARED_V5, T.keyed10, T.STORE_RSI9 = table, factory, store_rsi9
    try:
        yield
    finally:
        r3e.CLEARED_V5, T.keyed10, T.STORE_RSI9 = old


def logging_keyed10(orig, rowix, canon, scope, log):
    """keyed10's stand-in: orig(cls) (rsi10_store.keyed10, unchanged) subclassed with one more records() that calls the
    parent's and logs each output of a statement whose ROWIX key (rsi10_store.py:358) holds a qkey in scope, as keyed10
    logs its own; the outputs are returned unchanged."""
    def factory(cls):
        K = orig(cls)

        def records(self, s, pmid, pub, mesh, pclass):
            outs = K.records(self, s, pmid, pub, mesh, pclass)
            ks = rowix.get((str(pmid), canon(s)), ())
            hit = [k for k in ks if k in scope]
            if hit:
                for sfx, r, _names in outs:
                    ok = isinstance(r, dict)
                    log.append({"qkeys": hit, "unique": len(ks) == 1, "suffix": sfx or None,
                                "stmt_id": r["stmt_id"] if ok else None,
                                "reason": None if ok else getattr(r, "reason", None),
                                "rsi6": r.get("rsi6") if ok else None})
            return outs
        return type("RSI2" + K.__name__, (K,), {"records": records})
    return factory


# ---------------------------------------------------------------- identity check, block, rows (s3.md §4-§5)
def identity(new_c10, ref_c10, scope_keys, logged_new, ids_used):
    """P4's identity check against a3-1 run1 chain10: each quarantine minus the scope rows (canonical lines, in order);
    the shape4 statements minus the new logged lines (raw LF lines, in order); the entities a superset (raw lines)
    whose extra ids only the new logged lines use. Values are [ref, new]."""
    res = {}
    for part in PARTS:
        kept = []
        for root in (new_c10, ref_c10):
            qs = quarantine_lines(os.path.join(root, "build"), part)
            kept.append(([dumps(q) for q in qs if qkey(q) not in scope_keys], len(qs)))
        (a, na), (b, nb) = kept
        res[f"quarantine_{part}"] = {"ok": a == b, "lines": [nb, na], "kept": [len(b), len(a)],
                                     "first_diff": first_diff(a, b)}
    new_raw = raw_lines(os.path.join(new_c10, SHAPE4, "statements-b.jsonl"))
    ref_raw = raw_lines(os.path.join(ref_c10, SHAPE4, "statements-b.jsonl"))
    new_rows = [json.loads(x) for x in new_raw]
    keep = [x for x, r in zip(new_raw, new_rows) if r["stmt_id"] not in logged_new]
    res["statements"] = {"ok": keep == ref_raw, "lines": [len(ref_raw), len(new_raw)], "logged_new": len(logged_new),
                         "first_diff": first_diff(keep, ref_raw)}
    ne = {json.loads(x)["id"]: x for x in raw_lines(os.path.join(new_c10, SHAPE4, "entities.jsonl"))}
    re_ = {json.loads(x)["id"]: x for x in raw_lines(os.path.join(ref_c10, SHAPE4, "entities.jsonl"))}
    changed = sorted(i for i in re_ if ne.get(i) != re_[i])
    extra = sorted(set(ne) - set(re_))
    used_new, used_other = set(), set()
    for r in new_rows:
        (used_new if r["stmt_id"] in logged_new else used_other).update(ids_used(r))
    bad = [i for i in extra if i not in used_new or i in used_other]
    res["entities"] = {"ok": not changed and not bad, "lines": [len(re_), len(ne)], "missing_or_changed": changed,
                       "extra": extra, "extra_not_only_new": bad}
    return res


def block(rows4, logged, ref_ids, base, q10, version=VERSION, conflict=None):
    """The rsi2 block (s3.md §4 step 6, D-164, D-186) over the new shape4 records in chain order: (lines, listed,
    content_shared, stops); logged = {stmt_id: its first log entry}; conflict = {qkey: multi_conflict}."""
    conflict = conflict or {}
    base_ids = {r["stmt_id"] for _i, _b, r in base}
    ids9 = {}
    for _i, _b, r in base:
        ids9.setdefault(r["stmt_id"], r["stmt_id"])
        c = (r.get("derivation") or {}).get("content_id")
        if c:
            ids9.setdefault(c, r["stmt_id"])
    lines, listed, shared, stops = [], [], [], []
    for r in rows4:
        sid, x = r["stmt_id"], logged.get(r["stmt_id"])
        if x is None:
            continue
        row = x["qkeys"][0]
        if sid in ref_ids or sid in base_ids:
            listed.append({"stmt_id": sid, "match": "CHAIN10" if sid in ref_ids else "BASE", "in_base": sid in base_ids,
                           "row": row})
            continue
        q = q10.get(quote_key(r))
        if q:
            listed.append({"stmt_id": sid, "match": "QUOTE", "in_base": False, "rsi10": q[1], "base_line": q[0],
                           "row": row})
            continue
        cf = [conflict[k] for k in x["qkeys"] if k in conflict]
        if cf:  # D-186: every line a MULTI_CONFLICT row logged, whichever of its rows it was logged for first
            listed.append({"stmt_id": sid, "match": "MULTI_CONFLICT", "in_base": False, "pair": cf[0]["pair"],
                           "direction": cf[0]["direction"], "row": row})
            continue
        if r.get("rsi10") or (r.get("panel") or {}).get("state") != "NOT_JUDGED":
            stops.append(f"{sid}: carries rsi10 or its panel.state is not NOT_JUDGED")
            continue
        c = (r.get("derivation") or {}).get("content_id")
        hit = ids9.get(sid) or (ids9.get(c) if c else None)
        if hit:
            shared.append({"stmt_id": sid, "content_id": c, "base": hit, "row": row})
        line = {k: v for k, v in r.items() if k not in STRIP}
        line["rsi2"] = {"label": LABEL, "version": version, "row": row, "suffix": x["suffix"],
                        "rsi6_fixes": [{k: v for k, v in f.items() if k != "rule"}
                                       for f in ((x.get("rsi6") or r.get("rsi6") or {}).get("fixes") or [])]}
        lines.append(line)
    return lines, listed, shared, stops


def entity_block(T, lines, shape4):
    """rsi10_store.entity_lines (rsi10_store.py:467-493) against store/a3/rsi10's entities (STORE_RSI9 patched): a
    non-var: line must equal the new shape4's line for its id; its sys.exit is a recorded stop."""
    try:
        ents = T.entity_lines(lines, shape4)
    except SystemExit as e:
        return [], [f"entity_lines: {e}"]
    built = {i: e for i, (_b, e) in entity_rows(os.path.join(shape4, "entities.jsonl")).items()}
    return ents, [f"entity {e['id']}: not the new shape4's line" for e in ents
                  if not e["id"].startswith("var:") and built.get(e["id"]) != e]


def row_outcomes(scope, log, added_ids, listed, shape4_ids, quar):
    """{qkey: outcome record}, stops: ADMITTED (>= 1 added line), LISTED (lines, every one listed), HELD (no shape4
    line; its quarantine lines by reason, D-155 ruling 4); else UNACCOUNTED, a stop, as is a row still
    UNMAPPED_READOUT:NO_PHRASE (the table did not reach it)."""
    by_q = collections.defaultdict(list)
    for x in log:
        for k in x["qkeys"]:
            by_q[k].append(x)
    lst = {x["stmt_id"]: x["match"] for x in listed}
    out, stops = {}, []
    for s in scope:
        k = s["qkey"]
        xs = by_q.get(k, [])
        ids = sorted({x["stmt_id"] for x in xs if x["stmt_id"]})
        added = [i for i in ids if i in added_ids]
        held = M.cnt(quar.get(k, []))
        rec = {"part": s["part"], "copies": s["copies"], "logged": len(xs), "added": added,
               "listed": {i: lst[i] for i in ids if i in lst}, "held": held,
               "absent": [i for i in ids if i not in shape4_ids]}
        rec["outcome"] = ("ADMITTED" if added else "LISTED" if rec["listed"] else "HELD" if held and not
                          [i for i in ids if i in shape4_ids] else "UNACCOUNTED")
        if rec["outcome"] == "UNACCOUNTED":
            stops.append(f"{k}: neither added, listed nor held")
        if "UNMAPPED_READOUT:NO_PHRASE" in held:
            stops.append(f"{k}: still UNMAPPED_READOUT:NO_PHRASE (the table did not reach it)")
        out[k] = rec
    return out, stops


def kinds(rows):
    """Rows and statements by single (1 copy) and multi (2-3 copies) phrase."""
    out = {}
    for kind in ("single", "multi"):
        rs = [v for v in rows.values() if (v["copies"] == 1) == (kind == "single")]
        out[kind] = {"rows": len(rs), "admitted_rows": sum(1 for v in rs if v["outcome"] == "ADMITTED"),
                     "statements": sum(len(v["added"]) for v in rs)}
    return out


def quarantine_m1(ref_c10, new_c10):
    """M1's quarantine, before (a3-1 run1 chain10) -> after (this build): [before, after, delta] per part."""
    docs = []
    for root in (ref_c10, new_c10):
        with open(os.path.join(root, SHAPE4, "quarantine-counts.json"), encoding="utf-8") as f:
            docs.append(json.load(f)["parts"])
    b, a = docs
    parts = {}
    for part in sorted(set(b) | set(a)):
        bp, ap = b.get(part) or {}, a.get(part) or {}
        q = {"total": tri(bp.get("quarantined_total", 0), ap.get("quarantined_total", 0))}
        for key, name in (("quarantined", "by_reason"), ("unmapped_readouts_by_cause", "unmapped_by_cause")):
            bq, aq = bp.get(key) or {}, ap.get(key) or {}
            q[name] = {r: tri(bq.get(r, 0), aq.get(r, 0)) for r in sorted(set(bq) | set(aq))}
        parts[part] = q
    return {"before": "work/a3/a3-1/run1/chain10 (a3-1 run1)", "after": "work/rsi2/run<k>/chain10", "parts": parts}


def finish(mm, run, scope, counts, qrows, log, ids_used, entity_fn, stops, extra):
    """Everything after the chain (s3.md §4 steps 6-7): identity check, block, entities, rows, runK/rsi2/'s files."""
    c10, ref = os.path.join(run, "chain10"), path(mm, "ref")
    shape4 = os.path.join(c10, SHAPE4)
    keys = {s["qkey"] for s in scope}
    stops = list(stops) + [f"a logged output names {len(x['qkeys'])} rows in scope" for x in log if len(x["qkeys"]) != 1]
    logged = {}
    for x in log:
        if x["stmt_id"]:
            logged.setdefault(x["stmt_id"], x)
    ref_ids = {json.loads(b)["stmt_id"] for b in raw_lines(os.path.join(ref, SHAPE4, "statements-b.jsonl"))}
    logged_new = set(logged) - ref_ids
    ident = identity(c10, ref, keys, logged_new, ids_used)
    stops += [f"identity: {k} differs (first at {v.get('first_diff')})" for k, v in ident.items() if not v["ok"]]
    base = base_rows(mm)
    rows4 = [json.loads(b) for b in raw_lines(os.path.join(shape4, "statements-b.jsonl"))]
    conflict = {s["qkey"]: s["multi_conflict"] for s in scope if "multi_conflict" in s}
    lines, listed, shared, bstops = block(rows4, logged, ref_ids, base, rsi10_quotes(base), conflict=conflict)
    ents, estops = entity_fn(lines, shape4)
    stops += bstops + estops
    quar = collections.defaultdict(list)
    for part in PARTS:
        for q in quarantine_lines(os.path.join(c10, "build"), part):
            if qkey(q) in keys:
                quar[qkey(q)].append(q["reason"] + (":" + q["cause"] if q.get("cause") else ""))
    rows, rstops = row_outcomes(scope, log, {x["stmt_id"] for x in lines}, listed, {r["stmt_id"] for r in rows4}, quar)
    stops += rstops
    st = b"".join(raw_lines(path(mm, "base", "statements-b.jsonl"))) + \
        b"".join((dumps(x) + "\n").encode("utf-8") for x in lines)
    en = b"".join(raw_lines(path(mm, "base", "entities.jsonl"))) + b"".join((dumps(e) + "\n").encode("utf-8") for e in ents)
    doc = dict(extra, **{
        "schema": BUILD_SCHEMA, "version": VERSION, "variant": VARIANT, "brief": BRIEF, "design": DESIGN,
        "pins": counts, "scope": {"rows": len(scope), "qkeys": [s["qkey"] for s in scope]},
        "log": [{k: x[k] for k in ("qkeys", "unique", "suffix", "stmt_id", "reason")} for x in log],
        "identity": ident, "rows": rows, "kinds": kinds(rows), "listed": listed, "content_shared": shared,
        "absent_from_shape4": sorted(set(logged) - {r["stmt_id"] for r in rows4}),
        "new_stmt_ids": [x["stmt_id"] for x in lines], "new_entity_ids": [e["id"] for e in ents],
        "quote_rows": {k: {"rsi10": v, "outcome": rows[k]["outcome"], "listed": rows[k]["listed"]}
                       for k, v in sorted(qrows.items()) if k in rows},
        "multi_conflict_rows": {k: dict(v, outcome=rows[k]["outcome"], listed=rows[k]["listed"])
                                for k, v in sorted(conflict.items()) if k in rows},
        "quarantine": quarantine_m1(ref, c10), "inputs_sha256": inputs_sha256(mm), "tools_sha256": tools_sha256(),
        "pool": pool(mm)})
    ik = TB.identity_keys()
    hits = TB.key_hits(doc, ik) + [h for i, x in enumerate(lines + ents) for h in TB.key_hits(x, ik, f"line{i}")]
    if hits:
        stops.append(f"IDENTITY_KEYS keys {hits[:5]}")
    doc["status"], doc["stops"] = ("STOPS_RECORDED" if stops else "OK"), stops
    out = os.path.join(run, "rsi2")
    write_new(os.path.join(out, "statements-b.jsonl"), st)
    write_new(os.path.join(out, "entities.jsonl"), en)
    write_new(os.path.join(out, "build.json"), jbytes(doc))
    oc = M.cnt(v["outcome"] for v in rows.values())
    held = M.cnt("+".join(v["held"]) for v in rows.values() if v["outcome"] == "HELD")
    print(f"rsi2_store build: {rel(mm, run)} status {doc['status']}; {len(rows)} rows: {oc}; new statements "
          f"{len(lines)}, entity lines {len(ents)}; by kind {doc['kinds']}; listed {M.cnt(x['match'] for x in listed)}; "
          f"held by reason {held}; QUOTE rows {[(k, v['outcome']) for k, v in doc['quote_rows'].items()]}")
    print("rsi2_store identity: " + "; ".join(f"{k} {'OK' if v['ok'] else 'DIFFERENT'} {v['lines']}"
                                               for k, v in ident.items()))
    for s in stops[:20]:
        print(f"rsi2_store STOP: {s}")
    return 3 if stops else 0


def scope_rowix(rowix, keys):
    """The scope qkeys whose ROWIX entry is not exactly one key holding only themselves."""
    seen = collections.defaultdict(list)
    for v in rowix.values():
        for q in v:
            if q in keys:
                seen[q].append(list(v))
    return sorted(q for q in keys if seen.get(q) != [[q]])


def build(k, mm=MM):
    run = run_dir(mm, k)
    if k < 1:
        raise Stop("--run needs K >= 1")
    if os.path.exists(run):
        raise Stop(f"{rel(mm, run)} exists (build writes new only)")
    scope, counts, qrows = scope_counts(mm)
    errs = pin_errors(counts, qrows) + base_verified(mm) + ([] if sha_lf(path(mm, "pool")) == POOL_SHA else ["pool U"])
    if errs:
        raise Stop("pins: " + "; ".join(errs))
    inputs0 = inputs_sha256(mm)
    R, _net = chain()
    import rsi10_store as T
    import r3e_store
    errs = [m for c, m in ((T.R6 is R, "rsi10_store.R6 is not chain_modules' rsi6_rules"),
                           (tuple(T.STRIP) == STRIP, "rsi10_store.STRIP"),
                           (tuple(T.S6.r4st.PARTS) == PARTS, "the RSI-4 build's parts"),
                           (os.path.normcase(os.path.abspath(T.S6.RSI4_BUILD)) ==
                            os.path.normcase(os.path.abspath(path(mm, "rsi4"))), "rsi6_store.RSI4_BUILD")) if not c]
    if errs:
        raise Stop("; ".join(errs))
    keys = {s["qkey"] for s in scope}
    log, stops = [], []
    os.makedirs(run)
    factory = logging_keyed10(T.keyed10, T.ROWIX, T.S6.canon, keys, log)
    with patched(T, r3e_store, path(mm, "table"), path(mm, "base"), factory):
        with R.rsi5_scope():
            d0 = R.protected_digest()
            A, _ = T.R.audit("blocked-1")
            T.admission_table(A)
            shape4 = T.build_chain(os.path.join(run, "chain10"))
            d1 = R.protected_digest()
        if os.path.normcase(os.path.abspath(shape4)) != os.path.normcase(os.path.join(run, "chain10", SHAPE4)):
            stops.append("build_chain's shape4 is not runK/chain10/build-rsi4-shape")
        bad = scope_rowix(T.ROWIX, keys)
        on_pairs = sorted(keys & {x[0] for x in T.TABLE})
        stops += [f"{len(bad)} scope rows without their own ROWIX key, first {bad[:3]}"] if bad else []
        stops += [f"{len(on_pairs)} scope rows on RSI-10's pair list, first {on_pairs[:3]}"] if on_pairs else []
        stops += [] if d0 == d1 else ["rsi6_rules.protected_digest changed during the build"]
        stops += [] if inputs_sha256(mm) == inputs0 else ["an input changed during the build"]
        loaded = A3.closed_modules_loaded()
        stops += [f"P4-closed modules loaded: {loaded}"] if loaded else []
        extra = {"checks": {"rowix_own_key": not bad, "on_rsi10_pairs": on_pairs, "protected_digest_unchanged": d0 == d1,
                            "closed_modules_loaded": loaded, "rsi10_table_pairs": len(T.TABLE)},
                 "p4_closed": P4_CLOSED}
        return finish(mm, run, scope, counts, qrows, log, T.ids_used, lambda ls, d: entity_block(T, ls, d), stops, extra)


# ---------------------------------------------------------------- compose and --check (no chain import)
def run_files(run):
    """{posix path under runK: sha256 of the raw bytes} of every file."""
    out = {}
    for d, _dirs, files in os.walk(run):
        for n in files:
            p = os.path.join(d, n)
            out[os.path.relpath(p, run).replace(os.sep, "/")] = sha(read_bytes(p))
    return dict(sorted(out.items()))


def load_build(mm, k):
    p = os.path.join(run_dir(mm, k), "rsi2", "build.json")
    if not os.path.isfile(p):
        raise Stop(f"{rel(mm, p)} absent")
    with open(p, encoding="utf-8") as f:
        d = json.load(f)
    if d.get("status") != "OK" or d.get("stops"):
        raise Stop(f"run{k}: status {d.get('status')} ({len(d.get('stops') or [])} stops)")
    return d


def counts_of(st, en):
    ents = {}
    for x in en.split(b"\n"):
        if x.strip():
            e = json.loads(x)
            ents[e["id"]] = (x, e)
    return {"statements": sum(1 for x in st.split(b"\n") if x.strip()), "entities": len(ents),
            "drug_entities": len(M.drug_ids(ents))}


def compose_docs(mm=MM):
    """store/rsi2's three files in memory: run1 and run2 OK with the same files and sha256, inputs and tools unchanged,
    the base verified; statements and entities are run1's composed files (the base's bytes first)."""
    b1, _b2 = load_build(mm, 1), load_build(mm, 2)
    f1, f2 = run_files(run_dir(mm, 1)), run_files(run_dir(mm, 2))
    if f1 != f2:
        diff = sorted((set(f1) ^ set(f2)) | {p for p in set(f1) & set(f2) if f1[p] != f2[p]})
        raise Stop(f"run1 != run2: {len(diff)} files, first {diff[:5]}")
    if inputs_sha256(mm) != b1["inputs_sha256"]:
        raise Stop("an input changed since the builds")
    if tools_sha256() != b1["tools_sha256"]:
        raise Stop("a tool changed since the builds")
    errs = base_verified(mm)
    if errs:
        raise Stop(f"base: {errs}")
    files = {n: read_bytes(os.path.join(run_dir(mm, 1), "rsi2", n)) for n in STORE_FILES[:2]}
    for n in STORE_FILES[:2]:
        base = read_bytes(path(mm, "base", n))
        if files[n][:len(base)] != base:
            raise Stop(f"run1/rsi2/{n}: the base lines are not its first bytes")
    blk = [json.loads(x) for x in files["statements-b.jsonl"][len(read_bytes(path(mm, "base", STORE_FILES[0]))):]
           .split(b"\n") if x]
    if [r["stmt_id"] for r in blk] != b1["new_stmt_ids"] or \
            any((r.get("rsi2") or {}).get("label") != LABEL or (r.get("rsi2") or {}).get("row") not in b1["rows"]
                for r in blk):
        raise Stop("run1's block is not build.json's new_stmt_ids, each with rsi2.label and rsi2.row")
    rows = b1["rows"]
    held = M.cnt("+".join(v["held"]) for v in rows.values() if v["outcome"] == "HELD")
    man = {"schema": SCHEMA, "version": VERSION, "base": "store/a3/rsi10", "brief": BRIEF, "design": DESIGN,
           "variant": VARIANT, "label": LABEL, "inert": INERT, "p4_closed": b1["p4_closed"], "pool": b1["pool"],
           "counts": {"rsi2": counts_of(files["statements-b.jsonl"], files["entities.jsonl"]),
                      "baseline": counts_of(read_bytes(path(mm, "base", STORE_FILES[0])),
                                            read_bytes(path(mm, "base", STORE_FILES[1]))),
                      "new_statements": len(b1["new_stmt_ids"]), "new_entity_lines": len(b1["new_entity_ids"]),
                      "rows_in_scope": len(rows), "rows_by_outcome": M.cnt(v["outcome"] for v in rows.values()),
                      "rows_admitted": sum(1 for v in rows.values() if v["outcome"] == "ADMITTED"),
                      "rows_held": {"n": sum(held.values()), "by_reason": held}, "kinds": b1["kinds"],
                      "listed": M.cnt(x["match"] for x in b1["listed"])},
           "identity": b1["identity"], "inputs_sha256": b1["inputs_sha256"], "tools_sha256": b1["tools_sha256"],
           "p4": {"rule": "run1 == run2 for every file (sha256 of the raw bytes)", "files": len(f1), "sha256": f1},
           "files": [{"file": n, "lines": sum(1 for x in files[n].split(b"\n") if x.strip()), "bytes": len(files[n]),
                      "sha256": sha(files[n])} for n in sorted(files)],
           "quarantine": b1["quarantine"], "rows": rows, "quote_rows": b1["quote_rows"],
           "multi_conflict_rows": b1["multi_conflict_rows"], "listed": b1["listed"],
           "content_shared": b1["content_shared"], "absent_from_shape4": b1["absent_from_shape4"],
           "checks": b1["checks"], "pins": b1["pins"], "ruling": RULING, "choices": CHOICES}
    hits = TB.key_hits(man, TB.identity_keys())
    if hits:
        raise Stop(f"IDENTITY_KEYS keys in the manifest {hits[:5]}")
    files["manifest.json"] = jbytes(man)
    return files


def compose(mm=MM):
    out = path(mm, "store")
    if os.path.exists(out):
        raise Stop(f"{rel(mm, out)} exists (compose writes new only)")
    files = compose_docs(mm)
    os.makedirs(out)
    for n in STORE_FILES:
        write_new(os.path.join(out, n), files[n])
    m = json.loads(files["manifest.json"])
    print(f"rsi2_store compose: {rel(mm, out)} " + "; ".join(f"{e['file']} {e['lines']} lines sha256 {e['sha256']}"
                                                            for e in m["files"]))
    print(f"rsi2_store compose: counts {m['counts']['rsi2']} (baseline {m['counts']['baseline']}); p4 {m['p4']['files']} "
          f"files run1 == run2; manifest sha256 {sha(files['manifest.json'])}")
    return 0


def check(k, mm=MM):
    if k < 3:
        raise Stop("--check needs --run K with K >= 3 (run1 and run2 are compose's)")
    store = path(mm, "store")
    if not all(os.path.isfile(os.path.join(store, n)) for n in STORE_FILES):
        print(f"rsi2_store --check: MISSING {rel(mm, store)}")
        return 1
    if build(k, mm) != 0:
        print(f"rsi2_store --check: DIFFERENT (run{k} recorded stops)")
        return 1
    fk, f1 = run_files(run_dir(mm, k)), run_files(run_dir(mm, 1))
    docs = compose_docs(mm)
    same = {n: read_bytes(os.path.join(store, n)).replace(b"\r\n", b"\n") == docs[n] for n in STORE_FILES}
    print(f"rsi2_store --check: run{k} vs run1 {'identical' if fk == f1 else 'DIFFERENT'} ({len(fk)} files); compose vs "
          f"store/rsi2 " + "; ".join(f"{n} {'identical' if v else 'DIFFERENT'}" for n, v in same.items()))
    return 0 if fk == f1 and all(same.values()) else 1


# ---------------------------------------------------------------- metrics (brief P6, rsi-v1 dev_metrics)
def m2_share():
    """M2's chain stage (as a3_adopt.chain(), a3_adopt.py:372-388): chain() (this file's patch_chain), then rsi1_store,
    whose m2()[0] grades (subject, object, sign) against store/v3's R1 records."""
    chain()
    import rsi1_store
    loaded = A3.closed_modules_loaded()
    if loaded:
        raise Stop(f"P4-closed modules loaded: {loaded}")
    return rsi1_store.m2()[0]


def points(a, b):
    return None if a is None or b is None else round(100 * (a - b), 2)


def metrics_doc(mm, share):
    store = path(mm, "store")
    man = json.loads(read_bytes(os.path.join(store, "manifest.json")))
    for e in man["files"]:
        b = read_bytes(os.path.join(store, e["file"]))
        if sha(b) != e["sha256"] or len(b) != e["bytes"]:
            raise Stop(f"store/rsi2/{e['file']} is not its manifest's")
    errs = base_verified(mm)
    if errs:
        raise Stop(f"base: {errs}")
    bst, _ = M.read_rows(path(mm, "base", "statements-b.jsonl"), "stmt_id")
    bent, _ = M.read_rows(path(mm, "base", "entities.jsonl"), "id")
    nst, _ = M.read_rows(os.path.join(store, "statements-b.jsonl"), "stmt_id")
    nent, _ = M.read_rows(os.path.join(store, "entities.jsonl"), "id")
    gained, lost, changed, _by_field = M.compare_rows(bst, nst)
    blk = sorted(i for i, (_raw, r) in nst.items() if (r.get("rsi2") or {}).get("label") == LABEL)
    new_s, base_s = share([nst[i][1] for i in blk]), share([r for _raw, r in bst.values()])
    c = man["counts"]
    ins = {f"store/rsi2/{n}": sha_lf(os.path.join(store, n)) for n in STORE_FILES}
    ins.update({f"store/a3/rsi10/{n}": sha_lf(path(mm, "base", n)) for n in STORE_FILES})
    return {"schema": METRICS_SCHEMA, "version": VERSION, "brief": BRIEF, "base": "store/a3/rsi10", "store": "store/rsi2",
            "rule": "registry/rsi-v1.json dev_metrics against store/a3/rsi10 (brief P6)", "inputs_sha256": ins,
            "M1": {"statements": tri(len(bst), len(nst)), "entities": tri(len(bent), len(nent)),
                   "drug_entities": tri(len(M.drug_ids(bent)), len(M.drug_ids(nent))), "quarantine": man["quarantine"]},
            "M2": {"rule": "tools/rsi1_store.py m2(): (subject, object, sign) against store/v3 R1 records; reported, "
                           "not a gate", "new": new_s, "baseline": base_s,
                   "points": {"exact_share": points(new_s["exact_share"], base_s["exact_share"]),
                              "exact_or_family_share": points(new_s["exact_or_family_share"],
                                                              base_s["exact_or_family_share"])}},
            "M3": {"lost": len(lost), "changed": len(changed), "gained": len(gained),
                   "gained_is_block": sorted(gained) == blk, "lost_ids": sorted(lost), "changed_ids": sorted(changed)},
            "M4": {"usd": 0, "requests": 0, "model_calls": 0, "points": "the orchestrator's, from the loop ledger"},
            "rows": {"in_scope": c["rows_in_scope"], "by_outcome": c["rows_by_outcome"], "held": c["rows_held"],
                     "kinds": c["kinds"], "listed": c["listed"]},
            "quote_rows": man["quote_rows"]}


def report(d):
    m1, m2, m3, r = d["M1"], d["M2"], d["M3"], d["rows"]
    L = ["# RSI-2 (D-155): store/rsi2 against store/a3/rsi10", "",
         "<!-- generated by tools/rsi2_store.py metrics from metrics.json; "
         "check: py -B discovery/mechmap/tools/rsi2_store.py metrics --check -->", "",
         "| M1 | store/a3/rsi10 | store/rsi2 | delta |", "|---|---|---|---|"]
    for k in ("statements", "entities", "drug_entities"):
        L.append("| {} | {} | {} | {:+d} |".format(k, *m1[k]))
    for part, q in sorted(m1["quarantine"]["parts"].items()):
        L.append("| quarantined {} total | {} | {} | {:+d} |".format(part, *q["total"]))
        L += ["| quarantined {} {} | {} | {} | {:+d} |".format(part, k, *v) for k, v in q["by_reason"].items() if v[2]]
    L += ["", "| M2 | statements | EXACT | FAMILY_LEVEL | NONE | exact share | exact or family share |",
          "|---|---|---|---|---|---|---|"]
    for k in ("new", "baseline"):
        s, g = m2[k], m2[k]["by_grade"]
        L.append(f"| {k} | {s['statements']} | {g.get('EXACT', 0)} | {g.get('FAMILY_LEVEL', 0)} | {g.get('NONE', 0)} | "
                 f"{s['exact_share']} | {s['exact_or_family_share']} |")
    L += ["", f"M2 points (new - baseline): exact {m2['points']['exact_share']}, exact or family "
              f"{m2['points']['exact_or_family_share']}.",
          f"M3: lost {m3['lost']}, changed {m3['changed']}, gained {m3['gained']} (the block's ids: "
          f"{m3['gained_is_block']}).",
          f"Rows in scope {r['in_scope']}: {r['by_outcome']}; held by reason {r['held']['by_reason']}; listed "
          f"{r['listed']}.",
          f"M4: ${d['M4']['usd']}, {d['M4']['requests']} requests, {d['M4']['model_calls']} model calls; loop points "
          f"{d['M4']['points']}.", "", "<!-- end of the generated block -->", ""]
    return ("\n".join(L + list(PROSE)) + "\n").encode("utf-8")


def metrics(mm=MM, check=False, share=None):
    out = path(mm, "runs")
    paths = {n: os.path.join(out, n) for n in ("metrics.json", "REPORT.md")}
    if not check:
        have = [rel(mm, p) for p in paths.values() if os.path.exists(p)]
        if have:
            raise Stop(f"{have} exist (metrics writes new only)")
    d = metrics_doc(mm, share or m2_share())
    hits = TB.key_hits(d, TB.identity_keys())
    if hits:
        raise Stop(f"IDENTITY_KEYS keys in metrics.json {hits[:5]}")
    docs = {"metrics.json": jbytes(d), "REPORT.md": report(d)}
    if check:
        st = {n: ("MISSING" if not os.path.isfile(p) else "OK" if read_bytes(p).replace(b"\r\n", b"\n") == docs[n]
                  else "DIFFERENT") for n, p in paths.items()}
        print("rsi2_store metrics --check: " + "; ".join(f"{s} {rel(mm, paths[n])} sha256 (LF) {sha(docs[n])}"
                                                        for n, s in st.items()))
        return 0 if all(s == "OK" for s in st.values()) else 1
    for n, p in paths.items():
        write_new(p, docs[n])
    print("rsi2_store metrics: " + "; ".join(f"{rel(mm, p)} sha256 {sha(docs[n])}" for n, p in paths.items()))
    print(f"rsi2_store metrics: M1 {[d['M1'][k] for k in ('statements', 'entities', 'drug_entities')]}; M3 lost "
          f"{d['M3']['lost']} changed {d['M3']['changed']} gained {d['M3']['gained']}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="rsi2_store.py", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", nargs="?", choices=("build", "compose", "metrics"))
    ap.add_argument("--run", type=int, metavar="K")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    form = {("build", False, True): lambda: build(a.run), ("compose", False, False): compose,
            (None, True, True): lambda: check(a.run), ("metrics", False, False): metrics,
            ("metrics", True, False): lambda: metrics(check=True)}.get((a.command, a.check, a.run is not None))
    if form is None:
        ap.error("give one of: build --run K | compose | --check --run K (K >= 3) | metrics [--check]")
    A3.install_guards(VARIANT)
    try:
        return form()
    except Stop as e:
        print(f"rsi2_store: STOP {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
