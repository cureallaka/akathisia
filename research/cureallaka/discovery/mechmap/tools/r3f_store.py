"""The R3f store (HANDOFF-2026-10-12 P2, T2; registry/r3f-slice-v1.json `store`). No model call.

store/r3e carried over unchanged, plus P5n's extractions (runs/P5N/r3f/selection.json, runs/P5N/r3f/extract/
status.jsonl, work/p5n/r3f/extract/<pmid>.json) built by store r3e's builder, its rules unchanged: tools/r3e_store.py
Builder5 and everything under it (the quote check, the resolution through rcs.resolver with a Web3 lookup cache, the
place rules, readout table v5 for an object-side behaviour measure, the readout-relation rule, the validation), with
one change only: a P5n record's extraction block is {R3, r3f_extract, r3-extract-v1, P5N}. No readout table is
re-cleared, so a behaviour-measure phrase table v5 lacks stays quarantined (NO_PHRASE), as store r3e's final build
treats it.
- a new statement whose stmt_id store r3e holds is dropped (DUPLICATE_OF_R3E) and store r3e's record kept; one stmt_id
  twice among the new ones: the first is kept (store r3e's admit rule);
- store/r3f/statements-b.jsonl: store r3e's projection rows and the new ones, in stmt_id order; entities.jsonl: store
  r3e's rows, then a row for each new id store r3e lacks (rbs.entity_rows), in id order; gate.jsonl is written by
  tools/r3f_gate.py; carry-over.json: every store r3e row identical in store r3f (else a defect of this module).
Names files work/p5n/r3f/guard-names.json and uniprot-names.json (started as copies of P3e's); lookup-cap file
work/p5n/r3f/lookup-cap.json; network profile P5N (tools/panel/net_p5n.py).
Outputs: work/store-r3f/statements.jsonl, quarantine.jsonl, mentions.jsonl (the new statements' full records;
gitignored); store/r3f/statements-b.jsonl, entities.jsonl, quarantine-counts.json, carry-over.json, manifest.json. No
wall-clock.

    py -B discovery/mechmap/tools/r3f_store.py build [--fetch]   # T2
    py -B discovery/mechmap/tools/r3f_store.py --check           # rebuild offline to a temp dir, compare
    py -B discovery/mechmap/tools/r3f_store.py carry             # store/r3e carried over (exit 1 on a defect)
"""
import collections
import hashlib
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "panel"))
import net_p5n  # noqa: E402  (first: it imports net and every earlier profile)
import names as nm  # noqa: E402
import net  # noqa: E402
import p3d_places as pr  # noqa: E402
import passb  # noqa: E402
import r3_store as rs  # noqa: E402
import r3b_store as rbs  # noqa: E402
import r3c_resolve as rc  # noqa: E402
import r3c_store as rcs  # noqa: E402
import r3d_store as rds  # noqa: E402
import r3e_store as res  # noqa: E402
import validate_v3  # noqa: E402
from mmlib import load_registry  # noqa: E402

MM = os.path.normpath(os.path.join(HERE, ".."))
RUNS_F = os.path.join(MM, "runs", "P5N", "r3f")
WORK_F = os.path.join(MM, "work", "p5n", "r3f")
WORK_STORE_F = os.path.join(MM, "work", "store-r3f")
STORE_R3F = os.path.join(MM, "store", "r3f")
SEL_F = os.path.join(RUNS_F, "selection.json")
STATUS_F = os.path.join(RUNS_F, "extract", "status.jsonl")
EXTRACT_DIR_F = os.path.join(WORK_F, "extract")
EXTRACT_ITEMS_F = os.path.join(MM, "work", "items", "r3f-extract.jsonl")
CAP_FILE_F = os.path.join(WORK_F, "lookup-cap.json")
EXTRACTION_P5N = {"route": "R3", "tool": "r3f_extract", "tool_version": "r3-extract-v1", "run_id": "P5N"}
RUN = "P5N"
WORK_FILES = ("statements.jsonl", "quarantine.jsonl", "mentions.jsonl")
STORE_FILES = ("statements-b.jsonl", "entities.jsonl", "quarantine-counts.json", "carry-over.json", "manifest.json")
TOOLS = ["r3f_store.py", "r3e_store.py", "r3f_select.py", "panel/net_p5n.py"]


class Builder6(res.Builder5):
    """Store r3e's Builder5 with P5n's extraction block (module docstring)."""

    def _rest(self, s, rel, sign, construct, subj, obj, pmid, pub, mesh, pclass):
        r = super()._rest(s, rel, sign, construct, subj, obj, pmid, pub, mesh, pclass)
        if self.run_of.get(pmid) == RUN:
            r["extraction"] = dict(EXTRACTION_P5N)
            errs = validate_v3.check(r)
            if errs:
                raise rs.Q("VALIDATION_" + sorted({c for c, _ in errs})[0])
        return r


class Names6(nm.Names):
    """names.Names with a reached per-run cap (net.CapReached, §1.2's caps) answered as names.py answers a failed
    request (net.ToolFailure): no names for that UniProt chunk or ChEBI id, and a guard name left unanswered, so
    reason() gives GUARD_UNANSWERED. names.py catches only ToolFailure; P3e (cap 1,000) never met this, P5n (cap 50) did
    (blocking-bug fix, COMMON RULES rule 12, before T5). The cap stop is cached as a marker, so an offline rebuild meets
    the same stops. `capped` counts what the cap left unlooked-up (manifest `names_lookup_cap`)."""

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.capped = {"guard_names": set(), "uniprot_accessions": set(), "chebi_ids": set()}

    def prefetch_uniprot(self, accs, batch=100):
        todo = sorted({a.split("-")[0] for a in accs if a} - set(self.uni))
        for i in range(0, len(todo), batch):
            try:
                super().prefetch_uniprot(todo[i:i + batch], batch)
            except net.CapReached as e:
                self.failed.append(("UNIPROT_NAMES", str(e)[:80]))
                self.capped["uniprot_accessions"].update(todo[i:i + batch])

    def _guard_batch(self, chunk):
        try:
            super()._guard_batch(chunk)
        except net.CapReached as e:
            self.failed.append(("GUARD", str(e)[:80]))
            self.capped["guard_names"].update(chunk)

    def small_molecule_names(self, eid):
        try:
            return super().small_molecule_names(eid)
        except net.CapReached as e:
            self.failed.append(("OLS4", str(e)[:80]))
            self.capped["chebi_ids"].add(eid)
            self.chebi_names[eid] = []
            return []

    def capped_counts(self):
        return {k: len(v) for k, v in sorted(self.capped.items())}


def seed_names_files():
    """work/p5n/r3f/guard-names.json and uniprot-names.json start as copies of P3e's; P5n adds to its own copies only."""
    os.makedirs(WORK_F, exist_ok=True)
    for n in ("guard-names.json", "uniprot-names.json"):
        dst, src = os.path.join(WORK_F, n), os.path.join(res.WORK_P3E, n)
        if not os.path.exists(dst) and os.path.exists(src):
            shutil.copyfile(src, dst)


def load_context(online):
    """Everything a build needs for P5n's papers (net under profile P5N; offline unless online)."""
    import store
    net_p5n.install()
    net.set_offline(not online)
    sel, status, kept, answers = res._run_inputs_e(SEL_F, STATUS_F, EXTRACT_DIR_F)
    recs = passb.pubmed_records(kept, {})
    pmids = list(sel["selected_for_extraction"])
    run_of = {p: RUN for p in pmids}
    pc = store.pubclass({p: recs[p] for p in pmids if p in recs})
    ents = {e["id"]: e for e in rs.read_jsonl(os.path.join(MM, "store", "v3", "entities.jsonl"))}
    seed_names_files()
    nmx = Names6(ents, guard_file=os.path.join(WORK_F, "guard-names.json"),
                 uniprot_file=os.path.join(WORK_F, "uniprot-names.json"))
    ok_ids = {r["id"] for r in rs.read_json(os.path.join(rs.RUNS, "slice-ids-check.json"))["rows"] if r["state"] == "OK"}
    pools = rs.load_pools(nmx, ents, rs.cleared_readouts(), ok_ids)
    p10 = store.read_json(os.path.join(MM, "registry", "mappings-v2.json"))["p10"]
    abbrevs = rbs.paper_abbreviations(EXTRACT_ITEMS_F) if os.path.exists(EXTRACT_ITEMS_F) else {}
    return {"pmids": pmids, "run_of": run_of, "status": status, "recs": recs, "pc": pc, "ents": ents, "nmx": nmx,
            "ok_ids": ok_ids, "pools": pools, "answers": answers, "p10": p10, "abbrevs": abbrevs,
            "papers_selected_by_run": {RUN: len(pmids)}}


def carry_doc(r3f_proj, r3e_proj):
    """Every store/r3e projection row identical in store/r3f; the rest are defects."""
    by = {r["stmt_id"]: r for r in r3f_proj}
    same, bad = [], []
    for r in r3e_proj:
        (same if by.get(r["stmt_id"]) == r else bad).append(r["stmt_id"])
    return {"schema": "mechmap/r3f-carry-over/v1", "r3e_statements": len(r3e_proj), "identical": len(same),
            "defects": len(bad), "defect_ids": sorted(bad), "new_in_r3f": len(set(by) - set(same))}


def tool_versions():
    out = {}
    for t in TOOLS:
        p = os.path.join(HERE, t)
        if os.path.exists(p):
            with open(p, "rb") as f:
                out[t] = hashlib.sha256(f.read()).hexdigest()[:16]
    return out


def run(online=False, work_dir=WORK_STORE_F, store_dir=STORE_R3F):
    import store
    ctx = load_context(online)
    res2, check_doc = rcs.resolver(ctx, web=rc.Web3(cap_file=CAP_FILE_F))
    rules = pr.PlaceRules(res2)
    r3e_proj = rs.read_jsonl(os.path.join(res.STORE_R3E, "statements-b.jsonl"))
    held = {r["stmt_id"] for r in r3e_proj}
    try:
        stmts, dropped, n_extracted = rbs.valid_statements(ctx)
        doc = rs.read_json(res.CLEARED_V5)
        single, multi, ambiguous = rds.table_v4(doc)
        b = Builder6(ctx["pools"], res2, ctx["p10"], single, ambiguous, ctx["run_of"], multi, rules, "build")
        cen = rbs.census(ctx, res2, stmts)
        admitted, quarantine, mentions = {}, [], {}
        for p, i, s, rec in stmts:
            b.start(p, ctx["abbrevs"].get(p, {}))
            outs = b.records(s, p, rec.get("published"), rec.get("mesh") or [], ctx["pc"].get(p))
            for sfx, r, names in outs:
                if isinstance(r, rs.Q):
                    row = {"pmid": p, "index": i, "run": RUN, "reason": r.reason, "statement": s}
                    if sfx:
                        row["suffix"] = sfx
                    if r.reason == "UNMAPPED_READOUT":
                        row.update({"cause": getattr(r, "cause", None), "phrase": getattr(r, "phrase", None)})
                    quarantine.append(row)
                    continue
                if r["stmt_id"] in held:
                    dropped["DUPLICATE_OF_R3E"] += 1
                    continue
                act = res.admit_action(admitted.get(r["stmt_id"]), r)
                if act != "ADMIT":
                    dropped["DUPLICATE_READOUT_RELATION" if res.is_ns(admitted[r["stmt_id"]] if act == "REPLACE" else r) else "DUPLICATE"] += 1
                    if act == "DROP":
                        continue
                admitted[r["stmt_id"]] = r
                mentions[r["stmt_id"]] = {"stmt_id": r["stmt_id"], "pmid": p, "names": names}
    finally:
        ctx["nmx"].save()
    rows = sorted(admitted.values(), key=lambda r: r["stmt_id"])
    os.makedirs(work_dir, exist_ok=True)
    store.write_jsonl(os.path.join(work_dir, "statements.jsonl"), rows)
    store.write_jsonl(os.path.join(work_dir, "quarantine.jsonl"), quarantine)
    store.write_jsonl(os.path.join(work_dir, "mentions.jsonl"), [mentions[r["stmt_id"]] for r in rows])
    new_proj = [rs.projection(r) for r in rows]
    proj = sorted(r3e_proj + new_proj, key=lambda r: r["stmt_id"])
    os.makedirs(store_dir, exist_ok=True)
    store.write_jsonl(os.path.join(store_dir, "statements-b.jsonl"), proj)
    sl, rdreg = load_registry("r3-slice-v1.json"), load_registry("r3-readouts-v1.json")
    ents_r3e = rs.read_jsonl(os.path.join(res.STORE_R3E, "entities.jsonl"))
    have = {e["id"] for e in ents_r3e}
    ids = {r[k]["id"] for r in rows for k in ("subject", "object")}
    ids |= {x for i in list(ids) if i.startswith("var:") for x in rs.parse_var(i)[:2]}
    ids |= {m.group(1) for i in list(ids) for m in [rs.iv.STATE.match(i)] if m}
    ids |= {r["context"]["region"] for r in rows if r["context"].get("region")}
    extra = [e for e in rbs.entity_rows(ids - have, ctx["ents"], sl, rdreg, res2, check_doc) if e["id"] not in have]
    store.write_jsonl(os.path.join(store_dir, "entities.jsonl"), ents_r3e + sorted(extra, key=lambda e: e["id"]))
    qc = {"dropped": dict(sorted(dropped.items())),
          "quarantined": dict(sorted(collections.Counter(q["reason"] for q in quarantine).items())),
          "quarantined_total": len(quarantine),
          "unmapped_readouts_by_cause": dict(sorted(collections.Counter(
              q.get("cause") for q in quarantine if q["reason"] == "UNMAPPED_READOUT").items())),
          "census": cen}
    store.write_json(os.path.join(store_dir, "quarantine-counts.json"), qc)
    co = carry_doc(proj, r3e_proj)
    store.write_json(os.path.join(store_dir, "carry-over.json"), co)
    st_counts = collections.Counter((ctx["status"].get(p) or {}).get("status") or "NOT_RUN" for p in ctx["pmids"])
    cnt = lambda f, rr=rows: dict(sorted(collections.Counter(f(r) for r in rr).items()))  # noqa: E731
    man = {"schema": "mechmap/r3f-store/v1", "brief": "discovery/mechmap/HANDOFF-2026-10-12.md P2",
           "registry": ["r3f-slice-v1.json", "r3-slice-v4.json"], "chembl": check_doc.get("chembl"),
           "readout_table": "runs/P3E/readouts-v5-cleared.json", "carries": "store/r3e",
           "papers_selected": len(ctx["pmids"]), "papers_by_extraction_status": dict(sorted(st_counts.items())),
           "statements_extracted": n_extracted, "new_admitted": len(rows), "statements_total": len(proj),
           "entities_added": len(extra), "quarantined": len(quarantine), "dropped": dict(sorted(dropped.items())),
           "new_by_relation": cnt(lambda r: r["relation"]), "new_by_claim_type": cnt(lambda r: r["labels"]["claim_type"]),
           "new_by_state": cnt(lambda r: r["system_state"]["state"]), "new_by_polarity": cnt(lambda r: r["polarity"]),
           "new_by_verification": cnt(lambda r: r["evidence"]["verification"]),
           "carry_over": {k: co[k] for k in ("r3e_statements", "identical", "defects", "new_in_r3f")},
           "names_lookup_cap": ctx["nmx"].capped_counts(), "web_lookup_cap_urls": len(res2.web.capped),
           "projection_file": "statements-b.jsonl", "tool_versions_sha256_16": tool_versions(),
           "work_store_sha256": {n: rs.sha_lf(os.path.join(work_dir, n)) for n in WORK_FILES},
           "inputs_sha256": {"runs/P5N/r3f/selection.json": rs.sha_lf(SEL_F),
                             "runs/P5N/r3f/extract/status.jsonl": rs.sha_lf(STATUS_F),
                             "store/r3e/statements-b.jsonl": rs.sha_lf(os.path.join(res.STORE_R3E, "statements-b.jsonl")),
                             "store/r3e/entities.jsonl": rs.sha_lf(os.path.join(res.STORE_R3E, "entities.jsonl")),
                             "runs/P3E/readouts-v5-cleared.json": rs.sha_lf(res.CLEARED_V5)}}
    store.write_json(os.path.join(store_dir, "manifest.json"), man)
    return man, qc


def check():
    tmp = tempfile.mkdtemp(prefix="mm-r3f-check-")
    try:
        w, s = os.path.join(tmp, "work"), os.path.join(tmp, "store")
        run(False, w, s)
        bad = []
        for d_new, d_old, names_ in ((w, WORK_STORE_F, WORK_FILES), (s, STORE_R3F, STORE_FILES)):
            for n in names_:
                a, b = os.path.join(d_new, n), os.path.join(d_old, n)
                if not os.path.exists(b) or rs.sha_lf(a) != rs.sha_lf(b):
                    bad.append(n)
        print("r3f_store --check: identical" if not bad else "r3f_store --check: DIFFERENT " + ",".join(bad))
        return 0 if not bad else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    a = sys.argv[1:]
    if a[:1] == ["--check"]:
        sys.exit(check())
    if a[:1] == ["build"]:
        man, qc = run("--fetch" in a)
        print(json.dumps({k: man[k] for k in ("papers_selected", "papers_by_extraction_status", "statements_extracted",
                                              "new_admitted", "statements_total", "entities_added", "quarantined", "dropped",
                                              "carry_over")}, sort_keys=True))
        print("new by relation", json.dumps(man["new_by_relation"], sort_keys=True))
        print("new by claim type", json.dumps(man["new_by_claim_type"]), "state", json.dumps(man["new_by_state"]),
              "polarity", json.dumps(man["new_by_polarity"]), "verification", json.dumps(man["new_by_verification"]))
        print("quarantine", json.dumps(qc["quarantined"], sort_keys=True))
        print("requests (profile P5N)", json.dumps(net_p5n.counts(), sort_keys=True))
        return
    if a[:1] == ["carry"]:
        co = rs.read_json(os.path.join(STORE_R3F, "carry-over.json"))
        if co is None:
            sys.exit("store/r3f/carry-over.json is missing (run build)")
        print(f"carry-over: {co['identical']} of {co['r3e_statements']} store/r3e statements identical in store/r3f; "
              f"{co['defects']} defects; {co['new_in_r3f']} new")
        sys.exit(1 if co["defects"] else 0)
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
