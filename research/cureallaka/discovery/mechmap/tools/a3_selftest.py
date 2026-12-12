"""mechmap A3 self-test (discovery/mechmap/HANDOFF-2026-10-20b.md T2; design: discovery/mechmap/A3-DESIGN-s1.md §4.3):
S1-S9 and two checks of a3_store's helpers (X1, X2). No chain run; seconds; every check named; exit 1 on any failure.

  py -B discovery/mechmap/tools/a3_selftest.py

The git checks (S7, S8) run before any chain module is imported. A recorder of opens of rsi5_guard's two P4 files and of
seeds-v1 is installed first, then a3's P1 hook in its strictest variant (a3-2), so no check can open any of them; the
recorder must end empty. Counts and ids only.
"""
import ast
import glob
import json
import os
import re
import subprocess
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
RESULTS = []
FOLDERS = ("discovery/mechmap/tools", "discovery/mechmap/registry", "discovery/mechmap/store")
REMOVED_SHA256 = "65b15da0d7a426d6b39c64b600849071a279d8690ad5c0c88e8c439b40b91a01"  # s1.md §3.2


def ok(cond, name):
    RESULTS.append((bool(cond), name))
    print(("PASS " if cond else "FAIL ") + name, flush=True)


def raised(fn, *args):
    try:
        fn(*args)
    except PermissionError:
        return True
    return False


def closed_names():
    """CLOSED_NAMES of the two registered self-tests, read by ast (never imported)."""
    out = {}
    for f in ("rsi6_selftest.py", "rsi10_selftest.py"):
        with open(os.path.join(HERE, f), encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        for node in tree.body:
            if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == "CLOSED_NAMES" for t in node.targets):
                out[f] = tuple(ast.literal_eval(node.value))
    return out


def git(root, *a):
    return subprocess.run(("git",) + a, cwd=root, capture_output=True, text=True, check=True).stdout


def main():
    # ------------------------------------------------ S7, S8 (sources and git; nothing imported yet but a3_pool)
    names = closed_names()
    ok(len(names) == 2 and all(names.values()), "S7 both CLOSED_NAMES tuples read by ast")
    srcs = sorted(glob.glob(os.path.join(HERE, "a3_*.py")))
    hits = []
    for p in srcs:
        with open(p, encoding="utf-8") as f:
            s = f.read()
        hits += [(os.path.basename(p), n) for t in names.values() for n in t if n in s]
    ok(srcs and not hits, f"S7 no a3 source ({len(srcs)} files) spells a CLOSED_NAMES literal {sorted(set(hits))}")

    import a3_pool as P
    G = P.G
    diff = [x for x in git(P.ROOT, "diff", "--name-only", "HEAD", "--", *FOLDERS).split()
            if not os.path.basename(x).startswith("a3_")]
    ok(not diff, f"S8 no existing file changed under tools, registry, store (git diff HEAD) {diff[:5]}")
    st = git(P.ROOT, "status", "--short", "--", *FOLDERS).splitlines()
    bad = [x for x in st if not re.fullmatch(r"discovery/mechmap/tools/a3_[a-z0-9_]+\.py", x[3:])]
    ok(not bad, f"S8 git status over the same folders shows only a3_*.py files {bad[:5]}")

    # ------------------------------------------------ hooks: the recorder first, then a3's P1 hook (a3-2) and offline
    watch = {P._norm(G.P4_CLOSED_FILES[0]): "P4-0", P._norm(G.P4_CLOSED_FILES[1]): "P4-1", P._norm(P.SEEDS_PATH): "seeds"}
    opened = []

    def recorder(event, args):
        if event in P.OPEN_EVENTS and args and isinstance(args[0], (str, bytes, os.PathLike)):
            w = watch.get(P._norm(args[0]))
            if w:
                opened.append(w)
    sys.addaudithook(recorder)
    P.install_hook("a3-2")
    P.install_no_network()

    # ------------------------------------------------ S1 the a3 hook, called directly
    for v in P.VARIANTS:
        h = P.make_hook(v)
        for i, p in enumerate(G.P4_CLOSED_FILES):
            ok(raised(h, "open", (p, "r", 0)), f"S1 {v} hook raises on P4_CLOSED_FILES[{i}]")
            ok(raised(h, "os.listdir", (p,)), f"S1 {v} hook raises on a listdir of P4_CLOSED_FILES[{i}]")
        ok(raised(h, "open", (P.SEEDS_PATH, "r", 0)) == (v == "a3-2"), f"S1 {v} hook on seeds-v1: raises iff a3-2")
        ok(not raised(h, "open", (P.U_PATH, "r", 0)), f"S1 {v} hook passes pool U's path")

    # ------------------------------------------------ S4 the seeds router (a stub original: it must not be called)
    calls = []

    def stub(name):
        calls.append(name)
        return {"stub": name}
    f = P.seeds_router(stub)
    ok(f(P.SEEDS_NAME) == {"schema": "mechmap/seeds/v1", "rows": []} and not calls,
       "S4 the seeds router answers rows [] without calling the original")
    ok(f("hosts-v6.json") == {"stub": "hosts-v6.json"} and calls == ["hosts-v6.json"],
       "S4 any other registry name goes to the original")

    # ------------------------------------------------ S5 the v3 KEEP filter
    keep, info = P.v3_keep()
    ok(info["kept"] == 7397 == len(keep) and info["removed"] == 8912 and info["entities"] == 16309,
       f"S5 v3 KEEP 7,397, removed 8,912 of 16,309 ({info['kept']}, {info['removed']}, {info['entities']})")
    ok(info["removed_r1_only"] == 6675 and info["removed_in_no_statement"] == 2237,
       f"S5 removed = R1-only 6,675 + in no statement 2,237 ({info['removed_r1_only']}, "
       f"{info['removed_in_no_statement']})")
    ok(info["removed_sha256"] == REMOVED_SHA256, "S5 removed-id sha256 = s1.md §3.2's")

    # ------------------------------------------------ the chain modules (as a3_store's stages import them)
    import rsi6_rules as R
    import rsi6_store as S6
    import rsi10_store as T
    import rsi8b_store  # noqa: F401
    import rsi9_labels
    import r3_store as rs
    import r3_resolve as rr
    import net
    digest0 = R.protected_digest()
    orig_read_json = rs.read_json
    P.patch_chain("a3-1", R, rs, rr, net)

    # ------------------------------------------------ S2 the guard inside the chain
    ok(R.chain_scope is R.rsi5_scope and T.R6 is R, "S2 rsi6_rules.chain_scope is rsi5_scope (rsi10_store.R6 is it)")
    for f_, n in ((S6, "R.chain_scope()"), (T, "R6.chain_scope()")):
        with open(f_.__file__, encoding="utf-8") as fh:
            ok(fh.read().count(n) == 2, f"S2 {os.path.basename(f_.__file__)} looks {n} up at call time, twice")
    with R.chain_scope():
        depth = R._P4["depth"]
        r = [raised(R._p4_hook, "open", (p, "r", 0)) for p in G.P4_CLOSED_FILES]
    ok(depth >= 1 and all(r), f"S2 inside chain_scope depth {depth} >= 1 and _p4_hook raises on both P4 files")

    # ------------------------------------------------ S3 the drugs router
    with open(P.U_PATH, encoding="utf-8") as fh:
        udoc = json.load(fh)
    n0 = len(opened)
    got = [rs.read_json(G.P4_CLOSED_FILES[0]), rs.read_json(G.P4_CLOSED_FILES[0].replace(os.sep, "/"))]
    for k, doc in enumerate(got):
        recs = (doc or {}).get("drugs") or []
        ok(set(doc or {}) == {"drugs"} and len(recs) == 242 and all(tuple(x) == P.U_KEYS for x in recs),
           f"S3[{k}] the router returns 242 records with the keys {P.U_KEYS}")
        ok(sum(len(x["names"]) for x in recs) == 1099 and [x["chembl"] for x in recs] == [
            d["chembl"] for d in udoc["drugs"]], f"S3[{k}] 1,099 names in all; ids = U's parents, in U's order")
    ok(len(opened) == n0, "S3 a recording audit hook saw no open of the P4 path during the router calls")
    ok(rs.read_json(P.U_PATH) == orig_read_json(P.U_PATH), "S3 any other path returns what the original returns")
    ok(sum(P.COUNTS["drugs_pool"].values()) >= 2, "S3 router calls are counted by caller")
    ok(P.seeds_router(rs.load_registry)(P.SEEDS_NAME) == P.SEEDS_EMPTY and "seeds" not in opened,
       "S4 the seeds router on r3_store.load_registry answers rows [] and opens nothing")

    # ------------------------------------------------ S6 closed modules and offline
    loaded = sorted(m for m in sys.modules if m.split(".")[-1] in G.P4_CLOSED_MODULES)
    ok(not loaded, f"S6 neither P4_CLOSED_MODULES module is in sys.modules after the chain imports {loaded}")
    ok(net.OFFLINE is True, "S6 net.OFFLINE is True")
    import r3b_resolve as rb
    m0 = P.COUNTS["miss_stops"]["www.ebi.ac.uk"]
    try:
        rb.Web.get_json(types.SimpleNamespace(capped=set()), rb.CHEMBL + "molecule/CHEMBL0A3SELFTEST.json", "")
        cls_ = None
    except Exception as e:  # noqa: BLE001  (anything but LookupStop LOOKUP_CAP fails the check)
        cls_ = getattr(e, "cls", type(e).__name__)
    ok(getattr(rb.Web.get_json, "a3_wrapped", False) and cls_ == "LOOKUP_CAP"
       and P.COUNTS["miss_stops"]["www.ebi.ac.uk"] == m0 + 1,
       f"S6 an uncached lookup ends as LookupStop LOOKUP_CAP, counted in miss_stops, never fetched ({cls_})")

    # ------------------------------------------------ S9 the registered inputs, as the committed manifests pin them
    def pins(path, base, key):
        with open(path, encoding="utf-8") as fh:
            return [(os.path.join(base, k), v) for k, v in json.load(fh)[key].items()]

    def sha_of(p):
        if p.endswith(".obo"):
            with open(p, "rb") as fh:
                return P.sha_bytes(fh.read())
        return P.sha_lf(p)
    checks = (pins(os.path.join(P.MM, "store", "rsi10", "manifest.json"), P.MM, "inputs_sha256")
              + pins(os.path.join(P.MM, "store", "rsi8b", "manifest.json"), P.ROOT, "inputs_sha256_lf")
              + pins(os.path.join(P.MM, "store", "rsi9", "manifest.json"), P.ROOT, "inputs_sha256_lf"))
    miss = [os.path.relpath(p, P.ROOT) for p, v in checks if not os.path.exists(p) or sha_of(p) != v]
    ok(len(checks) >= 15 and not miss, f"S9 {len(checks)} pinned inputs of store/rsi8b, rsi9, rsi10 present with "
                                       f"their pinned sha256 {miss[:5]}")
    with open(rsi9_labels.OBO, "rb") as fh:
        obo = P.sha_bytes(fh.read())
    with open(rsi9_labels.META, encoding="utf-8") as fh:
        ok(obo == json.load(fh).get("sha256"), "S9 the obo's sha256 equals its meta's")
    ok(os.path.isdir(S6.RSI4_BUILD) and os.path.exists(T.PAIRS), "S9 the RSI-4 build folder and the pair list present")

    # ------------------------------------------------ X1, X2 a3_store's helpers
    import a3_store as A
    run = A.run_root("a3-1", 1)

    def orig_rel(p):
        return os.path.relpath(p, P.ROOT).replace(os.sep, "/")
    lr = A.logical_rel(orig_rel, run)
    ok(lr(os.path.join(run, "rsi6", "quarantine-counts.json")) == "discovery/mechmap/store/rsi6/quarantine-counts.json"
       and lr(os.path.join(run, "runs-rsi9", "metrics.json")) == "discovery/mechmap/runs/RSI-9/metrics.json"
       and lr(os.path.join(run, "rsi9")) == "discovery/mechmap/store/rsi9"
       and lr(P.U_PATH) == "discovery/mechmap/registry/drug-universe-v1.json",
       "X1 logical_rel names the redirected folders by their logical paths; other paths unchanged")
    st_ = A.classify("rsi10_exit", ["rsi10_store: entity cx:1 has no readable label: 'a label text'", "something else"])
    ok(st_[0] == {"kind": "UNREADABLE_LABEL", "line": 490, "ids": ["cx:1"]} and st_[1]["kind"] == "UNCLASSIFIED"
       and "label text" not in json.dumps(st_), "X2 stops are classified by kind, line and ids, with no message text")
    st_ = A.classify("rsi8b", ["not in store/rsi6: s1", "M6 cross-check failed: entities lost", "M3 regressions 2"])
    ok([x["kind"] for x in st_] == ["NOT_IN_RSI6", "M6_CROSS_CHECK", "M3_REGRESSIONS"] and st_[2]["n"] == 2,
       "X2 rsi8b stops by kind")

    # ------------------------------------------------ S8 (digest), S1/S3/S4 (nothing opened)
    ok(R.protected_digest() == digest0, "S8 rsi6_rules.protected_digest() unchanged")
    ok(not opened, f"S1 no closed path was opened during the self-test {opened}")
    bad = [n for c, n in RESULTS if not c]
    print(f"a3_selftest: {len(RESULTS) - len(bad)} of {len(RESULTS)} checks pass" + (f"; FAIL {bad}" if bad else ""))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
