"""The R3d store (HANDOFF-2026-10-08 P4, T2-T3; registry/r3-slice-v3.json `store`, r3-resolution-v3.json,
r3-readouts-v4.json). No model call and no new reading: P3a's and P3c's extractions go through store r3c's builder
(tools/r3c_store.py Builder3 and everything under it, imported unchanged) with these changes:
- places: a place mention resolution v2 left UNRESOLVED or AMBIGUOUS goes through the four place rules
  (tools/p3d_places.py). A rule-resolved place is used as v2's would be (the NEURON_AT_REGION consistency check
  included); POPULATION_IN_REGION's region joins the places from which context.region is set (one region, else none);
  a LIST_SPLIT place gives one statement per resolved part (`:p<n>`, the part's listed position), each part built and
  checked on its own; a part that does not resolve drops only its own statement (counted, LIST_PART_UNRESOLVED);
- readouts: table v4 (runs/P3D/readouts-v4-cleared.json, tools/readout_v4.py). Its single rows match as table v3's did;
  a multi phrase gives one statement per construct (`:c<n>`, the entry's copy number), each with its own direction's
  relation and sign and the flag MULTI_READOUT; an own-name phrase whose construct was not entered stays
  AMBIGUOUS_PHRASE;
- ids: a statement with no `:p`/`:c` copy keeps the content id (mmlib.stmt_id). A copy's stmt_id is
  '<parent>[:p<n>][:c<n>]', parent = mmlib.stmt_id over the extracted statement (its two ends as extracted, relation,
  state and regimen, pmid, quote), so every copy of one extracted statement shares it. Every record a rule or table v4
  touched carries `derivation` {parent, suffix, content_id (mmlib.stmt_id of the record), place_rules {ROLE: rule},
  multi_readout}, and a MULTI_READOUT copy `flags: ["MULTI_READOUT"]`; both survive the projection.
Every other check is P3c's. The place-rule census applies the rules once to every place mention of every well-formed,
quote-valid statement that v2 left UNRESOLVED or AMBIGUOUS (hits, pattern failures and list parts per rule).
Carry-over (`carry`): every store/r3c statement must reappear in store/r3d with the same stmt_id and projected record;
any difference is a defect of this module.
Validation (`validate`): validate_v3 on the projection; on the work records validate_v3.check unchanged on a copy whose
stmt_id is derivation.content_id (M15 checks the content hash), and stmt_id == parent + suffix (Brief correction).
Outputs:
  pre:   work/store-r3d-pre/places.json (the place-rule census and requests, counts only); nothing tracked.
  build: work/store-r3d/statements.jsonl, quarantine.jsonl, mentions.jsonl; store/r3d/statements-b.jsonl,
         entities.jsonl, quarantine-counts.json, carry-over.json, manifest.json. No wall-clock.

    py -B discovery/mechmap/tools/r3d_store.py pre [--fetch]     # T2 s1
    py -B discovery/mechmap/tools/r3d_store.py build [--fetch]   # T3 s2
    py -B discovery/mechmap/tools/r3d_store.py --check           # rebuild offline to a temp dir, compare
    py -B discovery/mechmap/tools/r3d_store.py carry             # store/r3c carried over (exit 1 on a defect)
    py -B discovery/mechmap/tools/r3d_store.py validate          # 0 errors or exit 1
"""
import collections
import copy
import hashlib
import json
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import net  # noqa: E402
import net_p3d  # noqa: E402
import p3d_places as pr  # noqa: E402
import r3_store as rs  # noqa: E402
import r3b_resolve as rb  # noqa: E402
import r3b_store as rbs  # noqa: E402
import r3c_store as rcs  # noqa: E402
import readout_v4 as rv4  # noqa: E402
import validate_v3  # noqa: E402
from mmlib import load_registry, stmt_id  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
WORK_PRE = os.path.join(MM, "work", "store-r3d-pre")
WORK_R3D = os.path.join(MM, "work", "store-r3d")
STORE_R3D = os.path.join(MM, "store", "r3d")
CLEARED_V4 = rv4.CLEARED
WORK_FILES = rcs.WORK_FILES
STORE_FILES = rcs.STORE_FILES
TOOLS = rcs.TOOLS + ["r3d_store.py", "p3d_places.py", "readout_v4.py", "net_p3d.py"]
REGISTRY = rcs.REGISTRY + ["r3-slice-v3.json", "r3-resolution-v3.json", "r3-readouts-v4.json"]
MULTI = "MULTI_READOUT"


class Split(Exception):
    """A LIST_SPLIT place: one statement per resolved part."""

    def __init__(self, role, parts, n_listed):
        super().__init__(role)
        self.role, self.parts, self.n_listed = role, parts, n_listed


class Copies(Exception):
    """A multi-construct readout: one statement per construct."""

    def __init__(self, copies):
        super().__init__("MULTI")
        self.copies = copies


def parent_id(s, pmid):
    """Content id of the extracted statement (module docstring)."""
    return stmt_id({"subject": s["subject"], "relation": s["relation"], "object": s["object"], "context": None,
                    "system_state": {"state": s.get("state"), "regimen": s.get("regimen")},
                    "evidence": {"pmid": pmid, "quote": s.get("quote")}})


class Builder4(rcs.Builder3):
    """Store r3c's Builder3 with the place rules and table v4 (module docstring)."""

    def __init__(self, pools, res2, p10, table, ambiguous, run_of, multi, rules):
        super().__init__(pools, res2, p10, "build", table, ambiguous, run_of)
        self.multi, self.rules = multi, rules
        self.forced_place, self.forced_copy = {}, None
        self.rule_of, self.pop_region, self.place_ids = {}, {}, {}
        self.copy_used = None

    # -- places
    def _place(self, e, role):
        p = e.get("place")
        implied = self.implied.pop(role, None)
        if p in (None, "") or not str(p).strip():
            return implied[0] if implied else None
        o = self.res2.place(str(p), self.abbrevs, ctx=self.pmid)
        shown = str(p)
        if o.state == "RESOLVED":
            pid = o.id
            self.mentions[("PLACE", o.state)] += 1
            self.detail[("PLACE", o.state, o.via or "-", o.cls or "-")] += 1
        else:
            pl = self.rules.apply(str(p), self.abbrevs, ctx=self.pmid)
            if pl is None:
                self.mentions[("PLACE", o.state)] += 1
                self.detail[("PLACE", o.state, o.via or "-", o.cls or "-")] += 1
                raise rs.Q(f"{o.state}_{role}_PLACE")
            self.mentions[("PLACE", "RESOLVED")] += 1
            self.detail[("PLACE", "RESOLVED", "RULE:" + pl.rule, "-")] += 1
            if pl.state == "SPLIT":
                if role not in self.forced_place:
                    raise Split(role, pl.parts, None)
                _n, shown, pid = self.forced_place[role]
            else:
                pid = pl.id
                if pl.region:
                    self.pop_region[role] = pl.region
            self.rule_of[role] = pl.rule
        if implied and implied[1] == "NEURON_AT_REGION" and pid != implied[0]:
            raise rs.Q(f"AMBIGUOUS_{role}_PLACE")
        self.names[role + "_PLACE"] = shown
        self.place_ids[role] = pid
        return pid

    # -- readouts (Builder3.record with the multi branch)
    def record(self, s, pmid, pub, mesh, pclass):
        self.names = {}
        self.rule_of, self.pop_region, self.place_ids = {}, {}, {}
        rel = s["relation"]
        subj, obj = s["subject"], s["object"]
        sign = rs.VOCAB["relations"][rel]["sign"] if rel != "ACTIVE_FORM" else "UNKNOWN"
        if subj["kind"] == "BEHAVIOUR_MEASURE":
            self.unmapped_readouts["AS_SUBJECT"] += 1
            raise rbs._rq("AS_SUBJECT")
        construct = None
        self.copy_used = None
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
                elif phrase in self.multi:
                    if self.forced_copy is None:
                        raise Copies(self.multi[phrase])
                    cp, construct, direction = self.forced_copy
                    rel, sign = rbs.signed(rel, direction)
                    self.names["READOUT"] = obj["name"]
                    self.copy_used = cp
                elif phrase in self.ambiguous:
                    self.unmapped_readouts["AMBIGUOUS_PHRASE"] += 1
                    raise rbs._rq("AMBIGUOUS_PHRASE", phrase=phrase)
                else:
                    self.unmapped_readouts["NO_PHRASE"] += 1
                    raise rbs._rq("NO_PHRASE", phrase=phrase)
        return self._rest(s, rel, sign, construct, subj, obj, pmid, pub, mesh, pclass)

    def _rest(self, s, rel, sign, construct, subj, obj, pmid, pub, mesh, pclass):
        r = super()._rest(s, rel, sign, construct, subj, obj, pmid, pub, mesh, pclass)
        if self.pop_region:
            regs = {p for p in self.place_ids.values() if p and p.startswith("UBERON:")} | set(self.pop_region.values())
            region = sorted(regs)[0] if len(regs) == 1 else None
            if region != r["context"]["region"]:
                r["context"]["region"] = region
                r["stmt_id"] = stmt_id(r)
                errs = validate_v3.check(r)
                if errs:
                    raise rs.Q("VALIDATION_" + sorted({c for c, _ in errs})[0])
        return r

    # -- one extracted statement -> [(suffix, record or rs.Q)]
    def records(self, s, pmid, pub, mesh, pclass):
        """[(suffix, record or rs.Q, names as written)] for one extracted statement, one per place part and construct."""
        out = self._records(s, pmid, pub, mesh, pclass, {}, None, "", "")
        pid = None
        res = []
        for suffix, r, rules, multi, names in out:
            if isinstance(r, rs.Q) or (not suffix and not rules and not multi):
                res.append((suffix, r, names))
                continue
            content = r["stmt_id"]
            if suffix:
                pid = pid or parent_id(s, pmid)
                r["stmt_id"] = pid + suffix
            r["derivation"] = {"parent": pid if suffix else None, "suffix": suffix or None, "content_id": content,
                               "place_rules": dict(sorted(rules.items())), "multi_readout": bool(multi)}
            if multi:
                r["flags"] = [MULTI]
            res.append((suffix, r, names))
        return res

    def _records(self, s, pmid, pub, mesh, pclass, forced, fcopy, psfx, csfx):
        """Every pass of one statement; the suffix is the place parts' (:p<n>, subject before object) then the copy's."""
        self.forced_place, self.forced_copy = dict(forced), fcopy
        suffix = psfx + csfx
        try:
            r = self.record(s, pmid, pub, mesh, pclass)
            return [(suffix, r, dict(self.rule_of), self.copy_used, dict(sorted(self.names.items())))]
        except Split as sp:
            out = []
            for n, shown, pid in sp.parts:
                f = dict(forced)
                f[sp.role] = (n, shown, pid)
                out += self._records(s, pmid, pub, mesh, pclass, f, fcopy, psfx + f":p{n}", csfx)
            return out
        except Copies as cp:
            out = []
            for c, construct, direction in cp.copies:
                out += self._records(s, pmid, pub, mesh, pclass, forced, (c, construct, direction), psfx, f":{c}")
            return out
        except rs.Q as q:
            return [(suffix, q, dict(self.rule_of), None, None)]


# ---------------------------------------------------------------- inputs
def table_v4(doc):
    single = rbs.readouts_v2(doc)
    multi = rv4.multi_map(doc)
    ambiguous = {rbs.readout_norm(x["phrase"]) for x in doc.get("own_name_unused") or []}
    return single, multi, ambiguous


def load_context(online):
    ctx = rcs.load_context(online)     # installs net_p3c; re-install P3D on top (net_p3c.install then routes here)
    net_p3d.install()
    net.set_offline(not online)
    return ctx


def place_census(ctx, res2, rules, stmts):
    """The rules applied once to every v2-UNRESOLVED/AMBIGUOUS place mention of the valid statements."""
    seen, v2 = set(), collections.Counter()
    for p, _i, s, _rec in stmts:
        ab = ctx["abbrevs"].get(p, {})
        for end in (s["subject"], s["object"]):
            pl = end.get("place")
            if pl in (None, "") or not str(pl).strip() or (p, str(pl)) in seen:
                continue
            seen.add((p, str(pl)))
            o = res2.place(str(pl), ab, ctx=p)
            v2[o.state] += 1
            if o.state != "RESOLVED":
                rules.apply(str(pl), ab, ctx=p)
    c = rules.counts()
    c["unit"] = "distinct (pmid, place as written) mentions of well-formed, quote-valid statements"
    c["place_mentions"] = len(seen)
    c["v2_outcomes"] = dict(sorted(v2.items()))
    c["v2_unresolved_or_ambiguous"] = v2["UNRESOLVED"] + v2["AMBIGUOUS"]
    c["resolved_by_rules"] = sum(c["hits"].values())
    c["left_unresolved"] = c["v2_unresolved_or_ambiguous"] - c["resolved_by_rules"]
    return c


def resolver(ctx):
    res2, check = rcs.resolver(ctx)
    return res2, check


# ---------------------------------------------------------------- the build
def run(mode, online=False, work_dir=None, store_dir=STORE_R3D, ctx=None, res2=None, check_doc=None, doc=None):
    import store
    ctx = ctx or load_context(online)
    if res2 is None:
        res2, check_doc = resolver(ctx)
    rules = pr.PlaceRules(res2)
    try:
        stmts, dropped, n_extracted = rbs.valid_statements(ctx)
        if mode == "pre":
            c = place_census(ctx, res2, rules, stmts)
            c["requests_p3d"] = net_p3d.counts()
            os.makedirs(work_dir or WORK_PRE, exist_ok=True)
            store.write_json(os.path.join(work_dir or WORK_PRE, "places.json"), c)
            return c
        doc = doc or rs.read_json(CLEARED_V4)
        if doc is None:
            raise FileNotFoundError("runs/P3D/readouts-v4-cleared.json is missing")
        single, multi, ambiguous = table_v4(doc)
        work_dir = work_dir or WORK_R3D
        b = Builder4(ctx["pools"], res2, ctx["p10"], single, ambiguous, ctx["run_of"], multi, rules)
        cen = rbs.census(ctx, res2, stmts)
        pcen = place_census(ctx, res2, rules, stmts)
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
                if r["stmt_id"] in admitted:
                    dropped["DUPLICATE"] += 1
                    by_run["dropped"][f"{ctx['run_of'][p]}:DUPLICATE"] += 1
                    continue
                admitted[r["stmt_id"]] = r
                mentions[r["stmt_id"]] = {"stmt_id": r["stmt_id"], "pmid": p, "names": names}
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
          "quarantined_copies": sum(1 for q in quarantine if q.get("suffix")),
          "unmapped_readouts_by_cause": dict(sorted(collections.Counter(
              q.get("cause") for q in quarantine if q["reason"] == "UNMAPPED_READOUT").items())),
          "mentions_by_kind_and_outcome": {f"{k}:{o}": v for (k, o), v in sorted(b.mentions.items())},
          "mentions_by_kind_outcome_lookup_class": {f"{k}:{o}:{v}:{c}": n for (k, o, v, c), n in sorted(b.detail.items())},
          "name_fixes": dict(sorted(collections.Counter(res2.name_fixes.values()).items())),
          "extracted_by_run": dict(sorted(by_run["extracted"].items())),
          "dropped_by_run": dict(sorted(by_run["dropped"].items())),
          "census": cen, "place_rules": pcen, "split_parent_statements": split_stmts.get("SPLIT_PARENTS", 0)}
    store.write_jsonl(os.path.join(work_dir, "mentions.jsonl"), [mentions[r["stmt_id"]] for r in rows])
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
    co = carry_doc(proj)
    store.write_json(os.path.join(store_dir, "carry-over.json"), co)
    st_counts = collections.Counter((ctx["status"].get(p) or {}).get("status") or "NOT_RUN" for p in ctx["pmids"])
    cnt = lambda f: dict(sorted(collections.Counter(f(r) for r in rows).items()))  # noqa: E731
    der = [r for r in rows if r.get("derivation")]
    man = {"schema": "mechmap/r3d-store/v1", "brief": "discovery/mechmap/HANDOFF-2026-10-08.md P4",
           "registry": REGISTRY, "chembl": check_doc.get("chembl"), "readout_table": "runs/P3D/readouts-v4-cleared.json",
           "fields": {"derivation": "parent, suffix (:p<n> place part, :c<n> construct copy), content_id, place_rules, multi_readout",
                      "flags": "MULTI_READOUT on every construct copy of a multi phrase"},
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
           "derived": len(der),
           "derived_by_place_rule": dict(sorted(collections.Counter(
               f"{role}:{rule}" for r in der for role, rule in r["derivation"]["place_rules"].items()).items())),
           "place_part_copies": sum(1 for r in der if ":p" in (r["derivation"]["suffix"] or "")),
           "multi_readout_copies": sum(1 for r in rows if MULTI in (r.get("flags") or [])),
           "carry_over": {k: co[k] for k in ("r3c_statements", "identical", "defects")},
           "projection_file": "statements-b.jsonl", "tool_versions_sha256_16": tool_versions(),
           "work_store_sha256": {n: rs.sha_lf(os.path.join(work_dir, n)) for n in WORK_FILES},
           "inputs_sha256": {"runs/P3A/selection.json": rs.sha_lf(os.path.join(rs.RUNS, "selection.json")),
                             "runs/P3C/selection.json": rs.sha_lf(rcs.SEL_C),
                             "runs/P3C/extract/status.jsonl": rs.sha_lf(rcs.STATUS_C),
                             "runs/P3B/tables-check.json": rs.sha_lf(rbs.TABLES_CHECK),
                             "runs/P3D/readouts-v4-cleared.json": rs.sha_lf(CLEARED_V4)}}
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
def carry_doc(r3d_proj, r3c_proj=None):
    """Every store/r3c projection row identical in store/r3d; the rest are defects."""
    r3c = r3c_proj if r3c_proj is not None else rs.read_jsonl(os.path.join(rcs.STORE_R3C, "statements-b.jsonl"))
    by = {r["stmt_id"]: r for r in r3d_proj}
    same, bad = [], []
    for r in r3c:
        (same if by.get(r["stmt_id"]) == r else bad).append(r["stmt_id"])
    return {"schema": "mechmap/r3d-carry-over/v1", "r3c_statements": len(r3c), "identical": len(same),
            "defects": len(bad), "defect_ids": sorted(bad), "new_in_r3d": len(set(by) - set(same))}


def check_record(r, projection=False):
    """validate_v3 errors of a store/r3d record (module docstring)."""
    d = r.get("derivation")
    if not d:
        return validate_v3.check(r, projection)
    errs = []
    want = (d.get("parent") or "") + (d.get("suffix") or "") if d.get("suffix") else d.get("content_id")
    if r["stmt_id"] != want:
        errs.append(("P3D_ID", r["stmt_id"]))
    x = copy.deepcopy(r)
    x["stmt_id"] = d.get("content_id")
    return errs + validate_v3.check(x, projection)


def validate(work_dir=WORK_R3D, store_dir=STORE_R3D):
    bad = 0
    for path, proj in ((os.path.join(store_dir, "statements-b.jsonl"), True), (os.path.join(work_dir, "statements.jsonl"), False)):
        n = 0
        for k, r in enumerate(rs.read_jsonl(path), 1):
            for code, detail in check_record(r, proj):
                n += 1
                print(f"{os.path.relpath(path, MM)}:{k}: {code} ({str(detail)[:40]})")
        print(f"validate {os.path.relpath(path, MM)}{' --projection' if proj else ''}: {n} error(s)")
        bad += n
    return bad


def check():
    tmp = tempfile.mkdtemp(prefix="mm-r3d-check-")
    try:
        w, s = os.path.join(tmp, "work"), os.path.join(tmp, "store")
        run("build", False, w, s)
        bad = []
        for d_new, d_old, names_ in ((w, WORK_R3D, WORK_FILES), (s, STORE_R3D, STORE_FILES)):
            for n in names_:
                a, b = os.path.join(d_new, n), os.path.join(d_old, n)
                if n == "manifest.json":
                    if rs.read_json(a) != rs.read_json(b):
                        bad.append(n)
                elif not os.path.exists(b) or rs.sha_lf(a) != rs.sha_lf(b):
                    bad.append(n)
        print("r3d_store --check: identical" if not bad else "r3d_store --check: DIFFERENT " + ",".join(bad))
        return 0 if not bad else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    a = sys.argv[1:]
    if a[:1] == ["--check"]:
        sys.exit(check())
    if a[:1] == ["pre"]:
        c = run("pre", "--fetch" in a)
        print(json.dumps({k: c[k] for k in ("place_mentions", "v2_outcomes", "v2_unresolved_or_ambiguous", "resolved_by_rules",
                                            "left_unresolved")}))
        print("hits", json.dumps(c["hits"]), "pattern_failed", json.dumps(c["pattern_failed"]),
              "list_parts", json.dumps(c["list_parts"]))
        print("requests", json.dumps(c["requests_p3d"]))
        return
    if a[:1] == ["build"]:
        man, qc = run("build", "--fetch" in a)
        print(json.dumps({k: man[k] for k in ("papers_selected", "statements_extracted", "admitted", "admitted_by_run",
                                              "quarantined", "dropped", "carry_over", "derived", "place_part_copies",
                                              "multi_readout_copies")}))
        print("by relation", json.dumps(man["admitted_by_relation"]))
        print("by level", json.dumps(man["admitted_by_level"]), "by state", json.dumps(man["admitted_by_state"]))
        print("quarantine", json.dumps(qc["quarantined"]), "by cause", json.dumps(qc["unmapped_readouts_by_cause"]))
        print("place rules", json.dumps(qc["place_rules"]["hits"]), "derived by rule", json.dumps(man["derived_by_place_rule"]))
        print("requests", json.dumps(net_p3d.counts()))
        return
    if a[:1] == ["carry"]:
        co = rs.read_json(os.path.join(STORE_R3D, "carry-over.json"))
        if co is None:
            sys.exit("store/r3d/carry-over.json is missing (run build)")
        print(f"carry-over: {co['identical']} of {co['r3c_statements']} store/r3c statements identical in store/r3d; "
              f"{co['defects']} defects; {co['new_in_r3d']} new")
        sys.exit(1 if co["defects"] else 0)
    if a[:1] == ["validate"]:
        sys.exit(1 if validate() else 0)
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
