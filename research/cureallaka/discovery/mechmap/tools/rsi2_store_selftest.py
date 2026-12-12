"""rsi2_store_selftest.py — nine checks (runs/RSI-2/s3.md §6, D-186) on tools/rsi2_store.py ($0, offline, no chain build).

Brief discovery/mechmap/HANDOFF-2026-10-24.md T4; D-164 (the QUOTE rule) and D-166 (this file installs its own hook and
calls its own patch_chain before it imports rsi2_store; it never calls rsi2_store's chain(), m2_share(), build() or
check(), so patch_chain runs once in this process).

  py -B discovery/mechmap/tools/rsi2_store_selftest.py

1. The pinned counts of s3.md §5 on the repo's inputs (json only): scope_counts + pin_errors == [], base_verified == [],
   pool U's sha256, every input present.
2. Check 3's detector (a3_adopt_selftest.py's own functions, taken by ast) and an own AST detector accept rsi2_store.py
   and this file (hook first, patch_chain called); the four copies and STRIP equal their originals by AST; patch_chain
   is called once in each file and chain_modules only by chain(); this file calls no build, check, chain or m2_share.
3. logging_keyed10 on fake classes (outputs unchanged, only scope hits logged); patched restores r3e_store.CLEARED_V5,
   rsi10_store.keyed10 and STORE_RSI9 on the real modules, also on an error; build's preflight attributes (run last).
4. finish for run1 and run2 on a synthetic mm, then compose: the base bytes first, the block only the new logged lines,
   STRIP keys gone, rsi2.label and rsi2.row set, each row's outcome, the manifest's keys (s3.md §6).
5. identity refuses one synthetic extra change in each of its four files, and passes the unchanged build.
6. D-164: block lists (QUOTE), does not add, a line sharing (pmid, quote_sha256) with an RSI10_CANDIDATE base line, and
   adds one sharing an rsi9 base line's sentence; on the repo's base the QUOTE test sees the 47 rsi10 lines only.
7. compose refuses an existing store/rsi2, run1 != run2, a changed input and a STOPS_RECORDED build, writing nothing.
8. No IDENTITY_KEYS key (D-059; the list read by ast) in build.json, the manifest or metrics.json; a planted one is
   caught; report, metrics and metrics --check on the synthetic store.
9. D-186: on a synthetic table and quarantine, block lists MULTI_CONFLICT (every line, not added) the rows whose phrase
   enters both OPPOSED_CONSTRUCT_PAIRS constructs in one direction and adds the (SAME, OPPOSITE) row; the repo table's
   new multi phrases entering both: 14, 13 in opposite directions, 1 in one (disk; D-186 counted 13 and 12).

Writes only in a temp folder outside the repo (removed at the end). Exit 0 when all nine pass, else 1.
"""
import ast
import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import a3_pool as P  # noqa: E402  (installs nothing on import)

P.install_hook("a3-1")  # brief §0 rule 9: a3's P1 hook before any chain import (a3_adopt_selftest.py check 3)
P.install_no_network()
import rsi6_rules as R  # noqa: E402
import r3_store as rs  # noqa: E402
import r3_resolve as rr  # noqa: E402
import net  # noqa: E402

P.patch_chain("a3-1", R, rs, rr, net)  # D-166: this process's one patch_chain, before rsi2_store is imported
import rsi2_store as S  # noqa: E402
import rsi2_table as TB  # noqa: E402

BASE4 = frozenset(("a3_pool", "rsi5_guard", "rsi1_guard", "mmlib"))  # a3_adopt_selftest.py BASE
COPIES = (("raw_lines", "rsi10_store.py"), ("dumps", "rsi10_store.py"), ("qkey", "rsi6_store.py"),
          ("chain_modules", "a3_store.py"))
TOOL_NAMES = {"build": ["a3_pool.py", "a3_store.py", "rsi2_store.py"],
              "chain": ["rsi10_rules.py", "rsi10_store.py", "rsi6_rules.py", "rsi6_store.py"]}
NOT_CALLED = ("build", "check", "chain", "chain_modules", "m2_share", "main")


def rd(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def put(root, rel, data):
    p = os.path.join(root, *rel.split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(data if isinstance(data, bytes) else S.jbytes(data))
    return p


def jl(rows):
    return b"".join((S.dumps(r) + "\n").encode("utf-8") for r in rows)


def quiet(fn, *a, **kw):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        return fn(*a, **kw), buf.getvalue()


def refused(fn, *a, **kw):
    """The Stop's text, or None when fn returned."""
    try:
        quiet(fn, *a, **kw)
    except S.Stop as e:
        return str(e)
    return None


# ---------------------------------------------------------------- the synthetic mm (checks 4-8)
def stmt(sid, pmid, sentence, s, o, **kw):
    r = {"stmt_id": sid, "evidence": {"pmid": pmid, "quote_sha256": S.sha(sentence.encode("utf-8"))},
         "derivation": {"content_id": "C" + sid[1:]}, "s": s, "o": o, "panel": {"state": "NOT_JUDGED"}}
    r.update(kw)
    return r


def qrow(run, pmid, index, reason, cause=None):
    q = {"run": run, "pmid": pmid, "index": index, "reason": reason, "statement": {}}
    if cause:
        q.update(cause=cause, phrase="synthetic phrase")
    return q


QA, QE, QF, QC = "P3A:400:0", "P3A:500:2", "P3C:100:3", "P3E:200:1"
B1 = stmt("S-b1", "100", "nine", "e:1", "e:2")  # an rsi9 base line
B2 = stmt("S-b2", "200", "ten", "e:1", "e:2", rsi10={"label": "RSI10_CANDIDATE"})  # an rsi10 base line
E1, E2, E3 = {"id": "e:1", "kind": "DRUG"}, {"id": "e:2", "kind": "GENE"}, {"id": "e:3", "kind": "GENE"}
R0 = stmt("S-r0", "300", "r0", "e:1", "e:2", rsi4={"k": 0})
R1 = stmt("S-r1", "310", "r1", "e:2", "e:1", rsi6={"fixes": []})
N1 = stmt("S-n1", "400", "n1", "e:1", "e:3", rsi4={"k": 1}, rsi1={"g": 1},
          rsi6={"fixes": [{"rule": "F1", "field": "object"}]})
N2 = stmt("S-n2", "400", "n1", "e:2", "e:1", rsi3={"k": 2})
N3 = stmt("S-n3", "200", "ten", "e:1", "e:2")  # B2's sentence: listed QUOTE (D-164)
N4 = stmt("S-n4", "100", "nine", "e:2", "e:1")  # B1's (rsi9) sentence: added
SHAPE_REF, SHAPE_NEW = [R0, R1], [R0, N1, R1, N2, N3, N4]
SCOPE = [{"qkey": QA, "part": "r3e", "run": "P3A", "pmid": "400", "copies": 2, "quote_sha256": None},
         {"qkey": QE, "part": "r3e", "run": "P3A", "pmid": "500", "copies": 1, "quote_sha256": None},
         {"qkey": QF, "part": "r3e", "run": "P3C", "pmid": "100", "copies": 1, "quote_sha256": None},
         {"qkey": QC, "part": "r3f", "run": "P3E", "pmid": "200", "copies": 1, "quote_sha256": None}]
LOG = [{"qkeys": [QA], "unique": True, "suffix": "a", "stmt_id": "S-n1", "reason": None,
        "rsi6": {"fixes": [{"rule": "F1", "field": "object"}]}},
       {"qkeys": [QA], "unique": True, "suffix": "b", "stmt_id": "S-n2", "reason": None, "rsi6": None},
       {"qkeys": [QC], "unique": True, "suffix": None, "stmt_id": "S-n3", "reason": None, "rsi6": None},
       {"qkeys": [QF], "unique": True, "suffix": None, "stmt_id": "S-n4", "reason": None, "rsi6": None},
       {"qkeys": [QF], "unique": True, "suffix": None, "stmt_id": "S-r1", "reason": None, "rsi6": None},
       {"qkeys": [QE], "unique": True, "suffix": None, "stmt_id": None, "reason": "UNRESOLVED", "rsi6": None}]
NOPH = ("UNMAPPED_READOUT", "NO_PHRASE")
QREF = {"r3e": [qrow("P3A", "400", 0, *NOPH), qrow("P3A", "500", 2, *NOPH), qrow("P3C", "100", 3, *NOPH),
                qrow("P3A", "600", 0, "LOOKUP_CAP")],
        "r3f": [qrow("P3E", "200", 1, *NOPH), qrow("P5N", "700", 0, "PLACE")]}
QNEW = {"r3e": [qrow("P3A", "500", 2, "UNRESOLVED"), qrow("P3A", "600", 0, "LOOKUP_CAP")],
        "r3f": [qrow("P5N", "700", 0, "PLACE")]}
NEW_IDS = {"S-n1", "S-n2", "S-n3", "S-n4"}


def ids_used(r):
    return {r["s"], r["o"]}


def entity_fn(lines, shape4):
    """rsi10_store.entity_lines' stand-in: the shape4 line of each id a block line uses that the base lacks."""
    have, out = {E1["id"], E2["id"]}, []
    built = {i: e for i, (_b, e) in S.entity_rows(os.path.join(shape4, "entities.jsonl")).items()}
    for x in lines:
        for i in sorted(ids_used(x) - have):
            have.add(i)
            out.append(built[i])
    return out, []


def qcounts(quar):
    return {"parts": {part: {"quarantined": S.M.cnt(q["reason"] for q in qs), "quarantined_total": len(qs),
                             "unmapped_readouts_by_cause": S.M.cnt(q["cause"] for q in qs if q.get("cause"))}
                      for part, qs in quar.items()}}


def write_c10(c10, quar, shape, ents):
    for part in S.PARTS:
        put(c10, f"build/{part}/work/quarantine.jsonl", jl(quar[part]))
    put(c10, f"{S.SHAPE4}/statements-b.jsonl", jl(shape))
    put(c10, f"{S.SHAPE4}/entities.jsonl", jl(ents))
    put(c10, f"{S.SHAPE4}/quarantine-counts.json", qcounts(quar))


def run_finish(mm, k, stop=None):
    return quiet(S.finish, mm, S.run_dir(mm, k), [dict(s) for s in SCOPE], {"rows": len(SCOPE)},
                 {QC: [2, B2["stmt_id"]]}, [dict(x) for x in LOG], ids_used, entity_fn, [stop] if stop else [],
                 {"checks": {"synthetic": True}, "p4_closed": "synthetic: no chain ran"})


def make_mm(root, stop=None):
    """A synthetic mechmap root: store/a3 (manifest, rsi10), pool U, the table, a3-1 run1 chain10, the RSI-4 build's
    quarantines, and run1 and run2 finished from the same chain10 files."""
    mm = os.path.join(root, "mm")
    base = {"statements-b.jsonl": jl([B1, B2]), "entities.jsonl": jl([E1, E2]),
            "manifest.json": S.jbytes({"label": "RSI10_CANDIDATE", "schema": "synthetic"})}
    for n, b in base.items():
        put(mm, f"store/a3/rsi10/{n}", b)
    pool_b = S.jbytes({"drugs": ["synthetic"]})
    put(mm, "registry/drug-universe-v1.json", pool_b)
    put(mm, "store/a3/manifest.json", {
        "pool": {"drugs": 1, "file": "registry/drug-universe-v1.json", "sha256": S.sha(pool_b)},
        "stages": {"rsi10": [{"file": n, "bytes": len(b), "lines": sum(1 for x in b.split(b"\n") if x),
                              "sha256": S.sha(b)} for n, b in base.items()]}})
    put(mm, "runs/RSI-2/readouts-rsi2-cleared.json", {"multi": [], "table": []})
    write_c10(S.path(mm, "ref"), QREF, SHAPE_REF, [E1, E2])
    for part in S.PARTS:
        put(S.path(mm, "rsi4"), f"{part}/work/quarantine.jsonl", jl(QREF[part]))
    runs = []
    for k in (1, 2):
        write_c10(os.path.join(S.run_dir(mm, k), "chain10"), QNEW, SHAPE_NEW, [E1, E2, E3])
        runs.append(run_finish(mm, k, stop))
    return mm, runs


def block_line(r, row, suffix, fixes):
    line = {k: v for k, v in r.items() if k not in S.STRIP}
    line["rsi2"] = {"label": S.LABEL, "version": S.VERSION, "row": row, "suffix": suffix, "rsi6_fixes": fixes}
    return line


def diffs(got, want):
    return [f"{k} {got.get(k)!r} (want {v!r})" for k, v in want.items() if got.get(k) != v]


# ---------------------------------------------------------------- AST helpers (check 2, check 8)
def fn_dump(path, name):
    """ast.dump of a module-level function without its docstring, or None."""
    for n in ast.parse(rd(path)).body:
        if isinstance(n, ast.FunctionDef) and n.name == name:
            b = n.body
            if b and isinstance(b[0], ast.Expr) and isinstance(b[0].value, ast.Constant) and \
                    isinstance(b[0].value.value, str):
                n.body = b[1:]
            return ast.dump(n)
    return None


def const(path, name):
    for n in ast.parse(rd(path)).body:
        if isinstance(n, ast.Assign) and any(getattr(t, "id", None) == name for t in n.targets):
            return ast.literal_eval(n.value)
    return None


def adopt_detect():
    """a3_adopt_selftest.py's check-3 detector, its four functions and BASE taken by ast (the module is not imported)."""
    want = {"import_roots", "a3_pool_names", "calls", "detect"}
    keep = [n for n in ast.parse(rd(os.path.join(HERE, "a3_adopt_selftest.py"))).body
            if (isinstance(n, ast.FunctionDef) and n.name in want) or
            (isinstance(n, ast.Assign) and any(getattr(t, "id", None) == "BASE" for t in n.targets))]
    if len(keep) != 5:
        return None
    ns = {"ast": ast}
    exec(compile(ast.Module(body=keep, type_ignores=[]), "a3_adopt_selftest.py (check 3)", "exec"), ns)
    return ns["detect"]


def tool_mods():
    """Module names under tools, top level only (.py stems and folder names; no subfolder is listed)."""
    return {n[:-3] if n.endswith(".py") else n for n in os.listdir(HERE)
            if (n.endswith(".py") or os.path.isdir(os.path.join(HERE, n))) and not n.startswith(("__", "."))}


def call_name(n):
    f = n.func
    return f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", None)


def own_detect(src, mods):
    """[] or why: a module-level install_hook("a3-1") before the first import of a tools module outside BASE4, and
    exactly one patch_chain call."""
    tree = ast.parse(src)
    hooks = [n.lineno for n in tree.body if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call)
             and call_name(n.value) == "install_hook" and len(n.value.args) == 1
             and isinstance(n.value.args[0], ast.Constant) and n.value.args[0].value == "a3-1"]
    imps = []
    for n in ast.walk(tree):
        roots = [a.name.split(".")[0] for a in n.names] if isinstance(n, ast.Import) else \
            [n.module.split(".")[0]] if isinstance(n, ast.ImportFrom) and n.module and not n.level else []
        imps += [n.lineno for r in roots if r in mods and r not in BASE4]
    pcs = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and call_name(n) == "patch_chain"]
    errs = [] if hooks else ["no module-level install_hook(\"a3-1\")"]
    errs += [] if imps else ["no tools import"]
    errs += [f"first tools import at line {min(imps)} before the hook"] if hooks and imps and min(imps) <= hooks[0] else []
    errs += [] if len(pcs) == 1 else [f"{len(pcs)} patch_chain calls"]
    return errs


def dict_keys(path):
    return {k.value.lower() for n in ast.walk(ast.parse(rd(path))) if isinstance(n, ast.Dict)
            for k in n.keys if isinstance(k, ast.Constant) and isinstance(k.value, str)}


# ---------------------------------------------------------------- the checks
def check1(ctx):
    scope, c, qrows = S.scope_counts(S.MM)
    errs = S.pin_errors(c, qrows) + [f"base {e}" for e in S.base_verified(S.MM)]
    errs += [] if sorted(S.MULTI_CONFLICT_ROWS) == ["P3E:39257740:1", "P3E:40695735:1"] else ["MULTI_CONFLICT_ROWS (D-189)"]
    p = S.pool(S.MM)
    errs += [] if p["sha256"] == S.POOL_SHA == S.sha_lf(S.path(S.MM, "pool")) else ["pool U sha256"]
    errs += [f"input absent {r}" for r in S.INPUTS if not os.path.isfile(os.path.join(S.MM, *r.split("/")))]
    errs += [] if len({s["qkey"] for s in scope}) == len(scope) else ["a qkey twice in scope"]
    return errs, (f"pinned counts (s3.md §5): rows {c['rows']} {c['by_part']} {c['by_run']}; single/multi rows "
                  f"{c['single_rows']}/{c['multi_rows']}, max statements {c['max_statements']}; table rows "
                  f"{c['table_rows']}, multi {c['multi_entries']} ({c['multi_copies']} copies), pairs {c['pairs']}; base "
                  f"{c['base']}; rsi10 lines {c['rsi10_lines']}; rsi9-sentence rows {c['rsi9_quote_rows']}; QUOTE rows "
                  f"{sorted(qrows)}; base verified; pool U {p['sha256'][:12]}…; {len(S.INPUTS)} inputs present")


def check2(ctx):
    errs, detect, mods = [], adopt_detect(), tool_mods()
    files = {"rsi2_store.py": os.path.join(HERE, "rsi2_store.py"), "rsi2_store_selftest.py": os.path.abspath(__file__)}
    if detect is None:
        errs.append("a3_adopt_selftest.py's detector not found by ast")
    for n, p in files.items():
        src = rd(p)
        if detect is not None:
            why, has = detect(src, mods)
            errs += [f"check 3 on {n}: {why or 'no chain import'}"] if why or not has else []
        errs += [f"own detector on {n}: {e}" for e in own_detect(src, mods)]
    for name, orig in COPIES:
        a, b = fn_dump(files["rsi2_store.py"], name), fn_dump(os.path.join(HERE, orig), name)
        errs += [] if a is not None and a == b else [f"{name} is not {orig}'s by AST"]
    errs += [] if const(files["rsi2_store.py"], "STRIP") == const(os.path.join(HERE, "rsi10_store.py"), "STRIP") \
        == S.STRIP else ["STRIP is not rsi10_store.py's"]
    tree = ast.parse(rd(files["rsi2_store.py"]))
    cm = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and call_name(n) == "chain_modules"]
    fch = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "chain"]
    in_chain = [n for f in fch for n in ast.walk(f) if isinstance(n, ast.Call) and call_name(n) == "chain_modules"]
    errs += [] if len(cm) == 1 and cm == in_chain else [f"chain_modules called {len(cm)} times, {len(in_chain)} in chain()"]
    mine = [call_name(n) for n in ast.walk(ast.parse(rd(files["rsi2_store_selftest.py"])))
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name)
            and n.func.value.id == "S" and n.func.attr in NOT_CALLED]
    errs += [f"this file calls S.{m}" for m in mine]
    return errs, ("check 3's detector (a3_adopt_selftest.py's functions, by ast) and an own detector accept "
                  "rsi2_store.py and this file (hook first, one patch_chain call each); raw_lines, dumps, qkey, "
                  "chain_modules and STRIP equal their originals by AST; chain_modules called once, in chain(); "
                  f"this file calls none of S.{'/'.join(NOT_CALLED)}")


def check4(ctx):
    mm, runs = make_mm(os.path.join(ctx["tmp"], "a"))
    ctx["mm"] = mm
    errs = [f"run{k} exit {c}: {o.strip()[-300:]}" for k, (c, o) in enumerate(runs, 1) if c != 0]
    b = json.loads(rd(os.path.join(S.run_dir(mm, 1), "rsi2", "build.json")))
    got = {"status": b["status"], "stops": b["stops"], "new_stmt_ids": b["new_stmt_ids"],
           "new_entity_ids": b["new_entity_ids"], "listed": [(x["stmt_id"], x["match"]) for x in b["listed"]],
           "outcomes": {k: v["outcome"] for k, v in b["rows"].items()}, "held": b["rows"][QE]["held"],
           "identity": {k: v["ok"] for k, v in b["identity"].items()}, "content_shared": b["content_shared"],
           "quote_rows": b["quote_rows"], "kinds": b["kinds"], "version": b["version"],
           "multi_conflict_rows": b["multi_conflict_rows"]}
    errs += diffs(got, {
        "status": "OK", "stops": [], "version": "rsi2-store/v1.1", "multi_conflict_rows": {}, "new_stmt_ids": ["S-n1", "S-n2", "S-n4"], "new_entity_ids": ["e:3"],
        "listed": [("S-r1", "CHAIN10"), ("S-n3", "QUOTE")],
        "outcomes": {QA: "ADMITTED", QE: "HELD", QF: "ADMITTED", QC: "LISTED"}, "held": {"UNRESOLVED": 1},
        "identity": {"quarantine_r3e": True, "quarantine_r3f": True, "statements": True, "entities": True},
        "content_shared": [], "quote_rows": {QC: {"rsi10": [2, "S-b2"], "outcome": "LISTED", "listed": {"S-n3": "QUOTE"}}},
        "kinds": {"single": {"rows": 3, "admitted_rows": 1, "statements": 1},
                  "multi": {"rows": 1, "admitted_rows": 1, "statements": 2}}})
    f1 = S.run_files(S.run_dir(mm, 1))
    errs += [] if f1 == S.run_files(S.run_dir(mm, 2)) else ["run1 != run2 on the synthetic builds"]
    code, _out = quiet(S.compose, mm)
    store = S.path(mm, "store")
    st, en = S.read_bytes(os.path.join(store, "statements-b.jsonl")), S.read_bytes(os.path.join(store, "entities.jsonl"))
    base_st = jl([B1, B2])
    errs += [] if code == 0 and st.startswith(base_st) else [f"compose {code}; base bytes first {st.startswith(base_st)}"]
    blk = [json.loads(x) for x in st[len(base_st):].split(b"\n") if x]
    want = [block_line(N1, QA, "a", [{"field": "object"}]), block_line(N2, QA, "b", []), block_line(N4, QF, None, [])]
    errs += [] if blk == want else [f"block {[x.get('stmt_id') for x in blk]} is not the logged new lines' (stripped)"]
    errs += [f"{x['stmt_id']} keeps {k}" for x in blk for k in S.STRIP if k in x]
    errs += [f"{x['stmt_id']} rsi2 {x.get('rsi2')}" for x in blk if (x.get("rsi2") or {}).get("label") != S.LABEL
             or (x.get("rsi2") or {}).get("row") not in b["rows"]]
    errs += [] if en == jl([E1, E2]) + jl([E3]) else ["entities are not the base bytes + e:3"]
    man = json.loads(rd(os.path.join(store, "manifest.json")))
    need = ("schema", "base", "brief", "counts", "identity", "inert", "inputs_sha256", "label", "p4", "p4_closed", "pool",
            "files", "tools_sha256", "variant")
    need_c = ("rsi2", "baseline", "new_statements", "new_entity_lines", "rows_admitted", "rows_held", "listed")
    errs += [f"manifest lacks {k}" for k in need if k not in man]
    errs += [f"manifest counts lacks {k}" for k in need_c if k not in man.get("counts", {})]
    c = man.get("counts", {})
    errs += diffs({"schema": man.get("schema"), "base": man.get("base"), "label": man.get("label"),
                   "variant": man.get("variant"), "rsi2": c.get("rsi2"), "baseline": c.get("baseline"),
                   "rows_admitted": c.get("rows_admitted"), "rows_held": c.get("rows_held"), "listed": c.get("listed"),
                   "tools": {k: sorted(v) for k, v in man.get("tools_sha256", {}).items()},
                   "pool": sorted(man.get("pool", {})), "p4": (man.get("p4") or {}).get("sha256"),
                   "files": man.get("files")},
                  {"schema": S.SCHEMA, "base": "store/a3/rsi10", "label": "RSI2_CANDIDATE", "variant": "a3-1",
                   "rsi2": {"statements": 5, "entities": 3, "drug_entities": 1},
                   "baseline": {"statements": 2, "entities": 2, "drug_entities": 1}, "rows_admitted": 2,
                   "rows_held": {"n": 1, "by_reason": {"UNRESOLVED": 1}}, "listed": {"CHAIN10": 1, "QUOTE": 1},
                   "tools": TOOL_NAMES, "pool": ["drugs", "file", "sha256"], "p4": f1,
                   "files": [{"file": n, "lines": len(S.raw_lines(os.path.join(store, n))),
                              "bytes": len(S.read_bytes(os.path.join(store, n))),
                              "sha256": S.sha(S.read_bytes(os.path.join(store, n)))}
                             for n in sorted(S.STORE_FILES[:2])]})
    return errs, (f"synthetic finish run1 and run2 (exit 0, {len(f1)} files, run1 == run2) and compose: base bytes first, "
                  f"block = the 3 new logged lines (S-n3 listed QUOTE, S-r1 listed CHAIN10, unlogged lines absent), STRIP "
                  f"keys gone, rsi2.label/row set; rows ADMITTED 2, LISTED 1, HELD 1; manifest keys of s3.md §6")


def check5(ctx):
    mm = ctx["mm"]
    c10, ref, keys = os.path.join(S.run_dir(mm, 1), "chain10"), S.path(mm, "ref"), {s["qkey"] for s in SCOPE}

    def bad(root):
        return [k for k, v in S.identity(root, ref, keys, NEW_IDS, ids_used).items() if not v["ok"]]
    errs = [] if bad(c10) == [] else [f"the unchanged build: {bad(c10)}"]
    variants = [("quarantine_r3e", "build/r3e/work/quarantine.jsonl",
                 jl(QNEW["r3e"] + [qrow("P3A", "800", 0, "PLACE")])),
                ("quarantine_r3f", "build/r3f/work/quarantine.jsonl", jl([dict(QNEW["r3f"][0], reason="LOOKUP_CAP")])),
                ("statements", f"{S.SHAPE4}/statements-b.jsonl", jl([dict(R0, extra=1)] + SHAPE_NEW[1:])),
                ("entities", f"{S.SHAPE4}/entities.jsonl", jl([E1, dict(E2, kind="DRUG"), E3])),
                ("entities", f"{S.SHAPE4}/entities.jsonl", jl([E1, E2, E3, {"id": "e:4", "kind": "GENE"}]))]
    for i, (want, rel, data) in enumerate(variants):
        v = os.path.join(ctx["tmp"], f"v{i}", "chain10")
        shutil.copytree(c10, v)
        put(v, rel, data)
        got = bad(v)
        errs += [] if got == [want] else [f"variant {i} ({want}): {got}"]
    return errs, ("identity passes the unchanged synthetic build and refuses an extra r3e quarantine row, a changed r3f "
                  "row, a changed shape4 line, a changed entity and an extra entity no new line uses (each alone)")


def check6(ctx):
    base = [(1, b"", B1), (2, b"", B2)]
    q10 = S.rsi10_quotes(base)
    errs = [] if q10 == {("200", S.sha(b"ten")): [2, "S-b2"]} else [f"rsi10_quotes {q10}"]
    rows4 = [stmt("S-q", "200", "ten", "e:1", "e:2"), stmt("S-s", "100", "nine", "e:2", "e:1"),
             stmt("S-c", "900", "c", "e:1", "e:2", derivation={"content_id": "C-b1"}), dict(B1),
             stmt("S-f", "910", "f", "e:1", "e:2"), stmt("S-r", "920", "r", "e:1", "e:2", rsi10={"label": "X"}),
             stmt("S-j", "930", "j", "e:1", "e:2", panel={"state": "JUDGED"}), stmt("S-u", "940", "u", "e:1", "e:2")]
    logged = {r["stmt_id"]: {"qkeys": ["Q:" + r["stmt_id"]], "suffix": None, "rsi6": None} for r in rows4
              if r["stmt_id"] != "S-u"}
    lines, listed, shared, stops = S.block(rows4, logged, {"S-f"}, base, q10)
    q = [x for x in listed if x["match"] == "QUOTE"]
    errs += diffs({"lines": [x["stmt_id"] for x in lines], "listed": [(x["stmt_id"], x["match"]) for x in listed],
                   "quote": [(x.get("rsi10"), x.get("base_line"), x.get("in_base")) for x in q],
                   "shared": shared, "stops": len(stops)},
                  {"lines": ["S-s", "S-c"], "listed": [("S-q", "QUOTE"), ("S-b1", "BASE"), ("S-f", "CHAIN10")],
                   "quote": [("S-b2", 2, False)],
                   "shared": [{"stmt_id": "S-c", "content_id": "C-b1", "base": "S-b1", "row": "Q:S-c"}], "stops": 2})
    real = S.base_rows(S.MM)
    rq = S.rsi10_quotes(real)
    l10 = {i for i, _b, r in real if (r.get("rsi10") or {}).get("label") == "RSI10_CANDIDATE"}
    errs += [] if len(l10) == 47 and {v[0] for v in rq.values()} <= l10 else [f"real QUOTE lines outside the 47: "
                                                                             f"{sorted({v[0] for v in rq.values()} - l10)[:5]}"]
    errs += [f"QUOTE row {k} -> {v} not an rsi10 line's" for k, v in S.QUOTE_ROWS.items() if v not in rq.values()]
    return errs, (f"D-164: a line sharing (pmid, quote_sha256) with an RSI10_CANDIDATE line is listed QUOTE, not added; "
                  f"one sharing an rsi9 line's sentence is added; a content_id equal to a base line's is added and "
                  f"named; base and chain10 ids listed; rsi10 or judged lines stop; on the repo's base the QUOTE test "
                  f"keys {len(rq)} sentences, all on the {len(l10)} rsi10 lines, and both pinned QUOTE rows are among them")


def check7(ctx):
    errs = []
    why = refused(S.compose, ctx["mm"])
    errs += [] if why and "exists" in why else [f"an existing store/rsi2: {why!r}"]
    mm2, _ = make_mm(os.path.join(ctx["tmp"], "b"))
    with open(os.path.join(S.run_dir(mm2, 2), "chain10", S.SHAPE4, "quarantine-counts.json"), "ab") as f:
        f.write(b" ")
    why = refused(S.compose, mm2)
    errs += [] if why and "run1 != run2" in why else [f"run1 != run2: {why!r}"]
    mm3, runs3 = make_mm(os.path.join(ctx["tmp"], "c"), stop="synthetic stop")
    why = refused(S.compose, mm3)
    errs += [] if [c for c, _o in runs3] == [3, 3] and why and "STOPS_RECORDED" in why else \
        [f"STOPS_RECORDED: exits {[c for c, _o in runs3]}, {why!r}"]
    mm4, _ = make_mm(os.path.join(ctx["tmp"], "d"))
    tp = S.path(mm4, "table")
    orig = S.read_bytes(tp)
    put(mm4, "runs/RSI-2/readouts-rsi2-cleared.json", {"multi": [], "table": [], "changed": 1})
    why = refused(S.compose, mm4)
    errs += [] if why and "input changed" in why else [f"a changed input: {why!r}"]
    errs += [f"store/rsi2 written in {m}" for m in (mm2, mm3, mm4) if os.path.exists(S.path(m, "store"))]
    put(mm4, "runs/RSI-2/readouts-rsi2-cleared.json", orig)
    os.makedirs(S.path(mm4, "store"))
    why = refused(S.compose, mm4)
    errs += [] if why and "exists" in why and os.listdir(S.path(mm4, "store")) == [] else [f"an empty store/rsi2: {why!r}"]
    return errs, ("compose refuses an existing store/rsi2 (composed, and empty), run1 != run2 (one byte), a changed "
                  "input and a STOPS_RECORDED build (exit 3 both runs), writing nothing")


def fake_share(rows):
    return {"statements": len(rows), "by_grade": {"EXACT": len(rows)}, "exact_share": 1.0 if rows else None,
            "exact_or_family_share": 1.0 if rows else None}


def check8(ctx):
    mm, ik = ctx["mm"], TB.identity_keys()
    errs = [] if ik and "name" in ik else [f"IDENTITY_KEYS by ast: {len(ik)} keys"]
    docs = {"build.json": json.loads(rd(os.path.join(S.run_dir(mm, 1), "rsi2", "build.json"))),
            "manifest.json": json.loads(rd(os.path.join(S.path(mm, "store"), "manifest.json"))),
            "metrics.json": S.metrics_doc(mm, fake_share)}
    errs += [f"{n}: {TB.key_hits(d, ik)[:3]}" for n, d in docs.items() if TB.key_hits(d, ik)]
    planted = json.loads(json.dumps(docs["metrics.json"]))
    planted["rows"]["kinds"][sorted(ik)[0]] = 1
    errs += [] if TB.key_hits(planted, ik) else ["a planted identity key was not caught"]
    d = docs["metrics.json"]
    errs += diffs({"M1": d["M1"]["statements"], "M3": {k: d["M3"][k] for k in ("lost", "changed", "gained",
                                                                                 "gained_is_block")}},
                  {"M1": [2, 5, 3], "M3": {"lost": 0, "changed": 0, "gained": 3, "gained_is_block": True}})
    rep = S.report(d).decode("utf-8")
    end = "<!-- end of the generated block -->"
    prose = rep.split(end, 1)[1].strip("\n").split("\n") if end in rep else None
    errs += [] if prose is not None and len(prose) <= 20 and "M3: lost 0, changed 0, gained 3" in rep else \
        [f"report: end marker {end in rep}, prose lines {len(prose or [])}"]
    w, _o = quiet(S.metrics, mm, share=fake_share)
    c, _o = quiet(S.metrics, mm, check=True, share=fake_share)
    why = refused(S.metrics, mm, share=fake_share)
    errs += [] if (w, c) == (0, 0) and why and "exist" in why else [f"metrics {w}, --check {c}, again {why!r}"]
    for n in ("rsi2_store.py", "rsi2_store_selftest.py"):
        errs += [f"{n}: dict key {k}" for k in sorted(dict_keys(os.path.join(HERE, n)) & ik)]
    return errs, (f"no IDENTITY_KEYS key ({len(ik)} keys by ast) in build.json, the manifest or metrics.json; a planted one "
                  f"caught; M1 statements {d['M1']['statements']}, M3 lost/changed 0; report (prose {len(prose or [])} "
                  f"lines); metrics, metrics --check identical, a second metrics refused; no such dict key in either file")


def check3(ctx):
    class Bad:
        reason = "SYNTH_REASON"

    class Base:
        OUT = [("a", {"stmt_id": "S-1", "rsi6": {"fixes": [1]}}, ["x"]), ("", Bad(), [])]

        def records(self, s, pmid, pub, mesh, pclass):
            return Base.OUT

    def canon(x):
        return json.dumps(x, sort_keys=True)
    rowix = {("10", canon({"q": 1})): ["P3A:10:0"], ("11", canon({"q": 2})): ["P3A:11:0", "P3A:11:1"],
             ("12", canon({"q": 3})): ["P3A:12:0"]}
    log = []
    F = S.logging_keyed10(lambda cls: cls, rowix, canon, {"P3A:10:0", "P3A:11:1"}, log)(Base)
    f = F()
    outs = [f.records({"q": i}, p, None, None, None) for i, p in ((1, 10), (2, "11"), (3, 12), (4, 13))]
    errs = [] if issubclass(F, Base) and F.__name__ == "RSI2Base" and all(o is Base.OUT for o in outs) else \
        ["logging_keyed10 changed an output or the class"]
    one = {"suffix": "a", "stmt_id": "S-1", "reason": None, "rsi6": {"fixes": [1]}}
    bad = {"suffix": None, "stmt_id": None, "reason": "SYNTH_REASON", "rsi6": None}
    want = [dict(qkeys=["P3A:10:0"], unique=True, **one), dict(qkeys=["P3A:10:0"], unique=True, **bad),
            dict(qkeys=["P3A:11:1"], unique=False, **one), dict(qkeys=["P3A:11:1"], unique=False, **bad)]
    errs += [] if log == want else [f"log {log}"]
    import rsi10_store as T  # after this file's module-level patch_chain (D-166)
    import r3e_store
    old = (r3e_store.CLEARED_V5, T.keyed10, T.STORE_RSI9)

    def factory(cls):
        return cls
    with S.patched(T, r3e_store, "synthetic-table", "synthetic-store", factory):
        inside = (r3e_store.CLEARED_V5, T.keyed10, T.STORE_RSI9)
    errs += [] if inside == ("synthetic-table", factory, "synthetic-store") else [f"inside the patch {inside}"]
    errs += [] if all(a is b for a, b in zip(old, (r3e_store.CLEARED_V5, T.keyed10, T.STORE_RSI9))) else \
        ["not restored on exit"]
    try:
        with S.patched(T, r3e_store, "t2", "s2", factory):
            raise ValueError("synthetic error")
    except ValueError:
        pass
    errs += [] if all(a is b for a, b in zip(old, (r3e_store.CLEARED_V5, T.keyed10, T.STORE_RSI9))) else \
        ["not restored on an error"]
    errs += diffs({"R6": T.R6 is R, "STRIP": tuple(T.STRIP), "PARTS": tuple(T.S6.r4st.PARTS),
                   "RSI4_BUILD": os.path.normcase(os.path.abspath(T.S6.RSI4_BUILD)),
                   "attrs": [a for a in ("keyed10", "ROWIX", "TABLE", "entity_lines", "ids_used", "build_chain",
                                         "admission_table") if not hasattr(T, a)],
                   "closed": S.A3.closed_modules_loaded()},
                  {"R6": True, "STRIP": S.STRIP, "PARTS": S.PARTS,
                   "RSI4_BUILD": os.path.normcase(os.path.abspath(S.path(S.MM, "rsi4"))), "attrs": [], "closed": []})
    return errs, ("logging_keyed10 on fake classes: outputs unchanged (the same object), 4 scope hits logged, 2 calls "
                  "outside scope not; patched sets and restores r3e_store.CLEARED_V5, rsi10_store.keyed10 and "
                  "STORE_RSI9 on exit and on an error; build's preflight attributes hold; no P4-closed module loaded")


def check9(ctx):
    """D-186: block lists (MULTI_CONFLICT), with every line, a row whose phrase the table's multi enters for both
    constructs of OPPOSED_CONSTRUCT_PAIRS in one direction, and adds the row whose phrase enters them in opposite
    directions; on the repo's table (json only) 14 new multi phrases enter both, 13 in opposite directions."""
    errs, pairs = [], S.OPPOSED_CONSTRUCT_PAIRS
    if pairs != (("construct:drug-induced-parkinsonism", "construct:locomotor-hyperactivity"),):
        return [f"OPPOSED_CONSTRUCT_PAIRS {pairs!r}"], "D-186's one pair"
    dip, lh = pairs[0]
    same, opp = "SAME_DIRECTION", "OPPOSITE_DIRECTION"
    cases = [("pace same", same, same, True), ("pace mixed", same, opp, False), ("pace opposite", opp, opp, True)]
    mm = os.path.join(ctx["tmp"], "m9")
    os.makedirs(os.path.dirname(S.path(mm, "table")))
    with open(S.path(mm, "table"), "w", encoding="utf-8") as f:
        json.dump({"table": [], "multi": [{"phrase": ph, "constructs": [
            {"construct": dip, "direction": a, "source": S.SOURCE},
            {"construct": lh, "direction": b, "source": S.SOURCE}]} for ph, a, b, _h in cases]}, f)
    quar = [{"run": "run1", "pmid": 9900 + i, "index": 1, "reason": "UNMAPPED_READOUT", "cause": "NO_PHRASE",
             "phrase": ph, "statement": {"quote": f"synthetic {i}"}} for i, (ph, _a, _b, _h) in enumerate(cases)]
    for j, part in enumerate(S.PARTS):  # no part file empty: rows 0 and 2 in the first part, row 1 in the second
        os.makedirs(S.path(mm, "rsi4", part, "work"))
        with open(S.path(mm, "rsi4", part, "work", "quarantine.jsonl"), "w", encoding="utf-8", newline="\n") as f:
            f.write("".join(json.dumps(q) + "\n" for i, q in enumerate(quar) if i % 2 == j))
    new, _c, conflicts = S.table_new(mm)
    keys = {ph: S.qkey(q) for (ph, _a, _b, _h), q in zip(cases, quar)}
    want_c = {ph: {"pair": [dip, lh], "direction": a} for ph, a, _b, h in cases if h}
    if conflicts != want_c:
        errs.append(f"table_new conflicts {conflicts!r}")
    scope = S.scope_rows(mm, new, conflicts)
    flagged = {s["qkey"]: s["multi_conflict"] for s in scope if "multi_conflict" in s}
    if len(scope) != 3 or flagged != {keys[ph]: v for ph, v in want_c.items()}:
        errs.append(f"scope {len(scope)} rows, flagged {sorted(flagged)}")
    rows4, logged = [], {}
    for i, (ph, _a, _b, _h) in enumerate(cases):
        for j in range(2):  # one statement per copy
            sid = f"S-9{i}{j}"
            rows4.append({"stmt_id": sid, "evidence": {"pmid": str(9900 + i), "quote_sha256": sid},
                          "panel": {"state": "NOT_JUDGED"}})
            logged[sid] = {"qkeys": [keys[ph]], "suffix": f"~{j}"}
    # a statement logged first for the admitted row and then for a held one is listed too
    rows4.append({"stmt_id": "S-9x", "evidence": {"pmid": "9901", "quote_sha256": "S-9x"},
                  "panel": {"state": "NOT_JUDGED"}})
    logged["S-9x"] = {"qkeys": [keys["pace mixed"], keys["pace same"]], "suffix": "~x"}
    lines, listed, shared, stops = S.block(rows4, logged, set(), [], {}, conflict=flagged)
    added = [(x["stmt_id"], x["rsi2"]["row"]) for x in lines]
    got = sorted((x["stmt_id"], x["match"], x["row"], x.get("direction"), x.get("pair"), x["in_base"]) for x in listed)
    want = sorted([(f"S-9{i}{j}", "MULTI_CONFLICT", keys[ph], a, [dip, lh], False)
                   for i, (ph, a, _b, h) in enumerate(cases) if h for j in range(2)]
                  + [("S-9x", "MULTI_CONFLICT", keys["pace mixed"], same, [dip, lh], False)])
    if stops or shared or added != [("S-910", keys["pace mixed"]), ("S-911", keys["pace mixed"])] or got != want:
        errs.append(f"block: added {added}, listed {got}, shared {len(shared)}, stops {stops[:2]}")
    with open(S.path(S.MM, "table"), encoding="utf-8") as f:
        t = json.load(f)
    both = [[c for c in e["constructs"] if c["construct"] in (dip, lh)] for e in t["multi"]
            if any(c.get("source") == S.SOURCE for c in e["constructs"])
            and {dip, lh} <= {c["construct"] for c in e["constructs"]}]
    repo = {"both": len(both), "opposite": sum(1 for cs in both if len({c["direction"] for c in cs}) == 2),
            "one_direction": sum(1 for cs in both if S.multi_conflict(cs)), "held_phrases": len(S.table_new(S.MM)[2])}
    if repo != {"both": 14, "opposite": 13, "one_direction": 1, "held_phrases": 1}:  # disk; D-186 counted 13 and 12
        errs.append(f"repo table {repo} (pinned: 14 new multi phrases enter both, 13 opposite, 1 in one direction)")
    return errs, (f"D-186: (SAME, SAME) and (OPP, OPP) rows listed MULTI_CONFLICT with all {len(listed)} lines, "
                  f"(SAME, OPP) row admitted ({len(lines)} lines); repo table {repo}")


ORDER = ((1, check1), (2, check2), (4, check4), (5, check5), (6, check6), (7, check7), (8, check8), (9, check9),
         (3, check3))


def main():
    tmp = tempfile.mkdtemp(prefix="rsi2-store-selftest-")
    root = os.path.normcase(os.path.abspath(P.ROOT))
    if os.path.normcase(os.path.abspath(tmp)).startswith(root + os.sep):
        print(f"rsi2_store_selftest: FAIL, the temp folder {tmp} is inside the repo")
        return 1
    print(f"rsi2_store_selftest: temp folder {tmp} (outside the repo)")
    ctx, passed = {"tmp": tmp}, 0
    try:
        for n, fn in ORDER:
            try:
                errs, what = fn(ctx)
            except Exception as e:  # a crash is a failed check, with where it happened
                tb = traceback.extract_tb(e.__traceback__)[-1]
                errs, what = [f"{type(e).__name__}: {e} ({os.path.basename(tb.filename)}:{tb.lineno})"], "crashed"
            passed += not errs
            print(f"{'ok' if not errs else 'FAIL'} {n}: {what}" + (f" -- {errs[:6]}" if errs else ""))
    finally:
        shutil.rmtree(tmp)
    print(f"rsi2_store_selftest: {passed} of {len(ORDER)} checks pass; temp folder removed")
    return 0 if passed == len(ORDER) else 1


if __name__ == "__main__":
    sys.exit(main())
