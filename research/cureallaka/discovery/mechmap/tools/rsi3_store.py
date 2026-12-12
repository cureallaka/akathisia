"""The RSI-3 candidate store (HANDOFF-2026-10-13c T3; pinned rules P1-P5 and the orchestrator's rulings for T3). No
model call, no network: importing tools/rsi3_resolve.py installs tools/rsi3_guard.py with no host.

Every stored R3 extraction is re-resolved with resolution v5 (tools/rsi3_resolve.py Resolver5) by tools/rsi1_store.py's
own build, imported unchanged (load_part = rsi3_resolve.load_part, as tools/rsi3_selftest.py part B), into
work/rsi3/build (gitignored). One admission step is added for the store, under r2-admission-v1.json unchanged (ruling):
- a v5 SMALL_MOLECULE resolution to a chebi: id is admitted only when the id is on the registry's list, its vocab-v3
  neutral parent is, or it is a direct is_a child of a listed id; the parents and the neutral parent are read only from
  an OLS4 record already cached (tools/chebi.py through work/cache, offline: no request). Any other such resolution
  stays UNRESOLVED with class NO_ROUTE (the existing route of an unlisted small molecule) and is counted as
  RESOLVED_NOT_ROUTED, by kind and source, so a list extension can be costed later.
store/rsi3/ is INERT (P3): no engine, run or registration loads it. A statement store/rsi1 did not admit carries
rsi3.label RSI3_CANDIDATE; store/rsi1's rows, its 67 RSI1_CANDIDATE rows included, are carried as built.

    py -B discovery/mechmap/tools/rsi3_store.py build      # T3 s1-s2: work/rsi3/build, store/rsi3, runs/RSI-3/metrics.json
    py -B discovery/mechmap/tools/rsi3_store.py --check    # rebuild offline to a temp dir, compare
No wall-clock in any output.
"""
import collections
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi3_resolve as rs5  # noqa: E402  (installs rsi3_guard with no host)
import rsi1_store as r4s  # noqa: E402

MM = r4s.MM
WORK_RSI3 = os.path.join(MM, "work", "rsi3")
BUILD = os.path.join(WORK_RSI3, "build")
STORE_RSI3 = os.path.join(MM, "store", "rsi3")
RUNS_RSI3 = os.path.join(MM, "runs", "RSI-3")
LABEL = "RSI3_CANDIDATE"
NOT_ROUTED = "RESOLVED_NOT_ROUTED"
NO_ROUTE = "NO_ROUTE"
BRIEF = "discovery/mechmap/HANDOFF-2026-10-13c.md"
TOOLS = ["rsi3_store.py", "rsi3_resolve.py", "rsi3_sources.py", "rsi3_guard.py", "rsi2_resolve.py", "rsi1_store.py",
         "rsi1_resolve.py", "rsi1_net.py", "rsi1_guard.py", "chebi.py"]
STORE_FILES = ("statements-b.jsonl", "entities.jsonl", "quarantine-counts.json", "manifest.json")
WORK_FILES = r4s.WORK_FILES
PARTS = r4s.PARTS
# T3b: store/rsi3/statements-b.jsonl as committed at 27968c8 (S3's build, resolution v5), read from git (T4, C13), not
# from a copy under work/; its sha256 is the blob's (`git show 27968c8:discovery/mechmap/store/rsi3/statements-b.jsonl | sha256sum`)
BASELINE_T3 = "27968c8:discovery/mechmap/store/rsi3/statements-b.jsonl"
BASELINE_T3_SHA256 = "ffe52ddd0cced2fb383b97bef9479dcd1566a04f27913ee84da85be919ef5fb3"
VERDICTS = os.path.join(RUNS_RSI3, "new-pairs-verdicts.json")


# ---------------------------------------------------------------- the admission step (ruling)
class Admission:
    """r2-admission-v1's small-molecule rule, offline: listed, vocab-v3 neutral parent listed, or a direct is_a child of
    a listed id, from cached OLS4 records only."""

    def __init__(self):
        from mmlib import load_registry
        self.listed = {x["id"] for x in load_registry("r2-admission-v1.json")["small_molecule_endpoints"]["list"]}
        self.memo = {}

    def decide(self, eid):
        if eid not in self.memo:
            self.memo[eid] = self._decide(eid)
        return self.memo[eid]

    def _decide(self, eid):
        if eid in self.listed:
            return "LISTED"
        import chebi
        n = chebi.num(eid)
        if not self.cached(chebi.url(n)):
            return "NOT_LISTED_NO_CACHED_RECORD"
        misses = []

        def get(u, **_kw):
            rec = self.cached(u)
            if rec is None:
                misses.append(u)
                return {"status": 0, "body": ""}
            return rec
        with r4s.patched(chebi.net, get=get):
            ch = chebi.Chebi()
            if set(ch.direct_parents(n)) & self.listed:
                return "IS_A_CHILD_OF_LISTED"
            if ch.normalise(n) in self.listed:
                return "NEUTRAL_PARENT_LISTED"
        return "NOT_LISTED_NOT_A_CHILD" + ("_INCOMPLETE_CACHE" if misses else "")

    @staticmethod
    def cached(u):
        """The OLS4 record tools/net_p2b.py would read for u (its cache, then work/cache/http), or None; no request."""
        import net_p2b
        p = net_p2b.cached_path("GET", u)
        if not p:
            return None
        rec = r4s.read_json(p)
        return None if rec.get("cap_reached") or rec.get("final_failure") else rec


ADMISSION = None


class Resolver5S(rs5.Resolver5):
    """Resolver5 with the store's small-molecule admission applied to its own (v5) resolutions only."""

    def _v5(self, o, name, kind, abbrevs):
        had = set(self.labels)
        out, hit = super()._v5(o, name, kind, abbrevs)
        if hit and kind == "SMALL_MOLECULE" and out.state == "RESOLVED" and str(out.id).startswith("chebi:"):
            why = ADMISSION.decide(out.id)
            hit = dict(hit, admission=why)
            if not why.startswith("NOT_LISTED"):
                return out, hit
            for k in set(self.labels) - had:
                del self.labels[k]
            return rb_out(NO_ROUTE), dict(hit, state=NOT_ROUTED, cls=NO_ROUTE)
        return out, hit


def rb_out(cls):
    return rs5.rb.Out("UNRESOLVED", cls=cls)


# ---------------------------------------------------------------- build
def build(out=BUILD, store_out=STORE_RSI3, runs_out=RUNS_RSI3, names_root=None, cap_dir=None, sources=None):
    global ADMISSION
    ADMISSION = Admission()
    sources = sources or rs5.Sources.load()
    names_root = names_root or os.path.join(WORK_RSI3, "names")
    cap_dir = cap_dir or os.path.join(WORK_RSI3, "caps")
    made = {}

    def lp(part, online, nr):
        with r4s.patched(rs5, Resolver5=Resolver5S):
            ctx, res, check_doc = rs5.load_part(part, online, nr, cap_dir, sources)
        made[part] = res
        return ctx, res, check_doc
    raw_store, raw_runs = os.path.join(out, "raw-store"), os.path.join(out, "raw-runs")
    import rsi1_net
    import net
    live0 = (dict(rsi1_net.counts()), net.STATS["live"])
    with r4s.patched(r4s, load_part=lp):
        r4s.build(False, out, raw_store, raw_runs, names_root=names_root)
    live = {"rsi1_net_counts_delta": {h: n - live0[0].get(h, 0) for h, n in sorted(rsi1_net.counts().items()) if n != live0[0].get(h, 0)},
            "net_stats_live_delta": net.STATS["live"] - live0[1]}
    hits = []
    for part in PARTS:
        for (c, n, k), h in sorted(made[part].v5_hits.items(), key=lambda x: (str(x[0][0]), x[0][1], x[0][2])):
            hits.append(dict(h, part=part, ctx=c, name=n, kind=k))
    r4s.write_jsonl(os.path.join(out, "v5-hits.jsonl"), hits)
    compose(out, raw_store, store_out, hits)
    m = metrics(out, store_out, hits, live)
    r4s.write_json(os.path.join(runs_out, "metrics.json"), m)
    r4s.write_json(os.path.join(runs_out, "new-pairs.json"), new_pairs(out, store_out, hits, sources))
    return m


def new_pairs(out, store_out, hits, sources):
    """M5 (T3b): every distinct (mention name, id) a v5 RESOLVED hit adds, with its kinds, sources, HGNC columns and
    symbols, outcomes, and the RSI3_CANDIDATE rows behind it (an end whose entity the pair's hit names, as
    resolving_ends). Entity names and ids only, never sentence text. Verdicts are read from the hand-written
    runs/RSI-3/new-pairs-verdicts.json ("<name> -> <id>": {verdict, reason}); a pair without one is UNJUDGED."""
    by2, _ = end_hits(hits)
    ment = mentions(out)
    behind = collections.defaultdict(set)
    for r in r4s.read_jsonl(os.path.join(store_out, "statements-b.jsonl")):
        if "rsi3" not in r:
            continue
        mrow = ment.get(r["stmt_id"]) or {}
        for role, end in (("SUBJECT", "subject"), ("OBJECT", "object")):
            name, eid = (mrow.get("names") or {}).get(role), r4s.end_entity(r[end]["id"])
            if any(h["state"] == "RESOLVED" and h["id"] == eid for h in by2.get((str(mrow.get("pmid")), name), ())):
                behind[(name, eid)].add(r["stmt_id"])
    ents = {e["id"]: e for e in r4s.read_jsonl(os.path.join(store_out, "entities.jsonl"))}
    verdicts = r4s.read_json(VERDICTS)["verdicts"] if os.path.exists(VERDICTS) else {}
    pairs = {}
    for h in hits:
        if h["state"] == "RESOLVED":
            p = pairs.setdefault((h["name"], h["id"]), {"kinds": collections.Counter(), "sources": set(), "keys": set(), "n": 0})
            p["kinds"][h["kind"]] += 1
            p["sources"].update(h["sources"])
            p["keys"].add(h["key"])
            p["n"] += 1
    rows = []
    for (name, eid), p in pairs.items():
        e, v = ents.get(eid) or {}, verdicts.get(f"{name} -> {eid}") or {"verdict": "UNJUDGED", "reason": None}
        rows.append({"name": name, "id": eid, "label": e.get("label"), "entity_kind": e.get("kind"),
                     "hgnc_symbols": sorted(sources.hgnc_symbol.get(eid, ())),
                     "hgnc_columns": sorted(set().union(*(sources.hgnc_via.get((k, eid), set()) for k in p["keys"]))),
                     "keys": sorted(p["keys"]), "mention_kinds": dict(sorted(p["kinds"].items())), "sources": sorted(p["sources"]),
                     "outcomes": p["n"],
                     "rows": len(behind[(name, eid)]), "stmt_ids": sorted(behind[(name, eid)]),
                     "verdict": v["verdict"], "reason": v["reason"]})
    rows.sort(key=lambda x: (-x["rows"], x["name"], x["id"]))
    stmts = collections.defaultdict(set)
    for x in rows:
        stmts[x["verdict"]].update(x["stmt_ids"])
    return {"schema": "mechmap/rsi3-new-pairs/v1", "brief": BRIEF + " T3b", "resolution": rs5.VERSION,
            "unit": "distinct (mention name as written, resolved id) over the v5 RESOLVED outcomes of both parts; rows = "
                    "store/rsi3 RSI3_CANDIDATE statements with an end the pair resolved",
            "verdicts": "runs/RSI-3/new-pairs-verdicts.json, hand-written in S4: label and kind against the name",
            "pairs_total": len(rows), "pairs_by_verdict": cnt(x["verdict"] for x in rows),
            "statements_by_verdict": {k: len(v) for k, v in sorted(stmts.items())},
            "verdicts_without_a_pair": sorted(set(verdicts) - {f"{x['name']} -> {x['id']}" for x in rows}),
            "pairs": rows}


def end_hits(hits):
    """(pmid, name) -> [hit] and (pmid, name, kind) -> [hit]."""
    by2, by3 = collections.defaultdict(list), collections.defaultdict(list)
    for h in hits:
        by2[(str(h["ctx"]), h["name"])].append(h)
        by3[(str(h["ctx"]), h["name"], h["kind"])].append(h)
    return by2, by3


def mentions(out):
    ment = {}
    for part in PARTS:
        for mrow in r4s.read_jsonl(os.path.join(out, part, "work", "mentions.jsonl")):
            ment.setdefault(mrow["stmt_id"], mrow)
    return ment


def resolving_ends(r, mrow, by2):
    """[(role, kind, source)] of the statement ends whose entity a v5 RESOLVED hit names."""
    got = []
    for role, end in (("SUBJECT", "subject"), ("OBJECT", "object")):
        eid = r4s.end_entity(r[end]["id"])
        for h in by2.get((str(mrow.get("pmid")), (mrow.get("names") or {}).get(role)), ()):
            if h["state"] == "RESOLVED" and h["id"] == eid:
                got.append((role, h["kind"], "+".join(h["sources"])))
                break
    return got


def compose(out, raw_store, store_out, hits):
    """store/rsi3: the raw projection; rows store/rsi1 holds are carried as built, the others labelled RSI3_CANDIDATE
    (the raw build's rsi1 block, which labels anything stores r3e/r3f lacked, is replaced by the rsi3 block)."""
    rsi1 = {r["stmt_id"] for r in r4s.read_jsonl(os.path.join(r4s.STORE_RSI1, "statements-b.jsonl"))}
    by2, _ = end_hits(hits)
    ment = mentions(out)
    rows = []
    for r in r4s.read_jsonl(os.path.join(raw_store, "statements-b.jsonl")):
        if r["stmt_id"] not in rsi1:
            ends = resolving_ends(r, ment.get(r["stmt_id"]) or {}, by2)
            v4 = [x for x in (r.get("rsi1") or {}).get("rules", []) if x != "NONE_FOUND"]
            r = {k: v for k, v in r.items() if k != "rsi1"}
            r["rsi3"] = {"label": LABEL, "v5_ends": [{"role": a, "kind": b, "source": c} for a, b, c in ends] or "NONE_FOUND",
                         "v4_rules": v4}
        rows.append(r)
    os.makedirs(store_out, exist_ok=True)
    r4s.write_jsonl(os.path.join(store_out, "statements-b.jsonl"), rows)
    shutil.copyfile(os.path.join(raw_store, "entities.jsonl"), os.path.join(store_out, "entities.jsonl"))
    qc = r4s.read_json(os.path.join(raw_store, "quarantine-counts.json"))
    r4s.write_json(os.path.join(store_out, "quarantine-counts.json"), dict(qc, schema="mechmap/rsi3-quarantine-counts/v1"))
    raw_man = r4s.read_json(os.path.join(raw_store, "manifest.json"))
    tools = {}
    for t in TOOLS:
        with open(os.path.join(HERE, t), "rb") as f:
            tools[t] = hashlib.sha256(f.read()).hexdigest()[:16]
    src = r4s.read_json(os.path.join(RUNS_RSI3, "sources.json"))
    man = {"schema": "mechmap/rsi3-store/v1", "brief": BRIEF + " T3b", "resolution": rs5.VERSION,
           "inert": "never loaded by any engine, run or registration (P3); statements store/rsi1 did not admit carry "
                    "rsi3.label RSI3_CANDIDATE and reach no map before the unchanged gate judges them",
           "admission": "r2-admission-v1.json unchanged; a v5 chebi: SMALL_MOLECULE resolution off its list (and not its "
                        "neutral parent's, nor a direct is_a child of a listed id, from cached OLS4 records) stays "
                        "UNRESOLVED class NO_ROUTE (RESOLVED_NOT_ROUTED in runs/RSI-3/metrics.json)",
           "statements_total": len(rows), "new_candidates": sum(1 for r in rows if "rsi3" in r),
           "rsi1_candidates_carried": sum(1 for r in rows if "rsi1" in r),
           "raw_build": {k: raw_man.get(k) for k in ("resolution", "statements_total", "part_manifests", "part_store_sha256",
                                                     "part_work_sha256", "inputs_sha256", "rule_hits_by_part",
                                                     "lookup_stops_by_part")},
           "sources_sha256": {s["key"]: s.get("sha256") for s in src["sources"] if s.get("role") == "data"},
           "inputs_sha256": {"store/rsi1/statements-b.jsonl": r4s.sha_lf(os.path.join(r4s.STORE_RSI1, "statements-b.jsonl")),
                             "registry/r2-admission-v1.json": r4s.sha_lf(os.path.join(MM, "registry", "r2-admission-v1.json"))},
           "v5_hits_sha256": r4s.sha_lf(os.path.join(out, "v5-hits.jsonl")),
           "tool_versions_sha256_16": tools}
    r4s.write_json(os.path.join(store_out, "manifest.json"), man)


# ---------------------------------------------------------------- metrics
def cnt(it):
    return dict(sorted(collections.Counter(it).items()))


def quarantine_rows(out, by3, pred):
    """Quarantined rows with an end whose (pmid, name, kind) has a v5 hit satisfying pred: rows and by reason."""
    n, why = 0, collections.Counter()
    for part in PARTS:
        for q in r4s.read_jsonl(os.path.join(out, part, "work", "quarantine.jsonl")):
            st = q.get("statement") or {}
            ends = [st.get("subject") or {}, st.get("object") or {}]
            if any(pred(h) for e in ends for h in by3.get((str(q.get("pmid")), e.get("name"), e.get("kind")), ())):
                n += 1
                why[q["reason"]] += 1
    return {"rows": n, "by_reason": dict(sorted(why.items()))}


def metrics(out, store_out, hits, live):
    rows = r4s.read_jsonl(os.path.join(store_out, "statements-b.jsonl"))
    old = r4s.read_jsonl(os.path.join(r4s.STORE_RSI1, "statements-b.jsonl"))
    new = [r for r in rows if "rsi3" in r]
    _, by3 = end_hits(hits)
    ends = [(e["kind"], e["source"]) for r in new if isinstance(r["rsi3"]["v5_ends"], list) for e in r["rsi3"]["v5_ends"]]
    # M1
    m1 = {"unit": "statements store/rsi3 admits that store/rsi1 did not (RSI3_CANDIDATE); an end counts under the kind "
                  "and source of the v5 hit that resolved its entity",
          "new_statements": len(new),
          "new_statements_by_run": cnt(r["extraction"]["run_id"] for r in new),
          "new_statements_by_relation": cnt(r["relation"] for r in new),
          "new_statements_without_a_v5_end": sum(1 for r in new if r["rsi3"]["v5_ends"] == "NONE_FOUND"),
          "resolved_ends_by_kind": cnt(k for k, _ in ends),
          "resolved_ends_by_source": cnt(s for _, s in ends),
          "resolved_ends_by_kind_and_source": cnt(f"{k}:{s}" for k, s in ends),
          "new_statements_by_kind_and_source": cnt(f"{k}:{s}" for r in new if isinstance(r["rsi3"]["v5_ends"], list)
                                                   for k, s in sorted({(e["kind"], e["source"]) for e in r["rsi3"]["v5_ends"]})),
          "v5_outcomes": {"unit": "(context, name, kind) outcomes the v5 step changed, both parts",
                          "by_kind_source_state": cnt(f"{h['kind']}:{'+'.join(h['sources'])}:{h['state']}" + (f":{h['cls']}" if h["cls"] else "")
                                                      for h in hits)},
          "statements_total": {"store_rsi1": len(old), "store_rsi3": len(rows)}}
    # the rulings' quarantine counts
    nr = [h for h in hits if h["state"] == NOT_ROUTED]
    quarantine = {
        NOT_ROUTED: {"rule": "r2-admission-v1.json unchanged (ruling): a v5 chebi: SMALL_MOLECULE resolution off the list, "
                             "not its neutral parent's, not a direct is_a child of a listed id -> UNRESOLVED class NO_ROUTE",
                     "outcomes_by_kind_and_source": cnt(f"{h['kind']}:{'+'.join(h['sources'])}" for h in nr),
                     "outcomes_by_admission_check": cnt(h["admission"] for h in nr),
                     "distinct_ids": len({h["id"] for h in nr}),
                     "distinct_ids_by_admission_check": cnt(a for a, _i in {(h["admission"], h["id"]) for h in nr}),
                     "quarantined_rows": quarantine_rows(out, by3, lambda h: h["state"] == NOT_ROUTED)},
        "ADMITTED_BY_ADMISSION_CHECK": cnt(h["admission"] for h in hits if h.get("admission") and h["state"] == "RESOLVED"),
        "AMBIGUOUS_SMALL_MOLECULE": {"outcomes": sum(1 for h in hits if h["kind"] == "SMALL_MOLECULE" and h["state"] == "AMBIGUOUS"),
                                     "quarantined_rows": quarantine_rows(out, by3, lambda h: h["kind"] == "SMALL_MOLECULE" and h["state"] == "AMBIGUOUS")},
        rs5.DRUG_CHEBI: {"outcomes": sum(1 for h in hits if h["cls"] == rs5.DRUG_CHEBI),
                         "quarantined_rows": quarantine_rows(out, by3, lambda h: h["cls"] == rs5.DRUG_CHEBI)},
        "AMBIGUOUS_ALL_KINDS": {"outcomes_by_kind_and_source": cnt(f"{h['kind']}:{'+'.join(h['sources'])}" for h in hits if h["state"] == "AMBIGUOUS"),
                                "quarantined_rows": quarantine_rows(out, by3, lambda h: h["state"] == "AMBIGUOUS")}}
    sa = [h for h in hits if h["cls"] == rs5.SHORT_ALIAS]
    quarantine[rs5.SHORT_ALIAS] = {
        "rule": "R-SHORT-ALIAS (T3b): a hit keyed %d characters or fewer whose hgnc ids include one named only through HGNC "
                "alias_symbol / prev_symbol -> UNRESOLVED class SHORT_ALIAS, whatever the other ids" % rs5.SHORT_ALIAS_MAX,
        "outcomes": len(sa), "outcomes_by_kind_and_source": cnt(f"{h['kind']}:{'+'.join(h['sources'])}" for h in sa),
        "outcomes_by_state_without_rule": cnt(h["without_rule"]["state"] for h in sa),
        "distinct_keys": len({h["key"] for h in sa}), "distinct_names": len({h["name"] for h in sa}),
        "quarantined_rows": quarantine_rows(out, by3, lambda h: h["cls"] == rs5.SHORT_ALIAS)}
    # against S3's build (27968c8): the RSI3 candidates removed and the names behind them
    blob = subprocess.run(["git", "show", BASELINE_T3], cwd=MM, capture_output=True, check=True).stdout
    if hashlib.sha256(blob).hexdigest() != BASELINE_T3_SHA256:
        raise SystemExit("baseline is not store/rsi3 at 27968c8: git show " + BASELINE_T3)
    b_new = {r["stmt_id"]: r for r in (json.loads(x) for x in blob.decode("utf-8").splitlines() if x.strip()) if "rsi3" in r}
    n_ids = {r["stmt_id"] for r in new}
    removed = sorted(set(b_new) - n_ids)
    # a removed row is quarantined now, so this build's mentions.jsonl lacks it: join on its paper and end id instead
    names = collections.defaultdict(set)
    for i in removed:
        pmid = str((b_new[i].get("evidence") or {}).get("pmid"))
        for end in ("subject", "object"):
            eid = r4s.end_entity(b_new[i][end]["id"])
            for h in sa:
                if str(h["ctx"]) == pmid and h["without_rule"]["id"] == eid:
                    names[(h["name"], eid)].add(i)
    vs_t3 = {"baseline": "store/rsi3/statements-b.jsonl at 27968c8 (sha256 %s)" % BASELINE_T3_SHA256,
             "candidates_before": len(b_new), "candidates_now": len(n_ids), "statements_removed": len(removed),
             "statements_added": len(n_ids - set(b_new)),
             "removed_with_a_short_alias_end": len(set().union(*names.values())) if names else 0,
             "names_removed": [{"name": n, "id_without_rule": e, "rows": len(s)} for (n, e), s in
                               sorted(names.items(), key=lambda x: (-len(x[1]), x[0]))],
             "removed_stmt_ids": removed}
    # M2: RSI-1's method and sources (rsi1_store.m2), unchanged
    share, r1 = r4s.m2()
    base = r4s.read_jsonl(os.path.join(MM, "store", "r3e", "statements-b.jsonl"))
    rsi1_m2 = r4s.read_json(r4s.METRICS_DOC)["M2"]
    m2 = {"rule": rsi1_m2["rule"], "method": "tools/rsi1_store.py m2(), unchanged", "r1_triples": len(r1),
          "newly_admitted_rsi3": share(new), "baseline_store_r3e_admitted": share(base),
          "reference_rsi1_newly_admitted": rsi1_m2["newly_admitted"]}
    # M3: against store/rsi1, every statement it admits (the 67 RSI1 candidates included)
    newk = {r["stmt_id"]: r for r in rows}
    missing, changed, same, rows_identical = [], [], 0, 0
    for r in old:
        a = newk.get(r["stmt_id"])
        if a is None:
            missing.append(r["stmt_id"])
        elif r4s.key_of(a) != r4s.key_of(r):
            changed.append({"stmt_id": r["stmt_id"], "fields": sorted(f for f in r4s.KEY_FIELDS if r4s.key_of(a)[f] != r4s.key_of(r)[f])})
        else:
            same += 1
            rows_identical += a == r
    cand = [r["stmt_id"] for r in old if "rsi1" in r]
    m3 = {"against": "store/rsi1/statements-b.jsonl", "key_fields": list(r4s.KEY_FIELDS), "before_admitted": len(old),
          "same": same, "missing": missing, "changed": changed, "regressions": len(missing) + len(changed),
          "rows_identical": rows_identical,
          "rsi1_candidates": {"total": len(cand), "kept_same_key": sum(1 for i in cand if i in newk and r4s.key_of(newk[i]) == r4s.key_of(next(r for r in old if r["stmt_id"] == i)))},
          "vs_stores_r3e_r3f": {k: v for k, v in r4s.m3(out).items() if k in ("regressions", "projection_rows_identical", "projection_rows_before")}}
    # M4
    src = r4s.read_json(os.path.join(RUNS_RSI3, "sources.json"))
    t2 = [s for s in src["sources"] if s["key"] == "hgnc_licence"]
    m4 = {"model_calls": 0, "spend_usd": 0,
          "live_requests_this_build": dict(live, note="the build is offline (rsi3_guard with no host); rsi1_net.counts() is "
                                                       "RSI-1's cumulative file (work/rsi1/net-counts-rsi1.json), so its delta "
                                                       "over this build is reported, not its total"),
          "downloaded": {"source": "runs/RSI-3/sources.json", "requests_total": src["requests"], "bytes_total": src["bytes_downloaded"],
                         "t0_requests": src["requests"] - len(t2), "t0_bytes": src["bytes_downloaded"] - sum(s["bytes"] or 0 for s in t2),
                         "t2_hgnc_licence_bytes": sum(s["bytes"] or 0 for s in t2)},
          "points": None, "points_source": "the loop ledger; per-session estimates in the brief's §10 LOG "
                                           "(COMMON RULES rule 8: hand-typed numbers only in the LOG)"}
    return {"schema": "mechmap/rsi3-metrics/v1", "brief": BRIEF + " T3b", "resolution": rs5.VERSION,
            "dev_metrics": "registry/rsi-v1.json dev_metrics", "M1": m1, "quarantine": quarantine, "M2": m2, "M3": m3, "M4": m4,
            "vs_27968c8": vs_t3, "M5": "runs/RSI-3/new-pairs.json (T3b precision list)"}


# ---------------------------------------------------------------- --check
def check():
    tmp = tempfile.mkdtemp(prefix="mm-rsi3-check-")
    try:
        out, s, r = os.path.join(tmp, "build"), os.path.join(tmp, "store"), os.path.join(tmp, "runs")
        build(out, s, r, names_root=os.path.join(tmp, "names"), cap_dir=os.path.join(tmp, "caps"))
        bad = []
        pairs = [(os.path.join(s, n), os.path.join(STORE_RSI3, n)) for n in STORE_FILES]
        pairs += [(os.path.join(r, n), os.path.join(RUNS_RSI3, n)) for n in ("metrics.json", "new-pairs.json")]
        pairs.append((os.path.join(out, "v5-hits.jsonl"), os.path.join(BUILD, "v5-hits.jsonl")))
        pairs += [(os.path.join(out, p, "work", n), os.path.join(BUILD, p, "work", n)) for p in PARTS for n in WORK_FILES]
        for a, b in pairs:
            if not os.path.exists(b) or r4s.sha_lf(a) != r4s.sha_lf(b):
                bad.append(r4s.rel(b))
        print("rsi3_store --check:", "identical" if not bad else "DIFFERENT " + ",".join(bad))
        return 0 if not bad else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    a = sys.argv[1:]
    if a[:1] == ["--check"]:
        sys.exit(check())
    if a[:1] == ["build"]:
        m = build()
        print("M1", json.dumps({k: m["M1"][k] for k in ("new_statements", "new_statements_by_run", "resolved_ends_by_kind_and_source",
                                                         "new_statements_without_a_v5_end", "statements_total")}))
        print("M1 v5 outcomes", json.dumps(m["M1"]["v5_outcomes"]["by_kind_source_state"]))
        print("quarantine", json.dumps(m["quarantine"]))
        print("M2 new", json.dumps(m["M2"]["newly_admitted_rsi3"]), "baseline", json.dumps(m["M2"]["baseline_store_r3e_admitted"]))
        print("M3 regressions", m["M3"]["regressions"], "rows identical", m["M3"]["rows_identical"], "of", m["M3"]["before_admitted"],
              "rsi1 candidates", json.dumps(m["M3"]["rsi1_candidates"]), "vs r3e/r3f", json.dumps(m["M3"]["vs_stores_r3e_r3f"]))
        print("M4", json.dumps(m["M4"]))
        print("vs 27968c8", json.dumps({k: v for k, v in m["vs_27968c8"].items() if k != "removed_stmt_ids"}))
        np = r4s.read_json(os.path.join(RUNS_RSI3, "new-pairs.json"))
        print("M5 pairs", np["pairs_total"], json.dumps(np["pairs_by_verdict"]), json.dumps(np["statements_by_verdict"]))
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
