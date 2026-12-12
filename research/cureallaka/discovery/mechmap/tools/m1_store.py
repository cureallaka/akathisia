"""The M1 gated store (HANDOFF-2026-10-27 T4; ruling D-255; store shape (a) of T4's finding 1). $0, offline, no model call.

    py -B discovery/mechmap/tools/m1_store.py build       # store/m1/ and runs/M1/engine/expression.json (T8 only)
    py -B discovery/mechmap/tools/m1_store.py --selftest  # fixtures only (tools/fixtures/m1_store/)

T8 then runs engine v8 with `--r3 store/m1 --run M1/engine` (no wrapper: the run id places v8's outputs, T4 finding 3).
v8 reads only statements-b.jsonl, entities.jsonl and gate.jsonl of a store (T4 finding 1); store/m1 holds:
  statements-b.jsonl  store/rsi11's lines byte for byte, read as bytes, never through rsi10_store's or rsi2_store's loaders
                      (D-250), minus T1's date-gated stmt_ids (runs/M1/preconditions.json; R6; none at T1);
  entities.jsonl      store/rsi11's, byte for byte;
  gate.jsonl          one row per statement line, in stmt_id order, in store/r3f's row form (tools/r3f_gate.py:96-122):
                      - a line T2 did not track (no candidate label) must be byte-identical to store/r3f's line of the
                        same stmt_id; it carries store/r3f's gate row unchanged;
                      - a tracked PROPOSAL line is NOT_JUDGED (PROPOSAL), source M1 (D-251);
                      - a judged line takes T7's final_state by item_id (runs/M1/gate/verdicts.jsonl, B3's rows), source
                        M1, or M1_S when seat S answered (r3f_gate.py:48-49), with the problems and the verdicts triple
                        (r3c_gate.py:158-160); a row that says NOT_JUDGED with reason CAP stays NOT_JUDGED (CAP);
  manifest.json       inputs' and outputs' sha256 and the counts (v8 never reads it).
E1 (D-255): runs/P5Q/expression.json is copied byte for byte to runs/M1/engine/expression.json, only when its sha256 is
EXPRESSION_SHA256. The ids and places that record lacks pass the context rule unfiltered; v8 counts them (T11 discloses).
Q1 (D-255): no quarantine is written or copied; work/store-m1/ stays absent, so v8 has no unmapped-readout rows.
build refuses, writing nothing, unless runs/M1/gate/run.json says DONE and every judged item has exactly one verdict row
(CLEARED, NOT_CLEARED or NOT_JUDGED:CAP); on any input hash, count, label or byte mismatch; on a privacy-gate key
(rsi10_store.IDENTITY_KEYS, read by ast) in an output; and when an output exists and differs (an equal one is kept).
"""
import ast
import hashlib
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
FIXTURES = os.path.join(HERE, "fixtures", "m1_store")
RSI10_STORE = os.path.join(HERE, "rsi10_store.py")  # IDENTITY_KEYS, read by ast, never imported

EXPRESSION_SHA256 = "ce0e4f6e9b67c13f7e91171efbaa9047725ba10cbcac3e786365efea44f1400d"  # D-255 E1: runs/P5Q/expression.json
SRC = {  # input -> path under MM
    "rsi11_statements": "store/rsi11/statements-b.jsonl",
    "rsi11_entities": "store/rsi11/entities.jsonl",
    "rsi11_manifest": "store/rsi11/manifest.json",
    "r3f_statements": "store/r3f/statements-b.jsonl",
    "r3f_gate": "store/r3f/gate.jsonl",
    "items": "runs/M1/gate/items.jsonl",
    "verdicts": "runs/M1/gate/verdicts.jsonl",
    "run": "runs/M1/gate/run.json",
    "preconditions": "runs/M1/preconditions.json",
    "expression": "runs/P5Q/expression.json",
}
FIXTURE = {  # input -> file under FIXTURES
    "rsi11_statements": "rsi11-statements-b.jsonl",
    "rsi11_entities": "rsi11-entities.jsonl",
    "rsi11_manifest": "rsi11-manifest.json",
    "r3f_statements": "r3f-statements-b.jsonl",
    "r3f_gate": "r3f-gate.jsonl",
    "items": "items.jsonl",
    "verdicts": "verdicts.jsonl",
    "run": "run.json",
    "preconditions": "preconditions.json",
    "expression": "expression.json",
}
OUT = {  # output -> path under MM; written in this order, the manifest last
    "statements": "store/m1/statements-b.jsonl",
    "entities": "store/m1/entities.jsonl",
    "gate": "store/m1/gate.jsonl",
    "expression": "runs/M1/engine/expression.json",
    "manifest": "store/m1/manifest.json",
}
BLOCKS = {"rsi1": "RSI1_CANDIDATE", "rsi2": "RSI2_CANDIDATE", "rsi3": "RSI3_CANDIDATE", "rsi4": "RSI4_CANDIDATE",
          "rsi6": "RSI6_CANDIDATE", "rsi10": "RSI10_CANDIDATE", "rsi11": "RSI11_CANDIDATE"}  # T2's seven blocks
EXPECT = {"rsi11_lines": 2527, "dategate_excluded": 0, "store_lines": 2527, "carried": 1907, "tracked": 620,
          "judged": 608, "proposal": 12}  # T1, T2 and T4 finding 2
SOURCE = "M1"
VERDICT_STATES = ("CLEARED", "NOT_CLEARED")


class Refused(Exception):
    """An input build will not build from; nothing is written."""


def sha(b):
    return hashlib.sha256(b).hexdigest()


def lf(b):
    return b.replace(b"\r\n", b"\n")


def file_text(rows):
    """items.py:67-68 (the form store/r3f/gate.jsonl is in)."""
    return "".join(json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n" for r in rows)


def has_s(v):
    """r3f_gate.py:48-49 (engine/v2/graph2.py has_s_answer)."""
    return isinstance(v.get("s"), dict) and bool(v["s"].get("verdict"))


def verdicts_triple(v):
    """r3c_gate.py:158-160."""
    j2 = v.get("j2") or {}
    return [(v.get("j1") or {}).get("raw"), "FILTERED" if j2.get("filtered") else j2.get("raw"), (v.get("s") or {}).get("raw")]


def jsonl_lines(b, what):
    """[(line bytes, record)] of a JSONL file read as bytes: LF only, a final LF, no blank line."""
    if b"\r" in b:
        raise Refused(f"{what} has a CR")
    if b and not b.endswith(b"\n"):
        raise Refused(f"{what} does not end with LF")
    out = []
    for k, x in enumerate(b.split(b"\n")[:-1] if b else []):
        if not x.strip():
            raise Refused(f"{what} has a blank line ({k + 1})")
        out.append((x, json.loads(x.decode("utf-8"))))
    return out


def by_stmt(lines, what):
    m = {}
    for x, r in lines:
        sid = r.get("stmt_id")
        if not isinstance(sid, str) or sid in m:
            raise Refused(f"{what}: a stmt_id is missing or repeated ({sid!r})")
        m[sid] = (x, r)
    return m


def candidate_labels(rec):
    return sorted(lab for blk, lab in BLOCKS.items() if isinstance(rec.get(blk), dict) and rec[blk].get("label") == lab)


def identity_keys():
    """rsi10_store.IDENTITY_KEYS (the privacy gate's list), read by ast."""
    with open(RSI10_STORE, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "IDENTITY_KEYS" for t in node.targets):
            return {n.value for n in ast.walk(node.value) if isinstance(n, ast.Constant) and isinstance(n.value, str)}
    raise Refused("rsi10_store.py has no module-level IDENTITY_KEYS")


def keys_of(o, acc):
    if isinstance(o, dict):
        for k, v in o.items():
            acc.add(k)
            keys_of(v, acc)
    elif isinstance(o, list):
        for v in o:
            keys_of(v, acc)
    return acc


def tool_sha256():
    with open(os.path.abspath(__file__), "rb") as f:
        return sha(lf(f.read()))


def build(read, expect=EXPECT, expression_sha256=EXPRESSION_SHA256):
    """({OUT key: bytes}, manifest) from read(input) -> bytes or None (absent). Raises Refused; writes nothing."""
    b = {k: read(k) for k in SRC}
    for k in SRC:
        if b[k] is None:
            raise Refused(f"{SRC[k]} is absent")
    status = json.loads(b["run"].decode("utf-8")).get("status")
    if status != "DONE":
        raise Refused(f"{SRC['run']} status is {status!r}, not DONE")
    files = {f["file"]: f for f in json.loads(b["rsi11_manifest"].decode("utf-8"))["files"]}
    for k, fn in (("rsi11_statements", "statements-b.jsonl"), ("rsi11_entities", "entities.jsonl")):
        f = files.get(fn) or {}
        if f.get("sha256") != sha(b[k]) or f.get("bytes") != len(b[k]):
            raise Refused(f"{SRC[k]} is not its manifest's (sha256 or bytes)")
    pre = json.loads(b["preconditions"].decode("utf-8"))
    if pre["store"]["manifest_sha256"] != sha(lf(b["rsi11_manifest"])):
        raise Refused(f"{SRC['rsi11_manifest']} is not the one T1 tested ({SRC['preconditions']} store)")
    gated = set(pre["dategate"]["excluded_stmt_ids"])
    if pre["dategate"]["excluded"] != len(gated):
        raise Refused(f"{SRC['preconditions']} dategate.excluded is not the length of its stmt_id list")
    if sha(b["expression"]) != expression_sha256:
        raise Refused(f"{SRC['expression']} sha256 is {sha(b['expression'])}, not the pinned {expression_sha256} (D-255 E1)")

    lines = jsonl_lines(b["rsi11_statements"], SRC["rsi11_statements"])
    rsi = by_stmt(lines, SRC["rsi11_statements"])
    if gated - set(rsi):
        raise Refused(f"{len(gated - set(rsi))} date-gated stmt_ids are not store/rsi11 lines")
    kept = [(x, r) for x, r in lines if r["stmt_id"] not in gated]
    entities = [r for _, r in jsonl_lines(b["rsi11_entities"], SRC["rsi11_entities"])]

    tracked = [r for _, r in jsonl_lines(b["items"], SRC["items"])]
    item_of = {}
    for t in tracked:
        if t.get("stmt_id") in item_of or not isinstance(t.get("item_id"), str):
            raise Refused(f"{SRC['items']}: a stmt_id is repeated or an item_id is missing ({t.get('stmt_id')!r})")
        item_of[t["stmt_id"]] = t
    if len({t["item_id"] for t in tracked}) != len(tracked):
        raise Refused(f"{SRC['items']}: an item_id is repeated")
    cand = {r["stmt_id"] for _, r in kept if candidate_labels(r)}
    if set(item_of) != cand:
        raise Refused(f"T2's tracked items ({len(item_of)}) are not the store's candidate lines ({len(cand)}): "
                      f"{len(set(item_of) - cand)} not candidates, {len(cand - set(item_of))} untracked")
    for t in tracked:
        rec = rsi[t["stmt_id"]][1]
        ct = rec["labels"]["claim_type"]
        if ct not in ("FINDING", "PROPOSAL") or t.get("claim_type") != ct or t.get("judged") is not (ct == "FINDING") \
                or sorted(t.get("blocks") or []) != candidate_labels(rec):
            raise Refused(f"{t['item_id']}: its claim type, judged flag or blocks are not its store line's")
    judged = {t["item_id"]: t for t in tracked if t["judged"] is True}

    by_item = {}
    for _, v in jsonl_lines(b["verdicts"], SRC["verdicts"]):
        iid = v.get("item_id")
        if iid not in judged:
            raise Refused(f"a verdict row is for {iid!r}, not a judged M1 item")
        if iid in by_item:
            raise Refused(f"{iid} has two verdict rows")
        if v.get("stmt_id") != judged[iid]["stmt_id"]:
            raise Refused(f"{iid}: the verdict row's stmt_id is not its tracked row's")
        st = v.get("final_state")
        if st not in VERDICT_STATES and not (st == "NOT_JUDGED" and v.get("reason") == "CAP"):
            raise Refused(f"{iid}: final_state {st!r} is not CLEARED, NOT_CLEARED or NOT_JUDGED:CAP")
        by_item[iid] = v
    missing = sorted(set(judged) - set(by_item))
    if missing:
        raise Refused(f"{len(missing)} judged items have no verdict row (first {missing[0]})")

    r3f = by_stmt(jsonl_lines(b["r3f_statements"], SRC["r3f_statements"]), SRC["r3f_statements"])
    r3f_gate = by_stmt(jsonl_lines(b["r3f_gate"], SRC["r3f_gate"]), SRC["r3f_gate"])
    rows, carried = [], 0
    for x, rec in sorted(kept, key=lambda p: p[1]["stmt_id"]):
        sid = rec["stmt_id"]
        t = item_of.get(sid)
        if t is None:
            if sid not in r3f or r3f[sid][0] != x:
                raise Refused(f"{sid}: an untracked line that is not byte-identical to store/r3f's line")
            if sid not in r3f_gate:
                raise Refused(f"{sid}: no store/r3f gate row")
            gx, g = r3f_gate[sid]
            if file_text([g]).encode("utf-8") != gx + b"\n":
                raise Refused(f"{sid}: its store/r3f gate row is not in file_text form")
            rows.append(dict(g))
            carried += 1
            continue
        if t["judged"] is not True:
            rows.append({"stmt_id": sid, "source": SOURCE, "outcome": "NOT_JUDGED", "reason": "PROPOSAL", "problems": None})
            continue
        v = by_item[t["item_id"]]
        if v["final_state"] == "NOT_JUDGED":
            rows.append({"stmt_id": sid, "source": SOURCE, "outcome": "NOT_JUDGED", "reason": "CAP", "problems": None})
            continue
        rows.append({"stmt_id": sid, "source": SOURCE + "_S" if has_s(v) else SOURCE, "outcome": v["final_state"],
                     "reason": None, "problems": v.get("problems"), "verdicts": verdicts_triple(v)})

    outs = {"statements": b"".join(x + b"\n" for x, _ in kept), "entities": b["rsi11_entities"],
            "gate": file_text(rows).encode("utf-8"), "expression": b["expression"]}
    tally = {}
    for r in rows:
        k = f"{r['source']}:{r['outcome']}" + (":" + r["reason"] if r.get("reason") else "")
        tally[k] = tally.get(k, 0) + 1
    counts = {"rsi11_lines": len(lines), "dategate_excluded": len(gated), "store_lines": len(kept), "carried": carried,
              "tracked": len(tracked), "judged": len(judged), "proposal": len(tracked) - len(judged),
              "verdict_rows": len(by_item), "gate_rows": len(rows), "by_source_outcome": dict(sorted(tally.items()))}
    for k, want in expect.items():
        if counts[k] != want:
            raise Refused(f"count {k} is {counts[k]}, expected {want}")
    if counts["gate_rows"] != counts["store_lines"] or counts["carried"] + counts["tracked"] != counts["store_lines"]:
        raise Refused("the gate rows are not one per statement line")
    manifest = {
        "schema": "mechmap/store-m1/v1", "brief": "discovery/mechmap/HANDOFF-2026-10-27.md T4, T8",
        "rulings": ["D-247 R3", "D-247 R6", "D-250", "D-251", "D-255"], "shape": "a", "base": "store/rsi11",
        "tool": "discovery/mechmap/tools/m1_store.py", "tool_sha256": tool_sha256(),
        "engine": "engine/v8/run.py --r3 store/m1 --run M1/engine", "run_status": status,
        "inputs_sha256": {SRC[k]: sha(b[k]) for k in SRC},
        "files": [{"file": OUT[k].rsplit("/", 1)[1], "bytes": len(outs[k]), "lines": outs[k].count(b"\n"),
                   "sha256": sha(outs[k])} for k in ("statements", "entities", "gate")],
        "expression": {"source": SRC["expression"], "target": OUT["expression"], "bytes": len(outs["expression"]),
                       "sha256": sha(outs["expression"])},
        "quarantine": None, "counts": counts}
    outs["manifest"] = (json.dumps(manifest, indent=1, sort_keys=True, ensure_ascii=True) + "\n").encode("utf-8")
    bad = (keys_of([r for _, r in kept] + entities + rows, set()) | keys_of(manifest, set())) & identity_keys()
    if bad:
        raise Refused(f"an output holds a privacy-gate key: {sorted(bad)}")
    return outs, manifest


def disk_reader(root, paths, over=None):
    def read(k):
        if over and k in over:
            return over[k]
        p = os.path.join(root, *paths[k].split("/"))
        if not os.path.exists(p):
            return None
        with open(p, "rb") as f:
            return f.read()
    return read


def write(outs, root=MM):
    """Writes the outputs under root; refuses (writing nothing) when one exists and differs. WRITTEN or UNCHANGED."""
    paths = {k: os.path.join(root, *OUT[k].split("/")) for k in OUT}
    same = set()
    for k, p in paths.items():
        if os.path.exists(p):
            with open(p, "rb") as f:
                if f.read() != outs[k]:
                    raise Refused(f"{OUT[k]} exists and differs")
            same.add(k)
    if len(same) == len(paths):
        return "UNCHANGED"
    for k in OUT:
        if k not in same:
            os.makedirs(os.path.dirname(paths[k]), exist_ok=True)
            with open(paths[k], "wb") as f:
                f.write(outs[k])
    return "WRITTEN"


def edit_line(b, sid, old, new):
    """b with one same-length edit inside the line of stmt_id sid."""
    out = []
    for x in b.split(b"\n"):
        if x and json.loads(x).get("stmt_id") == sid:
            assert old in x and len(old) == len(new)
            x = x.replace(old, new, 1)
        out.append(x)
    return b"\n".join(out)


def drop_line(b, key, value):
    return b"".join(x + b"\n" for x in b.split(b"\n")[:-1] if json.loads(x).get(key) != value)


def selftest():
    with open(os.path.join(FIXTURES, "expected.json"), encoding="utf-8") as f:
        exp = json.load(f)
    fx = disk_reader(FIXTURES, FIXTURE)
    fails, n = [], [0]

    def check(cond, what):
        n[0] += 1
        if not cond:
            fails.append(what)

    def run(over=None):
        return build(disk_reader(FIXTURES, FIXTURE, over), expect=exp["expect"], expression_sha256=exp["expression_sha256"])

    def refuses(over, needle, what):
        try:
            run(over)
        except Refused as e:
            check(needle in str(e), f"{what}: refused for another reason ({e})")
            return
        check(False, f"{what}: built")

    def fixture(fn):
        with open(os.path.join(FIXTURES, fn), "rb") as f:
            return f.read()

    outs, man = run()
    gate = [json.loads(x) for x in outs["gate"].decode("utf-8").splitlines()]
    check(outs["statements"] == fixture("expected-statements-b.jsonl"), "statements: rsi11's lines byte for byte minus the date-gated")
    check(outs["entities"] == fx("rsi11_entities"), "entities: rsi11's byte for byte")
    check(outs["gate"] == fixture("expected-gate.jsonl"), "gate.jsonl: the hand-written rows")
    check(man["counts"] == exp["counts"], f"counts {man['counts']}")
    r3f_rows = {json.loads(x)["stmt_id"]: x for x in fx("r3f_gate").split(b"\n") if x}
    carried = [r for r in gate if r["source"] not in exp["sources"]["judged"]]
    check(sorted({r["source"] for r in carried}) == exp["sources"]["carried"]
          and all(file_text([r]).encode("utf-8") == r3f_rows[r["stmt_id"]] + b"\n" for r in carried),
          "source 1: the carried lines hold store/r3f's rows byte for byte")
    check({r["source"] for r in gate if r["outcome"] in VERDICT_STATES and r["source"] in exp["sources"]["judged"]}
          == {"M1", "M1_S"}, "source 2: T7's verdicts as M1 and M1_S")
    check([r["stmt_id"] for r in gate if r.get("reason") == "PROPOSAL" and r["source"] == SOURCE] == ["s05"],
          "source 3: the tracked PROPOSAL line is NOT_JUDGED (PROPOSAL)")
    check([r["stmt_id"] for r in gate if r.get("reason") == "CAP"] == ["s07"], "a NOT_JUDGED:CAP verdict row stays NOT_JUDGED (CAP)")
    check("s08" not in {r["stmt_id"] for r in gate} and b'"s08"' not in outs["statements"], "the date-gated line is left out")
    check(outs["expression"] == fx("expression") and man["expression"]["sha256"] == exp["expression_sha256"],
          "E1: the expression record is copied byte for byte")
    check(man["quarantine"] is None and man["engine"].endswith("--r3 store/m1 --run M1/engine"), "Q1 and the engine entry")
    check(json.loads(outs["manifest"]) == man and [f["sha256"] for f in man["files"]]
          == [sha(outs[k]) for k in ("statements", "entities", "gate")], "manifest: the outputs' sha256")
    ident = identity_keys()
    check(len(ident) > 0 and not keys_of(man, set()) & ident and not keys_of(gate, set()) & ident, "no privacy-gate key in the outputs")
    fk = set()
    for fn in sorted(os.listdir(FIXTURES)):
        for x in fixture(fn).splitlines() if fn.endswith(".jsonl") else [fixture(fn)]:
            keys_of(json.loads(x), fk)
    check(not fk & ident, "no privacy-gate key in the fixtures")
    check(EXPECT["carried"] + EXPECT["tracked"] == EXPECT["store_lines"] == EXPECT["rsi11_lines"] - EXPECT["dategate_excluded"]
          and EXPECT["judged"] + EXPECT["proposal"] == EXPECT["tracked"], "EXPECT adds up (T2's 620 = 608 + 12)")

    refuses({"r3f_statements": edit_line(fx("r3f_statements"), "s09", b'"100009"', b'"100019"')},
            "not byte-identical", "a byte changed in a carried line (store/r3f side)")
    refuses({"rsi11_statements": edit_line(fx("rsi11_statements"), "s01", b'"100001"', b'"100011"')},
            "is not its manifest's", "a byte changed in a store/rsi11 line")
    refuses({"rsi11_entities": fx("rsi11_entities").replace(b'"E1"', b'"E9"')}, "is not its manifest's", "a byte changed in an entity")
    refuses({"verdicts": drop_line(fx("verdicts"), "item_id", "M1-000000000006")}, "have no verdict row", "a missing verdict")
    e = fx("expression")
    refuses({"expression": e[:-2] + bytes([e[-2] ^ 1]) + e[-1:]}, "not the pinned", "one changed byte in the expression record")
    refuses({"run": b'{"status": "CAP_REACHED"}\n'}, "not DONE", "run.json CAP_REACHED")
    refuses({"run": b'{"status": "RUNNING"}\n'}, "not DONE", "run.json RUNNING")
    refuses({"run": None}, "is absent", "no run.json")
    refuses({"verdicts": None}, "is absent", "no verdicts.jsonl")
    v = fx("verdicts").split(b"\n")
    refuses({"verdicts": fx("verdicts") + v[0] + b"\n"}, "two verdict rows", "a repeated verdict row")
    refuses({"verdicts": fx("verdicts").replace(b'"final_state": "NOT_CLEARED"', b'"final_state": "ABSTAINED"', 1)},
            "is not CLEARED", "a final_state outside the rule")
    refuses({"verdicts": fx("verdicts").replace(b'"reason": "CAP"', b'"reason": "XYZ"')}, "is not CLEARED", "NOT_JUDGED without CAP")
    refuses({"verdicts": fx("verdicts") + b'{"final_state": "CLEARED", "item_id": "M1-000000000005", "stmt_id": "s05"}\n'},
            "not a judged M1 item", "a verdict row for the PROPOSAL item")
    refuses({"verdicts": edit_line(fx("verdicts"), "s03", b'"stmt_id": "s03"', b'"stmt_id": "s02"')},
            "stmt_id is not its tracked", "a verdict row on another stmt_id")
    refuses({"items": drop_line(fx("items"), "stmt_id", "s10")}, "not the store's candidate lines", "a candidate line T2 did not track")
    refuses({"items": fx("items").replace(b'"judged": false', b'"judged": true')}, "judged flag", "a PROPOSAL item marked judged")
    refuses({"r3f_gate": drop_line(fx("r3f_gate"), "stmt_id", "s01")}, "no store/r3f gate row", "a carried line without a store/r3f row")
    refuses({"preconditions": fx("preconditions").replace(b'"s08"', b'"s99"')}, "not store/rsi11 lines", "an unknown date-gated id")
    refuses({"rsi11_manifest": fx("rsi11_manifest") + b"\n"}, "is not the one T1 tested", "a store manifest T1 did not test")
    try:
        build(fx, expect=dict(exp["expect"], tracked=7), expression_sha256=exp["expression_sha256"])
        check(False, "a count other than EXPECT: built")
    except Refused as e2:
        check("count tracked" in str(e2), f"a count other than EXPECT: {e2}")

    with tempfile.TemporaryDirectory() as tmp:
        check(write(outs, tmp) == "WRITTEN" and all(open(os.path.join(tmp, *OUT[k].split("/")), "rb").read() == outs[k] for k in OUT),
              "write: every output under its path")
        check(write(outs, tmp) == "UNCHANGED", "write: an equal rebuild is kept")
        g = os.path.join(tmp, *OUT["gate"].split("/"))
        with open(g, "ab") as f:
            f.write(b"\n")
        try:
            write(outs, tmp)
            check(False, "write: a differing output was overwritten")
        except Refused as e3:
            check("exists and differs" in str(e3), f"write: {e3}")
    for w in fails:
        print("FAIL", w)
    print(f"m1_store selftest {'PASS' if not fails else 'FAIL'} ({n[0] - len(fails)}/{n[0]} cases)")
    return 0 if not fails else 1


def main():
    a = sys.argv[1:]
    if a == ["--selftest"]:
        sys.exit(selftest())
    if a == ["build"]:
        try:
            outs, man = build(disk_reader(MM, SRC))
            state = write(outs)
        except Refused as e:
            print("m1_store build REFUSED: " + str(e))
            sys.exit(1)
        c = man["counts"]
        print(f"m1_store build {state}: store/m1 lines {c['store_lines']} carried {c['carried']} tracked {c['tracked']} "
              f"judged {c['judged']} proposal {c['proposal']}; {json.dumps(c['by_source_outcome'])}; expression "
              f"{man['expression']['sha256']}")
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
