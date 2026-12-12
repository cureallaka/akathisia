"""The RSI-1 candidate store (HANDOFF-2026-10-13 T2 step 3 and T3; pinned rules P1-P5). No model call.

Every stored R3 extraction is re-resolved with resolution v4 (tools/rsi1_resolve.py Resolver4) by the stores' own
builders, imported unchanged:
- part r3e: P3A's, P3C's and P3E's extractions through tools/r3e_store.py `run("build", ...)` with its own context
  (load_context) and Resolver4 in place of Resolver3;
- part r3f: P5N's extractions through tools/r3f_store.py `run(...)`, with its context and Resolver4 passed in, and the
  part r3e store standing where store r3e stood (so a P5N statement whose stmt_id part r3e admits is DUPLICATE_OF_R3E,
  as before).
The guard-name and UniProt-name tables are read from each store's own files and written only under work/rsi1/names/;
network profile RSI1 (tools/rsi1_net.py) wraps each store's own profile; caps come from runs/RSI-1/dry-run.json.
store/rsi1/ is INERT (P3): no engine, run or registration loads it; a statement it admits that stores r3e and r3f did
not is labelled RSI1_CANDIDATE and reaches no map before the unchanged gate judges it.

    py -B discovery/mechmap/tools/rsi1_store.py dry-run          # T2 s3: predicted live requests per host (no request)
    py -B discovery/mechmap/tools/rsi1_store.py build [--fetch]  # T3 s1-s2: work/rsi1/build, store/rsi1, runs/RSI-1
    py -B discovery/mechmap/tools/rsi1_store.py --check          # rebuild offline to a temp dir, compare
Outputs: work/rsi1/build/<part>/{work,store}/ (gitignored: full records and mention strings); store/rsi1/
statements-b.jsonl, entities.jsonl, quarantine-counts.json, manifest.json; runs/RSI-1/rules.json, metrics.json (and
dry-run.json from dry-run). No wall-clock.
"""
import collections
import contextlib
import gzip
import hashlib
import json
import math
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "panel"))
import rsi1_guard  # noqa: E402

MM = os.path.normpath(os.path.join(HERE, ".."))
WORK_RSI1 = os.path.join(MM, "work", "rsi1")
BUILD = os.path.join(WORK_RSI1, "build")
STORE_RSI1 = os.path.join(MM, "store", "rsi1")
RUNS_RSI1 = os.path.join(MM, "runs", "RSI-1")
DRY_DOC = os.path.join(RUNS_RSI1, "dry-run.json")
METRICS_DOC = os.path.join(RUNS_RSI1, "metrics.json")
RULES_DOC = os.path.join(RUNS_RSI1, "rules.json")
PARTS = ("r3e", "r3f")
WORK_FILES = ("statements.jsonl", "quarantine.jsonl", "mentions.jsonl")
PART_STORE_FILES = ("statements-b.jsonl", "entities.jsonl", "quarantine-counts.json", "carry-over.json", "manifest.json")
STORE_FILES = ("statements-b.jsonl", "entities.jsonl", "quarantine-counts.json", "manifest.json")
BEFORE = {"r3e": ("work/store-r3e", "store/r3e"), "r3f": ("work/store-r3f", "store/r3f")}
LABEL = "RSI1_CANDIDATE"
TOOLS = ["rsi1_store.py", "rsi1_resolve.py", "rsi1_net.py", "rsi1_guard.py"]
BRIEF = "discovery/mechmap/HANDOFF-2026-10-13.md"


def rel(p):
    return os.path.relpath(p, MM).replace(os.sep, "/")


def sha_lf(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(obj, indent=1, sort_keys=True, ensure_ascii=False) + "\n")


def write_jsonl(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n")


@contextlib.contextmanager
def patched(mod, **attrs):
    old = {k: getattr(mod, k) for k in attrs}
    for k, v in attrs.items():
        setattr(mod, k, v)
    try:
        yield
    finally:
        for k, v in old.items():
            setattr(mod, k, v)


# ---------------------------------------------------------------- one part
def load_part(part, online, names_root):
    """(ctx, Resolver4, tables-check) of a part: the store's own context (its profile wrapped by RSI1), its names
    tables written only under names_root/<part>/."""
    import rsi1_net
    import rsi1_resolve as r4
    if part == "r3e":
        import net_p3e
        import r3e_store as res
        rsi1_net.wrap(net_p3e)
        ctx = res.load_context(online)
        base_cap = res.CAP_FILE_E
    else:
        import net_p5n
        import r3f_store as rfs
        rsi1_net.wrap(net_p5n)
        ctx = rfs.load_context(online)
        base_cap = rfs.CAP_FILE_F
    d = os.path.join(names_root, part)
    os.makedirs(d, exist_ok=True)
    ctx["nmx"].guard_file = os.path.join(d, "guard-names.json")
    ctx["nmx"].uniprot_file = os.path.join(d, "uniprot-names.json")
    res4, check = r4.build(ctx, base_cap, os.path.join(WORK_RSI1, "lookup-cap-" + part + ".json"))
    res4.abbrevs_by_pmid = ctx["abbrevs"]
    return ctx, res4, check


def build_part(part, online, out, names_root, r3e_store_dir=None):
    """Build one part into out/<part>/{work,store}; returns (manifest, quarantine counts, Resolver4)."""
    import r3c_store as rcs
    import r3e_store as res
    import r3f_store as rfs
    w, s = os.path.join(out, part, "work"), os.path.join(out, part, "store")
    ctx, res4, check = load_part(part, online, names_root)
    if part == "r3e":
        man, qc = res.run("build", online, w, s, ctx=ctx, res2=res4, check_doc=check)
    else:
        with patched(rfs, load_context=lambda _online: ctx), \
                patched(rcs, resolver=lambda _ctx, _check=None, web=None: (res4, check)), \
                patched(res, STORE_R3E=r3e_store_dir):
            man, qc = rfs.run(online, w, s)
    hits = [dict(h, ctx=c, name=n, kind=k) for (c, n, k), h in sorted(res4.hits.items(), key=lambda x: (str(x[0][0]), x[0][1], x[0][2]))]
    write_jsonl(os.path.join(out, part, "rule-hits.jsonl"), hits)
    write_json(os.path.join(out, part, "lookup-stops.json"), dict(sorted(res4.stops.items())))
    return man, qc, res4


# ---------------------------------------------------------------- T2 step 3: the dry run
def hostname(url):
    import urllib.parse
    return urllib.parse.urlparse(url).hostname


def lookup_kind(url):
    if "molecule/search.json" in url:
        return "CHEMBL_SEARCH"
    if "uniprotkb/search" in url and "gene_exact" in url:
        return "UNIPROT_GENE"
    if "ols4/api/search" in url:
        return "OLS4_SEARCH"
    return "OTHER"


def dry_run():
    """Predicted live requests per host for resolution v4 over every stored extraction, with nothing sent; and the
    NO_REGISTERED_NAME mentions split into LOOKED_UP (a cached negative) and NEVER_LOOKED_UP (brief §1.3; the S2
    orchestrator scoping)."""
    rsi1_guard.install(network=False)
    import net
    import r3b_resolve as rb
    import r3c_resolve as rc
    import rsi1_diagnose as dg
    import rsi1_net
    rsi1_net.dry(True)
    rsi1_net.set_caps({})
    tmp = os.path.join(WORK_RSI1, "dry")   # kept for review (gitignored); replaced on every dry run
    if os.path.isdir(tmp):
        shutil.rmtree(tmp)
    stops, hits_by_rule, nrn = {}, collections.Counter(), {}
    dry_forms = set()
    try:
        for part in PARTS:
            _man, _qc, res4 = build_part(part, True, tmp, os.path.join(tmp, "names"),
                                         r3e_store_dir=os.path.join(tmp, "r3e", "store"))
            stops[part] = dict(sorted(res4.stops.items()))
            dry_forms |= res4.dry_forms
            for (_c, _n, k), h in res4.hits.items():
                hits_by_rule[f"{part}:{h['rule']}:{k}:{h['state']}"] += 1
            # the hypothetical below is counted apart from the v4 prediction
            v4_pred = {h: set(u) for h, u in rsi1_net.PREDICTED.items()}
            nrn[part] = no_registered_name_split(part, res4, dg, rb, rc, rsi1_net, net)
            rsi1_net.PREDICTED.clear()
            rsi1_net.PREDICTED.update(v4_pred)
    finally:
        rsi1_net.dry(False)
    pred = {h: sorted(u) for h, u in sorted(rsi1_net.PREDICTED.items())}
    by_host_kind = collections.Counter((hostname(u), lookup_kind(u)) for us in pred.values() for u in us)
    label_bound = sum(v for p in stops.values() for k, v in p.items() if k == "DRY_RUN")
    label_bound_names = len(dry_forms)
    predicted = {h: len(u) for h, u in pred.items()}
    # an upper bound on the label requests a hit could need: one molecule/<id>.json per distinct predicted search
    predicted_with_labels = dict(predicted)
    if label_bound_names:
        predicted_with_labels["www.ebi.ac.uk"] = predicted_with_labels.get("www.ebi.ac.uk", 0) + label_bound_names
    caps = {}
    for h in rsi1_net.LIVE_HOSTS:
        n = predicted_with_labels.get(h, 0)
        caps[h] = None if n > rsi1_net.MAX_CAP else min(rsi1_net.MAX_CAP, int(math.ceil(n * 1.1)))
    doc = {"schema": "mechmap/rsi1-dry-run/v1", "brief": BRIEF + " T2 s3", "resolution": "rsi1-resolution-v4",
           "unit": "distinct request URLs resolution v4 would send live (cache first: every root the stores' own "
                   "profiles read, then work/cache/http-rsi1); nothing was sent",
           "predicted_searches_by_host": predicted,
           "predicted_urls": pred,
           "predicted_by_host_and_lookup": {f"{h}:{k}": n for (h, k), n in sorted(by_host_kind.items())},
           "label_requests_upper_bound": label_bound_names,
           "predicted_with_label_bound_by_host": dict(sorted(predicted_with_labels.items())),
           "dry_run_mention_stops_by_part": stops, "dry_run_stops_total": label_bound,
           "rule_hits_offline_by_part_rule_kind": dict(sorted(hits_by_rule.items())),
           "caps": caps,
           "cap_rule": "brief §1.3: prediction (searches plus the label bound) plus 10%, rounded up, at most 300; a "
                       "host above 300 is deferred (None): nothing live, its mentions LOOKUP_DEFERRED",
           "deferred_hosts": sorted(h for h, c in caps.items() if c is None),
           "no_registered_name": nrn}
    write_json(DRY_DOC, doc)
    print("predicted searches by host", json.dumps(predicted), "by host and lookup", json.dumps(doc["predicted_by_host_and_lookup"]))
    print("label bound", label_bound_names, "with labels", json.dumps(doc["predicted_with_label_bound_by_host"]), "caps", json.dumps(caps))
    print("offline rule hits", json.dumps(doc["rule_hits_offline_by_part_rule_kind"]))
    print("stops", json.dumps(stops))
    for part, v in nrn.items():
        print("NO_REGISTERED_NAME", part, json.dumps({k: v[k] for k in ("rows", "by_state", "by_state_and_kind", "never_looked_up_route")}))
        print("  hypothetical", part, json.dumps(v["hypothetical_chembl_route_for_never_looked_up"]))
    return 0


def no_registered_name_split(part, res4, dg, rb, rc, rsi1_net, net):
    """For every NO_REGISTERED_NAME row of the T1 diagnosis (work/rsi1/diag/<part>-mentions.jsonl), replay the
    unchanged chain (a fresh Resolver3, offline) and record the name lookups it makes: LOOKED_UP when at least one
    name lookup (a ChEMBL search, a UniProt gene search, an OLS4 search) is served from cache, NEVER_LOOKED_UP when
    the chain makes none. A never-looked-up mention gets its route under the registered rules: SMALL_MOLECULE ->
    NO_ROUTE (r3-resolution-v2: the r2-admission-v1 list only); PROTEIN kinds -> BELOW_MIN_GENE (fewer than 3
    characters). Under resolution v4 no never-looked-up mention has a lookup route, so it predicts no request; the
    requests the DRUG route (ChEMBL search) WOULD need for them are counted as a hypothetical, not sent."""
    path = os.path.join(dg.DIAG, part + "-mentions.jsonl")
    rows = [m for m in read_jsonl(path) if m["slot"] == "ENTITY"]
    rows = [m for m in rows if dg.cause_of(m) == "NO_REGISTERED_NAME"]
    import urllib.parse
    ctx_ab = res4.abbrevs_by_pmid
    r3 = rc.Resolver3(res4.v1, res4.t, rc.Web3(cap_file=None))
    state, by_kind, route = collections.Counter(), collections.Counter(), collections.Counter()
    hyp_urls, seen = set(), {}
    for m in rows:
        k = (m["pmid"], m["name"], m["kind"])
        if k not in seen:
            ab = (ctx_ab or {}).get(m["pmid"], {})
            rsi1_net.TRACE = []
            try:
                r3.resolve(m["name"], m["kind"], ab, ctx=("NRN", m["pmid"]))
            finally:
                tr, rsi1_net.TRACE = rsi1_net.TRACE, None
            looked = [u for u, by in tr if lookup_kind(u) != "OTHER"]
            st = "LOOKED_UP" if looked else "NEVER_LOOKED_UP"
            rt = None
            if st == "NEVER_LOOKED_UP":
                rt = "NO_ROUTE" if m["kind"] == "SMALL_MOLECULE" else (
                    "BELOW_MIN_GENE" if m["kind"] in rb.rr.PROTEIN_KINDS else "NONE:" + m["kind"])
                if m["kind"] == "SMALL_MOLECULE":
                    d = r3.drug_norm(rb.normalise(rb.expand(rb.strip_trailing_abbr(m["name"].strip()), ab)))
                    for s in (r3.spellings(d) if d else []):
                        url = rb.CHEMBL + "molecule/search.json?" + urllib.parse.urlencode({"q": s, "limit": "100"})
                        try:
                            net.request("GET", url)
                        except rsi1_net.DryRun:
                            hyp_urls.add(url)
                        except net.CacheMiss:
                            hyp_urls.add(url)
            seen[k] = (st, rt)
        st, rt = seen[k]
        state[st] += 1
        by_kind[f"{st}:{m['kind']}"] += 1
        if rt:
            route[f"{rt}:{m['kind']}"] += 1
    distinct = collections.Counter(st for st, _rt in seen.values())
    return {"rows": len(rows), "distinct_pmid_name_kind": len(seen), "by_state": dict(sorted(state.items())),
            "distinct_by_state": dict(sorted(distinct.items())), "by_state_and_kind": dict(sorted(by_kind.items())),
            "never_looked_up_route": dict(sorted(route.items())),
            "predicted_requests_under_v4": 0,
            "hypothetical_chembl_route_for_never_looked_up": {
                "note": "not sent: SMALL_MOLECULE has no registered lookup route (maintainer decision)",
                "uncached_search_urls_by_host": dict(sorted(collections.Counter(hostname(u) for u in hyp_urls).items()))}}


# ---------------------------------------------------------------- T3: build, compose, metrics
def caps_from_dry_run():
    doc = read_json(DRY_DOC)
    return doc["caps"]


def build(online, out=BUILD, store_out=STORE_RSI1, runs_out=RUNS_RSI1, names_root=None):
    import rsi1_net
    rsi1_guard.install(network=online)
    rsi1_net.set_caps(caps_from_dry_run())
    names_root = names_root or os.path.join(WORK_RSI1, "names")
    man_e, qc_e, _res_e = build_part("r3e", online, out, names_root)
    man_f, qc_f, _res_f = build_part("r3f", online, out, names_root, r3e_store_dir=os.path.join(out, "r3e", "store"))
    compose(out, store_out, {"r3e": man_e, "r3f": man_f}, {"r3e": qc_e, "r3f": qc_f})
    m = metrics(out, store_out)
    write_json(os.path.join(runs_out, "metrics.json"), m)
    write_json(os.path.join(runs_out, "rules.json"), rules_doc())
    return m


def rules_doc():
    import rsi1_resolve as r4
    return {"schema": "mechmap/rsi1-rules/v1", "brief": BRIEF + " P1", "resolution": r4.VERSION,
            "applies_after": "tools/r3c_resolve.py Resolver3, unchanged: a RESOLVED outcome, a registered unresolved "
                             "class and a lookup stop are returned as they are; places, readouts, SMALL_MOLECULE, "
                             "REGION and CELL_POPULATION are never touched",
            "decision": "the first rule that yields ids decides: one id resolves, two or more make the mention "
                        "AMBIGUOUS (P1: nothing is guessed)",
            "never_compared": "a stereo descriptor ((+), (-), (±), (R), D-, L-, levo, dextro, a dangling leading sign) "
                              "or an isotope bracket, on the mention or on a ChEMBL name (R4, R5)",
            "rules": r4.RULES}


def new_label_rows(out):
    """stmt_id -> sorted rules that resolved one of its ends, for statements part r3e/r3f admits that the stores did
    not (RSI1_CANDIDATE)."""
    hits = {}
    for part in PARTS:
        for h in read_jsonl(os.path.join(out, part, "rule-hits.jsonl")):
            hits.setdefault((h["ctx"], h["name"]), set()).add(h["rule"])
    return hits


def compose(out, store_out, mans, qcs):
    """store/rsi1/: the part r3f projection (part r3e's rows and P5N's new ones), new rows labelled; entities; counts;
    manifest."""
    import r3e_store as res
    import r3f_store as rfs
    import rsi1_resolve as r4
    proj = read_jsonl(os.path.join(out, "r3f", "store", "statements-b.jsonl"))
    before = {r["stmt_id"] for r in read_jsonl(os.path.join(MM, "store", "r3f", "statements-b.jsonl"))}
    hits = new_label_rows(out)
    ment = {}
    for part in PARTS:
        for mrow in read_jsonl(os.path.join(out, part, "work", "mentions.jsonl")):
            ment.setdefault(mrow["stmt_id"], mrow)
    rows, new_rules = [], collections.Counter()
    for r in proj:
        if r["stmt_id"] not in before:
            mrow = ment.get(r["stmt_id"]) or {}
            rules = sorted({x for role in ("SUBJECT", "OBJECT") for x in hits.get((mrow.get("pmid"), (mrow.get("names") or {}).get(role)), ())})
            r = dict(r, rsi1={"label": LABEL, "rules": rules or ["NONE_FOUND"]})
            new_rules["+".join(rules) or "NONE_FOUND"] += 1
        rows.append(r)
    os.makedirs(store_out, exist_ok=True)
    write_jsonl(os.path.join(store_out, "statements-b.jsonl"), rows)
    shutil.copyfile(os.path.join(out, "r3f", "store", "entities.jsonl"), os.path.join(store_out, "entities.jsonl"))
    write_json(os.path.join(store_out, "quarantine-counts.json"),
               {"schema": "mechmap/rsi1-quarantine-counts/v1", "parts": {p: qcs[p] for p in PARTS}})
    tools = {}
    for t in TOOLS:
        with open(os.path.join(HERE, t), "rb") as f:
            tools[t] = hashlib.sha256(f.read()).hexdigest()[:16]
    man = {"schema": "mechmap/rsi1-store/v1", "brief": BRIEF + " T3", "resolution": r4.VERSION,
           "inert": "never loaded by any engine, run or registration (P3); statements stores r3e and r3f did not admit "
                    "carry rsi1.label RSI1_CANDIDATE and reach no map before the unchanged gate judges them",
           "parts": {"r3e": "P3A, P3C, P3E through tools/r3e_store.py run('build') with Resolver4",
                     "r3f": "P5N through tools/r3f_store.py run() with Resolver4, part r3e standing for store r3e"},
           "chembl": mans["r3e"].get("chembl"),
           "statements_total": len(rows), "new_candidates": sum(1 for r in rows if "rsi1" in r),
           "new_candidates_by_rules": dict(sorted(new_rules.items())),
           "part_manifests": {p: {k: mans[p].get(k) for k in ("statements_extracted", "admitted", "new_admitted",
                                                              "quarantined", "dropped", "carry_over")
                                  if k in mans[p]} for p in PARTS},
           "part_store_sha256": {f"{p}/{n}": sha_lf(os.path.join(out, p, "store", n)) for p in PARTS for n in PART_STORE_FILES},
           "part_work_sha256": {f"{p}/{n}": sha_lf(os.path.join(out, p, "work", n)) for p in PARTS for n in WORK_FILES},
           "inputs_sha256": {"store/r3e/manifest.json": sha_lf(os.path.join(res.STORE_R3E, "manifest.json")),
                             "store/r3f/manifest.json": sha_lf(os.path.join(rfs.STORE_R3F, "manifest.json")),
                             "runs/RSI-1/dry-run.json": sha_lf(DRY_DOC)},
           "tool_versions_sha256_16": tools,
           "rule_hits_by_part": {p: dict(sorted(collections.Counter(h["rule"] for h in read_jsonl(os.path.join(out, p, "rule-hits.jsonl"))).items()))
                                 for p in PARTS},
           "lookup_stops_by_part": {p: read_json(os.path.join(out, p, "lookup-stops.json")) for p in PARTS}}
    write_json(os.path.join(store_out, "manifest.json"), man)


# -- metrics
KEY_FIELDS = ("subject", "object", "sign", "relation", "state", "region", "cell_population")


def key_of(r):
    c = r.get("context") or {}
    return {"subject": r["subject"]["id"], "object": r["object"]["id"], "sign": r["sign"], "relation": r["relation"],
            "state": (r.get("system_state") or {}).get("state"), "region": c.get("region"),
            "cell_population": c.get("cell_population")}


def m1(out):
    """Per run: extracted, admitted, dropped and quarantined by reason, before (stores r3e, r3f) and after."""
    doc = {}
    for when in ("before", "after"):
        runs = collections.defaultdict(lambda: {"extracted": 0, "admitted": 0, "quarantined": 0, "quarantined_by_reason": collections.Counter(),
                                                "dropped": collections.Counter()})
        for part in PARTS:
            wdir = os.path.join(MM, BEFORE[part][0]) if when == "before" else os.path.join(out, part, "work")
            sdir = os.path.join(MM, BEFORE[part][1]) if when == "before" else os.path.join(out, part, "store")
            man = read_json(os.path.join(sdir, "manifest.json"))
            qc = read_json(os.path.join(sdir, "quarantine-counts.json"))
            if part == "r3e":
                for run, n in man["extracted_by_run"].items():
                    runs[run]["extracted"] += n
                for k, n in man["dropped_by_run"].items():
                    run, why = k.split(":", 1)
                    runs[run]["dropped"][why] += n
            else:
                runs["P5N"]["extracted"] += man["statements_extracted"]
                for why, n in qc["dropped"].items():
                    runs["P5N"]["dropped"][why] += n
            for r in read_jsonl(os.path.join(wdir, "statements.jsonl")):
                runs[r["extraction"]["run_id"]]["admitted"] += 1
            for q in read_jsonl(os.path.join(wdir, "quarantine.jsonl")):
                runs[q["run"]]["quarantined"] += 1
                runs[q["run"]]["quarantined_by_reason"][q["reason"]] += 1
        doc[when] = {run: {"extracted": v["extracted"], "admitted": v["admitted"], "quarantined": v["quarantined"],
                           "admit_rate": round(v["admitted"] / v["extracted"], 4) if v["extracted"] else None,
                           "quarantined_by_reason": dict(sorted(v["quarantined_by_reason"].items())),
                           "dropped": dict(sorted(v["dropped"].items()))} for run, v in sorted(runs.items())}
    doc["delta_admitted"] = {run: doc["after"][run]["admitted"] - doc["before"].get(run, {}).get("admitted", 0) for run in doc["after"]}
    doc["delta_quarantined_by_reason"] = {
        run: {k: doc["after"][run]["quarantined_by_reason"].get(k, 0) - doc["before"].get(run, {}).get("quarantined_by_reason", {}).get(k, 0)
              for k in sorted(set(doc["after"][run]["quarantined_by_reason"]) | set(doc["before"].get(run, {}).get("quarantined_by_reason", {})))}
        for run in doc["after"]}
    return doc


def m3(out):
    """Every statement stores r3e and r3f admitted (full work records) must be admitted after with the same key."""
    after = {}
    for part in PARTS:
        for r in read_jsonl(os.path.join(out, part, "work", "statements.jsonl")):
            after.setdefault(r["stmt_id"], r)
    doc = {"key_fields": list(KEY_FIELDS)}
    for part in PARTS:
        missing, changed, same = [], [], 0
        for r in read_jsonl(os.path.join(MM, BEFORE[part][0], "statements.jsonl")):
            a = after.get(r["stmt_id"])
            if a is None:
                missing.append(r["stmt_id"])
            elif key_of(a) != key_of(r):
                changed.append({"stmt_id": r["stmt_id"], "fields": sorted(f for f in KEY_FIELDS if key_of(a)[f] != key_of(r)[f])})
            else:
                same += 1
        doc[part] = {"before_admitted": same + len(missing) + len(changed), "same": same, "missing": missing,
                     "changed": changed, "regressions": len(missing) + len(changed)}
    proj_before = {r["stmt_id"]: r for r in read_jsonl(os.path.join(MM, "store", "r3f", "statements-b.jsonl"))}
    proj_after = {r["stmt_id"]: r for r in read_jsonl(os.path.join(out, "r3f", "store", "statements-b.jsonl"))}
    doc["projection_rows_identical"] = sum(1 for k, r in proj_before.items() if proj_after.get(k) == r)
    doc["projection_rows_before"] = len(proj_before)
    doc["regressions"] = sum(doc[p]["regressions"] for p in PARTS)
    return doc


def end_entity(eid):
    import r3_store as rs
    if eid.startswith("var:"):
        return rs.parse_var(eid)[0]
    m = rs.iv.STATE.match(eid)
    return m.group(1) if m else eid


def m2():
    """Corroboration by an R1 record of store v3: (subject, object, sign) with a variable read as its entity and a
    protein state as its protein; EXACT, else FAMILY_LEVEL (an end replaced by a family it belongs to or a member of
    it, store v3 entities), else NONE. For the newly admitted (RSI1_CANDIDATE) and, as the baseline, store r3e's."""
    r1 = set()
    with gzip.open(os.path.join(MM, "store", "v3", "statements-b.jsonl.gz"), "rt", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if (r.get("extraction") or {}).get("route") == "R1":
                r1.add((end_entity(r["subject"]["id"]), end_entity(r["object"]["id"]), r["sign"]))
    fams_of, members = collections.defaultdict(set), {}
    with open(os.path.join(MM, "store", "v3", "entities.jsonl"), encoding="utf-8") as f:
        for line in f:
            e = json.loads(line)
            if e.get("members"):
                members[e["id"]] = set(e["members"])
                for x in e["members"]:
                    fams_of[x].add(e["id"])

    def near(x):
        return {x} | fams_of.get(x, set()) | members.get(x, set())

    def grade(r):
        s, o = end_entity(r["subject"]["id"]), end_entity(r["object"]["id"])
        if (s, o, r["sign"]) in r1:
            return "EXACT"
        if any((a, b, r["sign"]) in r1 for a in near(s) for b in near(o)):
            return "FAMILY_LEVEL"
        return "NONE"

    def share(rows):
        c = collections.Counter(grade(r) for r in rows)
        n = len(rows)
        return {"statements": n, "by_grade": dict(sorted(c.items())),
                "exact_share": round(c["EXACT"] / n, 4) if n else None,
                "exact_or_family_share": round((c["EXACT"] + c["FAMILY_LEVEL"]) / n, 4) if n else None}
    return share, r1


def metrics(out, store_out):
    import rsi1_net
    share, r1 = m2()
    rows = read_jsonl(os.path.join(store_out, "statements-b.jsonl"))
    new = [r for r in rows if "rsi1" in r]
    base = read_jsonl(os.path.join(MM, "store", "r3e", "statements-b.jsonl"))
    cnt = lambda f, rr: dict(sorted(collections.Counter(f(r) for r in rr).items()))  # noqa: E731
    import r3_store as rs
    m3doc = m3(out)
    doc = {"schema": "mechmap/rsi1-metrics/v1", "brief": BRIEF + " T3", "dev_metrics": "registry/rsi-v1.json dev_metrics",
           "M1": m1(out),
           "M2": {"rule": "(subject, object, sign) in an R1 record of store v3 (route R1: ChEMBL, SIGNOR, UniProt-CA); a "
                          "variable's entity, a protein state's protein; FAMILY_LEVEL: an end replaced by a family it "
                          "belongs to or one of its members (store v3 entities), counted separately",
                  "r1_triples": len(r1), "newly_admitted": share(new), "baseline_store_r3e_admitted": share(base)},
           "M3": m3doc,
           "M4": {"model_calls": 0, "spend_usd": 0, "live_requests_by_host": dict(sorted(rsi1_net.counts().items())),
                  "points": None, "points_source": "the loop ledger; per-session estimates in the brief's §10 LOG "
                                                   "(COMMON RULES rule 8: hand-typed numbers only in the LOG)"},
           "new_candidates": {"total": len(new), "by_rules": cnt(lambda r: "+".join(r["rsi1"]["rules"]), new),
                              "by_relation": cnt(lambda r: r["relation"], new),
                              "by_run": cnt(lambda r: r["extraction"]["run_id"], new),
                              "by_subject_level": cnt(lambda r: rs.level_of(r["subject"]["id"]), new),
                              "by_object_level": cnt(lambda r: rs.level_of(r["object"]["id"]), new)}}
    return doc


# ---------------------------------------------------------------- --check
def check():
    tmp = tempfile.mkdtemp(prefix="mm-rsi1-check-")
    try:
        out, s, r = os.path.join(tmp, "build"), os.path.join(tmp, "store"), os.path.join(tmp, "runs")
        build(False, out, s, r, names_root=os.path.join(tmp, "names"))
        bad = []
        for d_new, d_old, names_ in ((s, STORE_RSI1, STORE_FILES), (r, RUNS_RSI1, ("metrics.json", "rules.json"))):
            for n in names_:
                a, b = os.path.join(d_new, n), os.path.join(d_old, n)
                if not os.path.exists(b) or sha_lf(a) != sha_lf(b):
                    bad.append(rel(b))
        for part in PARTS:
            for n in WORK_FILES:
                a, b = os.path.join(out, part, "work", n), os.path.join(BUILD, part, "work", n)
                if not os.path.exists(b) or sha_lf(a) != sha_lf(b):
                    bad.append(rel(b))
        print("rsi1_store --check:", "identical" if not bad else "DIFFERENT " + ",".join(bad))
        return 0 if not bad else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    a = sys.argv[1:]
    if a[:1] == ["--check"]:
        sys.exit(check())
    if a[:1] == ["dry-run"]:
        sys.exit(dry_run())
    if a[:1] == ["build"]:
        m = build("--fetch" in a)
        print("M1 delta admitted", json.dumps(m["M1"]["delta_admitted"]))
        print("M2 new", json.dumps(m["M2"]["newly_admitted"]), "baseline", json.dumps(m["M2"]["baseline_store_r3e_admitted"]))
        print("M3 regressions", m["M3"]["regressions"], "projection identical", m["M3"]["projection_rows_identical"], "of", m["M3"]["projection_rows_before"])
        print("M4", json.dumps(m["M4"]))
        print("new candidates", json.dumps(m["new_candidates"]))
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
