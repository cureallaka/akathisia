"""mechmap RSI-2 build (discovery/mechmap/HANDOFF-2026-10-24.md T1; D-155 rulings 1-2, pinned rules P1-P2): the RSI-2
cleared readout table, B2's ENTERED readouts added to table v5. No model call, no request, no chain import.

  py -B discovery/mechmap/tools/rsi2_table.py write      # runs/RSI-2/readouts-rsi2-cleared.json (new only)
  py -B discovery/mechmap/tools/rsi2_table.py --check    # rebuilt in memory == that file, LF bytes (exit 0 OK, 1 not)
  py -B discovery/mechmap/tools/rsi2_table.py selftest   # in a temp folder outside the repo, removed after

The join (rsi2-plan PLAN.md 1): rank r of runs/B2/readout.json by_phrase is the r-th TO_REVIEW phrase of
runs/RSI-2/inventory.json phrases. It is checked on every entry: first_item == rsi2_readout.rsi2_item_id(first
constructs_to_judge, phrase), rows equal, the cells exactly the phrase's constructs_to_judge, and the inventory's
sha256 (LF) the one B2 records as its input. The phrase is the quarantine row's own store key (r3b_store.readout_norm).

The table: runs/P3E/readouts-v5-cleared.json unchanged (every key, every table, multi and own_name entry, in order),
with entries added the way rsi2_readout.table_doc adds them, source "rsi2-b2", in rank order. ENTERED cells only, the
direction the cell's suffix, nothing inferred (P2). A phrase entered for one construct is a table row {construct,
direction, phrase, source}; one entered for two or three is a multi entry {phrase, constructs [{construct, copy
c1.., direction, source}]} in registry/r3-readouts-v1.json's construct order (MULTI_READOUT, one statement per
copy). One new top-level key, rsi2, records the inputs' sha256 (LF), the rule, the unit and the counts; the chain
reads only table, multi and own_name_unused (r3d_store.table_v4). Written with sorted keys, indent 1, UTF-8, LF and
a final newline.

It raises on a changed table v5 entry or key, a phrase that is not a new store key (readout_norm changes it, or it is
already a table, multi or own_name phrase of table v5, or it is added twice), a join that does not hold, a cell value
or construct it does not know, a P1 match in the inventory, an identity key anywhere in the table, or counts other
than F1/F4's: 512 B2 phrases, cells 3243 / 209 / 51 / 56, 136 table rows and 56 multi entries with 124 copies = 260
pairs over 192 phrases and 267 rows (136 / 44 / 12 by construct count). F4 and PLAN line 86 say 128 copies; that is a
sum error (44 x 2 + 12 x 3 = 124, and 136 + 124 = 260 = the 209 + 51 ENTERED cells), so the disk's 124 is pinned
(brief rule 5; HANDOFF-2026-10-24.md "Brief corrections").

readout_norm and rsi2_item_id are copies of r3b_store's and rsi2_readout's (the selftest compares the ASTs without
importing either); the construct order is read from registry/r3-readouts-v1.json the way readout_v3.constructs_order
reads it. The identity keys are read by ast from evaluation/gates/gate_privacy.py and tools/rsi10_store.py (D-059).
"""
import argparse
import ast
import collections
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
ROOT = os.path.normpath(os.path.join(MM, "..", ".."))
CLEARED_V5 = os.path.join(MM, "runs", "P3E", "readouts-v5-cleared.json")
B2_READOUT = os.path.join(MM, "runs", "B2", "readout.json")
INVENTORY = os.path.join(MM, "runs", "RSI-2", "inventory.json")
R1 = os.path.join(MM, "registry", "r3-readouts-v1.json")
OUT = os.path.join(MM, "runs", "RSI-2", "readouts-rsi2-cleared.json")
GATE = os.path.join(ROOT, "evaluation", "gates", "gate_privacy.py")
RSI10_STORE = os.path.join(HERE, "rsi10_store.py")
PATHS = {"v5": CLEARED_V5, "b2": B2_READOUT, "inventory": INVENTORY, "r1": R1}
LABELS = {"v5": "runs/P3E/readouts-v5-cleared.json", "b2": "runs/B2/readout.json",
          "inventory": "runs/RSI-2/inventory.json", "r1": "registry/r3-readouts-v1.json"}
BRIEF = "discovery/mechmap/HANDOFF-2026-10-24.md"
SCHEMA = "mechmap/rsi2/readouts-rsi2-cleared/v1"
SOURCE = "rsi2-b2"
CELLS = ("NOT_ENTERED", "NOT_ENTERED:ABSTAINED", "ENTERED:SAME_DIRECTION", "ENTERED:OPPOSITE_DIRECTION")
EXPECT = {"b2_phrases": 512,   # F1 and F4 (rsi2-plan PLAN.md 1, lines 25-31 and 80-86)
          "cells": {"ENTERED:OPPOSITE_DIRECTION": 51, "ENTERED:SAME_DIRECTION": 209, "NOT_ENTERED": 3243,
                    "NOT_ENTERED:ABSTAINED": 56},
          "phrases": 192, "rows": 267, "pairs": 260, "by_construct_count": {"1": 136, "2": 44, "3": 12},
          "by_direction": {"OPPOSITE_DIRECTION": 51, "SAME_DIRECTION": 209},
          "table_rows": 136, "multi_phrases": 56, "multi_copies": 124}   # F4's 128 is a sum error: 44 x 2 + 12 x 3
RULE = ("ENTERED cells of runs/B2/readout.json by_phrase only; rank r = the r-th TO_REVIEW phrase of "
        "runs/RSI-2/inventory.json phrases (first_item, rows, cells and the inventory's sha256 checked); direction = "
        "the cell's suffix; one construct -> a table row, two or three -> a multi entry with copies c1.. in "
        "registry/r3-readouts-v1.json's order (MULTI_READOUT); added in rank order after table v5's entries, which "
        "are unchanged; nothing inferred (D-155 P2)")
UNIT = ("phrases: store keys (r3b_store.readout_norm) with at least one ENTERED cell; rows: their quarantined statement "
        "rows as runs/RSI-2/inventory.json counts them; pairs: ENTERED (phrase, construct) cells; cells: every B2 cell")
STDLIB = frozenset(("argparse", "ast", "collections", "hashlib", "json", "os", "re", "shutil", "sys", "tempfile",
                    "unicodedata"))
ORDER_SRC = ('def constructs_order(r1=None):\n    r1 = r1 or load_registry("r3-readouts-v1.json")\n'
             '    return [row["construct"] for row in r1["readouts"]]\n')
LOAD_SRC = ('def load_registry(name):\n    with open(os.path.join(REG, name), encoding="utf-8") as f:\n'
            '        return json.load(f)\n')
REG_SRC = 'REG = os.path.join(MM, "registry")\n'
MM_SRC = 'MM = os.path.normpath(os.path.join(HERE, ".."))\n'


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def sha_lf(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()


def dumps(obj):
    return json.dumps(obj, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def shown(path):
    try:
        r = os.path.relpath(path, MM)
    except ValueError:
        return path
    return path if r.startswith("..") else r.replace(os.sep, "/")


# a copy of r3b_store.readout_norm (the selftest compares the two ASTs)
def readout_norm(s):
    t = unicodedata.normalize("NFKC", str(s or "")).lower()
    t = re.sub(r"[\-_‐-―]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(r"\bbehaviour", "behavior", t)
    t = re.sub(r"\btravelled\b", "traveled", t)
    t = re.sub(r"\s+\([^()\s]{1,12}\)$", "", t).strip()
    w = t.split(" ")
    if w and len(w[-1]) > 2 and w[-1].endswith("s") and not re.search(r"(ss|us|is)$", w[-1]):
        w[-1] = w[-1][:-1]
    return " ".join(w)


# a copy of rsi2_readout.rsi2_item_id (the selftest compares the two ASTs)
def rsi2_item_id(construct, phrase):
    return "RR6-" + hashlib.sha256(f"{construct}|{phrase}".encode("utf-8")).hexdigest()[:10]


def constructs_order(r1):
    """registry/r3-readouts-v1.json's construct order, as readout_v3.constructs_order reads it."""
    return [row["construct"] for row in r1["readouts"]]


def ast_set(path, var="IDENTITY_KEYS"):
    with open(path, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == var for t in node.targets):
            v = node.value
            if isinstance(v, ast.Call) and getattr(v.func, "id", None) in ("frozenset", "set") and len(v.args) == 1:
                v = v.args[0]
            return frozenset(ast.literal_eval(v))
    raise ValueError(f"{var} not found in {os.path.basename(path)}")


def identity_keys():
    return ast_set(GATE) | ast_set(RSI10_STORE)


def key_hits(doc, keys, path="$"):
    hits = []
    if isinstance(doc, dict):
        for k, v in doc.items():
            if str(k).lower() in keys:
                hits.append(f"{path}.{k}")
            hits += key_hits(v, keys, f"{path}.{k}")
    elif isinstance(doc, list):
        for i, v in enumerate(doc):
            hits += key_hits(v, keys, f"{path}[{i}]")
    return hits


def join(b2, inv, order):
    """[(rank, phrase, inventory rows, {construct: cell})] in rank order; raises unless the join holds on every entry."""
    if b2.get("run_status") != "COMPLETE":
        raise ValueError("runs/B2/readout.json run_status is not COMPLETE")
    if ((inv.get("counts") or {}).get("phrases_by_state") or {}).get("P1_MATCH") != 0 or any(
            x["state"] == "P1_MATCH" for x in inv["phrases"]):
        raise ValueError("the inventory has a P1 match (or no P1_MATCH count); this table carries none (F1: P1_MATCH 0)")
    todo = [x for x in inv["phrases"] if x["state"] == "TO_REVIEW"]
    entries = sorted(b2["by_phrase"], key=lambda e: e["rank"])
    if [e["rank"] for e in entries] != list(range(1, len(todo) + 1)):
        raise ValueError(f"B2's ranks are not 1..{len(todo)}, one per TO_REVIEW phrase of the inventory")
    out = []
    for e in entries:
        x = todo[e["rank"] - 1]
        ctj, cells = x["constructs_to_judge"], e["cells"]
        if set(ctj) - set(order) or set(cells) - set(order):
            raise ValueError(f"rank {e['rank']}: a construct not in registry/r3-readouts-v1.json")
        if not ctj or ctj != sorted(ctj, key=order.index) or sorted(cells) != sorted(ctj) or e["rows"] != x["rows"] \
                or e["first_item"] != rsi2_item_id(ctj[0], x["phrase"]):
            raise ValueError(f"the join does not hold at rank {e['rank']} (first_item, rows or cells)")
        bad = sorted(set(cells.values()) - set(CELLS))
        if bad:
            raise ValueError(f"rank {e['rank']}: cell value(s) {bad} unknown")
        out.append((e["rank"], x["phrase"], x["rows"], dict(cells)))
    return out


def entered(cells, order):
    """[(construct, direction)] of the ENTERED cells, in the registry's construct order."""
    return [(c, cells[c].split(":", 1)[1]) for c in order if cells.get(c, "").startswith("ENTERED:")]


def unchanged(v5, doc):
    """Raises if a table v5 entry or key would change: every key but table, multi and the new rsi2 equal, and table
    v5's table and multi entries the first entries of the new lists, in order."""
    for k in sorted((set(v5) | set(doc)) - {"table", "multi", "rsi2"}):
        if k not in v5 or k not in doc or json.dumps(v5[k], sort_keys=True) != json.dumps(doc[k], sort_keys=True):
            raise ValueError(f"table v5's {k} would change")
    for k in ("table", "multi"):
        old = [json.dumps(r, sort_keys=True) for r in v5.get(k) or []]
        if [json.dumps(r, sort_keys=True) for r in (doc.get(k) or [])[:len(old)]] != old:
            raise ValueError(f"a table v5 {k} entry would change")


def table_doc(v5, joined, order):
    """Table v5 with B2's entered readouts added (module docstring); raises if a v5 entry would change."""
    out = json.loads(json.dumps(v5))
    have = ({readout_norm(r["phrase"]) for r in v5["table"]} | {readout_norm(m["phrase"]) for m in v5.get("multi") or []}
            | {readout_norm(o["phrase"]) for k in ("own_name", "own_name_unused") for o in v5.get(k) or []})
    seen = set()
    for rank, phrase, _rows, cells in joined:
        pairs = entered(cells, order)
        if not pairs:
            continue
        if readout_norm(phrase) != phrase or phrase in have or phrase in seen:
            raise ValueError(f"rank {rank}: the phrase is not a new store key")
        seen.add(phrase)
        if len(pairs) == 1:
            (c, d), = pairs
            out["table"].append({"construct": c, "direction": d, "phrase": phrase, "source": SOURCE})
        else:
            out["multi"].append({"phrase": phrase, "constructs": [
                {"construct": c, "copy": f"c{i + 1}", "direction": d, "source": SOURCE} for i, (c, d) in enumerate(pairs)]})
    unchanged(v5, out)
    return out


def counts(joined, v5, doc, order):
    cells = collections.Counter(v for _r, _p, _n, cs in joined for v in cs.values())
    ent = [(n, entered(cs, order)) for _r, _p, n, cs in joined]
    ent = [(n, ps) for n, ps in ent if ps]
    add_t, add_m = doc["table"][len(v5["table"]):], doc["multi"][len(v5["multi"]):]
    by_c = collections.Counter(c for _n, ps in ent for c, _d in ps)
    return {"b2_phrases": len(joined), "cells": dict(sorted(cells.items())), "phrases": len(ent),
            "rows": sum(n for n, _ps in ent), "pairs": sum(len(ps) for _n, ps in ent),
            "by_construct_count": {str(k): v for k, v in sorted(collections.Counter(len(ps) for _n, ps in ent).items())},
            "by_direction": dict(sorted(collections.Counter(d for _n, ps in ent for _c, d in ps).items())),
            "by_construct": {c: by_c[c] for c in order if by_c[c]},
            "table_rows": len(add_t), "multi_phrases": len(add_m),
            "multi_copies": sum(len(m["constructs"]) for m in add_m),
            "table_rows_after": len(doc["table"]), "multi_phrases_after": len(doc["multi"])}


def build(paths=None):
    """The new table as a document (module docstring); every raise of the tool happens here."""
    p = dict(PATHS, **(paths or {}))
    v5, b2, inv, r1 = (read_json(p[k]) for k in ("v5", "b2", "inventory", "r1"))
    if "rsi2" in v5:
        raise ValueError("table v5 already has an rsi2 key")
    if sha_lf(p["inventory"]) != ((b2.get("inputs") or {}).get("inventory") or {}).get("sha256_lf"):
        raise ValueError("runs/RSI-2/inventory.json is not the inventory B2 judged (sha256 LF differs from B2's inputs)")
    order = constructs_order(r1)
    joined = join(b2, inv, order)
    doc = table_doc(v5, joined, order)
    c = counts(joined, v5, doc, order)
    diff = sorted(k for k in EXPECT if c.get(k) != EXPECT[k])
    if diff or c["pairs"] != c["table_rows"] + c["multi_copies"]:
        raise ValueError("counts other than F1/F4's: " + json.dumps({k: c.get(k) for k in diff or ["pairs"]},
                                                                     sort_keys=True))
    doc["rsi2"] = {"schema": SCHEMA, "brief": BRIEF + " T2 (tool: T1)", "source": SOURCE, "base": LABELS["v5"],
                   "inputs_sha256": {LABELS[k]: sha_lf(p[k]) for k in LABELS}, "rule": RULE, "unit": UNIT, "counts": c}
    unchanged(v5, doc)
    hits = key_hits(doc, identity_keys())
    if hits:
        raise ValueError(f"identity key(s) in the table: {hits[:5]}")
    return doc


def write(out=OUT, paths=None):
    if os.path.exists(out):
        raise ValueError(f"{shown(out)} exists; write makes it new only (use --check)")
    text = dumps(build(paths))
    with open(out, "x", encoding="utf-8", newline="\n") as f:
        f.write(text)
    return text


def check(out=OUT, paths=None):
    """(OK | DIFFERENT | MISSING, detail): the table rebuilt in memory against the file, LF bytes."""
    want = dumps(build(paths)).encode("utf-8")
    if not os.path.exists(out):
        return "MISSING", shown(out)
    with open(out, "rb") as f:
        have = f.read().replace(b"\r\n", b"\n")
    sw, sh = hashlib.sha256(want).hexdigest(), hashlib.sha256(have).hexdigest()
    if have == want:
        return "OK", f"{shown(out)} sha256 (LF) {sh}"
    return "DIFFERENT", f"{shown(out)} sha256 (LF) {sh[:16]}, rebuilt {sw[:16]}"


def summary(c):
    return (f"added {c['table_rows']} table rows and {c['multi_phrases']} multi entries ({c['multi_copies']} copies) = "
            f"{c['pairs']} pairs over {c['phrases']} phrases and {c['rows']} rows, by construct count "
            f"{' / '.join(str(c['by_construct_count'].get(k, 0)) for k in ('1', '2', '3'))}; directions "
            f"{json.dumps(c['by_direction'], sort_keys=True)}; table {c['table_rows_after']} rows, multi "
            f"{c['multi_phrases_after']} entries; source {SOURCE}")


# ---------------------------------------------------------------- selftest
def fn_dump(path, name, kind=ast.FunctionDef):
    with open(path, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    for node in tree.body:
        if isinstance(node, kind) and kind is ast.FunctionDef and node.name == name:
            return ast.dump(node)
        if isinstance(node, kind) and kind is ast.Assign and any(getattr(t, "id", None) == name for t in node.targets):
            return ast.dump(node)
    return None


def src_dump(src):
    return ast.dump(ast.parse(src).body[0])


def import_roots(path):
    with open(path, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    roots, dyn = set(), False
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            roots |= {a.name.split(".")[0] for a in n.names}
        elif isinstance(n, ast.ImportFrom):
            roots.add("." if n.level else (n.module or "").split(".")[0])
        elif isinstance(n, ast.Name) and n.id == "__import__":
            dyn = True
    return roots, dyn


def outside(path):
    a, b = os.path.normcase(os.path.realpath(path)), os.path.normcase(os.path.realpath(ROOT))
    try:
        return os.path.commonpath([a, b]) != b
    except ValueError:
        return True


def view(doc):
    """The chain's reading of a table (copies of r3b_store.readouts_v2, readout_v4.multi_map and r3d_store.table_v4's
    ambiguous set): normalised phrase -> (construct, direction); -> [(copy, construct, direction)]; a set."""
    single, multi, bad_s, bad_m = {}, {}, set(), set()
    for row in doc["table"]:
        k, v = readout_norm(row["phrase"]), (row["construct"], row["direction"])
        if k in single and single[k] != v:
            bad_s.add(k)
        single.setdefault(k, v)
    for m in doc.get("multi") or []:
        k, v = readout_norm(m["phrase"]), [(c["copy"], c["construct"], c["direction"]) for c in m["constructs"]]
        if k in multi and multi[k] != v:
            bad_m.add(k)
        multi.setdefault(k, v)
    amb = {readout_norm(x["phrase"]) for x in doc.get("own_name_unused") or []}
    return ({k: v for k, v in single.items() if k not in bad_s}, {k: v for k, v in multi.items() if k not in bad_m}, amb)


def variant(tmp, tag, **docs):
    """Copies of the four inputs in tmp/<tag> (bytes verbatim) with the given ones replaced (a dict is dumped, a str
    written as is); -> paths for build()."""
    d = os.path.join(tmp, tag)
    os.makedirs(d)
    paths = {}
    for k, src in PATHS.items():
        dst = os.path.join(d, os.path.basename(src))
        if k in docs:
            with open(dst, "w", encoding="utf-8", newline="\n") as f:
                f.write(docs[k] if isinstance(docs[k], str) else dumps(docs[k]))
        else:
            shutil.copyfile(src, dst)
        paths[k] = dst
    return paths


def selftest():
    results = []

    def ok(cond, msg):
        results.append(bool(cond))
        print(("PASS " if cond else "FAIL ") + msg)

    def raises(fn, needle):
        try:
            fn()
        except ValueError as e:
            if needle in str(e):
                return True
            print(f"  (raised another ValueError: {e})")
            return False
        except Exception as e:  # noqa: BLE001 - any other error is a failed check, shown
            print(f"  (raised {type(e).__name__}: {e})")
            return False
        return False

    me = os.path.abspath(__file__)
    ok(fn_dump(me, "readout_norm") is not None
       and fn_dump(me, "readout_norm") == fn_dump(os.path.join(HERE, "r3b_store.py"), "readout_norm"),
       "readout_norm == r3b_store.readout_norm (AST, no import)")
    ok(fn_dump(me, "rsi2_item_id") is not None
       and fn_dump(me, "rsi2_item_id") == fn_dump(os.path.join(HERE, "rsi2_readout.py"), "rsi2_item_id"),
       "rsi2_item_id == rsi2_readout.rsi2_item_id (AST, no import)")
    mml = os.path.join(HERE, "mmlib.py")
    ok(fn_dump(os.path.join(HERE, "readout_v3.py"), "constructs_order") == src_dump(ORDER_SRC)
       and fn_dump(mml, "load_registry") == src_dump(LOAD_SRC)
       and fn_dump(mml, "REG", ast.Assign) == src_dump(REG_SRC) and fn_dump(mml, "MM", ast.Assign) == src_dump(MM_SRC)
       and fn_dump(me, "MM", ast.Assign) == src_dump(MM_SRC),
       "the construct order is read from registry/r3-readouts-v1.json as readout_v3.constructs_order reads it (AST)")
    roots, dyn = import_roots(me)
    ok(roots <= STDLIB and not dyn and not any(os.path.exists(os.path.join(HERE, r + ".py"))
                                               or os.path.isdir(os.path.join(HERE, r)) for r in roots),
       f"imports {sorted(roots)}: stdlib only, no tools module, no __import__")

    v5, b2, inv = read_json(CLEARED_V5), read_json(B2_READOUT), read_json(INVENTORY)
    order = constructs_order(read_json(R1))
    try:
        text = dumps(build())
    except ValueError as e:
        ok(False, f"build from the repo's inputs: {e}")
        print(f"rsi2_table selftest: {sum(results)} of {len(results)} checks pass")
        return 1
    doc = json.loads(text)
    c = doc["rsi2"]["counts"]
    ok(all(c.get(k) == EXPECT[k] for k in EXPECT), "counts == F1/F4: " + summary(c))
    ok(dumps(build()) == text, "build twice: identical bytes")

    tmp = tempfile.mkdtemp(prefix="rsi2_table_selftest_")
    print(f"temp folder: {tmp}")
    try:
        ok(outside(tmp), "the temp folder is outside the repo")
        ok(dumps(build(variant(tmp, "same"))) == text, "build from verbatim temp copies of the four inputs: identical bytes")
        os.makedirs(os.path.join(tmp, "out"))
        out = os.path.join(tmp, "out", "readouts-rsi2-cleared.json")
        w = write(out)
        with open(out, "rb") as f:
            raw = f.read()
        ok(w == text and raw == text.encode("utf-8") and b"\r" not in raw and raw.endswith(b"}\n")
           and dumps(json.loads(raw.decode("utf-8"))) == text, "write: UTF-8, LF, a final newline, sorted keys, indent 1")
        keys = identity_keys()
        ok({"name", "author", "user", "profile"} <= keys and not key_hits(doc, keys),
           f"no identity key ({len(keys)} keys of gate_privacy.py and rsi10_store.py, read by ast)")
        ok(key_hits({"a": [{"Name": 1}], "b": {"profile_x": 2}}, keys) == ["$.a[0].Name"],
           "key_hits finds an identity key at any depth, case-blind, and only whole keys")
        ok(set(doc) == set(v5) | {"rsi2"} and all(doc[k] == v5[k] for k in v5 if k not in ("table", "multi"))
           and doc["table"][:len(v5["table"])] == v5["table"] and doc["multi"][:len(v5["multi"])] == v5["multi"],
           f"table v5 unchanged: every key, its {len(v5['table'])} table and {len(v5['multi'])} multi entries in order; "
           "one new key rsi2")
        add_t, add_m = doc["table"][len(v5["table"]):], doc["multi"][len(v5["multi"]):]
        joined = join(b2, inv, order)
        ranks = {p: r for r, p, _n, _cs in joined}
        want = {(p, k, v.split(":", 1)[1]) for _r, p, _n, cs in joined for k, v in cs.items() if v.startswith("ENTERED:")}
        got = ({(r["phrase"], r["construct"], r["direction"]) for r in add_t}
               | {(m["phrase"], x["construct"], x["direction"]) for m in add_m for x in m["constructs"]})
        ok(got == want and len(got) == 260 and all(set(r) == {"construct", "direction", "phrase", "source"}
                                                   and r["source"] == SOURCE for r in add_t)
           and all(set(m) == {"constructs", "phrase"} and set(x) == {"construct", "copy", "direction", "source"}
                   and x["source"] == SOURCE for m in add_m for x in m["constructs"]),
           "the added entries are B2's 260 ENTERED cells exactly, the direction the cell's suffix, source rsi2-b2")
        ok(all(2 <= len(m["constructs"]) <= 3
               and [x["copy"] for x in m["constructs"]] == [f"c{i + 1}" for i in range(len(m["constructs"]))]
               and [x["construct"] for x in m["constructs"]] == sorted((x["construct"] for x in m["constructs"]),
                                                                       key=order.index) for m in add_m)
           and [ranks[r["phrase"]] for r in add_t] == sorted(ranks[r["phrase"]] for r in add_t)
           and [ranks[m["phrase"]] for m in add_m] == sorted(ranks[m["phrase"]] for m in add_m),
           "multi copies c1.. in r3-readouts-v1.json's order (2 or 3 each); rows and multi entries added in rank order")
        s5, m5, a5 = view(v5)
        s, m, a = view(doc)
        newt, newm = {r["phrase"] for r in add_t}, {x["phrase"] for x in add_m}
        ok(all(s.get(k) == v for k, v in s5.items()) and all(m.get(k) == v for k, v in m5.items()) and a == a5
           and set(s) == set(s5) | newt and set(m) == set(m5) | newm and not newt & newm
           and not (newt | newm) & (set(s5) | set(m5) | a5)
           and all(s[r["phrase"]] == (r["construct"], r["direction"]) for r in add_t)
           and all(m[x["phrase"]] == [(y["copy"], y["construct"], y["direction"]) for y in x["constructs"]] for x in add_m),
           f"the chain's view (readouts_v2, multi_map, table_v4's ambiguous set): table v5's {len(s5)} + {len(m5)} keys "
           f"read as before; each added phrase one new key ({len(newt)} single, {len(newm)} multi)")

        st, detail = check(out)
        ok(st == "OK", f"--check on the written file: {st}")
        with open(out + ".crlf", "wb") as f:
            f.write(raw.replace(b"\n", b"\r\n"))
        ok(check(out + ".crlf")[0] == "OK", "--check on a CRLF copy: OK (LF bytes compared)")
        with open(os.path.join(tmp, "out", "bent.json"), "wb") as f:
            f.write(raw.replace(b'"source": "rsi2-b2"', b'"source": "rsi2-b3"', 1))
        ok(check(os.path.join(tmp, "out", "bent.json"))[0] == "DIFFERENT", "--check on a copy with one byte changed: DIFFERENT")
        ok(check(os.path.join(tmp, "out", "absent.json"))[0] == "MISSING", "--check on an absent file: MISSING")
        ok(raises(lambda: write(out), "exists") and open(out, "rb").read() == raw,
           "write refuses an existing path (new only); the file is unchanged")

        p0 = next(p for _r, p, _n, cs in joined if entered(cs, order))
        v5a = json.loads(json.dumps(v5))
        v5a["table"].append({"construct": order[0], "direction": "SAME_DIRECTION", "phrase": p0, "source": "v5"})
        ok(raises(lambda: build(variant(tmp, "v5-table", v5=v5a)), "not a new store key"),
           "refuses: an added phrase already a table v5 row")
        v5b = json.loads(json.dumps(v5))
        v5b["multi"].append({"phrase": p0, "constructs": [
            {"construct": order[i], "copy": f"c{i + 1}", "direction": "SAME_DIRECTION", "source": "v5"} for i in (0, 1)]})
        ok(raises(lambda: build(variant(tmp, "v5-multi", v5=v5b)), "not a new store key"),
           "refuses: an added phrase already a table v5 multi entry")
        v5c = json.loads(json.dumps(v5))
        v5c["own_name_unused"] = [{"construct": order[0], "phrase": p0}]
        ok(raises(lambda: build(variant(tmp, "v5-own", v5=v5c)), "not a new store key"),
           "refuses: an added phrase already a table v5 own_name_unused phrase")
        one = {order[0]: "ENTERED:SAME_DIRECTION"}
        ok(raises(lambda: table_doc(v5, [(1, "Foo-Bars", 1, one)], order), "not a new store key"),
           "refuses: a phrase that readout_norm changes (not a store key)")
        ok(raises(lambda: table_doc(v5, [(1, "zz new key", 1, one), (2, "zz new key", 1, {order[1]: "ENTERED:SAME_DIRECTION"})],
                                    order), "not a new store key"), "refuses: the same phrase added twice")
        ok(table_doc(v5, [(1, "zz new key", 1, {order[0]: "NOT_ENTERED"})], order) == v5,
           "no ENTERED cell: the table is table v5 unchanged")

        def flip(d):
            d["table"][0]["direction"] = ("OPPOSITE_DIRECTION" if d["table"][0]["direction"] == "SAME_DIRECTION"
                                          else "SAME_DIRECTION")
        for tag, bend in (("a v5 row's direction changed", flip), ("a v5 multi entry dropped", lambda d: d["multi"].pop(0)),
                          ("v5's counts changed", lambda d: d["counts"].update(table_rows=0)),
                          ("a v5 key dropped", lambda d: d.pop("own_name")),
                          ("a key added", lambda d: d.update(extra=1))):
            d = json.loads(text)
            bend(d)
            ok(raises(lambda: unchanged(v5, d), "would change"), f"refuses: {tag} (unchanged())")
        unchanged(v5, doc)
        ok(True, "unchanged() accepts the built table")

        def b2_with(fn):
            x = json.loads(json.dumps(b2))
            fn({e["rank"]: e for e in x["by_phrase"]}, x)
            return x

        e0 = next(e["rank"] for e in sorted(b2["by_phrase"], key=lambda e: e["rank"])
                  if any(v.startswith("ENTERED:") for v in e["cells"].values()))

        def drop_cell(by, _x):
            k = next(k for k, v in by[e0]["cells"].items() if v.startswith("ENTERED:"))
            by[e0]["cells"][k] = "NOT_ENTERED"

        def swap(by, _x):
            by[1]["rank"], by[2]["rank"] = 2, 1

        def unknown(by, _x):
            k = next(iter(by[e0]["cells"]))
            by[e0]["cells"][k] = "ENTERED:BOTH"

        for tag, fn, needle in (("one ENTERED cell fewer (counts other than F1/F4's)", drop_cell, "counts other than"),
                                ("rows changed on one entry (the join)", lambda by, _x: by[1].update(rows=by[1]["rows"] + 1),
                                 "join does not hold"),
                                ("two ranks swapped (the join)", swap, "join does not hold"),
                                ("an entry missing (the ranks)", lambda _by, x: x["by_phrase"].pop(), "ranks are not"),
                                ("a cell value unknown", unknown, "unknown"),
                                ("B2 not COMPLETE", lambda _by, x: x.update(run_status="CAP_REACHED"), "COMPLETE")):
            ok(raises(lambda: build(variant(tmp, "b2-" + str(len(results)), b2=b2_with(fn))), needle), f"refuses: {tag}")
        inv1 = json.loads(json.dumps(inv))
        next(x for x in inv1["phrases"] if x["state"] == "TO_REVIEW")["state"] = "P1_MATCH"
        ok(raises(lambda: join(b2, inv1, order), "P1 match"), "refuses: a P1 match in the inventory (join())")
        ok(raises(lambda: build(variant(tmp, "inv-bytes", inventory=json.dumps(inv, indent=2) + "\n")),
                  "not the inventory B2 judged"), "refuses: an inventory other than the one B2 judged (sha256 LF)")
        v5d = json.loads(json.dumps(v5))
        v5d["rsi2"] = {}
        ok(raises(lambda: build(variant(tmp, "v5-rsi2", v5=v5d)), "already has an rsi2 key"),
           "refuses: a table v5 that already has an rsi2 key")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    ok(not os.path.exists(tmp), "the temp folder is removed")
    n = sum(results)
    print(f"rsi2_table selftest: {n} of {len(results)} checks pass")
    return 0 if n == len(results) else 1


def main(argv=None):
    ap = argparse.ArgumentParser(prog="rsi2_table.py", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", nargs="?", choices=("write", "selftest"),
                    help="write: " + shown(OUT) + " (refuses an existing file); selftest: every check, writing only "
                         "in a temp folder outside the repo")
    ap.add_argument("--check", action="store_true",
                    help="rebuild the table in memory and compare it with " + shown(OUT) + " (LF bytes); "
                         "prints OK, DIFFERENT or MISSING; exit 0 only on OK")
    a = ap.parse_args(argv)
    if a.check == (a.command is not None):
        ap.error("give exactly one of: write, --check, selftest")
    try:
        if a.command == "selftest":
            return selftest()
        if a.command == "write":
            text = write()
            print(f"rsi2_table write: {shown(OUT)} sha256 (LF) {hashlib.sha256(text.encode('utf-8')).hexdigest()}")
            print("rsi2_table write: " + summary(json.loads(text)["rsi2"]["counts"]))
            return 0
        st, detail = check()
        print(f"rsi2_table --check: {st} {detail}")
        return 0 if st == "OK" else 1
    except ValueError as e:
        print(f"rsi2_table: REFUSED {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
