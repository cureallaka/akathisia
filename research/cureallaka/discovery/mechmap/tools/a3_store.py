"""mechmap A3 (discovery/mechmap/HANDOFF-2026-10-20b.md T2; design: discovery/mechmap/A3-DESIGN-s1.md §2.4, §4.4): the
registered compose chain rsi6 -> rsi8b -> rsi9 -> rsi10 rebuilt with pool U (a3_pool.py), into the gitignored
MM/work/a3/<variant>/run<k>/, never into MM/store/ (brief P3, P6).

  py -B discovery/mechmap/tools/a3_store.py stage <rsi6|rsi8b|rsi9|rsi10> --variant <a3-1|a3-2> --run <k>
  py -B discovery/mechmap/tools/a3_store.py build --variant <a3-1|a3-2> --run <k>
  py -B discovery/mechmap/tools/a3_store.py compare --variant <a3-1|a3-2>

- Each stage is its own process (as each registered builder is) and reads its predecessor from disk. Before any chain
  module is imported it installs a3's P1 hook (a3_pool.install_hook), the no-network hook and, first of all, a counter
  of open attempts on the paths that hook refuses; the chain stages then apply a3_pool.patch_chain.
- rsi6: rsi6_store.build_chain + compose_rsi6 (rsi6_store.py:106-147) under rsi6_rules.rsi5_scope as rsi6_store.main;
  rsi6_rules.WRITABLE is the run folder around its guard_out (rsi6_rules.py:519-525; brief correction A3-B1 (a)); a3
  writes its own manifest.json (schema mechmap/a3-store/v1).
- rsi8b, rsi9: rsi8b_store.docs() and rsi9_labels.docs() with their store and runs globals redirected, and their rel()
  naming a redirected folder by the logical path it stands in for (correction (b)); every `out` entry is written, also
  when docs() reports stops (s1.md §2.4).
- rsi10: rsi10_store.build + verify under rsi5_scope as rsi10_store.main, with STORE_RSI9, RSI9_LINES and rsi1_store.rel
  patched; _main's two extra stops are recorded as ABSENT_FROM_SHAPE4 and HELD_UNEXPLAINED (correction (c)).
- Stops are recorded by kind, code line and ids, never message text. Stage exit codes: 0 no stop; 3 stops recorded,
  outputs written; 4 stage stopped (rsi10 SystemExit), no outputs; 1 error or a P1 PermissionError.
- build refuses an existing run folder (a3 deletes nothing); compare hashes every file of run1 and run2 (P4).

Patches are module attributes set inside a3's own processes only; no existing file is edited. Offline, $0, no request.
"""
import ast
import collections
import json
import os
import re
import subprocess
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import a3_pool as P  # noqa: E402  (installs nothing on import)

G = P.G
VERSION = "a3-store/v1"
BRIEF = "discovery/mechmap/HANDOFF-2026-10-20b.md T2"
DESIGN = "discovery/mechmap/A3-DESIGN-s1.md §2.4"
STAGES = ("rsi6", "rsi8b", "rsi9", "rsi10")
A3_TOOLS = ("a3_pool.py", "a3_store.py")
# a3's redirected folders (under run<k>/) and the logical paths (under MM) that each stands in for
LOGICAL = {"rsi6": ("store", "rsi6"), "rsi8b": ("store", "rsi8b"), "rsi9": ("store", "rsi9"),
           "rsi10": ("store", "rsi10"), "runs-rsi8b": ("runs", "RSI-8b"), "runs-rsi9": ("runs", "RSI-9")}
COMPARED = tuple(LOGICAL)
CHAIN_QC = tuple(os.path.join(c, "build-rsi4-shape", "quarantine-counts.json") for c in ("chain6", "chain10"))
QC_KINDS = ("DRUG", "SMALL_MOLECULE")

# (kind, code line, pattern, what the groups hold) per stop source; the first match wins
STOP_RULES = {
    "rsi8b": (
        ("STORE_SHAPE", 86, r"^(\S+): no final newline$", "path"),
        ("REMOVAL_SET", 105, r"^NOT_CONFIRMED in the verdicts ", None),
        ("REMOVAL_SET", 108, r"^removals\.json: list and count disagree", None),
        ("REMOVAL_SET", 109, r"^removals\.json: (\S+) reason ", "ids"),
        ("REMOVAL_SET", 110, r"^removals\.json: (\S+) not in marks\.json$", "ids"),
        ("REMOVAL_SET", 111, r"^marks check: (\S+) not in removals\.json$", "ids"),
        ("M6_BALANCE", 244, r"^M6 (\S+): components do not balance$", "keys"),
        ("M6_CROSS_CHECK", 264, r"^M6 cross-check failed: (.+)$", "keys"),
        ("STORE_SHAPE", 276, r"^store/rsi6: a stmt_id repeats$", None),
        ("NOT_IN_RSI6", 277, r"^not in store/rsi6: (\S+)$", "ids"),
        ("M3_REGRESSIONS", 292, r"^M3 regressions (.+)$", "value")),
    "rsi9": (
        ("STORE_SHAPE", 86, r"^(\S+): no final newline$", "path"),
        ("OBO_LICENCE", 125, r"^obo: a \[Term\] without id", None),
        ("OBO_LICENCE", 129, r"^obo: (\S+) repeats ", "ids"),
        ("RULE_SOURCE", 154, r"^(\S+):\d+ no longer holds the label rule$", "path"),
        ("ROUND_TRIP", 169, r"^store/rsi8b/entities\.jsonl lines that do not round-trip: (.+)$", "value"),
        ("ID_REPEAT", 172, r"^store/rsi8b/entities\.jsonl: an id repeats$", None),
        ("NO_TERM", 178, r"^obo: no name for (\S+)$", "ids"),
        ("NO_TERM", 180, r"^store/rsi8b/entities\.jsonl: no (\S+)$", "ids"),
        ("NO_LABEL", 194, r"^(\S+): its entity has no label$", "ids"),
        ("RULE_NOT_REPRODUCED", 200, r"^the rule does not reproduce store/rsi8b's label of (.+)$", "value"),
        ("STATEMENTS_DIFFER", 208, r"^statements differ: (\d+)$", "value"),
        ("ENTITY_LINES", 210, r"^entity lines differing (\d+), expected \d+$", "value"),
        ("OBO_LICENCE", 240, r"^registry/licences-v7\.json: (\d+) UBERON entries$", "value"),
        ("OBO_LICENCE", 243, r"^obo sha256 differs from its meta's$", None)),
    "rsi10_exit": (
        ("PAIR_GRAMMAR", 152, r"^rsi10_store: member id (\S+) of (\S+) breaks the P2 grammar$", "ids"),
        ("PAIR_ENTITY", 200, r"^rsi10_store: entity (\S+) has two different lines in the pair list$", "ids"),
        ("PAIR_ROW", 209, r"^rsi10_store: row (\S+) (\S+) is listed twice or its role differs$", "ids"),
        ("PAIR_ROWS", 386, r"^rsi10_store: pair-list rows not in the RSI-4 build's quarantine: (.+)$", "value"),
        ("PANEL_STATE", 448, r"^rsi10_store: (\S+) \w+\.state is not NOT_JUDGED$", "ids"),
        ("NO_ENTITY_LINE", 478, r"^rsi10_store: no entity line for (\S+)$", "ids"),
        ("NO_LABEL_PART", 484, r"^rsi10_store: no label for a part of (\S+)$", "ids"),
        ("UNREADABLE_LABEL", 490, r"^rsi10_store: entity (\S+) has no readable label: ", "ids")),
    "rsi10_verify": (
        ("RSI9_PREFIX", 639, r"^(\S+): the first \d+ lines are not store/rsi9's$", "keys"),
        ("DUPLICATE", 643, r"^duplicate new stmt_id$", None),
        ("LABEL_OR_PANEL", 649, r"^(\S+) label or \w+$", "ids"),
        ("NO_ENTITY_LINE", 652, r"^(\S+) uses (\S+) with no entity line$", "ids"),
        ("NO_SHAPE", 655, r"^(\S+) has no shape$", "ids"),
        ("LABEL", 657, r"^(\S+) label ", "ids"),
        ("IDENTITY_KEYS", 662, r"^identity keys (.+)$", "value"),
        ("PROJECTION", 647, r"^(\S+) ", "ids")),
}


# ---------------------------------------------------------------- small helpers
def dumps(doc):
    return json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def write_new(path, b):
    """Write bytes to a path that does not exist yet (mode x: a3 never overwrites)."""
    with open(path, "xb") as f:
        f.write(b)


def mkdir_new(path):
    os.makedirs(path, exist_ok=False)
    return path


def rel_mm(path):
    return os.path.relpath(path, P.MM).replace(os.sep, "/")


def run_root(variant, k):
    if variant not in P.VARIANTS:
        sys.exit(f"a3_store: variant must be one of {P.VARIANTS}")
    if not re.fullmatch(r"[1-9]", str(k)):
        sys.exit("a3_store: --run must be a digit 1-9")
    return os.path.join(P.WORK, variant, f"run{k}")


def tools_sha():
    return {t: P.sha_lf(os.path.join(HERE, t)) for t in A3_TOOLS}


def outputs_of(run, dirs):
    """{path under run<k>/: {bytes, sha256}} of every file in the named folders (raw bytes)."""
    out = {}
    for d in dirs:
        root = os.path.join(run, d)
        for dp, dn, fn in os.walk(root):
            dn.sort()
            for n in sorted(fn):
                p = os.path.join(dp, n)
                with open(p, "rb") as f:
                    b = f.read()
                out[os.path.relpath(p, run).replace(os.sep, "/")] = {"bytes": len(b), "sha256": P.sha_bytes(b)}
    return out


def numeric(x):
    """The numbers (and booleans) of a nested dict, nothing else."""
    if isinstance(x, dict):
        out = {}
        for k, v in x.items():
            n = numeric(v)
            if n is not None and n != {}:
                out[str(k)] = n
        return out
    if isinstance(x, (bool, int, float)):
        return x
    return None


def ids_from(v, out=None):
    """Id-like strings (no whitespace) of a value: lists and dict values recursed, dict keys never."""
    out = [] if out is None else out
    if isinstance(v, str):
        if v and not re.search(r"\s", v):
            out.append(v)
    elif isinstance(v, int) and not isinstance(v, bool):
        out.append(str(v))
    elif isinstance(v, dict):
        for k in ("stmt_id", "id", "row"):
            if k in v:
                ids_from(v[k], out)
        if not any(k in v for k in ("stmt_id", "id", "row")):
            for x in v.values():
                ids_from(x, out)
    elif isinstance(v, (list, tuple, set, frozenset)):
        for x in v:
            ids_from(x, out)
    return out


def classify(source, messages):
    """Stops as {kind, line, ids|keys|path|n}: the message text itself is never kept (s1.md §2.4)."""
    out = []
    for msg in messages:
        msg = str(msg)
        rec = None
        for kind, line, pat, what in STOP_RULES[source]:
            m = re.match(pat, msg)
            if not m:
                continue
            rec = {"kind": kind, "line": line}
            g = list(m.groups())
            if what == "ids":
                rec["ids"] = g
            elif what == "keys":
                rec["keys"] = g
            elif what == "path":
                rec["path"] = g[0]
            elif what == "value":
                try:
                    v = ast.literal_eval(g[0])
                except (ValueError, SyntaxError):
                    v = None
                if isinstance(v, (bool, int, float)):
                    rec["n"] = v
                elif v is not None:
                    rec["ids"] = sorted(set(ids_from(v)))
                    rec["n"] = len(v) if hasattr(v, "__len__") else None
                else:
                    rec["sha256"] = P.sha_bytes(g[0].encode("utf-8"))
            break
        if rec is None:
            rec = {"kind": "UNCLASSIFIED", "line": None, "sha256": P.sha_bytes(msg.encode("utf-8"))}
        out.append(rec)
    return out


def stops_by_kind(stops):
    return dict(sorted(collections.Counter(s["kind"] for s in stops).items()))


def qc_drug(path):
    """DRUG and SMALL_MOLECULE outcome counts of a chain quarantine-counts.json, per part (brief P5)."""
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        doc = json.load(f)
    out = {}
    for p, d in sorted((doc.get("parts") or {}).items()):
        out[p] = {f: {k: v for k, v in sorted((d.get(f) or {}).items()) if str(k).split(":")[0] in QC_KINDS}
                  for f in ("mentions_by_kind_and_outcome", "mentions_by_kind_outcome_lookup_class")}
    return out


def logical_rel(orig, run):
    """rel() that names a3's redirected folders by the logical path each stands in for (brief correction A3-B1 (b)), so
    manifests carry no run<k> path; any other path goes to the original unchanged."""
    def rel(p):
        for d, parts in LOGICAL.items():
            root = os.path.join(run, d)
            if P.under(p, root):
                rest = os.path.relpath(os.path.abspath(p), os.path.abspath(root))
                q = os.path.join(P.MM, *parts) if rest == "." else os.path.join(P.MM, *parts, rest)
                return orig(q)
        return orig(p)
    rel.a3_logical = True
    return rel


def assert_under(paths, root):
    bad = [p for p in paths if not P.under(p, root)]
    if bad:
        raise PermissionError("A3 P3: an output outside " + rel_mm(root))


# ---------------------------------------------------------------- guards (every a3 process)
def install_guards(variant):
    """A counter of open attempts that a3's P1 hook refuses (installed first, so it sees them even if the chain were to
    swallow the PermissionError), then the P1 hook itself and the no-network hook; in a3-2 the store v3 recorder."""
    attempts = collections.Counter()
    probe = P.make_hook(variant)

    def count(event, args):
        if event in P.OPEN_EVENTS and args and isinstance(args[0], (str, bytes, os.PathLike)):
            try:
                probe(event, args)
            except PermissionError:
                why = G.closed(args[0]) or ""
                attempts["P4" if why.startswith("P4 ") else "a3-2 seeds"] += 1
    sys.addaudithook(count)
    P.install_hook(variant)
    P.install_no_network()
    if variant == "a3-2":
        P.install_v3_recorder()
    return attempts


def chain_modules(variant):
    import rsi6_rules as R
    import r3_store as rs
    import r3_resolve as rr
    import net
    P.patch_chain(variant, R, rs, rr, net)
    return R, net


def closed_modules_loaded():
    return sorted(m for m in sys.modules if m.split(".")[-1] in G.P4_CLOSED_MODULES)


# ---------------------------------------------------------------- stages
def stage_rsi6(variant, run):
    R, net = chain_modules(variant)
    import rsi6_store as S6
    chain6, store6 = os.path.join(run, "chain6"), os.path.join(run, "rsi6")
    rec = {}
    with R.rsi5_scope():  # as rsi6_store.main (rsi6_store.py:434-436)
        rec["protected_digest_before"] = R.protected_digest()
        saved = R.WRITABLE
        R.WRITABLE = (run,)  # correction (a): guard_out admits the run folder; its PROTECTED check is unchanged
        try:
            R.guard_out(chain6)
            mkdir_new(R.guard_out(store6))
        finally:
            R.WRITABLE = saved
        out, shape4 = S6.build_chain(chain6)
        rows, old, new = S6.compose_rsi6(out, shape4, store6)
        u = P.u_info()
        man = {"schema": "mechmap/a3-store/v1", "tool": VERSION, "brief": BRIEF, "design": DESIGN, "variant": variant,
               "stage": "rsi6", "inert": "an A3 measurement (brief P6): never loaded by any engine, run or registration",
               "build": "rsi6_store.build_chain and compose_rsi6, unchanged, with the R3 chain's drug pool answered by "
                        "pool U (a3_pool.py) and rsi5_guard's P4 list kept closed through the chain",
               "base": "store/rsi4 (its stmt_ids mark the new candidates, as compose_rsi6)",
               "statements_total": len(rows), "new_candidates": len(new), "rsi4_rows": len(rows) - len(new),
               "rsi4_store_statements": len(old),
               "pool": {"path": u["path"], "sha256_lf": u["sha256_lf"], "records": u["records"],
                        "name_count": u["names"], "ids": u["ids"]},
               "a3_tools_sha256_lf": tools_sha(),
               "tools_sha256_16": {t: P.sha_lf(os.path.join(HERE, t))[:16] for t in S6.TOOLS}}
        write_new(os.path.join(store6, "manifest.json"), dumps(man).encode("utf-8"))
        rec["protected_digest_after"] = R.protected_digest()
    rec["counts"] = {k: man[k] for k in ("statements_total", "new_candidates", "rsi4_rows", "rsi4_store_statements")}
    rec["quarantine_counts"] = qc_drug(os.path.join(store6, "quarantine-counts.json"))
    rec["net_offline"] = getattr(net, "OFFLINE", None)
    rec["stops"] = []
    rec["outputs"] = outputs_of(run, ("rsi6",))
    return rec


def write_out(out, variant, dirs):
    assert_under(list(out), os.path.join(P.WORK, variant))
    for d in dirs:
        mkdir_new(d)
    for p, b in out.items():
        write_new(p, b)


def stage_rsi8b(variant, run):
    import rsi8b_store as B
    B.STORE_RSI6 = os.path.join(run, "rsi6")
    B.STORE = os.path.join(run, "rsi8b")
    B.RUNS = os.path.join(run, "runs-rsi8b")
    B.rel = logical_rel(B.rel, run)
    out, m, stop = B.docs()
    write_out(out, variant, (B.STORE, B.RUNS))
    with open(os.path.join(B.STORE, "manifest.json"), encoding="utf-8") as f:
        man = json.load(f)
    M6 = m.get("M6") or {}
    return {"stops": classify("rsi8b", stop),
            "counts": {k: man.get(k) for k in ("statements_total", "base_statements", "quarantined")},
            "M3": numeric({k: v for k, v in (m.get("M3") or {}).items() if k not in ("removed", "rule")}),
            "M6_cross_checks": numeric((M6.get("end_entity") or {}).get("cross_checks") or {}),
            "outputs": outputs_of(run, ("rsi8b", "runs-rsi8b"))}


def stage_rsi9(variant, run):
    import rsi9_labels as L
    L.BASE = os.path.join(run, "rsi8b")
    L.STORE = os.path.join(run, "rsi9")
    L.RUNS = os.path.join(run, "runs-rsi9")
    L.rel = logical_rel(L.rel, run)
    out, m, stop = L.docs()
    write_out(out, variant, (L.STORE, L.RUNS))
    with open(os.path.join(L.BASE, "entities.jsonl"), "rb") as f:
        before = f.read().split(b"\n")
    after = out[os.path.join(L.STORE, "entities.jsonl")].split(b"\n")
    changed = [json.loads(a)["id"] for a, b in zip(after, before) if a != b and a.strip()]
    return {"stops": classify("rsi9", stop),
            "counts": {"statements": len(out[os.path.join(L.STORE, "statements-b.jsonl")].splitlines()),
                       "entities": len([x for x in after if x.strip()]), "entity_lines_changed": len(changed),
                       "expected_entity_lines": L.EXPECTED_ENTITY_LINES},
            "entity_lines_changed_ids": changed,
            "outputs": outputs_of(run, ("rsi9", "runs-rsi9"))}


def stage_rsi10(variant, run):
    R, net = chain_modules(variant)
    import rsi10_store as T
    if T.R6 is not R:
        raise RuntimeError("a3: rsi10_store.R6 is not rsi6_rules")
    T.STORE_RSI9 = os.path.join(run, "rsi9")
    T.RSI9_LINES = {n: len(T.raw_lines(os.path.join(T.STORE_RSI9, n))) for n in T.RSI9_LINES}  # D-111 (b)
    T.r4s.rel = logical_rel(T.r4s.rel, run)  # correction (b): r4s is rsi1_store (rsi10_store.py:602)
    chain10, store = os.path.join(run, "chain10"), os.path.join(run, "rsi10")
    if os.path.exists(store) or os.path.exists(chain10):
        raise FileExistsError("a3: rsi10 output exists")
    rec = {"rsi9_lines": dict(T.RSI9_LINES), "rel_module": T.r4s.__name__, "net_offline": getattr(net, "OFFLINE", None)}
    with R.rsi5_scope():  # as rsi10_store.main (rsi10_store.py:693-695)
        rec["protected_digest_before"] = R.protected_digest()
        try:
            man, new, ents = T.build(chain10, store)
        except SystemExit as e:
            rec["stops"] = classify("rsi10_exit", [e.code])
            rec["stopped"] = True
            rec["quarantine_counts"] = qc_drug(os.path.join(chain10, "build-rsi4-shape", "quarantine-counts.json"))
            rec["protected_digest_after"] = R.protected_digest()
            return rec
        assert_under([store, chain10], run)
        stops = classify("rsi10_verify", T.verify(store))
        absent = man.get("chain_admitted_absent_from_shape4")
        if absent:
            stops.append({"kind": "ABSENT_FROM_SHAPE4", "line": 711, "ids": sorted(set(ids_from(absent))),
                          "n": len(absent)})
        held = man.get("held_by_rule") or {}
        if "UNEXPLAINED" in held:
            ids = sorted(set(ids_from(held["UNEXPLAINED"])))
            stops.append({"kind": "HELD_UNEXPLAINED", "line": 711, "ids": ids, "n": len(ids)})
        rec["protected_digest_after"] = R.protected_digest()
    rec["stops"] = stops
    rec["counts"] = {"new_statements": len(new), "entity_lines": len(ents), "manifest_counts": numeric(
        man.get("counts") or {}), "held_by_rule": {k: sum(len(v) for v in d.values()) for k, d in held.items()}}
    rec["quarantine_counts"] = qc_drug(os.path.join(chain10, "build-rsi4-shape", "quarantine-counts.json"))
    rec["outputs"] = outputs_of(run, ("rsi10",))
    return rec


STAGE_FN = {"rsi6": stage_rsi6, "rsi8b": stage_rsi8b, "rsi9": stage_rsi9, "rsi10": stage_rsi10}


def stage(name, variant, k):
    run = run_root(variant, k)
    if not os.path.isdir(run):
        sys.exit(f"a3_store stage: {rel_mm(run)} does not exist (a3_store.py build creates it)")
    attempts = install_guards(variant)
    rec = {"schema": "mechmap/a3-stage-record/v1", "tool": VERSION, "brief": BRIEF, "variant": variant, "run": int(k),
           "stage": name, "a3_tools_sha256_lf": tools_sha()}
    t0, code = time.time(), 1
    try:
        res = STAGE_FN[name](variant, run)
        rec.update(res)
        if res.get("stopped"):
            rec["status"], code = "STOPPED", 4
        elif res["stops"]:
            rec["status"], code = "STOPS_RECORDED", 3
        else:
            rec["status"], code = "OK", 0
    except PermissionError as e:
        rec["status"], rec["error"] = "BLOCKED", {"type": "PermissionError", "sha256": P.sha_bytes(str(e).encode())}
        traceback.print_exc()
    except Exception as e:  # noqa: BLE001  (recorded by type and place, re-raised as exit 1)
        tb = traceback.extract_tb(e.__traceback__)
        rec["status"] = "ERROR"
        rec["error"] = {"type": type(e).__name__,
                        "at": f"{os.path.basename(tb[-1].filename)}:{tb[-1].lineno}" if tb else None}
        traceback.print_exc()
    rec["stops_by_kind"] = stops_by_kind(rec.get("stops") or [])
    rec["seconds"] = round(time.time() - t0, 1)
    rec["a3_counts"] = P.snapshot()
    rec["p1_open_attempts"] = dict(sorted(attempts.items()))
    rec["closed_modules_loaded"] = closed_modules_loaded()
    write_new(os.path.join(run, name + ".json"), dumps(rec).encode("utf-8"))
    print(f"a3_store stage {name} {variant} run{k}: {rec['status']} stops {json.dumps(rec['stops_by_kind'])} "
          f"p1 {json.dumps(rec['p1_open_attempts'])} cache_misses {rec['a3_counts']['cache_misses_total']} "
          f"miss_stops {rec['a3_counts']['miss_stops_total']} {rec['seconds']} s", flush=True)
    sys.exit(code)


# ---------------------------------------------------------------- build and compare
def build(variant, k):
    run = run_root(variant, k)
    if os.path.exists(run):
        sys.exit(f"a3_store build: {rel_mm(run)} exists (a3 deletes nothing: use another --run)")
    install_guards(variant)
    os.makedirs(run)
    status, done, t0 = "COMPLETE", [], time.time()
    for s in STAGES:
        t = time.time()
        p = subprocess.run([sys.executable, "-B", os.path.abspath(__file__), "stage", s, "--variant", variant,
                            "--run", str(k)], cwd=P.ROOT)
        done.append({"stage": s, "exit": p.returncode, "seconds": round(time.time() - t, 1)})
        if p.returncode == 3:
            status = "STOPS_RECORDED"
        elif p.returncode == 4:
            status = "STOPPED_AT:" + s
            break
        elif p.returncode != 0:
            status = "ERROR_AT:" + s
            break
    doc = {"schema": "mechmap/a3-build/v1", "tool": VERSION, "brief": BRIEF, "variant": variant, "run": int(k),
           "status": status, "stages": done, "seconds": round(time.time() - t0, 1), "a3_tools_sha256_lf": tools_sha()}
    write_new(os.path.join(run, "build.json"), dumps(doc).encode("utf-8"))
    print(f"a3_store build {variant} run{k}: {status} {doc['seconds']} s", flush=True)
    sys.exit(0 if status in ("COMPLETE", "STOPS_RECORDED") else 4 if status.startswith("STOPPED") else 1)


def hashes(run):
    out = {p: v["sha256"] for p, v in outputs_of(run, COMPARED).items()}
    for q in CHAIN_QC:
        p = os.path.join(run, q)
        if os.path.exists(p):
            with open(p, "rb") as f:
                out[q.replace(os.sep, "/")] = P.sha_bytes(f.read())
    return out


def stage_counts(run):
    """Each stage record without its timing: an extra, informational determinism check."""
    out = {}
    for s in STAGES:
        p = os.path.join(run, s + ".json")
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                d = json.load(f)
            d.pop("seconds", None)
            out[s] = P.sha_bytes(dumps(d).encode("utf-8"))
    return out


def compare(variant):
    base = os.path.join(P.WORK, variant)
    runs = [run_root(variant, k) for k in (1, 2)]
    for r in runs:
        if not os.path.exists(os.path.join(r, "build.json")):
            sys.exit(f"a3_store compare: {rel_mm(r)} has no build.json")
    install_guards(variant)
    st = []
    for r in runs:
        with open(os.path.join(r, "build.json"), encoding="utf-8") as f:
            st.append(json.load(f)["status"])
    a, b = hashes(runs[0]), hashes(runs[1])
    diff = sorted((set(a) ^ set(b)) | {p for p in set(a) & set(b) if a[p] != b[p]})
    same = not diff and st[0] == st[1] and bool(a)
    sc = [stage_counts(r) for r in runs]
    doc = {"schema": "mechmap/a3-compare/v1", "tool": VERSION, "brief": BRIEF, "variant": variant,
           "identical": same, "files": len(a), "differing": diff, "build_status": st,
           "stage_records_equal_without_seconds": {s: sc[0].get(s) == sc[1].get(s) for s in STAGES},
           "sha256": dict(sorted(a.items()))}
    p = os.path.join(base, "compare.json")
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(dumps(doc))
    print(f"a3_store compare {variant}:", "identical" if same else "DIFFERENT", len(a), "files;", "status", st,
          "; differing", diff[:20], "; stage records equal", json.dumps(doc["stage_records_equal_without_seconds"]))
    sys.exit(0 if same else 1)


def main():
    a = sys.argv[1:]

    def opt(name):
        if name not in a or a.index(name) + 1 >= len(a):
            sys.exit(__doc__)
        return a[a.index(name) + 1]
    if a[:1] == ["stage"] and len(a) == 6 and a[1] in STAGES:
        stage(a[1], opt("--variant"), opt("--run"))
    elif a[:1] == ["build"] and len(a) == 5:
        build(opt("--variant"), opt("--run"))
    elif a[:1] == ["compare"] and len(a) == 3:
        compare(opt("--variant"))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
