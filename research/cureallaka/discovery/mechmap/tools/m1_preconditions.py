"""M1 T1: ruling 8's two preconditions on store/rsi11 (review-rsi-11-2026-10-26.json:333-337; PLAN.md:141-148;
HANDOFF-2026-10-27.md T1). $0, offline, stdlib only; imports no chain module.

    py -B discovery/mechmap/tools/m1_preconditions.py strip [--fixture F]      # STRIP survival per label and loader
    py -B discovery/mechmap/tools/m1_preconditions.py dategate [--fixture F]   # QUANTLESS R3 lines the date gate excludes
    py -B discovery/mechmap/tools/m1_preconditions.py write                    # runs/M1/preconditions.json (new path only)
    py -B discovery/mechmap/tools/m1_preconditions.py --check                  # fixtures, pins, and the json byte for byte

strip: rsi10_store.py's and rsi2_store.py's STRIP tuple and the one dict comprehension that applies it are read by ast;
the comprehension (checked to use only the record and STRIP) is compiled and run here, in-process, on every line of a
fixture or of store/rsi11/statements-b.jsonl. A label is a string QUANTLESS (the manifest's quant_status) or
RSI<n>_CANDIDATE at any depth; it is kept when the stripped line still holds it at the same path. Required: the
manifest's quant_status and label (QUANTLESS, RSI11_CANDIDATE: the gate's input, PLAN.md:143), kept by both STRIPs and
under no key a loader rewrites after the STRIP. The other block labels are tested and reported (STRIP_UNDER_KEY lists
those that sit under a STRIP key, so a line passed through either STRIP loses them).
dategate: a QUANTLESS line (manifest block_key.quant_status) with extraction.route R3 is kept only when
evidence.published is a full calendar date on or before 2026-10-26; no date, a partial or unparsed one, or a later one
is excluded (PLAN.md:146-147, the conservative reading). Outputs are counts, labels, key paths, stmt_ids and sha256 only.
"""
import argparse
import ast
import collections
import datetime
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.dirname(HERE)
SCHEMA = "mechmap/m1-preconditions/v1"
VERSION = "m1-preconditions/v1"
BRIEF = "discovery/mechmap/HANDOFF-2026-10-27.md T1"
LOADERS = (("rsi10_store", "rsi10_store.py"), ("rsi2_store", "rsi2_store.py"))
STORE = os.path.join(MM, "store", "rsi11")
OUT = os.path.join(MM, "runs", "M1", "preconditions.json")
FIX = os.path.join(HERE, "fixtures", "m1")
EXPECTED = "expected.json"
FIXTURES = ("strip-pos.jsonl", "strip-neg.jsonl", "dategate.jsonl")
CUTOFF = datetime.date(2026, 10, 26)
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
RSI_LABEL = re.compile(r"RSI\d+_CANDIDATE")


class Stop(Exception):
    pass


def sha(b):
    return hashlib.sha256(b).hexdigest()


def read_bytes(p):
    with open(p, "rb") as f:
        return f.read()


def sha_lf(p):
    return sha(read_bytes(p).replace(b"\r\n", b"\n"))


def jbytes(doc):
    return (json.dumps(doc, sort_keys=True, indent=1, ensure_ascii=True) + "\n").encode("ascii")


def rel(p):
    return os.path.relpath(p, MM).replace(os.sep, "/")


def lines_of(p):
    return [json.loads(x) for x in read_bytes(p).replace(b"\r\n", b"\n").split(b"\n") if x]


def manifest():
    with open(os.path.join(STORE, "manifest.json"), encoding="utf-8") as f:
        m = json.load(f)
    return m


def loader(key, fname):
    """One loader's STRIP, read by ast: the tuple, the comprehension that applies it (compiled), what it rewrites."""
    p = os.path.join(HERE, fname)
    tree = ast.parse(read_bytes(p).decode("utf-8"), p)
    found = [(n.lineno, ast.literal_eval(n.value)) for n in tree.body if isinstance(n, ast.Assign)
             and [t.id for t in n.targets if isinstance(t, ast.Name)] == ["STRIP"]]
    if len(found) != 1 or not all(isinstance(x, str) for x in found[0][1]):
        raise Stop(f"{fname}: not one module-level STRIP tuple of strings")
    uses = []
    for f in tree.body:
        if not isinstance(f, ast.FunctionDef):
            continue
        for a in ast.walk(f):
            if isinstance(a, ast.Assign) and isinstance(a.value, ast.DictComp) and \
                    any(isinstance(x, ast.Name) and x.id == "STRIP" for x in ast.walk(a.value)):
                uses.append((f, a))
    if len(uses) != 1 or len(uses[0][1].targets) != 1 or not isinstance(uses[0][1].targets[0], ast.Name):
        raise Stop(f"{fname}: not one `<name> = {{...STRIP...}}` comprehension")
    f, a = uses[0]
    dc, out = a.value, a.targets[0].id
    g = dc.generators
    it = g[0].iter if len(g) == 1 else None
    if not (isinstance(it, ast.Call) and isinstance(it.func, ast.Attribute) and it.func.attr == "items"
            and isinstance(it.func.value, ast.Name) and not it.args and not it.keywords):
        raise Stop(f"{fname}:{dc.lineno}: the comprehension does not iterate <record>.items()")
    var = it.func.value.id
    bound = {x.id for x in ast.walk(g[0].target) if isinstance(x, ast.Name)}
    free = {x.id for x in ast.walk(dc) if isinstance(x, ast.Name)} - bound
    calls = [x for x in ast.walk(dc) if isinstance(x, ast.Call)]
    if free != {var, "STRIP"} or calls != [it]:
        raise Stop(f"{fname}:{dc.lineno}: the comprehension uses more than the record and STRIP")
    rewrites = sorted({t.slice.value for x in ast.walk(f) if isinstance(x, ast.Assign) for t in x.targets
                       if isinstance(t, ast.Subscript) and isinstance(t.value, ast.Name) and t.value.id == out
                       and isinstance(t.slice, ast.Constant) and isinstance(t.slice.value, str)})
    ident = [ast.literal_eval(n.value.args[0]) for n in tree.body if isinstance(n, ast.Assign)
             and [t.id for t in n.targets if isinstance(t, ast.Name)] == ["IDENTITY_KEYS"]
             and isinstance(n.value, ast.Call) and n.value.args]
    return {"key": key, "file": rel(p), "sha256": sha_lf(p), "strip": list(found[0][1]), "strip_line": found[0][0],
            "applied_in": f.name, "applied_line": dc.lineno, "record_var": var, "rewrites": rewrites,
            "code": compile(ast.Expression(dc), p, "eval"), "identity_keys": frozenset(ident[0]) if ident else None}


def apply(L, r):
    return eval(L["code"], {"__builtins__": {}, L["record_var"]: r, "STRIP": tuple(L["strip"])})


def labels_in(x, quant, path=()):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from labels_in(v, quant, path + (k,))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from labels_in(v, quant, path + (i,))
    elif isinstance(x, str) and (x == quant or RSI_LABEL.fullmatch(x)):
        yield path, x


def at(x, path):
    for p in path:
        if isinstance(x, dict) and p in x or isinstance(x, list) and isinstance(p, int) and p < len(x):
            x = x[p]
        else:
            return None
    return x


def strip_table(rows, loaders, required, quant):
    """Per label: lines, paths, kept per loader, under a STRIP key, a sample line (keys only); and the failures."""
    tab, fails = {}, []
    stripped = [{L["key"]: apply(L, r) for L in loaders} for r in rows]
    for i, (r, s) in enumerate(zip(rows, stripped)):
        for path, val in labels_in(r, quant):
            t = tab.setdefault(val, {"lines": set(), "occurrences": 0, "paths": set(), "kept": collections.Counter(),
                                     "sample": None})
            t["lines"].add(i)
            t["occurrences"] += 1
            t["paths"].add(".".join(map(str, path)))
            if t["sample"] is None:
                t["sample"] = {"stmt_id": r.get("stmt_id"), "line": i + 1, "keys": sorted(r),
                               "keys_after": {k: sorted(v) for k, v in s.items()}}
            for L in loaders:
                ok = at(s[L["key"]], path) == val
                t["kept"][L["key"]] += ok
                if val in required and (not ok or path[0] in L["rewrites"]):
                    fails.append((r.get("stmt_id"), ".".join(map(str, path)), val, L["key"]))
    strip = set().union(*(L["strip"] for L in loaders))
    out = {}
    for val, t in sorted(tab.items()):
        under = sorted({p.split(".")[0] for p in t["paths"]} & strip)
        out[val] = {"lines": len(t["lines"]), "occurrences": t["occurrences"], "paths": sorted(t["paths"]),
                    "under_strip_key": under,
                    "kept": {L["key"]: t["kept"][L["key"]] for L in loaders},
                    "rewritten_by": sorted(L["key"] for L in loaders if {p.split(".")[0] for p in t["paths"]}
                                           & set(L["rewrites"])), "sample": t["sample"]}
    req = sum(t["lines"] and 1 for v, t in tab.items() if v in required)
    survives = "yes" if not fails and req == len(required) else "no"
    return out, fails, survives


def strip_result(rows, loaders, required, quant):
    tab, fails, survives = strip_table(rows, loaders, required, quant)
    return {"survives": survives, "lines": len(rows), "required": sorted(required),
            "required_occurrences": sum(sum(1 for _p, v in labels_in(r, quant) if v in required) for r in rows),
            "failing": len(fails), "failing_stmt_ids": sorted({f[0] for f in fails if f[0]}),
            "under_strip_key": sorted(v for v, t in tab.items() if t["under_strip_key"]), "labels": tab}, fails


def date_reason(r):
    ev = r.get("evidence")
    p = ev.get("published") if isinstance(ev, dict) else None
    if p is None or p == "":
        return "MISSING"
    if not isinstance(p, str) or not DATE.fullmatch(p):
        return "UNPARSED"
    try:
        d = datetime.date.fromisoformat(p)
    except ValueError:
        return "UNPARSED"
    return "LATE" if d > CUTOFF else None


def dategate(rows, block_key, quant):
    q = [r for r in rows if isinstance(r.get(block_key), dict) and r[block_key].get("quant_status") == quant]
    r3 = [r for r in q if (r.get("extraction") or {}).get("route") == "R3"]
    gated = {id(r) for r in r3}
    why = {r["stmt_id"]: date_reason(r) for r in r3}
    ex = sorted(s for s, w in why.items() if w)
    kept = [r["evidence"]["published"] for r in r3 if not why[r["stmt_id"]]]
    return {"quantless": len(q), "quantless_r3": len(r3), "quantless_not_r3": len(q) - len(r3),
            "kept": len(r3) - len(ex), "excluded": len(ex),
            "by_reason": dict(sorted(collections.Counter(w for w in why.values() if w).items())),
            "excluded_stmt_ids": ex, "latest_kept": max(kept) if kept else None,
            "ungated_lines_failing_date": sum(1 for r in rows if id(r) not in gated and date_reason(r))}


def fixture_results(loaders, required, block_key, quant):
    res = {}
    for fn in FIXTURES:
        p = os.path.join(FIX, fn)
        rows = lines_of(p)
        if fn.startswith("strip"):
            r, _f = strip_result(rows, loaders, required, quant)
            r = {k: v for k, v in r.items() if k != "labels"}
        else:
            r = dategate(rows, block_key, quant)
        res[fn] = {"sha256": sha_lf(p), "outcome": r}
    return res


def build_doc():
    m = manifest()
    block_key, label, quant = m["block_key"], m["label"], m["quant_status"]
    required = {label, quant}
    loaders = [loader(k, f) for k, f in LOADERS]
    st = os.path.join(STORE, "statements-b.jsonl")
    rows, stb = lines_of(st), read_bytes(st).replace(b"\r\n", b"\n")
    pin = {x["file"]: x for x in m["files"]}.get("statements-b.jsonl") or {}
    sres, fails = strip_result(rows, loaders, required, quant)
    exp = os.path.join(FIX, EXPECTED)
    doc = {"schema": SCHEMA, "version": VERSION, "brief": BRIEF,
           "ruling": {"file": "discovery/mechmap/registry/review-rsi-11-2026-10-26.json", "lines": "333-337",
                      "plan": "PLAN.md:141-148", "spec": "discovery/mechmap/SPEC.md:207"},
           "store": {"dir": rel(STORE), "manifest_sha256": sha_lf(os.path.join(STORE, "manifest.json")),
                     "block_key": block_key, "label": label, "quant_status": quant,
                     "new_statements": m["counts"]["new_statements"],
                     "statements": {"file": "statements-b.jsonl", "bytes": len(stb), "lines": len(rows),
                                    "sha256": sha(stb), "manifest_sha256": pin.get("sha256")}},
           "loaders": {L["key"]: {k: L[k] for k in ("file", "sha256", "strip", "strip_line", "applied_in",
                                                    "applied_line", "record_var", "rewrites")} for L in loaders},
           "strip_equal": len({tuple(L["strip"]) for L in loaders}) == 1,
           "strip": sres,
           "dategate": dict(dategate(rows, block_key, quant), cutoff=CUTOFF.isoformat(), field="evidence.published"),
           "fixtures": dict(fixture_results(loaders, required, block_key, quant),
                            **{EXPECTED: {"sha256": sha_lf(exp)}}),
           "tool": {"file": rel(os.path.abspath(__file__)), "sha256": sha_lf(os.path.abspath(__file__))}}
    return doc, loaders, fails


def keys_of(x, out):
    if isinstance(x, dict):
        for k, v in x.items():
            out.add(str(k).lower())
            keys_of(v, out)
    elif isinstance(x, list):
        for v in x:
            keys_of(v, out)
    return out


def errors(doc, loaders):
    errs = []
    st, dg, s = doc["store"], doc["dategate"], doc["strip"]
    if not doc["strip_equal"]:
        errs.append("the loaders' STRIP tuples differ")
    if st["statements"]["sha256"] != st["statements"]["manifest_sha256"]:
        errs.append("statements-b.jsonl is not the manifest's")
    for v in (st["label"], st["quant_status"]):
        if (s["labels"].get(v) or {}).get("lines") != st["new_statements"]:
            errs.append(f"{v} lines are not the manifest's new_statements")
    for v, t in s["labels"].items():
        for k, n in t["kept"].items():
            if n != (0 if t["under_strip_key"] else t["occurrences"]):
                errs.append(f"{v} {k}: kept {n} of {t['occurrences']} disagrees with the ast reading")
    if dg["quantless_not_r3"] or dg["quantless"] != st["new_statements"]:
        errs.append("QUANTLESS lines that are not R3, or not the manifest's count")
    with open(os.path.join(FIX, EXPECTED), encoding="utf-8") as f:
        exp = json.load(f)
    for fn in FIXTURES:
        if doc["fixtures"][fn]["outcome"] != exp.get(fn):
            errs.append(f"fixture {fn}: outcome is not {EXPECTED}'s")
    if exp.get("strip-neg.jsonl", {}).get("survives") != "no":
        errs.append("the negative control is not expected to fail")
    ident = set().union(*(L["identity_keys"] or () for L in loaders))
    if not ident:
        errs.append("no IDENTITY_KEYS read")
    docs = [doc, exp] + [lines_of(os.path.join(FIX, fn)) for fn in FIXTURES]
    bad = set().union(*(keys_of(d, set()) for d in docs)) & ident
    if bad:
        errs.append(f"identity keys {sorted(bad)}")
    return errs


def show_strip(res, loaders):
    for L in loaders:
        print(f"loader {L['key']} STRIP ({','.join(L['strip'])}) at :{L['strip_line']}, applied in "
              f"{L['applied_in']}:{L['applied_line']}, rewrites {','.join(L['rewrites']) or '-'}")
    for v, t in res["labels"].items():
        kept = " ".join(f"{k} {n}" for k, n in t["kept"].items())
        print(f"label {v} {','.join(t['paths'])} lines {t['lines']} kept {kept} sample {t['sample']['stmt_id']}")
    print(f"required {','.join(res['required'])} occurrences {res['required_occurrences']} failing {res['failing']}")
    print(f"STRIP_UNDER_KEY {','.join(res['under_strip_key']) or '-'}")
    print(f"STRIP_SURVIVES {res['survives']}")


def show_dategate(d):
    print(f"QUANTLESS {d['quantless']} QUANTLESS_R3 {d['quantless_r3']} kept {d['kept']} latest_kept {d['latest_kept']}"
          f" by_reason {json.dumps(d['by_reason'], sort_keys=True)}")
    print(f"excluded_stmt_ids {','.join(d['excluded_stmt_ids']) or '-'}")
    print(f"DATEGATE_EXCLUDED {d['excluded']}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="m1_preconditions.py", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", nargs="?", choices=("strip", "dategate", "write"))
    ap.add_argument("--fixture", metavar="F")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    if (a.command is None) != a.check or a.fixture and a.command not in ("strip", "dategate"):
        ap.error("give one of: strip [--fixture F] | dategate [--fixture F] | write | --check")
    try:
        if a.fixture:
            m = manifest()
            rows = lines_of(a.fixture)
            if a.command == "dategate":
                show_dategate(dategate(rows, m["block_key"], m["quant_status"]))
                return 0
            loaders = [loader(k, f) for k, f in LOADERS]
            res, fails = strip_result(rows, loaders, {m["label"], m["quant_status"]}, m["quant_status"])
            for f in fails:
                print(f"fail {f[0]} {f[1]} {f[2]} {f[3]}")
            show_strip(res, loaders)
            return 0 if res["survives"] == "yes" else 1
        doc, loaders, fails = build_doc()
        if a.command == "strip":
            show_strip(doc["strip"], loaders)
            return 0 if doc["strip"]["survives"] == "yes" else 1
        if a.command == "dategate":
            show_dategate(doc["dategate"])
            return 0
        errs = errors(doc, loaders)
        if a.command == "write":
            if errs:
                raise Stop("; ".join(errs))
            os.makedirs(os.path.dirname(OUT), exist_ok=True)
            with open(OUT, "xb") as f:
                f.write(jbytes(doc))
            print(f"wrote {rel(OUT)} sha256 {sha(jbytes(doc))}")
            return 0
        if not os.path.exists(OUT) or read_bytes(OUT).replace(b"\r\n", b"\n") != jbytes(doc):
            errs.append(f"{rel(OUT)} is missing or not this recomputation byte for byte")
        for e in errs:
            print(f"error {e}")
        print(f"fixtures {len(FIXTURES)} (negative control strip-neg.jsonl: "
              f"{doc['fixtures']['strip-neg.jsonl']['outcome']['survives']})")
        print(f"STRIP_UNDER_KEY {','.join(doc['strip']['under_strip_key']) or '-'}")
        print(f"STRIP_SURVIVES {doc['strip']['survives']}")
        print(f"DATEGATE_EXCLUDED {doc['dategate']['excluded']}")
        print("CHECK " + ("ok" if not errs and doc["strip"]["survives"] == "yes" else "FAIL"))
        return 0 if not errs and doc["strip"]["survives"] == "yes" else 1
    except Stop as e:
        print(f"m1_preconditions: STOP {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
