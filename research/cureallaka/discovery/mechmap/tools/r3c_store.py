"""The R3c store (HANDOFF-2026-10-07b P4, T4; registry/r3-slice-v2.json `store` and `resolution_fixes`,
r3-resolution-v2.json, r3-readouts-v2.json and r3-readouts-v3.json). No model call and no new reading: P3a's
extraction (runs/P3A/extract/status.jsonl, work/p3a/extract/<pmid>.json) and P3c's (runs/P3C/extract/status.jsonl,
work/p3c/extract/<pmid>.json), P3a's papers first, go through store r3b's builder (tools/r3b_store.py Builder2 and
P3a's checks, imported unchanged) with these changes:
- names: tools/r3c_resolve.py (resolution v2 with the name fixes; failed lookups sent again under net profile P3C);
- extraction block: a P3c paper's statement records tool r3c_extract and run P3C (the content id does not read it);
- readouts: a BEHAVIOUR_MEASURE object is matched as store r3b matched it (the v1 phrases first, then the normalised
  phrase by exact equality in a cleared table), with one table per mode:
    pre   (P4 pre-store): table v2 (runs/P3B/readouts-v2-cleared.json). A phrase with no entry is quarantined
          UNMAPPED_READOUT (NO_PHRASE) and probed as store r3b's pre-store probed it: `candidate` is the phrase when
          every other check passes, else null with `probe_reason` the first other failing check;
    build (P4 final store): table v3 (runs/P3C/readouts-v3-cleared.json). A phrase with no entry is NO_PHRASE.
  In both modes a phrase the table lists AMBIGUOUS is quarantined with cause AMBIGUOUS_PHRASE (never a candidate).
Every other check is P3a's. The census looks up every mention of every well-formed, quote-valid statement once.
Carry-over (`carry`): every store/r3b statement must reappear in store/r3c with the same stmt_id and projected record,
except statements whose readout phrase table v3 makes AMBIGUOUS (a v2 pair removed), which are listed; any other
difference is a defect of this module.
Outputs:
  pre:   work/store-r3c-pre/statements.jsonl, quarantine.jsonl (run, reason, cause, phrase, candidate, probe_reason,
         statement), census.json (counts only); nothing tracked.
  build: work/store-r3c/statements.jsonl, quarantine.jsonl, mentions.jsonl (names as written, for the rendering);
         store/r3c/statements-b.jsonl (projection as store/r3b), entities.jsonl, quarantine-counts.json (by reason,
         by run, by unresolved class, the census), carry-over.json (stmt ids only), manifest.json (tool hashes,
         registry files, the ChEMBL release). No wall-clock.

    py -B discovery/mechmap/tools/r3c_store.py pre [--fetch]     # the pre-store (T4 s1)
    py -B discovery/mechmap/tools/r3c_store.py build [--fetch]   # store r3c (T4 s3)
    py -B discovery/mechmap/tools/r3c_store.py --check           # rebuild offline to a temp dir, compare
    py -B discovery/mechmap/tools/r3c_store.py carry             # store/r3b carried over (exit 1 on a defect)
"""
import collections
import hashlib
import json
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import names as nm  # noqa: E402
import net  # noqa: E402
import net_p3c  # noqa: E402
import passb  # noqa: E402
import r3_store as rs  # noqa: E402
import r3b_resolve as rb  # noqa: E402
import r3b_store as rbs  # noqa: E402
import r3c_resolve as rc  # noqa: E402
import validate_v3  # noqa: E402
from mmlib import load_registry  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
RUNS_P3C = os.path.join(MM, "runs", "P3C")
WORK_P3C = rc.WORK_P3C
WORK_PRE = os.path.join(MM, "work", "store-r3c-pre")
WORK_R3C = os.path.join(MM, "work", "store-r3c")
STORE_R3C = os.path.join(MM, "store", "r3c")
SEL_C = os.path.join(RUNS_P3C, "selection.json")
STATUS_C = os.path.join(RUNS_P3C, "extract", "status.jsonl")
EXTRACT_DIR_C = os.path.join(MM, "work", "p3c", "extract")
EXTRACT_ITEMS_C = os.path.join(MM, "work", "items", "r3c-extract.jsonl")
CLEARED_V2 = rbs.CLEARED_V2
CLEARED_V3 = os.path.join(RUNS_P3C, "readouts-v3-cleared.json")
WORK_FILES = rbs.WORK_FILES
STORE_FILES = ["statements-b.jsonl", "entities.jsonl", "quarantine-counts.json", "carry-over.json", "manifest.json"]
TOOLS = rbs.TOOLS + ["r3c_store.py", "r3c_resolve.py", "net_p3c.py"]
REGISTRY = rbs.REGISTRY + ["r3-slice-v2.json", "r3-readouts-v3.json"]
EXTRACTION_P3C = {"route": "R3", "tool": "r3c_extract", "tool_version": "r3-extract-v1", "run_id": "P3C"}
RUNS = ("P3A", "P3C")


# ---------------------------------------------------------------- readout tables
def table_of(doc):
    """(normalised phrase -> (construct, direction), {AMBIGUOUS normalised phrases}) from a cleared-table document."""
    return rbs.readouts_v2(doc), {rbs.readout_norm(a["phrase"]) for a in doc.get("ambiguous") or []}


# ---------------------------------------------------------------- the builder
class Builder3(rbs.Builder2):
    """Store r3b's Builder2 with one readout step for both modes and the P3c extraction block (module docstring)."""

    def __init__(self, pools, res2, p10, mode, table, ambiguous=(), run_of=None):
        super().__init__(pools, res2, p10, "build", table)
        self.mode3, self.ambiguous, self.run_of = mode, set(ambiguous), run_of or {}

    def record(self, s, pmid, pub, mesh, pclass):
        self.names = {}
        rel = s["relation"]
        subj, obj = s["subject"], s["object"]
        sign = rs.VOCAB["relations"][rel]["sign"] if rel != "ACTIVE_FORM" else "UNKNOWN"
        if subj["kind"] == "BEHAVIOUR_MEASURE":
            self.unmapped_readouts["AS_SUBJECT"] += 1
            raise rbs._rq("AS_SUBJECT")
        construct, candidate = None, None
        if obj["kind"] == "BEHAVIOUR_MEASURE":
            o = self.pools.readout(obj["name"])
            if rel not in rs.READOUT_RELATIONS:
                self.unmapped_readouts["RELATION"] += 1
                raise rbs._rq("RELATION")
            if o.state == "RESOLVED":
                construct = o.id
                rel, sign = rs.READOUT_RELATIONS[rel]
            elif len(o.cands) > 1:
                self.unmapped_readouts["TWO_CONSTRUCTS"] += 1
                raise rbs._rq("TWO_CONSTRUCTS")
            else:
                phrase = rbs.readout_norm(rb.expand(obj["name"], self.abbrevs))
                hit = self.readouts2.get(phrase)
                if hit is not None:
                    construct = hit[0]
                    rel, sign = rbs.signed(rel, hit[1])
                    self.names["READOUT"] = obj["name"]
                elif phrase in self.ambiguous:
                    self.unmapped_readouts["AMBIGUOUS_PHRASE"] += 1
                    raise rbs._rq("AMBIGUOUS_PHRASE", phrase=phrase)
                elif self.mode3 == "build":
                    self.unmapped_readouts["NO_PHRASE"] += 1
                    raise rbs._rq("NO_PHRASE", phrase=phrase)
                else:
                    self.unmapped_readouts["NO_PHRASE"] += 1
                    candidate = phrase
                    construct = rbs.PROBE
                    rel, sign = rs.READOUT_RELATIONS[rel]
        try:
            r = self._rest(s, rel, sign, construct, subj, obj, pmid, pub, mesh, pclass)
        except rs.Q as q:
            if candidate is not None:
                raise rbs._rq("NO_PHRASE", phrase=candidate, probe_reason=q.reason)
            raise
        if candidate is not None:
            raise rbs._rq("NO_PHRASE", phrase=candidate, candidate=candidate)
        return r

    def _rest(self, s, rel, sign, construct, subj, obj, pmid, pub, mesh, pclass):
        r = super()._rest(s, rel, sign, construct, subj, obj, pmid, pub, mesh, pclass)
        if self.run_of.get(pmid) == "P3C":
            r["extraction"] = dict(EXTRACTION_P3C)
            errs = validate_v3.check(r)
            if errs:
                raise rs.Q("VALIDATION_" + sorted({c for c, _ in errs})[0])
        return r


# ---------------------------------------------------------------- inputs
def seed_names_files():
    """work/p3c/guard-names.json and uniprot-names.json start as copies of P3b's; P3c adds to its own copies only."""
    os.makedirs(WORK_P3C, exist_ok=True)
    for n in ("guard-names.json", "uniprot-names.json"):
        dst, src = os.path.join(WORK_P3C, n), os.path.join(rbs.WORK_P3B, n)
        if not os.path.exists(dst) and os.path.exists(src):
            shutil.copyfile(src, dst)


def _run_inputs(sel_path, status_path, extract_dir):
    sel = rs.read_json(sel_path)
    if sel is None:
        raise FileNotFoundError(os.path.relpath(sel_path, MM) + " is missing")
    status = {r["pmid"]: r for r in rs.read_jsonl(status_path)} if os.path.exists(status_path) else {}
    kept = [p for q in sel["order"] for p in sel["queries"][q]["pmids"]]
    answers = {}
    for p in sel["selected_for_extraction"]:
        if (status.get(p) or {}).get("status") == "OK":
            answers[p] = (rs.read_json(os.path.join(extract_dir, p + ".json")) or {}).get("statements") or []
    return sel, status, kept, answers


def load_context(online):
    """Everything a build needs (net under profile P3C; offline unless online)."""
    import store
    net_p3c.install()
    net.set_offline(not online)
    parts = {"P3A": _run_inputs(os.path.join(rs.RUNS, "selection.json"), os.path.join(rs.RUNS, "extract", "status.jsonl"),
                                rs.EXTRACT_DIR),
             "P3C": _run_inputs(SEL_C, STATUS_C, EXTRACT_DIR_C)}
    pmids, run_of, status, answers, recs = [], {}, {}, {}, {}
    for run in RUNS:
        sel, st, kept, ans = parts[run]
        recs.update(passb.pubmed_records(kept, {}))
        for p in sel["selected_for_extraction"]:
            if p not in run_of:
                pmids.append(p)
                run_of[p] = run
        status.update(st)
        answers.update(ans)
    pc = store.pubclass({p: recs[p] for p in pmids if p in recs})
    ents = {e["id"]: e for e in rs.read_jsonl(os.path.join(MM, "store", "v3", "entities.jsonl"))}
    seed_names_files()
    nmx = nm.Names(ents, guard_file=os.path.join(WORK_P3C, "guard-names.json"),
                   uniprot_file=os.path.join(WORK_P3C, "uniprot-names.json"))
    ok_ids = {r["id"] for r in rs.read_json(os.path.join(rs.RUNS, "slice-ids-check.json"))["rows"] if r["state"] == "OK"}
    pools = rs.load_pools(nmx, ents, rs.cleared_readouts(), ok_ids)
    p10 = store.read_json(os.path.join(MM, "registry", "mappings-v2.json"))["p10"]
    abbrevs = rbs.paper_abbreviations(rbs.EXTRACT_ITEMS)
    if os.path.exists(EXTRACT_ITEMS_C):
        abbrevs.update(rbs.paper_abbreviations(EXTRACT_ITEMS_C))
    return {"pmids": pmids, "run_of": run_of, "status": status, "recs": recs, "pc": pc, "ents": ents, "nmx": nmx,
            "ok_ids": ok_ids, "pools": pools, "answers": answers, "p10": p10, "abbrevs": abbrevs,
            "papers_selected_by_run": {run: len(parts[run][0]["selected_for_extraction"]) for run in RUNS}}


def per_run_counts(ctx):
    """Statements extracted per run, and those dropped as malformed or quote-invalid (rbs.valid_statements' checks)."""
    ext, drop = collections.Counter(), collections.Counter()
    for p in ctx["pmids"]:
        run, rec = ctx["run_of"][p], ctx["recs"].get(p) or {}
        for s in ctx["answers"].get(p, []):
            ext[run] += 1
            if not rs.well_formed(s):
                drop[f"{run}:EXTRACTION_MALFORMED"] += 1
            elif not rs.quote_ok(s["quote"], rec.get("title"), rec.get("abstract")):
                drop[f"{run}:EXTRACTION_QUOTE_INVALID"] += 1
    return {"extracted": ext, "dropped": drop}


def resolver(ctx, check=None, web=None):
    check = check or rs.read_json(rbs.TABLES_CHECK)
    if check is None:
        raise FileNotFoundError("runs/P3B/tables-check.json is missing")
    return rc.Resolver3(ctx["pools"], rb.tables_for(check), web or rc.Web3()), check


# ---------------------------------------------------------------- the build
def run(mode, online=False, work_dir=None, store_dir=STORE_R3C, ctx=None, res2=None, check_doc=None):
    import store
    ctx = ctx or load_context(online)
    if res2 is None:
        res2, check_doc = resolver(ctx)
    doc = rs.read_json(CLEARED_V2 if mode == "pre" else CLEARED_V3)
    if doc is None:
        raise FileNotFoundError(os.path.relpath(CLEARED_V2 if mode == "pre" else CLEARED_V3, MM) + " is missing")
    table, ambiguous = table_of(doc)
    work_dir = work_dir or (WORK_PRE if mode == "pre" else WORK_R3C)
    b = Builder3(ctx["pools"], res2, ctx["p10"], mode, table, ambiguous, ctx["run_of"])
    try:
        stmts, dropped, n_extracted = rbs.valid_statements(ctx)
        cen = rbs.census(ctx, res2, stmts)
        cen_by_run = {run: rbs.census(ctx, res2, [x for x in stmts if ctx["run_of"][x[0]] == run]) for run in RUNS}
        by_run = per_run_counts(ctx)
        admitted, quarantine, mentions = {}, [], {}
        for p, i, s, rec in stmts:
            b.start(p, ctx["abbrevs"].get(p, {}))
            try:
                r = b.record(s, p, rec.get("published"), rec.get("mesh") or [], ctx["pc"].get(p))
            except rs.Q as q:
                row = {"pmid": p, "index": i, "run": ctx["run_of"][p], "reason": q.reason, "statement": s}
                if q.reason == "UNMAPPED_READOUT":
                    row.update({"cause": getattr(q, "cause", None), "phrase": getattr(q, "phrase", None),
                                "candidate": getattr(q, "candidate", None), "probe_reason": getattr(q, "probe_reason", None)})
                quarantine.append(row)
                continue
            if r["stmt_id"] in admitted:
                dropped["DUPLICATE"] += 1
                by_run["dropped"][f"{ctx['run_of'][p]}:DUPLICATE"] += 1
                continue
            admitted[r["stmt_id"]] = r
            mentions[r["stmt_id"]] = {"stmt_id": r["stmt_id"], "pmid": p, "names": dict(sorted(b.names.items()))}
    finally:
        ctx["nmx"].save()
    rows = sorted(admitted.values(), key=lambda r: r["stmt_id"])
    os.makedirs(work_dir, exist_ok=True)
    store.write_jsonl(os.path.join(work_dir, "statements.jsonl"), rows)
    store.write_jsonl(os.path.join(work_dir, "quarantine.jsonl"), quarantine)
    run_of = lambda r: r["extraction"]["run_id"]  # noqa: E731
    qc = {"dropped": dict(sorted(dropped.items())),
          "quarantined": dict(sorted(collections.Counter(q["reason"] for q in quarantine).items())),
          "quarantined_by_run": dict(sorted(collections.Counter(q["run"] for q in quarantine).items())),
          "quarantined_by_run_and_reason": dict(sorted(collections.Counter(f"{q['run']}:{q['reason']}" for q in quarantine).items())),
          "quarantined_total": len(quarantine),
          "unmapped_readouts_by_cause": dict(sorted(collections.Counter(
              q.get("cause") for q in quarantine if q["reason"] == "UNMAPPED_READOUT").items())),
          "mentions_by_kind_and_outcome": {f"{k}:{o}": v for (k, o), v in sorted(b.mentions.items())},
          "mentions_by_kind_outcome_lookup_class": {f"{k}:{o}:{v}:{c}": n for (k, o, v, c), n in sorted(b.detail.items())},
          "name_fixes": dict(sorted(collections.Counter(res2.name_fixes.values()).items())),
          "extracted_by_run": dict(sorted(by_run["extracted"].items())),
          "dropped_by_run": dict(sorted(by_run["dropped"].items())),
          "census": cen, "census_by_run": cen_by_run}
    if mode == "pre":
        qc["candidate_statements"] = sum(1 for q in quarantine if q.get("candidate"))
        qc["candidate_statements_by_run"] = dict(sorted(collections.Counter(
            q["run"] for q in quarantine if q.get("candidate")).items()))
        qc["no_phrase_not_candidate_by_probe_reason"] = dict(sorted(collections.Counter(
            q["probe_reason"] for q in quarantine if q.get("cause") == "NO_PHRASE" and not q.get("candidate")).items()))
        qc["admitted"] = len(rows)
        qc["admitted_by_run"] = dict(sorted(collections.Counter(run_of(r) for r in rows).items()))
        qc["statements_extracted"] = n_extracted
        store.write_json(os.path.join(work_dir, "census.json"), qc)
        return qc
    store.write_jsonl(os.path.join(work_dir, "mentions.jsonl"), [mentions[r["stmt_id"]] for r in rows])
    proj = [rs.projection(r) for r in rows]
    store.write_jsonl(os.path.join(store_dir, "statements-b.jsonl"), proj)
    sl, rdreg = load_registry("r3-slice-v1.json"), load_registry("r3-readouts-v1.json")
    ids = {r[k]["id"] for r in rows for k in ("subject", "object")}
    ids |= {x for i in list(ids) if i.startswith("var:") for x in rs.parse_var(i)[:2]}
    ids |= {m.group(1) for i in list(ids) for m in [rs.iv.STATE.match(i)] if m}
    store.write_jsonl(os.path.join(store_dir, "entities.jsonl"), rbs.entity_rows(ids, ctx["ents"], sl, rdreg, res2, check_doc))
    store.write_json(os.path.join(store_dir, "quarantine-counts.json"), qc)
    co = carry_doc(proj, removed_by_v3(doc, ctx["abbrevs"]))
    store.write_json(os.path.join(store_dir, "carry-over.json"), co)
    st_counts = collections.Counter((ctx["status"].get(p) or {}).get("status") or "NOT_RUN" for p in ctx["pmids"])
    cnt = lambda f: dict(sorted(collections.Counter(f(r) for r in rows).items()))  # noqa: E731
    man = {"schema": "mechmap/r3c-store/v1", "brief": "discovery/mechmap/HANDOFF-2026-10-07b.md P4",
           "registry": REGISTRY, "chembl": check_doc.get("chembl"), "readout_table": "runs/P3C/readouts-v3-cleared.json",
           "papers_selected": len(ctx["pmids"]), "papers_selected_by_run": ctx["papers_selected_by_run"],
           "papers_by_extraction_status": dict(sorted(st_counts.items())),
           "statements_extracted": n_extracted, "admitted": len(rows), "quarantined": len(quarantine),
           "dropped": dict(sorted(dropped.items())), "admitted_by_run": cnt(run_of),
           "extracted_by_run": qc["extracted_by_run"], "dropped_by_run": qc["dropped_by_run"],
           "admitted_by_relation": cnt(lambda r: r["relation"]), "admitted_by_level": cnt(rs.stmt_level),
           "admitted_by_state": cnt(lambda r: r["system_state"]["state"]),
           "admitted_by_claim_type": cnt(lambda r: r["labels"]["claim_type"]),
           "admitted_by_polarity": cnt(lambda r: r["polarity"]),
           "admitted_by_object_level": cnt(lambda r: rs.level_of(r["object"]["id"])),
           "admitted_by_subject_level": cnt(lambda r: rs.level_of(r["subject"]["id"])),
           "admitted_by_species": cnt(lambda r: r["context"]["species"]),
           "admitted_by_scope": cnt(lambda r: r["context"]["scope"]),
           "carry_over": {k: co[k] for k in ("r3b_statements", "identical", "removed_ambiguous", "defects")},
           "projection_file": "statements-b.jsonl", "tool_versions_sha256_16": tool_versions(),
           "work_store_sha256": {n: rs.sha_lf(os.path.join(work_dir, n)) for n in WORK_FILES},
           "inputs_sha256": {"runs/P3A/selection.json": rs.sha_lf(os.path.join(rs.RUNS, "selection.json")),
                             "runs/P3C/selection.json": rs.sha_lf(SEL_C),
                             "runs/P3C/extract/status.jsonl": rs.sha_lf(STATUS_C),
                             "runs/P3B/tables-check.json": rs.sha_lf(rbs.TABLES_CHECK),
                             "runs/P3C/readouts-v3-cleared.json": rs.sha_lf(CLEARED_V3)}}
    store.write_json(os.path.join(store_dir, "manifest.json"), man)
    return man, qc


def tool_versions():
    out = {}
    for t in TOOLS:
        p = os.path.join(HERE, t)
        if os.path.exists(p):
            with open(p, "rb") as f:
                out[t] = hashlib.sha256(f.read()).hexdigest()[:16]
    return out


# ---------------------------------------------------------------- carry-over
def removed_by_v3(doc, abbrevs, mentions_r3b=None):
    """{stmt_id} of store/r3b statements whose readout phrase is a v2 pair table v3 removed (AMBIGUOUS)."""
    gone = {rbs.readout_norm(x["phrase"]) for x in doc.get("removed_v2_pairs") or []}
    if not gone:
        return set()
    ms = mentions_r3b if mentions_r3b is not None else rs.read_jsonl(os.path.join(rbs.WORK_R3B, "mentions.jsonl"))
    out = set()
    for m in ms:
        name = (m.get("names") or {}).get("READOUT")
        if name and rbs.readout_norm(rb.expand(name, abbrevs.get(m["pmid"], {}))) in gone:
            out.add(m["stmt_id"])
    return out


def carry_doc(r3c_proj, removed, r3b_proj=None):
    """Every store/r3b projection row identical in store/r3c, or listed as removed by table v3; the rest are defects."""
    r3b = r3b_proj if r3b_proj is not None else rs.read_jsonl(os.path.join(rbs.STORE_R3B, "statements-b.jsonl"))
    by = {r["stmt_id"]: r for r in r3c_proj}
    same, gone, bad = [], [], []
    for r in r3b:
        sid = r["stmt_id"]
        if by.get(sid) == r:
            same.append(sid)
        elif sid in removed and sid not in by:
            gone.append(sid)
        else:
            bad.append(sid)
    return {"schema": "mechmap/r3c-carry-over/v1", "r3b_statements": len(r3b), "identical": len(same),
            "removed_ambiguous": len(gone), "removed_ambiguous_ids": sorted(gone), "defects": len(bad),
            "defect_ids": sorted(bad)}


# ---------------------------------------------------------------- --check
def check():
    tmp = tempfile.mkdtemp(prefix="mm-r3c-check-")
    try:
        w, s = os.path.join(tmp, "work"), os.path.join(tmp, "store")
        run("build", False, w, s)
        bad = []
        for d_new, d_old, names_ in ((w, WORK_R3C, WORK_FILES), (s, STORE_R3C, STORE_FILES)):
            for n in names_:
                a, b = os.path.join(d_new, n), os.path.join(d_old, n)
                if n == "manifest.json":
                    if rs.read_json(a) != rs.read_json(b):
                        bad.append(n)
                elif not os.path.exists(b) or rs.sha_lf(a) != rs.sha_lf(b):
                    bad.append(n)
        print("r3c_store --check: identical" if not bad else "r3c_store --check: DIFFERENT " + ",".join(bad))
        return 0 if not bad else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    a = sys.argv[1:]
    if a[:1] == ["--check"]:
        sys.exit(check())
    if a[:1] == ["pre"]:
        qc = run("pre", "--fetch" in a)
        print(json.dumps({k: qc[k] for k in ("statements_extracted", "admitted", "admitted_by_run", "quarantined_total",
                                             "quarantined_by_run", "dropped", "candidate_statements",
                                             "candidate_statements_by_run", "name_fixes")}))
        print("quarantine", json.dumps(qc["quarantined"]))
        print("readouts", json.dumps(qc["unmapped_readouts_by_cause"]))
        c = qc["census"]
        print("census mentions", c["mentions"], "v1-unresolved looked up", c["v1_unresolved_looked_up"])
        print("still unresolved", json.dumps(c["still_unresolved_by_kind_and_class"]))
        print("requests", net_p3c.counts())
        return
    if a[:1] == ["build"]:
        man, qc = run("build", "--fetch" in a)
        print(json.dumps({k: man[k] for k in ("papers_selected", "statements_extracted", "admitted", "admitted_by_run",
                                              "quarantined", "dropped", "carry_over")}))
        print("by relation", json.dumps(man["admitted_by_relation"]))
        print("by level", json.dumps(man["admitted_by_level"]), "by state", json.dumps(man["admitted_by_state"]))
        print("quarantine", json.dumps(qc["quarantined"]), "by cause", json.dumps(qc["unmapped_readouts_by_cause"]))
        print("requests", net_p3c.counts())
        return
    if a[:1] == ["carry"]:
        co = rs.read_json(os.path.join(STORE_R3C, "carry-over.json"))
        if co is None:
            sys.exit("store/r3c/carry-over.json is missing (run build)")
        print(f"carry-over: {co['identical']} of {co['r3b_statements']} store/r3b statements identical in store/r3c; "
              f"{co['removed_ambiguous']} removed (readout phrase AMBIGUOUS in table v3); {co['defects']} defects")
        sys.exit(1 if co["defects"] else 0)
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
