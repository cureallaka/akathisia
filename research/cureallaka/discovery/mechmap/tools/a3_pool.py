"""mechmap A3 (discovery/mechmap/HANDOFF-2026-10-20b.md T2; design: discovery/mechmap/A3-DESIGN-s1.md §2.1-§2.3, §3):
pool U's records, the routers that answer the R3 chain's reads of the drug pool (and, in variant a3-2, of seeds-v1 and of
store v3's entities), the a3 audit hooks, and the counters a3_store.py writes into each stage record.

- read_json router (D1 r3_store.py:369 load_pools, D2 :381 entity_rows; s1.md §2.1): the P4 drug-list path, compared as
  rsi1_guard._norm of rsi5_guard.P4_CLOSED_FILES[0] (never spelled here), is answered with {"drugs": U_RECORDS} without
  opening it; every other path goes to the saved original.
- U_RECORDS: registry/drug-universe-v1.json's 242 drugs as {"chembl", "label", "names"}, in the file's order; forms are
  not pool keys (every name maps to the parent, as r3b_resolve.drug_universe_index does).
- a3-2 only (s1.md §3): load_registry("seeds-v1.json") -> {"schema": "mechmap/seeds/v1", "rows": []} without opening it;
  read_jsonl(store/v3/entities.jsonl) -> the original's rows filtered to KEEP (v3_keep()).
- Hooks: the a3 P1 hook (any rsi5_guard rule starting "P4 ", at every depth; in a3-2 also seeds-v1), a no-network hook,
  and a recorder of opens of store v3's two files. Counters: router calls by caller, Pools sizes, cache misses by host
  (every net.CacheMiss built, rsi1_net's swallowed base-layer misses included) and miss_stops by host (stop_cache_misses).

Imports only the standard library, rsi5_guard (closed() and P4_CLOSED_FILES; it installs nothing), rsi1_guard (_norm)
and mmlib, so install_hook() runs before any chain module is imported. Counts and ids only; no text is recorded.
"""
import collections
import gzip
import hashlib
import inspect
import json
import os
import sys
import threading
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi5_guard as G  # noqa: E402  (closed() and P4_CLOSED_FILES only; its hook is never installed here)
import rsi1_guard  # noqa: E402  (_norm only)
import mmlib  # noqa: E402

VERSION = "a3-pool/v1"
MM = mmlib.MM
ROOT = os.path.dirname(os.path.dirname(MM))
WORK = os.path.join(MM, "work", "a3")
U_PATH = os.path.join(mmlib.REG, "drug-universe-v1.json")
SEEDS_NAME = "seeds-v1.json"
SEEDS_PATH = os.path.join(mmlib.REG, SEEDS_NAME)
SEEDS_EMPTY = {"schema": "mechmap/seeds/v1", "rows": []}
V3 = os.path.join(MM, "store", "v3")
V3_ENTS = os.path.join(V3, "entities.jsonl")
V3_STMTS = os.path.join(V3, "statements-b.jsonl.gz")
VARIANTS = ("a3-1", "a3-2")
U_KEYS = ("chembl", "label", "names")
NET_EVENTS = ("socket.connect", "socket.getaddrinfo", "socket.gethostbyname", "socket.gethostbyname_ex",
              "socket.gethostbyaddr", "socket.sendto", "socket.sendmsg", "urllib.Request", "http.client.connect")
OPEN_EVENTS = ("open", "os.listdir", "os.scandir")

_norm = rsi1_guard._norm
P4_DRUGS = _norm(G.P4_CLOSED_FILES[0])
_SEEDS_N = _norm(SEEDS_PATH)
_V3_N = {_norm(V3_ENTS): "entities.jsonl", _norm(V3_STMTS): "statements-b.jsonl.gz"}
_TOOLS_N = os.path.normcase(HERE) + os.sep
_LOCAL = threading.local()

COUNTS = {"drugs_pool": collections.Counter(), "seeds": collections.Counter(), "v3_entities": collections.Counter(),
          "v3_rows": collections.Counter(), "v3_opens": collections.Counter(), "cache_misses": collections.Counter(),
          "miss_stops": collections.Counter(), "net_blocked": collections.Counter(), "pools": []}
_STATE = {"variant": None, "hook": False, "net": False, "v3rec": False, "u": None, "keep": None}


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha_lf(path):
    with open(path, "rb") as f:
        return sha_bytes(f.read().replace(b"\r\n", b"\n"))


def under(path, root):
    p, r = os.path.normcase(os.path.abspath(path)), os.path.normcase(os.path.abspath(root))
    return p == r or p.startswith(r + os.sep)


def caller(depth=2, n=1):
    """The first n frames outside a3's own files whose file is under MM/tools, as file:function, innermost first."""
    out, f = [], sys._getframe(depth)
    while f is not None and len(out) < n:
        fn = os.path.normcase(os.path.abspath(f.f_code.co_filename))
        base = os.path.basename(fn)
        if fn.startswith(_TOOLS_N) and not base.startswith("a3_"):
            out.append(f"{base}:{f.f_code.co_name}")
        f = f.f_back
    return "<".join(out) or "a3"


# ---------------------------------------------------------------- pool U
def u_records():
    """U's 242 drugs as the record shape the chain reads drugs.json in (r3_store.py:370, :381), in U's file order."""
    if _STATE["u"] is None:
        with open(U_PATH, encoding="utf-8") as f:
            doc = json.load(f)
        _STATE["u"] = [{"chembl": d["chembl"], "label": d["label"], "names": list(d["names"])} for d in doc["drugs"]]
    return [dict(r, names=list(r["names"])) for r in _STATE["u"]]


def u_info():
    recs = u_records()
    return {"path": "registry/drug-universe-v1.json", "sha256_lf": sha_lf(U_PATH), "records": len(recs),
            "names": sum(len(r["names"]) for r in recs), "ids": len({r["chembl"] for r in recs})}


# ---------------------------------------------------------------- routers
def drugs_router(orig):
    """r3_store.read_json: the P4 drug-list path answered with pool U, never opened; any other path -> orig."""
    def read_json(p, default=None):
        if isinstance(p, (str, bytes, os.PathLike)) and _norm(p) == P4_DRUGS:
            COUNTS["drugs_pool"][caller()] += 1
            return {"drugs": u_records()}
        return orig(p, default)
    read_json.a3_router = "drugs"
    return read_json


def seeds_router(orig):
    """a3-2, r3_store.load_registry: seeds-v1.json answered with no rows, never opened; any other name -> orig."""
    def load_registry(name):
        if name == SEEDS_NAME:
            COUNTS["seeds"][caller()] += 1
            return json.loads(json.dumps(SEEDS_EMPTY))
        return orig(name)
    load_registry.a3_router = "seeds"
    return load_registry


def v3_router(orig, keep):
    """a3-2, r3_store.read_jsonl: store v3's entities.jsonl -> the original's rows in KEEP; any other path -> orig."""
    def read_jsonl(p):
        if isinstance(p, (str, bytes, os.PathLike)) and _norm(p) == _norm(V3_ENTS):
            COUNTS["v3_entities"][caller()] += 1
            _LOCAL.routed = True
            try:
                rows = orig(p)
            finally:
                _LOCAL.routed = False
            out = [r for r in rows if r.get("id") in keep]
            COUNTS["v3_rows"]["in"] += len(rows)
            COUNTS["v3_rows"]["out"] += len(out)
            return out
        return orig(p)
    read_jsonl.a3_router = "v3"
    return read_jsonl


# ---------------------------------------------------------------- the v3 KEEP filter (s1.md §3.2)
def stmt_ids(r, state):
    ids = set()
    for k in ("subject", "object"):
        i = (r.get(k) or {}).get("id")
        if not i:
            continue
        parts = [i]
        if i.startswith("var:"):
            parts += i[4:].split("|")[:2]
        for x in parts:
            ids.add(x)
            m = state.match(x)
            if m:
                ids.add(m.group(1))
    ctx = r.get("context") or {}
    for k in ("region", "cell_population"):
        v = ctx.get(k)
        if isinstance(v, str) and v:
            ids.add(v)
    return ids


def v3_keep():
    """(KEEP, info): store v3's entity ids that occur in a v3 statement whose extraction.route is not R1."""
    if _STATE["keep"] is None:
        import items_v2 as iv  # (STATE, items_v2.py:40; imported here, after the hooks)
        kind = {}
        with open(V3_ENTS, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    e = json.loads(line)
                    kind[e["id"]] = e.get("kind")
        used, used_r1, routes = set(), set(), collections.Counter()
        with gzip.open(V3_STMTS, "rt", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                r = json.loads(line)
                route = (r.get("extraction") or {}).get("route")
                routes[str(route)] += 1
                (used_r1 if route == "R1" else used).update(stmt_ids(r, iv.STATE))
        keep = {i for i in kind if i in used}
        removed = sorted(set(kind) - keep)
        r1_only = [i for i in removed if i in used_r1]
        unused = [i for i in removed if i not in used_r1]

        def by_kind(ids):
            return dict(sorted(collections.Counter(str(kind[i]) for i in ids).items()))
        info = {"entities": len(kind), "kept": len(keep), "removed": len(removed), "removed_r1_only": len(r1_only),
                "removed_in_no_statement": len(unused), "routes": dict(sorted(routes.items())),
                "entities_by_kind": by_kind(kind), "kept_by_kind": by_kind(keep),
                "removed_r1_only_by_kind": by_kind(r1_only), "removed_in_no_statement_by_kind": by_kind(unused),
                "removed_sha256": sha_bytes("\n".join(removed).encode("utf-8"))}
        _STATE["keep"] = (frozenset(keep), info)
    return _STATE["keep"]


# ---------------------------------------------------------------- hooks
def make_hook(variant):
    """The a3 P1 hook: PermissionError on open/listdir/scandir of a path rsi5_guard.closed names a P4 rule, at every
    depth; in a3-2 also on seeds-v1.json. Returned uninstalled (the self-test calls it directly)."""
    if variant not in VARIANTS:
        raise ValueError("variant " + str(variant))
    seeds = _SEEDS_N if variant == "a3-2" else None

    def hook(event, args):
        if event in OPEN_EVENTS and args and isinstance(args[0], (str, bytes, os.PathLike)):
            why = G.closed(args[0])
            if why and why.startswith("P4 "):
                raise PermissionError("A3 P1: " + why)
            if seeds and _norm(args[0]) == seeds:
                raise PermissionError("A3 P1: a3-2 " + SEEDS_NAME)
    return hook


def install_hook(variant):
    if _STATE["hook"]:
        if _STATE["variant"] != variant:
            raise RuntimeError("a3 hook already installed for " + str(_STATE["variant"]))
        return
    sys.addaudithook(make_hook(variant))
    _STATE.update(hook=True, variant=variant)


def _no_network(event, args):
    if event in NET_EVENTS:
        COUNTS["net_blocked"][event] += 1
        raise PermissionError("A3 no network: " + event)


def install_no_network():
    if not _STATE["net"]:
        sys.addaudithook(_no_network)
        _STATE["net"] = True


def _v3_recorder(event, args):
    if event == "open" and args and isinstance(args[0], (str, bytes, os.PathLike)):
        which = _V3_N.get(_norm(args[0]))
        if which:
            how = "routed" if getattr(_LOCAL, "routed", False) else "direct"
            COUNTS["v3_opens"][f"{which} {how} {caller(depth=2, n=2)}"] += 1


def install_v3_recorder():
    if not _STATE["v3rec"]:
        sys.addaudithook(_v3_recorder)
        _STATE["v3rec"] = True


# ---------------------------------------------------------------- chain patches
def record_pools(rr):
    """Wrap r3_resolve.Pools.__init__ (r3_resolve.py:129): counts of each pool built (s1.md §3.1), no names."""
    orig = rr.Pools.__init__
    if getattr(orig, "a3_wrapped", False):
        return
    sig = inspect.signature(orig)
    u_ids = {"chembl:" + r["chembl"] for r in u_records()}

    def init(self, *a, **k):
        orig(self, *a, **k)
        b = sig.bind(self, *a, **k).arguments
        comps = b.get("compounds") or {}
        COUNTS["pools"].append({
            "caller": caller(), "seeds_rows": len(b.get("seeds_rows") or ()),
            "seed_keys": len(self.seed_idx), "seed_ids": len({i for v in self.seed_idx.values() for i in v}),
            "protein_ids": len(b.get("protein_names") or {}), "prot_keys": len(self.prot_idx),
            "family_ids": len(b.get("families") or {}), "fam_keys": len(self.fam_idx),
            "compound_ids": len(comps), "compound_ids_in_u": len(set(comps) & u_ids), "comp_keys": len(self.comp_idx)})
    init.a3_wrapped = True
    rr.Pools.__init__ = init


def count_cache_misses(net):
    """Wrap net.CacheMiss.__init__ (net.py:50; raised at :180 when offline and uncached): counted by host only."""
    cls = net.CacheMiss
    if getattr(cls.__init__, "a3_wrapped", False):
        return

    def init(self, *a):
        Exception.__init__(self, *a)
        parts = str(a[0]).split(" ", 1) if a else []
        host = urllib.parse.urlparse(parts[1]).hostname if len(parts) == 2 else None
        COUNTS["cache_misses"][host or "?"] += 1
    init.a3_wrapped = True
    cls.__init__ = init


def stop_cache_misses(net):
    """Rule 9 / D-107 (counted, never fetched): a plain net.CacheMiss out of r3b_resolve.Web.get_json (:380-391 re-raises
    one unless the URL is capped) becomes LookupStop("LOOKUP_CAP"), the class the chain gives an offline rebuild's lookup
    not made (:361-362), so the mention ends UNRESOLVED (:585-586) and the build goes on. Counted by host in miss_stops;
    CacheMiss subclasses (rsi1_net.DryRun, LookupDeferred) pass unchanged. Imported here, after install_hook()."""
    import r3b_resolve as rb
    orig = rb.Web.get_json
    if getattr(orig, "a3_wrapped", False):
        return

    def get_json(self, url, query):
        try:
            return orig(self, url, query)
        except net.CacheMiss as e:
            if type(e) is not net.CacheMiss:
                raise
            COUNTS["miss_stops"][urllib.parse.urlparse(url).hostname or "?"] += 1
            raise rb.LookupStop("LOOKUP_CAP") from None
    get_json.a3_wrapped = True
    rb.Web.get_json = get_json


def patch_chain(variant, R, rs, rr, net):
    """The a3 patches of one chain stage (s1.md §2.1-§2.3, §3): P4 kept closed through the chain; the drug-pool router;
    the Pools and cache-miss counters; offline; in a3-2 the seeds and store v3 routers."""
    if variant not in VARIANTS:
        raise ValueError("variant " + str(variant))
    R.chain_scope = R.rsi5_scope
    if not getattr(rs.read_json, "a3_router", None):
        rs.read_json = drugs_router(rs.read_json)
    record_pools(rr)
    count_cache_misses(net)
    stop_cache_misses(net)
    net.set_offline(True)
    if variant == "a3-2":
        if not getattr(rs.load_registry, "a3_router", None):
            rs.load_registry = seeds_router(rs.load_registry)
        if not getattr(rs.read_jsonl, "a3_router", None):
            rs.read_jsonl = v3_router(rs.read_jsonl, v3_keep()[0])


def snapshot():
    def c(x):
        return dict(sorted(x.items()))
    out = {k: c(v) for k, v in COUNTS.items() if k != "pools"}
    out["cache_misses_total"] = sum(COUNTS["cache_misses"].values())
    out["miss_stops_total"] = sum(COUNTS["miss_stops"].values())
    out["pools"] = list(COUNTS["pools"])
    return out
