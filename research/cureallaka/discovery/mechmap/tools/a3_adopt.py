"""mechmap A3 adoption (discovery/mechmap/HANDOFF-2026-10-21.md T1; owner D-144, orchestrator D-146, D-147): store/a3
becomes the cycle baseline, a sha256-verified copy of the measured bytes (MM/work/a3/a3-1/run1), never a fresh build.

  py -B discovery/mechmap/tools/a3_adopt.py write            store/a3/{rsi6,rsi8b,rsi9,rsi10}/ (15 files) + manifest.json
  py -B discovery/mechmap/tools/a3_adopt.py --check          write's checks, the committed store/a3 against them, then a
                                                             rebuild into the first free work/a3/a3-1/run<k> (k 3-9)
                                                             compared on the 19 P4 hashes
  py -B discovery/mechmap/tools/a3_adopt.py metrics          runs/A3/metrics.json + runs/A3/REPORT.md (brief P5)
  py -B discovery/mechmap/tools/a3_adopt.py metrics --check  both regenerated in memory, compared byte for byte
  py -B discovery/mechmap/tools/a3_adopt.py selftest         write and metrics into a temp folder outside the repo (removed
                                                             after), their refusals and checks; prints counts

- write (brief P2): copies run1 only after sha256(run1) == sha256(run2) == runs/A3/m3-1.json's determinism pin for each of
  the 19 P4 files (the 4 it does not copy included); refuses if a3_store.py / a3_pool.py differ from m3-1's tools_sha256;
  checks m3-1's 9 inputs, the tag rsi-10-final's store/rsi10 blobs, the chain tools against store/rsi10's tools_sha256,
  the counts, the logical-path pins and the identity keys, all in memory; then creates store/a3 (exist_ok False) and
  writes each file new-only (mode x).
- metrics (brief P5, rsi-v1 dev_metrics against store/rsi10): M1 counts and quarantine by reason; M2 rsi1_store.m2() for
  the 3 gained beside the baseline share (n = 3 reported, not a gate); M3 each lost and changed id with its class,
  recomputed from the committed files, failing on any id outside its class or any id set unequal to m3-1's; M4 $0.
- Integrity compares LF-normalised bytes (core.autocrlf is true; the run1 files hold no CR; D-147 (4)).

P4 closed for the whole process: a3's P1 hook and the no-network hook are installed below before any chain import, and
M2's one chain stage applies a3_pool.patch_chain. Offline, $0, no request; outputs hold counts, ids and sha256 only.
"""
import ast
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import a3_pool as P  # noqa: E402  (installs nothing on import)

P.install_hook("a3-1")  # brief §0 rule 9: a3's P1 hook, then no network, before any chain import
P.install_no_network()

import a3_store as S  # noqa: E402  (installs nothing on import: dumps, write_new, hashes, run_root, LOGICAL)
import a3_m3 as M  # noqa: E402  (installs nothing on import: compare_rows, Ref, drug_ids, run_id, first_marker, key_hits)

VERSION = "a3-adopt/v1"
BRIEF = "discovery/mechmap/HANDOFF-2026-10-21.md"
VARIANT = "a3-1"
MM = P.MM
STORE_A3 = ("store", "a3")
RUNS_A3 = ("runs", "A3")
M3_PATH = os.path.join(MM, "runs", "A3", "m3-1.json")
COMPARE_PATH = os.path.join(P.WORK, VARIANT, "compare.json")
REVIEW = "registry/review-a3-2026-10-21.json"
# AD-T's pins (brief LOG, T1 s1): sha256 of the LF bytes
M3_SHA = "6d8d6d46767266712d30960c5a684a2ea0e037b6ba4d9067ea646a50094b806d"
COMPARE_SHA = "dc04da54fa9ae82093a7ff786244541d8ae1da7ec3f4ccd65a27d266617edd68"
TAG, TAG_COMMIT = "rsi-10-final", "3d92d00d77a5befbc506fdb9429e57d03bf6ce35"
TAG_BLOBS = {"statements-b.jsonl": "879b309b88afd7f1826e9cbd96c95fd9f5a8d8e017ec830f7310f36dcc1a049d",
             "entities.jsonl": "39dcb8215c50c29012bcaa292cc37d5c06436121b78e34adc19f0f502156c2fb",
             "manifest.json": "ef1155015707049625625f1c0b0fd6e8ca6daf3b791d370c9931e8eccb70c577"}
# brief F1, F5 and m3-1's counts
P4_FILES, COPIED, TOTAL_BYTES, LARGEST = 19, 15, 10916898, 2629110
U_SHA, U_DRUGS = "c26d82f9d5706e11596032eb2c474d58df4b091154d0657c4a563f58d3d8da56", 242
COUNTS = {"a3": {"statements": 2140, "entities": 824, "drug_entities": 163},
          "baseline": {"statements": 2172, "entities": 830, "drug_entities": 169}}
BUILD_STATUS = "STOPS_RECORDED"
LOST, CHANGED = "DRUG_ID_LOST_OUTSIDE_U", "RSI4_V6_ENDS_ONLY"
CLASSES = {LOST: "the statement has a DRUG end (store/rsi10 entities) and every DRUG end is outside pool U and absent "
                 "from store/a3/rsi10 entities",
           CHANGED: "only the top-level field rsi4 differs, and inside it only v6_ends (D-143)"}
P4_CLOSED = ("[…] swaps the registered lift for "
             "rsi5_scope, a3_pool.py:325)")
PROSE = (
    "## Notes",
    "",
    "- Authority: D-144 (maintainer-delegated) chooses ADOPT a3-1 of registry/review-a3-2026-10-21.json A3R-2. rsi-v1's",
    "  adoption rule (M1 improves) is not met; the adoption stands on D-144, an evaluation-layer separation under D-081.",
    "- store/a3 is a sha256-verified copy of work/a3/a3-1/run1 (run1 == run2 == runs/A3/m3-1.json's pin), never a fresh",
    "  build; its rebuild is `py -B discovery/mechmap/tools/a3_adopt.py --check`. Later cycles compose on store/a3/rsi10.",
    "- M3 is recomputed from the committed files; the tool fails on any id outside its class or any id set unequal to",
    "  m3-1's. Losses are an upper bound for an online rebuild (m3-1 bounds).",
    "- M2: n = 3 is reported, not a gate. M4: $0, no request, no model call; loop points come from the ledger.",
)
_CHAIN = {}


def fail(msg):
    sys.exit("a3_adopt: " + msg)


def sha(b):
    return P.sha_bytes(b)


def lf(path):
    with open(path, "rb") as f:
        return f.read().replace(b"\r\n", b"\n")


def mm(rel):
    return os.path.join(MM, *rel.split("/"))


def shown(path):
    """A path under MM by its logical name; any other (the self-test's temp folder) as it is."""
    return S.rel_mm(path) if P.under(path, MM) else path


def git(*a):
    p = subprocess.run(("git",) + a, cwd=P.ROOT, capture_output=True)
    if p.returncode:
        fail(f"git {' '.join(a)}: exit {p.returncode}")
    return p.stdout


def lines(b):
    return sum(1 for x in b.split(b"\n") if x.strip())


def parse_rows(b, key):
    """{key value: (line bytes, record)} of JSONL bytes already read (a3_m3.read_rows over bytes)."""
    rows = {}
    for raw in b.split(b"\n"):
        if raw.strip():
            r = json.loads(raw)
            rows[r[key]] = (raw, r)
    return rows


def differing(a, b):
    return sorted((set(a) ^ set(b)) | {p for p in set(a) & set(b) if a[p] != b[p]})


def tri(b, a):
    return [b, a, a - b]


def ast_set(path, var="IDENTITY_KEYS"):
    with open(path, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == var for t in node.targets):
            v = node.value
            if isinstance(v, ast.Call) and getattr(v.func, "id", None) in ("frozenset", "set") and len(v.args) == 1:
                v = v.args[0]
            return frozenset(ast.literal_eval(v))
    fail(f"{var} not found in {os.path.basename(path)}")


def identity_keys():
    """The privacy gate's IDENTITY_KEYS | rsi10_store.py's, both read by ast, never imported (brief §0 rule 8)."""
    return ast_set(M.GATE) | ast_set(os.path.join(HERE, "rsi10_store.py"))


def key_hits_file(p, b, keys):
    if p.endswith(".jsonl"):
        return [h for i, raw in enumerate(x for x in b.split(b"\n") if x.strip())
                for h in M.key_hits(json.loads(raw), keys, f"{p}[{i}]")]
    return M.key_hits(json.loads(b), keys, p)


def store_counts(st_b, en_b):
    st, en = parse_rows(st_b, "stmt_id"), parse_rows(en_b, "id")
    c = {"statements": len(st), "entities": len(en), "drug_entities": len(M.drug_ids(en))}
    return c, lines(st_b) == len(st) and lines(en_b) == len(en)


def store_pins(doc):
    """(key, sha256) of every 64-hex value under a store/ key, anywhere in a manifest."""
    if isinstance(doc, dict):
        for k, v in doc.items():
            if isinstance(v, str) and str(k).startswith("store/") and re.fullmatch(r"[0-9a-f]{64}", v):
                yield k, v
            yield from store_pins(v)
    elif isinstance(doc, list):
        for v in doc:
            yield from store_pins(v)


def logical_pins(data):
    """The logical paths (PLAN §1): a run1 stage manifest names a copied stage as store/<stage>/; each such pin must be
    the run1 file. Returns (pins checked, the ones that are not run1's)."""
    n, bad = 0, []
    for s in S.STAGES:
        for k, v in store_pins(json.loads(data[s + "/manifest.json"])):
            m = re.fullmatch(r"store/(rsi6|rsi8b|rsi9|rsi10)/(.+)", k)
            if m:
                n += 1
                p = m.group(1) + "/" + m.group(2)
                if p not in data or sha(data[p]) != v:
                    bad.append(f"{s}/manifest.json {k}")
    return n, bad


# ---------------------------------------------------------------- write (brief P2, P4)
def entry(f, b):
    e = {"file": f, "bytes": len(b), "sha256": sha(b)}
    if f.endswith(".jsonl"):
        e["lines"] = lines(b)
    return e


def manifest(m3, pins, data, rest, a3c, bc, chain, n_lp, review_sha):
    return {
        "schema": "mechmap/a3-adopted/v1",
        "decision": {"id": "D-144", "date": "2026-10-21", "choice": "ADOPT a3-1", "rulings": ["D-146", "D-147"]},
        "review": {"file": REVIEW, "decision": "A3R-2", "sha256": review_sha},
        "brief": BRIEF + " T2",
        "variant": VARIANT,
        "replaces": {"cycle_baseline": "store/rsi10",
                     "drug_pool": "rsi5_guard.P4_CLOSED_FILES[0] -> registry/drug-universe-v1.json",
                     "lift": "D-035's interim ruling, withdrawn for every new build"},
        "base": "store/a3/rsi10",
        "logical_paths": {"store/a3/" + s: "/".join(S.LOGICAL[s]) for s in S.STAGES},
        "stages": {s: [entry(p.split("/", 1)[1], data[p]) for p in sorted(data) if p.split("/")[0] == s]
                   for s in S.STAGES},
        "p4": {"pins": {"file": "runs/A3/m3-1.json", "key": "determinism.sha256", "sha256": M3_SHA},
               "compare": {"file": "work/a3/a3-1/compare.json", "sha256": COMPARE_SHA, "identical": True},
               "files": len(pins), "copied": len(data), "run1_equals_run2_equals_pin": True,
               "build_status": [BUILD_STATUS] * 2, "not_copied": [{"file": p, "sha256": pins[p]} for p in rest],
               "run1_manifest_store_pins_equal_run1": n_lp},
        "pool": {"file": "registry/drug-universe-v1.json", "sha256": U_SHA, "drugs": U_DRUGS},
        "tools_sha256": {"build": {t: P.sha_lf(os.path.join(HERE, t)) for t in S.A3_TOOLS},
                         "chain": dict(sorted(chain.items())),
                         "writer": {"a3_adopt.py": P.sha_lf(os.path.abspath(__file__))}},
        "inputs_sha256": dict(sorted(m3["inputs_sha256"].items())),
        "counts": {"files": len(data), "bytes": sum(len(b) for b in data.values()),
                   "largest": max(len(b) for b in data.values()), "a3": a3c, "baseline": bc,
                   "m3_1": {k: m3["statements"][k]["n"] for k in ("lost", "changed", "gained")}},
        "p4_closed": P4_CLOSED,
        "inert": "new paths only (brief P1, P6): no other store replaced, no registered file or review edited",
    }


def verify():
    """Every check of write (brief P2), in memory: (manifest doc, {path under run1: bytes} of the 15, the 19 pins)."""
    errs = []

    def need(cond, what):
        if not cond:
            errs.append(what)

    m3b = lf(M3_PATH)
    need(sha(m3b) == M3_SHA, "runs/A3/m3-1.json is not the pinned file")
    m3 = json.loads(m3b)
    det = m3["determinism"]
    pins = det["sha256"]
    need(det.get("identical") is True and det.get("files") == P4_FILES == len(pins) and det.get("differing") == []
         and det.get("build_status") == [BUILD_STATUS] * 2, "m3-1 determinism is not identical over 19 files")
    for t in S.A3_TOOLS:
        ts, now = m3["tools_sha256"][t], P.sha_lf(os.path.join(HERE, t))
        need(ts.get("equal") is True and ts.get("now") == now and set(ts.get("build") or ()) == {now},
             f"the work tree's {t} differs from m3-1's tools_sha256")
    cb = lf(COMPARE_PATH)
    cmp_ = json.loads(cb)
    need(sha(cb) == COMPARE_SHA and cmp_.get("identical") is True and cmp_.get("files") == P4_FILES
         and cmp_.get("sha256") == pins, "work/a3/a3-1/compare.json is not the pinned identical 19-file compare")
    runs = [S.run_root(VARIANT, k) for k in (1, 2)]
    for r in runs:
        with open(os.path.join(r, "build.json"), encoding="utf-8") as f:
            need(json.load(f).get("status") == BUILD_STATUS, f"{shown(r)}/build.json status")
        need(not differing(S.hashes(r), pins), f"{shown(r)}: the 19 P4 hashes are not m3-1's pins")
    copied = sorted(p for p in pins if p.split("/")[0] in S.STAGES)
    rest = sorted(set(pins) - set(copied))
    need(len(copied) == COPIED and len(rest) == P4_FILES - COPIED, "not 15 copied + 4 not copied")
    data = {}
    for p in copied:
        with open(os.path.join(runs[0], *p.split("/")), "rb") as f:
            b = f.read()
        need(b"\r" not in b and b.endswith(b"\n") and sha(b) == pins[p], f"run1/{p}: a CR, no final LF or not the pin")
        data[p] = b
    sizes = [len(b) for b in data.values()] or [0]
    need(sum(sizes) == TOTAL_BYTES and max(sizes) == LARGEST, f"sizes {sum(sizes)}, {max(sizes)} are not brief F1's")
    ins = m3["inputs_sha256"]
    need(len(ins) == 9 and ins.get("registry/drug-universe-v1.json") == U_SHA, "m3-1 inputs_sha256: not 9, or not pool U")
    for k, v in sorted(ins.items()):
        need(P.sha_lf(mm(k)) == v, f"m3-1 input {k} differs from the work tree")
    ub = lf(P.U_PATH)
    need(sha(ub) == U_SHA and len(json.loads(ub)["drugs"]) == U_DRUGS, "pool U is not brief F5's")
    need(git("rev-parse", TAG + "^{commit}").decode().strip() == TAG_COMMIT, f"tag {TAG} is not {TAG_COMMIT[:12]}")
    for f, h in sorted(TAG_BLOBS.items()):
        blob = git("cat-file", "blob", f"{TAG}:discovery/mechmap/store/rsi10/{f}").replace(b"\r\n", b"\n")
        need(sha(blob) == h == P.sha_lf(mm("store/rsi10/" + f)), f"store/rsi10/{f} is not tag {TAG}'s blob")
    chain = json.loads(lf(mm("store/rsi10/manifest.json")))["tools_sha256"]
    for k, v in sorted(chain.items()):
        need(P.sha_lf(mm(k)) == v, f"{k} differs from store/rsi10's tools_sha256")
    if len(copied) != COPIED:
        fail("write refused: " + "; ".join(errs[:10]))
    need(json.loads(data["rsi10/manifest.json"]).get("tools_sha256") == chain, "run1/rsi10's tools_sha256 != store/rsi10's")
    a3c, a3d = store_counts(data["rsi10/statements-b.jsonl"], data["rsi10/entities.jsonl"])
    bc, bd = store_counts(lf(mm("store/rsi10/statements-b.jsonl")), lf(mm("store/rsi10/entities.jsonl")))
    need(a3d and bd and a3c == COUNTS["a3"] and bc == COUNTS["baseline"]
         and all(m3[k]["a3"] == a3c[k] and m3[k]["baseline"] == bc[k] for k in a3c),
         f"counts {a3c} against {bc} are not m3-1's 2140/824/163 against 2172/830/169")
    n_lp, bad_lp = logical_pins(data)
    need(n_lp >= 1 and not bad_lp, f"logical-path pins: {n_lp} checked, not run1's {bad_lp[:5]}")
    keys = identity_keys()
    hits = [h for p in copied for h in key_hits_file(p, data[p], keys)]
    need(not hits, f"IDENTITY_KEYS keys in the 15 files {hits[:5]}")
    rv = lf(mm(REVIEW))
    need(b'"A3R-2"' in rv, f"{REVIEW} has no A3R-2")
    if errs:
        fail("write refused: " + "; ".join(errs[:10]))
    doc = manifest(m3, pins, data, rest, a3c, bc, chain, n_lp, sha(rv))
    if M.key_hits(doc, keys):
        fail("write refused: an IDENTITY_KEYS key in the manifest")
    return doc, data, pins


def write(root=MM):
    dest = os.path.join(root, *STORE_A3)
    if os.path.exists(dest):
        fail(f"write refused: {shown(dest)} exists (new-only, brief P2)")
    doc, data, pins = verify()
    os.makedirs(dest, exist_ok=False)
    for s in S.STAGES:
        os.mkdir(os.path.join(dest, s))
    for p in sorted(data):
        S.write_new(os.path.join(dest, *p.split("/")), data[p])
    S.write_new(os.path.join(dest, "manifest.json"), S.dumps(doc).encode("utf-8"))
    c = doc["counts"]
    print(f"a3_adopt write: {shown(dest)}: {c['files']} files ({c['bytes']} bytes) + manifest.json; statements "
          f"{c['a3']['statements']}, entities {c['a3']['entities']}, DRUG entities {c['a3']['drug_entities']}; "
          f"{len(pins)} P4 pins run1 == run2 == m3-1", flush=True)
    return doc


def store_diff(root, doc):
    """Where root's store/a3 differs from doc: each file by LF bytes and sha256, the manifest byte for byte, and any
    extra or missing file."""
    dest = os.path.join(root, *STORE_A3)
    if not os.path.isdir(dest):
        return ["store/a3 absent"]
    want = {f"{s}/{e['file']}": e for s, es in doc["stages"].items() for e in es}
    have = set()
    for dp, dn, fn in os.walk(dest):
        have |= {os.path.relpath(os.path.join(dp, n), dest).replace(os.sep, "/") for n in fn}
    out = sorted(have ^ (set(want) | {"manifest.json"}))
    for p in sorted(set(want) & have):
        b = lf(os.path.join(dest, *p.split("/")))
        if len(b) != want[p]["bytes"] or sha(b) != want[p]["sha256"]:
            out.append(p)
    if "manifest.json" in have and lf(os.path.join(dest, "manifest.json")) != S.dumps(doc).encode("utf-8"):
        out.append("manifest.json")
    return out


def check():
    doc, data, pins = verify()
    diff = store_diff(MM, doc)
    print(f"a3_adopt --check committed store/a3: {'identical' if not diff else 'DIFFERENT'} ({len(data)} files + "
          f"manifest.json) {diff[:10]}", flush=True)
    k = next((k for k in range(3, 10) if not os.path.exists(S.run_root(VARIANT, k))), None)
    if k is None:
        fail("--check: no free work/a3/a3-1/run<k> for k 3-9 (a3 deletes nothing)")
    run = S.run_root(VARIANT, k)
    p = subprocess.run([sys.executable, "-B", os.path.join(HERE, "a3_store.py"), "build", "--variant", VARIANT,
                        "--run", str(k)], cwd=P.ROOT)
    status = None
    if os.path.exists(os.path.join(run, "build.json")):
        with open(os.path.join(run, "build.json"), encoding="utf-8") as f:
            status = json.load(f).get("status")
    bad = differing(S.hashes(run), pins)
    print(f"a3_adopt --check rebuild {shown(run)}: exit {p.returncode}, status {status}; "
          f"{'identical' if not bad else 'DIFFERENT'} on the {len(pins)} P4 hashes {bad[:10]}", flush=True)
    ok = not diff and p.returncode == 0 and status == BUILD_STATUS and not bad
    print("a3_adopt --check:", "OK" if ok else "DIFFERENT", flush=True)
    sys.exit(0 if ok else 1)


# ---------------------------------------------------------------- metrics (brief P5)
def chain():
    """M2's one chain stage (brief §0 rule 9): the chain modules, imported after the hook, under a3_pool.patch_chain;
    then rsi1_store, whose m2() is rsi6_store.py:332's method. None of P4's closed modules may be loaded."""
    if "share" not in _CHAIN:
        import rsi6_rules as R
        import r3_store as rs
        import r3_resolve as rr
        import net
        P.patch_chain(VARIANT, R, rs, rr, net)
        import rsi1_store
        loaded = S.closed_modules_loaded()
        if loaded:
            fail(f"closed modules loaded {loaded}")
        _CHAIN["share"] = rsi1_store.m2()[0]
    return _CHAIN["share"]


def lost_class(r, drug, a3_ids, in_u):
    ends = sorted({x for x in ((r.get("subject") or {}).get("id"), (r.get("object") or {}).get("id")) if x in drug})
    good = bool(ends) and all(not in_u(x) and x not in a3_ids for x in ends)
    return (LOST if good else None), ends


def diff_keys(x, y):
    return sorted(k for k in set(x) | set(y) if (k in x) != (k in y) or x.get(k) != y.get(k))


def changed_class(x, y):
    fields = diff_keys(x, y)
    a, b = x.get("rsi4"), y.get("rsi4")
    sub = diff_keys(a, b) if fields == ["rsi4"] and isinstance(a, dict) and isinstance(b, dict) else []
    return (CHANGED if fields == ["rsi4"] and sub == ["v6_ends"] else None), fields, sub


def fmt(d):
    return ", ".join(f"{k} {v}" for k, v in d.items()) or "-"


def report(d):
    m1, m2, m3 = d["M1"], d["M2"], d["M3"]
    L = ["# A3 adoption (D-144): store/a3/rsi10 against store/rsi10", "",
         "<!-- generated by tools/a3_adopt.py metrics from metrics.json; "
         "check: py -B discovery/mechmap/tools/a3_adopt.py metrics --check -->", "",
         "| M1 | store/rsi10 | store/a3/rsi10 | delta |", "|---|---|---|---|"]
    for k in ("statements", "entities", "drug_entities"):
        L.append("| {} | {} | {} | {:+d} |".format(k, *m1[k]))
    for part, q in sorted(m1["quarantine"]["parts"].items()):
        L.append("| quarantined {} total | {} | {} | {:+d} |".format(part, *q["total"]))
        L += ["| quarantined {} {} | {} | {} | {:+d} |".format(part, r, *v) for r, v in q["by_reason"].items() if v[2]]
    rule = m1["rsi_v1_rule"]
    L += ["", f"rsi-v1's rule ({rule['rule']}) met: {rule['met']}; authority {rule['authority']}.", "",
          "| M2 | statements | EXACT | FAMILY_LEVEL | NONE | exact share | exact or family share |",
          "|---|---|---|---|---|---|---|"]
    for k in ("gained", "baseline"):
        s, g = m2[k], m2[k]["by_grade"]
        L.append(f"| {k} | {s['statements']} | {g.get('EXACT', 0)} | {g.get('FAMILY_LEVEL', 0)} | {g.get('NONE', 0)} | "
                 f"{s['exact_share']} | {s['exact_or_family_share']} |")
    lo, ch, ga = m3["lost"], m3["changed"], m3["gained"]
    L += ["", "| M3 | n | by class | detail |", "|---|---|---|---|",
          f"| lost | {lo['n']} | {fmt(lo['by_class'])} | DRUG ids {fmt(lo['by_drug_id'])}; run_id {fmt(lo['by_run_id'])}; "
          f"first marker {fmt(lo['by_first_marker'])} |",
          f"| changed | {ch['n']} | {fmt(ch['by_class'])} | {', '.join(r['stmt_id'] for r in ch['statements'])} |",
          f"| gained | {ga['n']} | M5 {ga['m5']} | {', '.join(ga['ids'])} |", "",
          f"M3 id sets equal to runs/A3/m3-1.json: {fmt(m3['equal_to_m3_1'])}; ids outside their class: "
          f"{m3['outside_class']}.", "",
          f"M4: usd {d['M4']['usd']}, requests {d['M4']['requests']}, model calls {d['M4']['model_calls']}; "
          f"points {d['M4']['points']}.", "", "<!-- end of the generated block -->", ""]
    return ("\n".join(L + list(PROSE)) + "\n").encode("utf-8")


def metrics_docs(root=MM):
    """metrics.json and REPORT.md bytes from the committed files: root's store/a3 (each file checked against its manifest
    and m3-1's pin), MM's store/rsi10 and store/rsi6 (against m3-1's inputs), pool U and store v3."""
    m3b = lf(M3_PATH)
    if sha(m3b) != M3_SHA:
        fail("metrics: runs/A3/m3-1.json is not the pinned file")
    m3 = json.loads(m3b)
    pins, ins = m3["determinism"]["sha256"], m3["inputs_sha256"]
    dest = os.path.join(root, *STORE_A3)
    manb = lf(os.path.join(dest, "manifest.json"))
    man = json.loads(manb)
    if man.get("schema") != "mechmap/a3-adopted/v1" or man.get("base") != "store/a3/rsi10":
        fail("metrics: store/a3/manifest.json is not mechmap/a3-adopted/v1 with base store/a3/rsi10")
    ent = {f"{s}/{e['file']}": e for s, es in man["stages"].items() for e in es}
    used = {"runs/A3/m3-1.json": M3_SHA, "store/a3/manifest.json": sha(manb)}

    def a3f(p):
        b = lf(os.path.join(dest, *p.split("/")))
        if sha(b) != ent[p]["sha256"] or len(b) != ent[p]["bytes"] or pins.get(p) != ent[p]["sha256"]:
            fail(f"metrics: store/a3/{p} differs from its manifest or m3-1's pin")
        used["store/a3/" + p] = sha(b)
        return b

    def base(p):
        b = lf(mm(p))
        if sha(b) != ins.get(p):
            fail(f"metrics: {p} differs from m3-1's inputs_sha256")
        used[p] = sha(b)
        return b

    bst = parse_rows(base("store/rsi10/statements-b.jsonl"), "stmt_id")
    bent = parse_rows(base("store/rsi10/entities.jsonl"), "id")
    ast_ = parse_rows(a3f("rsi10/statements-b.jsonl"), "stmt_id")
    aent = parse_rows(a3f("rsi10/entities.jsonl"), "id")
    bq, aq = json.loads(base("store/rsi6/quarantine-counts.json")), json.loads(a3f("rsi6/quarantine-counts.json"))
    base("registry/drug-universe-v1.json")
    base("store/v3/entities.jsonl")
    with open(P.V3_STMTS, "rb") as f:
        used["store/v3/statements-b.jsonl.gz"] = sha(f.read())
    gained, lost, changed, by_field = M.compare_rows(bst, ast_)
    ref, bdrug, adrug = M.Ref(), M.drug_ids(bent), M.drug_ids(aent)

    def in_u(i):
        return ref.pool(i) == "U"

    lost_rows = []
    for i in sorted(lost):
        r = bst[i][1]
        c, ends = lost_class(r, bdrug, set(aent), in_u)
        lost_rows.append({"stmt_id": i, "class": c, "drug_ids": ends, "run_id": M.run_id(r),
                          "first_marker": M.first_marker(r)})
    changed_rows = []
    for i in sorted(changed):
        c, fields, sub = changed_class(bst[i][1], ast_[i][1])
        changed_rows.append({"stmt_id": i, "class": c, "fields": fields, "rsi4_subkeys": sub})
    st = m3["statements"]
    same = {k: sorted(v) == sorted(st[k]["ids"]) for k, v in (("lost", lost), ("changed", changed), ("gained", gained))}
    outside = [r["stmt_id"] for r in lost_rows + changed_rows if r["class"] is None]
    if outside or not all(same.values()):
        fail(f"metrics: ids outside their class {outside[:10]}; id sets equal to m3-1's {same}")
    quar = {}
    for part in sorted(set(bq.get("parts") or {}) | set(aq.get("parts") or {})):
        b, a = (bq.get("parts") or {}).get(part) or {}, (aq.get("parts") or {}).get(part) or {}
        bqr, aqr = b.get("quarantined") or {}, a.get("quarantined") or {}
        quar[part] = {"total": tri(b.get("quarantined_total", 0), a.get("quarantined_total", 0)),
                      "by_reason": {k: tri(bqr.get(k, 0), aqr.get(k, 0)) for k in sorted(set(bqr) | set(aqr))}}
    share = chain()
    doc = {
        "schema": "mechmap/a3-adopt-metrics/v1", "tool": VERSION, "brief": BRIEF + " T2", "decision": "D-144",
        "check": "py -B discovery/mechmap/tools/a3_adopt.py metrics --check",
        "against": "store/rsi10", "measured": "store/a3/rsi10", "inputs_sha256": dict(sorted(used.items())),
        "M1": {"statements": tri(len(bst), len(ast_)), "entities": tri(len(bent), len(aent)),
               "drug_entities": tri(len(bdrug), len(adrug)),
               "quarantine": {"baseline": "store/rsi6/quarantine-counts.json",
                              "a3": "store/a3/rsi6/quarantine-counts.json", "parts": quar},
               "rsi_v1_rule": {"rule": "adopted when M1 improves", "met": len(ast_) > len(bst),
                               "authority": "D-144 (an evaluation-layer separation under D-081)"}},
        "M2": {"rule": "tools/rsi1_store.py m2(): (subject, object, sign) against store/v3 R1 records",
               "gained": share([ast_[i][1] for i in sorted(gained)]), "baseline": share([r for _, r in bst.values()]),
               "baseline_is": "store/rsi10 statements-b.jsonl, every statement",
               "gate": "none: n = 3 is reported, not a gate (brief P5)"},
        "M3": {"classes": CLASSES, "losses_bound": (m3.get("bounds") or {}).get("losses"),
               "lost": {"n": len(lost_rows), "by_class": M.cnt(r["class"] for r in lost_rows),
                        "by_drug_id": M.cnt(x for r in lost_rows for x in r["drug_ids"]),
                        "by_run_id": M.cnt(r["run_id"] for r in lost_rows),
                        "by_first_marker": M.cnt(r["first_marker"] for r in lost_rows), "statements": lost_rows},
               "changed": {"n": len(changed_rows), "by_class": M.cnt(r["class"] for r in changed_rows),
                           "by_field": by_field, "statements": changed_rows},
               "gained": {"n": len(gained), "ids": sorted(gained), "by_run_id": M.cnt(M.run_id(ast_[i][1]) for i in gained),
                          "by_first_marker": M.cnt(M.first_marker(ast_[i][1]) for i in gained),
                          "m5": "D-143 (not recomputed here)"},
               "equal_to_m3_1": same, "outside_class": len(outside)},
        "M4": {"usd": 0, "requests": 0, "model_calls": 0, "points": "the orchestrator's, from the loop ledger"},
    }
    hits = M.key_hits(doc, identity_keys())
    if hits:
        fail(f"metrics: IDENTITY_KEYS keys {hits[:5]}")
    return S.dumps(doc).encode("utf-8"), report(doc)


def metrics(root=MM, check=False):
    mb, rb = metrics_docs(root)
    out = os.path.join(root, *RUNS_A3)
    paths = (os.path.join(out, "metrics.json"), os.path.join(out, "REPORT.md"))
    if check:
        diff = [shown(p) for p, b in zip(paths, (mb, rb)) if not os.path.exists(p) or lf(p) != b]
        print("a3_adopt metrics --check:", "identical" if not diff else "DIFFERENT", diff, flush=True)
        return not diff
    old = [shown(p) for p in paths if os.path.exists(p)]
    if old:
        fail(f"metrics refused: {old} exist (new-only)")
    os.makedirs(out, exist_ok=True)
    for p, b in zip(paths, (mb, rb)):
        S.write_new(p, b)
    d = json.loads(mb)
    print(f"a3_adopt metrics: {shown(paths[0])}, {shown(paths[1])}: M1 statements {d['M1']['statements']}, entities "
          f"{d['M1']['entities']}, DRUG entities {d['M1']['drug_entities']}; M3 lost {d['M3']['lost']['by_class']}, "
          f"changed {d['M3']['changed']['by_class']}, gained {d['M3']['gained']['n']}", flush=True)
    return True


# ---------------------------------------------------------------- selftest (D-147 (2))
def selftest():
    res = []

    def ok(c, what):
        res.append(bool(c))
        print(("PASS " if c else "FAIL ") + what, flush=True)

    def refused(fn, *a):
        try:
            fn(*a)
        except SystemExit as e:
            return str(e)
        return ""

    rec = {"subject": {"id": "chembl:X1"}, "object": {"id": "p:Y"}}
    ok(lost_class(rec, {"chembl:X1"}, set(), lambda i: False)[0] == LOST, "lost class: a DRUG end outside U, gone")
    ok(lost_class(rec, {"chembl:X1"}, set(), lambda i: True)[0] is None, "lost class: a DRUG end in U is outside it")
    ok(lost_class(rec, {"chembl:X1"}, {"chembl:X1"}, lambda i: False)[0] is None, "lost class: a kept DRUG end is outside")
    ok(lost_class(rec, set(), set(), lambda i: False)[0] is None, "lost class: no DRUG end is outside it")
    x = {"rsi4": {"v6_ends": [1], "k": 1}, "sign": 1}
    ok(changed_class(x, dict(x, rsi4={"v6_ends": [2], "k": 1}))[0] == CHANGED, "changed class: only rsi4.v6_ends")
    ok(changed_class(x, dict(x, rsi4={"v6_ends": [2], "k": 2}))[0] is None, "changed class: another rsi4 subkey is outside")
    ok(changed_class(x, dict(x, sign=-1))[0] is None, "changed class: another field is outside")
    ok(len(PROSE) <= 20, f"REPORT.md prose: {len(PROSE)} lines (at most 20)")
    tmp = tempfile.mkdtemp(prefix="a3-adopt-selftest-")
    print("a3_adopt selftest: temp folder", tmp, flush=True)
    try:
        if P.under(tmp, P.ROOT):
            fail("selftest: the temp folder is inside the repo")
        doc = write(tmp)
        dest = os.path.join(tmp, *STORE_A3)
        ok(store_diff(tmp, doc) == [], "write: the temp store/a3 == verify()'s files and manifest (--check's first part)")
        ok("exists" in refused(write, tmp), "write: refuses an existing store/a3")
        ok(metrics(tmp), "metrics: written into the temp folder")
        ok(metrics(tmp, check=True), "metrics --check: identical on the files just written")
        ok("exist" in refused(metrics, tmp), "metrics: refuses existing outputs")
        gen = {"store/a3/manifest.json": os.path.join(dest, "manifest.json"),
               "runs/A3/metrics.json": os.path.join(tmp, *RUNS_A3, "metrics.json"),
               "runs/A3/REPORT.md": os.path.join(tmp, *RUNS_A3, "REPORT.md")}
        keys = identity_keys()
        ok(not any(M.key_hits(json.loads(lf(p)), keys) for n, p in gen.items() if n.endswith(".json")),
           f"no IDENTITY_KEYS key ({len(keys)} keys) in the manifest or metrics.json")
        import mmlib
        fw = mmlib.Firewall()
        fh = {n: fw.hits(lf(p).decode("utf-8")) for n, p in gen.items()}
        ok(not any(fh.values()), f"firewall: no F1 pattern in the 3 generated files {fh}")
        cmd = [sys.executable, "-B", os.path.join(HERE, "a3_adopt_selftest.py"), "--store-a3", dest]
        p = subprocess.run(cmd, cwd=P.ROOT, capture_output=True, text=True)
        ok(p.returncode == 0, f"a3_adopt_selftest.py --store-a3 <temp>: exit {p.returncode} "
                              f"({(p.stdout.strip().splitlines() or [''])[-1]})")
        with open(os.path.join(dest, "rsi9", "manifest.json"), "ab") as f:
            f.write(b"\n")
        ok(store_diff(tmp, doc) == ["rsi9/manifest.json"], "a changed file shows in --check's first part")
        p = subprocess.run(cmd, cwd=P.ROOT, capture_output=True, text=True)
        ok(p.returncode == 1, f"a3_adopt_selftest.py check 4 fails on the changed temp store (exit {p.returncode})")
        S.write_new(os.path.join(dest, "extra.json"), b"{}\n")
        ok("extra.json" in store_diff(tmp, doc), "an extra file shows in --check's first part")
        with open(gen["runs/A3/REPORT.md"], "ab") as f:
            f.write(b"\n")
        ok(not metrics(tmp, check=True), "metrics --check: DIFFERENT after a changed byte")
        c = doc["counts"]
        print(f"a3_adopt selftest counts: {c['files']} files, {c['bytes']} bytes, largest {c['largest']}; a3 {c['a3']}; "
              f"baseline {c['baseline']}; m3-1 {c['m3_1']}", flush=True)
    finally:
        shutil.rmtree(tmp)
        print("a3_adopt selftest: removed", tmp, flush=True)
    print(f"a3_adopt selftest: {sum(res)} of {len(res)} checks pass", flush=True)
    sys.exit(0 if all(res) else 1)


def main():
    a = sys.argv[1:]
    if a in (["--help"], ["-h"]):
        print(__doc__)
        sys.exit(0)
    if a == ["write"]:
        write()
    elif a == ["--check"]:
        check()
    elif a == ["metrics"]:
        metrics()
    elif a == ["metrics", "--check"]:
        sys.exit(0 if metrics(check=True) else 1)
    elif a == ["selftest"]:
        selftest()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
