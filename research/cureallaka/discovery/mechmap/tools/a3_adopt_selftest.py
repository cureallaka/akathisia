"""mechmap A3 adoption (discovery/mechmap/HANDOFF-2026-10-21.md T1; D-146 ruling 3, D-147): the four checks that keep
D-035's lift out of every later build.

  py -B discovery/mechmap/tools/a3_adopt_selftest.py [--store-a3 <folder>]

1. The lift's token (rsi6_rules.py:86-92's function, brief F3), counted in lines by `git grep --untracked -c` over
   discovery/mechmap/tools, equals the frozen map by file; this file spells the token split, and its own count is
   reported and excluded. Synthetic maps check the comparison.
2. sha256 (LF) of the chain tools == store/rsi10/manifest.json tools_sha256 (rsi6_rules, rsi6_store, rsi10_store,
   rsi10_rules); a3_pool.py and a3_store.py == runs/A3/m3-1.json tools_sha256 now; rsi8b_store.py and rsi9_labels.py ==
   the 16-hex tool versions of store/rsi8b and store/rsi9.
3. Every .py under tools that is not in `git ls-tree -r 4dabdbf` (D-147 (1)) and imports a tools module other than
   a3_pool, rsi5_guard, rsi1_guard and mmlib (by ast; import_module and __import__ of a constant included) calls
   a3_pool.install_hook("a3-1") as a module-level statement on an earlier line than its first such import, and calls
   a3_pool.patch_chain(...). Synthetic sources check the detector.
4. While store/a3 is absent it passes vacuously and says so. Else its 15 files == its manifest (LF bytes and sha256) ==
   m3-1's determinism pins, with no extra or missing file, base store/a3/rsi10 and no IDENTITY_KEYS key in the
   manifest. --store-a3 points check 4 at another folder (a3_adopt.py selftest's temp copy).

Offline; reads sources, git listings and sha256 only; a3's P1 hook and the no-network hook are installed first.
"""
import ast
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import a3_pool as P  # noqa: E402  (installs nothing on import)

P.install_hook("a3-1")  # brief §0 rule 9: a3's P1 hook, then no network, before anything else is read
P.install_no_network()

MM, ROOT = P.MM, P.ROOT
TOOLS = "discovery/mechmap/tools"
OWN = os.path.basename(os.path.abspath(__file__))
TOKEN = "chain" + "_scope"  # spelled split, so that this file stays out of check 1's count
# brief F3 (PLAN §2): lines holding the token, by file, frozen at the adoption
FROZEN_MAP = {"rsi6_rules.py": 2, "rsi6_store.py": 3, "rsi10_store.py": 3, "rsi6_selftest.py": 2, "a3_pool.py": 1,
              "a3_selftest.py": 4}
FROZEN_TREE = "4dabdbf"  # D-147 (1): the tool listing before the adoption, so the two new tools are checked too
BASE = frozenset(("a3_pool", "rsi5_guard", "rsi1_guard", "mmlib"))  # tools modules that install nothing, import no chain
STAGES = ("rsi6", "rsi8b", "rsi9", "rsi10")
M3_PATH = os.path.join(MM, "runs", "A3", "m3-1.json")
GATE = os.path.join(ROOT, "evaluation", "gates", "gate_privacy.py")
RESULTS = []

PC = 'P.patch_chain("a3-1", 1, 2, 3, 4)\n'
SYNTH_MODS = frozenset(("a3_pool", "a3_store", "rsi6_rules", "r3_store", "net", "mmlib"))
SYNTH = (  # (what, source, accepted)
    ("hook first, patch_chain in a function",
     'import os\nimport a3_pool as P\nP.install_hook("a3-1")\nimport rsi6_rules as R\n\n\ndef f():\n'
     '    import r3_store as rs\n    ' + PC, True),
    ("from-import names", 'from a3_pool import install_hook as ih, patch_chain\nih("a3-1")\nimport a3_store\n'
                          'patch_chain("a3-1", 1, 2, 3, 4)\n', True),
    ("no chain import", 'import json\nimport a3_pool as P\nimport mmlib\n', True),
    ("a chain import before the hook", 'import a3_pool as P\nimport rsi6_rules\nP.install_hook("a3-1")\n' + PC, False),
    ("a from-import before the hook", 'import a3_pool as P\nfrom r3_store import read_json\nP.install_hook("a3-1")\n'
                                      + PC, False),
    ("a dynamic import before the hook", 'import importlib\nimport a3_pool as P\nimportlib.import_module("net")\n'
                                         'P.install_hook("a3-1")\n' + PC, False),
    ("no hook", 'import a3_pool as P\nimport rsi6_rules\n' + PC, False),
    ("the hook only inside a function", 'import a3_pool as P\n\n\ndef main():\n    P.install_hook("a3-1")\n'
                                        '    import rsi6_rules\n    ' + PC, False),
    ("the hook for another variant", 'import a3_pool as P\nP.install_hook("a3-2")\nimport rsi6_rules\n' + PC, False),
    ("install_hook of another module", 'import a3_pool as P\nimport mmlib as Q\nQ.install_hook("a3-1")\nimport net\n'
                                       + PC, False),
    ("no patch_chain", 'import a3_pool as P\nP.install_hook("a3-1")\nimport rsi6_rules\n', False),
)


def ok(cond, what):
    RESULTS.append(bool(cond))
    print(("PASS " if cond else "FAIL ") + what, flush=True)


def git(*a, codes=(0,)):
    p = subprocess.run(("git",) + a, cwd=ROOT, capture_output=True, text=True)
    if p.returncode not in codes:
        sys.exit(f"a3_adopt_selftest: git {' '.join(a)}: exit {p.returncode}")
    return p.stdout


def lf(path):
    with open(path, "rb") as f:
        return f.read().replace(b"\r\n", b"\n")


def shown(path):
    return os.path.relpath(path, MM).replace(os.sep, "/") if P.under(path, MM) else path


# ------------------------------------------------ check 1
def grep_map():
    m = {}
    for line in git("grep", "--untracked", "-c", TOKEN, "--", TOOLS, codes=(0, 1)).splitlines():
        path, n = line.rsplit(":", 1)
        m[path[len(TOOLS) + 1:] if path.startswith(TOOLS + "/") else path] = int(n)
    return m


def map_diff(m, frozen=FROZEN_MAP, own=OWN):
    """(files whose line count differs from the frozen map, this file's own count, which is excluded)."""
    m = dict(m)
    mine = m.pop(own, 0)
    return sorted((set(m) ^ set(frozen)) | {f for f in set(m) & set(frozen) if m[f] != frozen[f]}), mine


def check1():
    diff, mine = map_diff(grep_map())
    ok(not diff, f"check 1 the lift's token by file == the frozen map ({sum(FROZEN_MAP.values())} lines in "
                 f"{len(FROZEN_MAP)} files; differing {diff}; {OWN} excluded: {mine} lines)")
    syn = (map_diff(FROZEN_MAP)[0] == [], map_diff(dict(FROZEN_MAP, **{"a3_new.py": 1}))[0] == ["a3_new.py"],
           map_diff(dict(FROZEN_MAP, **{"rsi6_store.py": 4}))[0] == ["rsi6_store.py"],
           map_diff({k: v for k, v in FROZEN_MAP.items() if k != "a3_pool.py"})[0] == ["a3_pool.py"],
           map_diff(dict(FROZEN_MAP, **{OWN: 3})) == ([], 3))
    ok(all(syn), f"check 1 comparison on {len(syn)} synthetic maps (an extra, a changed and a missing file flagged; "
                 f"the own file excluded)")


# ------------------------------------------------ check 2
def check2():
    man = json.loads(lf(os.path.join(MM, "store", "rsi10", "manifest.json")))["tools_sha256"]
    bad = [k for k, v in sorted(man.items()) if P.sha_lf(os.path.join(MM, *k.split("/"))) != v]
    want = {"tools/rsi6_rules.py", "tools/rsi6_store.py", "tools/rsi10_store.py"}
    ok(want <= set(man) and not bad, f"check 2 the chain tools == store/rsi10's tools_sha256 ({len(man)} pins; "
                                     f"differing {bad})")
    m3 = json.loads(lf(M3_PATH))["tools_sha256"]
    bad = [t for t in ("a3_pool.py", "a3_store.py") if P.sha_lf(os.path.join(HERE, t)) != m3[t]["now"]]
    ok(not bad, f"check 2 a3_pool.py, a3_store.py == runs/A3/m3-1.json tools_sha256 now (differing {bad})")
    bad = []
    for s, t in (("rsi8b", "rsi8b_store.py"), ("rsi9", "rsi9_labels.py")):
        v = json.loads(lf(os.path.join(MM, "store", s, "manifest.json")))["tool_versions_sha256_16"][t]
        if P.sha_lf(os.path.join(HERE, t))[:16] != v:
            bad.append(t)
    ok(not bad, f"check 2 rsi8b_store.py, rsi9_labels.py == the 16-hex tool versions of store/rsi8b, store/rsi9 "
                f"(differing {bad})")


# ------------------------------------------------ check 3
def import_roots(node):
    if isinstance(node, ast.Import):
        return [a.name.split(".")[0] for a in node.names]
    if isinstance(node, ast.ImportFrom):
        return [node.module.split(".")[0]] if node.module and not node.level else []
    if isinstance(node, ast.Call):
        f = node.func
        fn = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", None)
        a = node.args[0] if node.args else None
        if fn in ("import_module", "__import__") and isinstance(a, ast.Constant) and isinstance(a.value, str):
            return [a.value.split(".")[0]]
    return []


def a3_pool_names(tree):
    """Names bound to the module a3_pool, and names bound to its functions."""
    mod, fn = set(), {}
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            mod.update(a.asname or a.name for a in n.names if a.name == "a3_pool")
        elif isinstance(n, ast.ImportFrom) and n.module == "a3_pool" and not n.level:
            fn.update({a.asname or a.name: a.name for a in n.names})
    return mod, fn


def calls(n, what, mod, fn):
    if not isinstance(n, ast.Call):
        return False
    f = n.func
    if isinstance(f, ast.Attribute):
        return f.attr == what and isinstance(f.value, ast.Name) and f.value.id in mod
    return isinstance(f, ast.Name) and fn.get(f.id) == what


def detect(src, mods):
    """('' if the source is right, else why; whether it has a chain import)."""
    tree = ast.parse(src)
    mod, fn = a3_pool_names(tree)
    chain = sorted((n.lineno, r) for n in ast.walk(tree) for r in import_roots(n) if r in mods and r not in BASE)
    if not chain:
        return "", False
    hooks = [n.lineno for n in tree.body if isinstance(n, ast.Expr) and calls(n.value, "install_hook", mod, fn)
             and len(n.value.args) == 1 and isinstance(n.value.args[0], ast.Constant)
             and n.value.args[0].value == "a3-1"]
    if not hooks:
        return 'no module-level a3_pool.install_hook("a3-1")', True
    if hooks[0] >= chain[0][0]:
        return f"chain import {chain[0][1]} at line {chain[0][0]}, not after the hook (line {hooks[0]})", True
    if not any(calls(n, "patch_chain", mod, fn) for n in ast.walk(tree)):
        return "no a3_pool.patch_chain(...) call", True
    return "", True


def tool_modules(paths):
    """Module names under tools: every .py stem (tools and its subfolders, which rsi1_store puts on sys.path) and every
    subfolder."""
    out = set()
    for p in paths:
        parts = p[len(TOOLS) + 1:].split("/")
        if p.endswith(".py"):
            out.add(parts[-1][:-3])
        out.update(parts[:-1])
    return out


def check3():
    bad = [w for w, src, want in SYNTH if (detect(src, SYNTH_MODS)[0] == "") != want]
    ok(not bad, f"check 3 detector on {len(SYNTH)} synthetic sources ({sum(w for _, _, w in SYNTH)} accepted, "
                f"{sum(not w for _, _, w in SYNTH)} refused) {bad}")
    frozen = {x for x in git("ls-tree", "-r", "--name-only", FROZEN_TREE, "--", TOOLS).splitlines() if x}
    now = {x for x in git("ls-files", "--cached", "--others", "--exclude-standard", "--", TOOLS).splitlines()
           if x and os.path.exists(os.path.join(ROOT, *x.split("/")))}
    mods = tool_modules(frozen | now)
    out, bad = [], []
    new = sorted(p for p in now - frozen if p.endswith(".py"))
    for p in new:
        with open(os.path.join(ROOT, *p.split("/")), encoding="utf-8") as f:
            why, has = detect(f.read(), mods)
        n = p[len(TOOLS) + 1:]
        if why:
            bad.append(n)
        out.append(f"{n}: {why or ('chain imports after the hook, patch_chain called' if has else 'no chain import')}")
    ok(frozen and not bad, f"check 3 {len(new)} new .py under tools since {FROZEN_TREE} ({len(frozen)} files then): "
                           f"{'; '.join(out)}")


# ------------------------------------------------ check 4
def ast_set(path, var="IDENTITY_KEYS"):
    with open(path, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == var for t in node.targets):
            v = node.value
            if isinstance(v, ast.Call) and getattr(v.func, "id", None) in ("frozenset", "set") and len(v.args) == 1:
                v = v.args[0]
            return frozenset(ast.literal_eval(v))
    sys.exit(f"a3_adopt_selftest: {var} not found in {os.path.basename(path)}")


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


def check4(store):
    """True when vacuous."""
    if not os.path.isdir(store):
        ok(True, f"check 4 vacuous: {shown(store)} absent")
        return True
    pins = json.loads(lf(M3_PATH))["determinism"]["sha256"]
    man = json.loads(lf(os.path.join(store, "manifest.json")))
    want = {f"{s}/{e['file']}": e for s, es in (man.get("stages") or {}).items() for e in es}
    have = set()
    for dp, dn, fn in os.walk(store):
        have |= {os.path.relpath(os.path.join(dp, n), store).replace(os.sep, "/") for n in fn}
    copied = {p for p in pins if p.split("/")[0] in STAGES}
    extra, missing = sorted(have - set(want) - {"manifest.json"}), sorted(set(want) - have)
    bad = []
    for p in sorted(set(want) & have):
        b = lf(os.path.join(store, *p.split("/")))
        if len(b) != want[p]["bytes"] or P.sha_bytes(b) != want[p]["sha256"] or pins.get(p) != want[p]["sha256"]:
            bad.append(p)
    hits = key_hits(man, ast_set(GATE) | ast_set(os.path.join(HERE, "rsi10_store.py")))
    good = (man.get("schema") == "mechmap/a3-adopted/v1" and man.get("base") == "store/a3/rsi10" and len(want) == 15
            and set(want) == copied and not extra and not missing and not bad and not hits)
    ok(good, f"check 4 {shown(store)}: {len(want)} files == manifest (LF bytes, sha256) == m3-1's pins, no extra file "
             f"(extra {extra[:5]}, missing {missing[:5]}, differing {bad[:5]}, identity keys {hits[:5]})")
    return False


def main():
    a = sys.argv[1:]
    store = os.path.join(MM, "store", "a3")
    if a in (["--help"], ["-h"]):
        print(__doc__)
        sys.exit(0)
    if len(a) == 2 and a[0] == "--store-a3":
        store = os.path.abspath(a[1])
    elif a:
        sys.exit(__doc__)
    check1()
    check2()
    check3()
    vac = check4(store)
    print(f"a3_adopt_selftest: {sum(RESULTS)} of {len(RESULTS)} checks pass; check 4 "
          f"{'vacuous (' + shown(store) + ' absent)' if vac else 'on ' + shown(store)}", flush=True)
    sys.exit(0 if all(RESULTS) else 1)


if __name__ == "__main__":
    main()
