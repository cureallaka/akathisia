"""The R3e store (HANDOFF-2026-10-08d P4, T4; registry/r3-slice-v4.json `store`, `readout_relations`). No model call.
P3a's, P3c's and P3e's extractions go through store r3d's builder (tools/r3d_store.py Builder4 and everything under it,
imported unchanged: the place rules, table v4's multi-construct copies, P3c's checks) with these changes:
- readout relations: an object-side behaviour measure with relation SUFFICIENT_FOR or NECESSARY_FOR is looked up as
  INCREASES_AMOUNT's is (readout table v1 through the pools, then the table's single rows, then its multi entries, then
  its AMBIGUOUS list; in the pre-store an unmapped phrase is probed as before). A hit gives the construct with
  CONTRIBUTES_TO +1 for a SAME_DIRECTION phrase (a v1 phrase is SAME_DIRECTION) and INHIBITS -1 for an
  OPPOSITE_DIRECTION one (Brief correction C6: vocab-v3 gives CONTRIBUTES_TO the sign +1 only, so the -1 link is
  written as r3b_store.signed writes it), flagged SUFFICIENCY or NECESSITY (`flags`, sorted, beside MULTI_READOUT on a
  multi copy) with derivation.readout_relation the relation as extracted. Every other relation into a behaviour measure
  stays quarantined (UNMAPPED_READOUT, cause RELATION). Applies to P3a's, P3c's and P3e's extractions alike;
- P3e's papers: runs/P3E/selection.json (kept_pmids for the record fetch, selected_for_extraction), runs/P3E/extract/
  status.jsonl and work/p3e/extract/<pmid>.json; extraction {R3, r3e_extract, r3-extract-v1, P3E};
- names files work/p3e/guard-names.json and uniprot-names.json (started as copies of P3c's; P3e adds to its own) and the
  lookup-cap file work/p3e/lookup-cap.json; network profile P3E (tools/net_p3e.py);
- the readout table: table v4 (runs/P3D/readouts-v4-cleared.json) for the pre-store, table v5
  (runs/P3E/readouts-v5-cleared.json, tools/readout_v5.py) for the final store;
- one stmt_id twice: the first is kept (DUPLICATE), except that a statement the readout-relation rule made never
  displaces one without it (store r3d never held the flagged one, so carry-over keeps store r3d's record).
ids, derivation (parent, suffix, content_id, place_rules, multi_readout; readout_relation only on a flagged record),
the projection and validation are store r3d's.
Carry-over (`carry`): every store/r3d statement must reappear in store/r3e with the same stmt_id and projected record;
any difference is a defect of this module.
Outputs:
  pre:   work/store-r3e-pre/statements.jsonl, quarantine.jsonl, mentions.jsonl, counts.json (gitignored; the readout
         candidates come from its quarantine); nothing tracked.
  build: work/store-r3e/statements.jsonl, quarantine.jsonl, mentions.jsonl; store/r3e/statements-b.jsonl,
         entities.jsonl, quarantine-counts.json, carry-over.json, manifest.json. No wall-clock.

    py -B discovery/mechmap/tools/r3e_store.py pre [--fetch]     # T4 s1
    py -B discovery/mechmap/tools/r3e_store.py build [--fetch]   # T4 s2
    py -B discovery/mechmap/tools/r3e_store.py --check           # rebuild offline to a temp dir, compare
    py -B discovery/mechmap/tools/r3e_store.py carry             # store/r3d carried over (exit 1 on a defect)
    py -B discovery/mechmap/tools/r3e_store.py validate          # 0 errors or exit 1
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
import net_p3e  # noqa: E402
import p3d_places as pr  # noqa: E402
import passb  # noqa: E402
import r3_store as rs  # noqa: E402
import r3b_resolve as rb  # noqa: E402
import r3b_store as rbs  # noqa: E402
import r3c_resolve as rc  # noqa: E402
import r3c_store as rcs  # noqa: E402
import r3d_store as rds  # noqa: E402
import validate_v3  # noqa: E402
from mmlib import load_registry  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
RUNS_P3E = os.path.join(MM, "runs", "P3E")
WORK_P3E = os.path.join(MM, "work", "p3e")
WORK_PRE = os.path.join(MM, "work", "store-r3e-pre")
WORK_R3E = os.path.join(MM, "work", "store-r3e")
STORE_R3E = os.path.join(MM, "store", "r3e")
SEL_E = os.path.join(RUNS_P3E, "selection.json")
STATUS_E = os.path.join(RUNS_P3E, "extract", "status.jsonl")
EXTRACT_DIR_E = os.path.join(WORK_P3E, "extract")
EXTRACT_ITEMS_E = os.path.join(MM, "work", "items", "r3e-extract.jsonl")
CAP_FILE_E = os.path.join(WORK_P3E, "lookup-cap.json")
CLEARED_V4 = rds.CLEARED_V4
CLEARED_V5 = os.path.join(RUNS_P3E, "readouts-v5-cleared.json")
WORK_FILES = rds.WORK_FILES
STORE_FILES = rds.STORE_FILES
TOOLS = rds.TOOLS + ["r3e_store.py", "net_p3e.py", "readout_v5.py"]
REGISTRY = rds.REGISTRY + ["r3-slice-v4.json"]
EXTRACTION_P3E = {"route": "R3", "tool": "r3e_extract", "tool_version": "r3-extract-v1", "run_id": "P3E"}
RUNS = ("P3A", "P3C", "P3E")
MULTI = rds.MULTI
NS = {"NECESSARY_FOR": "NECESSITY", "SUFFICIENT_FOR": "SUFFICIENCY"}
NS_FLAGS = set(NS.values())


def ns_signed(direction):
    """(relation, sign) of a necessity or sufficiency finding into a phrase of this direction (module docstring, C6)."""
    return ("CONTRIBUTES_TO", "+1") if direction == "SAME_DIRECTION" else ("INHIBITS", "-1")


class Builder5(rds.Builder4):
    """Store r3d's Builder4 with the readout-relation rule, the P3e extraction block and a probing pre-store."""

    def __init__(self, pools, res2, p10, table, ambiguous, run_of, multi, rules, mode="build"):
        super().__init__(pools, res2, p10, table, ambiguous, run_of, multi, rules)
        self.mode3 = mode

    def record(self, s, pmid, pub, mesh, pclass):
        """Builder4.record with the readout-relation rule and (pre) the probe of an unmapped phrase."""
        self.names = {}
        self.rule_of, self.pop_region, self.place_ids = {}, {}, {}
        rel = s["relation"]
        subj, obj = s["subject"], s["object"]
        sign = rs.VOCAB["relations"][rel]["sign"] if rel != "ACTIVE_FORM" else "UNKNOWN"
        if subj["kind"] == "BEHAVIOUR_MEASURE":
            self.unmapped_readouts["AS_SUBJECT"] += 1
            raise rbs._rq("AS_SUBJECT")
        construct, candidate, flag = None, None, None
        self.copy_used = None
        if obj["kind"] == "BEHAVIOUR_MEASURE":
            flag = NS.get(rel)
            o = self.pools.readout(obj["name"])
            if rel not in rs.READOUT_RELATIONS and flag is None:
                self.unmapped_readouts["RELATION"] += 1
                raise rbs._rq("RELATION")
            sig = (lambda d: ns_signed(d)) if flag else (lambda d, r=rel: rbs.signed(r, d))
            if o.state == "RESOLVED":
                construct = o.id
                rel, sign = ns_signed("SAME_DIRECTION") if flag else rs.READOUT_RELATIONS[rel]
            elif len(o.cands) > 1:
                self.unmapped_readouts["TWO_CONSTRUCTS"] += 1
                raise rbs._rq("TWO_CONSTRUCTS")
            else:
                phrase = rbs.readout_norm(rb.expand(obj["name"], self.abbrevs))
                hit = self.readouts2.get(phrase)
                if hit is not None:
                    construct = hit[0]
                    rel, sign = sig(hit[1])
                    self.names["READOUT"] = obj["name"]
                elif phrase in self.multi:
                    if self.forced_copy is None:
                        raise rds.Copies(self.multi[phrase])
                    cp, construct, direction = self.forced_copy
                    rel, sign = sig(direction)
                    self.names["READOUT"] = obj["name"]
                    self.copy_used = cp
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
                    rel, sign = ns_signed("SAME_DIRECTION") if flag else rs.READOUT_RELATIONS[rel]
        try:
            r = self._rest(s, rel, sign, construct, subj, obj, pmid, pub, mesh, pclass)
        except rs.Q as q:
            if candidate is not None:
                raise rbs._rq("NO_PHRASE", phrase=candidate, probe_reason=q.reason)
            raise
        if candidate is not None:
            raise rbs._rq("NO_PHRASE", phrase=candidate, candidate=candidate)
        if flag:
            r["_readout_relation"] = s["relation"]
        return r

    def _rest(self, s, rel, sign, construct, subj, obj, pmid, pub, mesh, pclass):
        r = super()._rest(s, rel, sign, construct, subj, obj, pmid, pub, mesh, pclass)
        if self.run_of.get(pmid) == "P3E":
            r["extraction"] = dict(EXTRACTION_P3E)
            errs = validate_v3.check(r)
            if errs:
                raise rs.Q("VALIDATION_" + sorted({c for c, _ in errs})[0])
        return r

    def records(self, s, pmid, pub, mesh, pclass):
        """Builder4.records with the readout-relation flag and derivation.readout_relation (module docstring)."""
        out = self._records(s, pmid, pub, mesh, pclass, {}, None, "", "")
        pid = None
        res = []
        for suffix, r, rules, multi, names in out:
            nsrel = r.pop("_readout_relation", None) if isinstance(r, dict) else None
            if isinstance(r, rs.Q) or (not suffix and not rules and not multi and not nsrel):
                res.append((suffix, r, names))
                continue
            content = r["stmt_id"]
            if suffix:
                pid = pid or rds.parent_id(s, pmid)
                r["stmt_id"] = pid + suffix
            r["derivation"] = {"parent": pid if suffix else None, "suffix": suffix or None, "content_id": content,
                               "place_rules": dict(sorted(rules.items())), "multi_readout": bool(multi)}
            flags = [MULTI] if multi else []
            if nsrel:
                r["derivation"]["readout_relation"] = nsrel
                flags.append(NS[nsrel])
            if flags:
                r["flags"] = sorted(flags)
            res.append((suffix, r, names))
        return res


def is_ns(r):
    return bool(NS_FLAGS & set(r.get("flags") or []))


def admit_action(old, new):
    """ADMIT (stmt_id not yet admitted), REPLACE (the admitted one carries the readout-relation flag and the new one
    does not) or DROP (module docstring: one stmt_id twice)."""
    if old is None:
        return "ADMIT"
    return "REPLACE" if is_ns(old) and not is_ns(new) else "DROP"


# ---------------------------------------------------------------- inputs
def seed_names_files():
    """work/p3e/guard-names.json and uniprot-names.json start as copies of P3c's; P3e adds to its own copies only."""
    os.makedirs(WORK_P3E, exist_ok=True)
    for n in ("guard-names.json", "uniprot-names.json"):
        dst, src = os.path.join(WORK_P3E, n), os.path.join(rcs.WORK_P3C, n)
        if not os.path.exists(dst) and os.path.exists(src):
            shutil.copyfile(src, dst)


def _run_inputs_e(sel_path=SEL_E, status_path=STATUS_E, extract_dir=EXTRACT_DIR_E):
    sel = rs.read_json(sel_path)
    if sel is None:
        raise FileNotFoundError(os.path.relpath(sel_path, MM) + " is missing")
    status = {r["pmid"]: r for r in rs.read_jsonl(status_path)} if os.path.exists(status_path) else {}
    kept = list(sel["kept_pmids"])
    answers = {}
    for p in sel["selected_for_extraction"]:
        if (status.get(p) or {}).get("status") == "OK":
            answers[p] = (rs.read_json(os.path.join(extract_dir, p + ".json")) or {}).get("statements") or []
    return sel, status, kept, answers


def load_context(online):
    """Everything a build needs (net under profile P3E; offline unless online)."""
    import store
    net_p3e.install()
    net.set_offline(not online)
    parts = {"P3A": rcs._run_inputs(os.path.join(rs.RUNS, "selection.json"), os.path.join(rs.RUNS, "extract", "status.jsonl"),
                                    rs.EXTRACT_DIR),
             "P3C": rcs._run_inputs(rcs.SEL_C, rcs.STATUS_C, rcs.EXTRACT_DIR_C),
             "P3E": _run_inputs_e()}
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
    nmx = nm.Names(ents, guard_file=os.path.join(WORK_P3E, "guard-names.json"),
                   uniprot_file=os.path.join(WORK_P3E, "uniprot-names.json"))
    ok_ids = {r["id"] for r in rs.read_json(os.path.join(rs.RUNS, "slice-ids-check.json"))["rows"] if r["state"] == "OK"}
    pools = rs.load_pools(nmx, ents, rs.cleared_readouts(), ok_ids)
    p10 = store.read_json(os.path.join(MM, "registry", "mappings-v2.json"))["p10"]
    abbrevs = rbs.paper_abbreviations(rbs.EXTRACT_ITEMS)
    for path in (rcs.EXTRACT_ITEMS_C, EXTRACT_ITEMS_E):
        if os.path.exists(path):
            abbrevs.update(rbs.paper_abbreviations(path))
    return {"pmids": pmids, "run_of": run_of, "status": status, "recs": recs, "pc": pc, "ents": ents, "nmx": nmx,
            "ok_ids": ok_ids, "pools": pools, "answers": answers, "p10": p10, "abbrevs": abbrevs,
            "papers_selected_by_run": {run: len(parts[run][0]["selected_for_extraction"]) for run in RUNS}}


def resolver(ctx):
    return rcs.resolver(ctx, web=rc.Web3(cap_file=CAP_FILE_E))


# ---------------------------------------------------------------- the build
def run(mode, online=False, work_dir=None, store_dir=STORE_R3E, ctx=None, res2=None, check_doc=None, doc=None,
        r3d_proj=None):
    import store
    ctx = ctx or load_context(online)
    if res2 is None:
        res2, check_doc = resolver(ctx)
    rules = pr.PlaceRules(res2)
    pre = mode == "pre"
    work_dir = work_dir or (WORK_PRE if pre else WORK_R3E)
    try:
        stmts, dropped, n_extracted = rbs.valid_statements(ctx)
        doc = doc or rs.read_json(CLEARED_V4 if pre else CLEARED_V5)
        if doc is None:
            raise FileNotFoundError(os.path.relpath(CLEARED_V4 if pre else CLEARED_V5, MM) + " is missing")
        single, multi, ambiguous = rds.table_v4(doc)
        b = Builder5(ctx["pools"], res2, ctx["p10"], single, ambiguous, ctx["run_of"], multi, rules, "pre" if pre else "build")
        cen = rbs.census(ctx, res2, stmts)
        pcen = rds.place_census(ctx, res2, rules, stmts)
        by_run = rcs.per_run_counts(ctx)
        admitted, quarantine, mentions = {}, [], {}
        split_stmts = collections.Counter()
        for p, i, s, rec in stmts:
            b.start(p, ctx["abbrevs"].get(p, {}))
            outs = b.records(s, p, rec.get("published"), rec.get("mesh") or [], ctx["pc"].get(p))
            if any(":p" in sfx for sfx, _r, _n in outs):
                split_stmts["SPLIT_PARENTS"] += 1
            for sfx, r, names in outs:
                if isinstance(r, rs.Q):
                    q = r
                    row = {"pmid": p, "index": i, "run": ctx["run_of"][p], "reason": q.reason, "statement": s}
                    if sfx:
                        row["suffix"] = sfx
                    if q.reason == "UNMAPPED_READOUT":
                        row.update({"cause": getattr(q, "cause", None), "phrase": getattr(q, "phrase", None),
                                    "candidate": getattr(q, "candidate", None), "probe_reason": getattr(q, "probe_reason", None)})
                    quarantine.append(row)
                    continue
                act = admit_action(admitted.get(r["stmt_id"]), r)
                if act != "ADMIT":
                    lost = admitted[r["stmt_id"]] if act == "REPLACE" else r
                    why = "DUPLICATE_READOUT_RELATION" if is_ns(lost) else "DUPLICATE"
                    dropped[why] += 1
                    by_run["dropped"][f"{lost['extraction']['run_id']}:{why}"] += 1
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
    run_of = lambda r: r["extraction"]["run_id"]  # noqa: E731
    qc = {"dropped": dict(sorted(dropped.items())),
          "quarantined": dict(sorted(collections.Counter(q["reason"] for q in quarantine).items())),
          "quarantined_by_run": dict(sorted(collections.Counter(q["run"] for q in quarantine).items())),
          "quarantined_by_run_and_reason": dict(sorted(collections.Counter(f"{q['run']}:{q['reason']}" for q in quarantine).items())),
          "quarantined_total": len(quarantine),
          "quarantined_copies": sum(1 for q in quarantine if q.get("suffix")),
          "unmapped_readouts_by_cause": dict(sorted(collections.Counter(
              q.get("cause") for q in quarantine if q["reason"] == "UNMAPPED_READOUT").items())),
          "unmapped_readouts_by_run_and_cause": dict(sorted(collections.Counter(
              f"{q['run']}:{q.get('cause')}" for q in quarantine if q["reason"] == "UNMAPPED_READOUT").items())),
          "relation_quarantine_by_relation": dict(sorted(collections.Counter(
              q["statement"]["relation"] for q in quarantine if q.get("cause") == "RELATION").items())),
          "mentions_by_kind_and_outcome": {f"{k}:{o}": v for (k, o), v in sorted(b.mentions.items())},
          "mentions_by_kind_outcome_lookup_class": {f"{k}:{o}:{v}:{c}": n for (k, o, v, c), n in sorted(b.detail.items())},
          "name_fixes": dict(sorted(collections.Counter(res2.name_fixes.values()).items())),
          "extracted_by_run": dict(sorted(by_run["extracted"].items())),
          "dropped_by_run": dict(sorted(by_run["dropped"].items())),
          "census": cen, "place_rules": pcen, "split_parent_statements": split_stmts.get("SPLIT_PARENTS", 0)}
    cnt = lambda f, rr=rows: dict(sorted(collections.Counter(f(r) for r in rr).items()))  # noqa: E731
    if pre:
        c = {"admitted": len(rows), "admitted_by_run": cnt(run_of), "quarantined": qc["quarantined"],
             "quarantined_by_run_and_reason": qc["quarantined_by_run_and_reason"],
             "unmapped_readouts_by_run_and_cause": qc["unmapped_readouts_by_run_and_cause"],
             "candidate_rows_by_run": dict(sorted(collections.Counter(q["run"] for q in quarantine if q.get("candidate")).items())),
             "dropped": qc["dropped"], "statements_extracted": n_extracted, "requests_p3e": net_p3e.counts()}
        store.write_json(os.path.join(work_dir, "counts.json"), c)
        return c, qc
    proj = [rs.projection(r) for r in rows]
    os.makedirs(store_dir, exist_ok=True)
    store.write_jsonl(os.path.join(store_dir, "statements-b.jsonl"), proj)
    sl, rdreg = load_registry("r3-slice-v1.json"), load_registry("r3-readouts-v1.json")
    ids = {r[k]["id"] for r in rows for k in ("subject", "object")}
    ids |= {x for i in list(ids) if i.startswith("var:") for x in rs.parse_var(i)[:2]}
    ids |= {m.group(1) for i in list(ids) for m in [rs.iv.STATE.match(i)] if m}
    ids |= {r["context"]["region"] for r in rows if r["context"].get("region")}
    store.write_jsonl(os.path.join(store_dir, "entities.jsonl"), rbs.entity_rows(ids, ctx["ents"], sl, rdreg, res2, check_doc))
    store.write_json(os.path.join(store_dir, "quarantine-counts.json"), qc)
    co = carry_doc(proj, r3d_proj)
    store.write_json(os.path.join(store_dir, "carry-over.json"), co)
    st_counts = collections.Counter((ctx["status"].get(p) or {}).get("status") or "NOT_RUN" for p in ctx["pmids"])
    der = [r for r in rows if r.get("derivation")]
    ns = [r for r in rows if is_ns(r)]
    man = {"schema": "mechmap/r3e-store/v1", "brief": "discovery/mechmap/HANDOFF-2026-10-08d.md P4",
           "registry": REGISTRY, "chembl": check_doc.get("chembl"), "readout_table": "runs/P3E/readouts-v5-cleared.json",
           "fields": {"derivation": "parent, suffix (:p<n> place part, :c<n> construct copy), content_id, place_rules, multi_readout; "
                                    "readout_relation (NECESSARY_FOR or SUFFICIENT_FOR as extracted) on a flagged record only",
                      "flags": "sorted; MULTI_READOUT on every construct copy of a multi phrase; NECESSITY or SUFFICIENCY on a "
                               "statement the readout-relation rule mapped"},
           "papers_selected": len(ctx["pmids"]), "papers_selected_by_run": ctx["papers_selected_by_run"],
           "papers_by_extraction_status": dict(sorted(st_counts.items())),
           "papers_by_run_and_extraction_status": dict(sorted(collections.Counter(
               f"{ctx['run_of'][p]}:{(ctx['status'].get(p) or {}).get('status') or 'NOT_RUN'}" for p in ctx["pmids"]).items())),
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
           "derived": len(der),
           "derived_by_place_rule": dict(sorted(collections.Counter(
               f"{role}:{rule}" for r in der for role, rule in r["derivation"]["place_rules"].items()).items())),
           "place_part_copies": sum(1 for r in der if ":p" in (r["derivation"]["suffix"] or "")),
           "multi_readout_copies": sum(1 for r in rows if MULTI in (r.get("flags") or [])),
           "readout_relation": {"admitted": len(ns), "by_flag": cnt(lambda r: [f for f in r["flags"] if f in NS_FLAGS][0], ns),
                                "by_run_and_flag": cnt(lambda r: r["extraction"]["run_id"] + ":" + [f for f in r["flags"] if f in NS_FLAGS][0], ns),
                                "by_relation_and_sign": cnt(lambda r: f"{r['relation']}:{r['sign']}", ns),
                                "by_subject_level": cnt(lambda r: rs.level_of(r["subject"]["id"]), ns),
                                "multi_readout_copies": sum(1 for r in ns if MULTI in r["flags"])},
           "carry_over": {k: co[k] for k in ("r3d_statements", "identical", "defects", "new_in_r3e")},
           "projection_file": "statements-b.jsonl", "tool_versions_sha256_16": tool_versions(),
           "work_store_sha256": {n: rs.sha_lf(os.path.join(work_dir, n)) for n in WORK_FILES},
           "inputs_sha256": {"runs/P3A/selection.json": rs.sha_lf(os.path.join(rs.RUNS, "selection.json")),
                             "runs/P3C/selection.json": rs.sha_lf(rcs.SEL_C),
                             "runs/P3C/extract/status.jsonl": rs.sha_lf(rcs.STATUS_C),
                             "runs/P3E/selection.json": rs.sha_lf(SEL_E),
                             "runs/P3E/extract/status.jsonl": rs.sha_lf(STATUS_E),
                             "runs/P3B/tables-check.json": rs.sha_lf(rbs.TABLES_CHECK),
                             "runs/P3E/readouts-v5-cleared.json": rs.sha_lf(CLEARED_V5)}}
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


# ---------------------------------------------------------------- carry-over and validation
def carry_doc(r3e_proj, r3d_proj=None):
    """Every store/r3d projection row identical in store/r3e; the rest are defects."""
    r3d = r3d_proj if r3d_proj is not None else rs.read_jsonl(os.path.join(rds.STORE_R3D, "statements-b.jsonl"))
    by = {r["stmt_id"]: r for r in r3e_proj}
    same, bad = [], []
    for r in r3d:
        (same if by.get(r["stmt_id"]) == r else bad).append(r["stmt_id"])
    return {"schema": "mechmap/r3e-carry-over/v1", "r3d_statements": len(r3d), "identical": len(same),
            "defects": len(bad), "defect_ids": sorted(bad), "new_in_r3e": len(set(by) - set(same))}


def validate(work_dir=WORK_R3E, store_dir=STORE_R3E):
    bad = 0
    for path, proj in ((os.path.join(store_dir, "statements-b.jsonl"), True), (os.path.join(work_dir, "statements.jsonl"), False)):
        n = 0
        for k, r in enumerate(rs.read_jsonl(path), 1):
            for code, detail in rds.check_record(r, proj):
                n += 1
                print(f"{os.path.relpath(path, MM)}:{k}: {code} ({str(detail)[:40]})")
        print(f"validate {os.path.relpath(path, MM)}{' --projection' if proj else ''}: {n} error(s)")
        bad += n
    return bad


def check():
    tmp = tempfile.mkdtemp(prefix="mm-r3e-check-")
    try:
        w, s = os.path.join(tmp, "work"), os.path.join(tmp, "store")
        run("build", False, w, s)
        bad = []
        for d_new, d_old, names_ in ((w, WORK_R3E, WORK_FILES), (s, STORE_R3E, STORE_FILES)):
            for n in names_:
                a, b = os.path.join(d_new, n), os.path.join(d_old, n)
                if n == "manifest.json":
                    if rs.read_json(a) != rs.read_json(b):
                        bad.append(n)
                elif not os.path.exists(b) or rs.sha_lf(a) != rs.sha_lf(b):
                    bad.append(n)
        print("r3e_store --check: identical" if not bad else "r3e_store --check: DIFFERENT " + ",".join(bad))
        return 0 if not bad else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    a = sys.argv[1:]
    if a[:1] == ["--check"]:
        sys.exit(check())
    if a[:1] == ["pre"]:
        c, qc = run("pre", "--fetch" in a)
        print(json.dumps({k: c[k] for k in ("statements_extracted", "admitted", "admitted_by_run", "dropped")}))
        print("quarantine by run and reason", json.dumps(c["quarantined_by_run_and_reason"]))
        print("unmapped by run and cause", json.dumps(c["unmapped_readouts_by_run_and_cause"]))
        print("candidate rows by run", json.dumps(c["candidate_rows_by_run"]), "requests", json.dumps(c["requests_p3e"]))
        return
    if a[:1] == ["build"]:
        man, qc = run("build", "--fetch" in a)
        print(json.dumps({k: man[k] for k in ("papers_selected", "statements_extracted", "admitted", "admitted_by_run",
                                              "quarantined", "dropped", "carry_over", "derived", "place_part_copies",
                                              "multi_readout_copies")}))
        print("by relation", json.dumps(man["admitted_by_relation"]))
        print("by level", json.dumps(man["admitted_by_level"]), "by state", json.dumps(man["admitted_by_state"]))
        print("quarantine", json.dumps(qc["quarantined"]), "by cause", json.dumps(qc["unmapped_readouts_by_cause"]))
        print("readout relation", json.dumps(man["readout_relation"]))
        print("requests", json.dumps(net_p3e.counts()))
        return
    if a[:1] == ["carry"]:
        co = rs.read_json(os.path.join(STORE_R3E, "carry-over.json"))
        if co is None:
            sys.exit("store/r3e/carry-over.json is missing (run build)")
        print(f"carry-over: {co['identical']} of {co['r3d_statements']} store/r3d statements identical in store/r3e; "
              f"{co['defects']} defects; {co['new_in_r3e']} new")
        sys.exit(1 if co["defects"] else 0)
    if a[:1] == ["validate"]:
        sys.exit(1 if validate() else 0)
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
