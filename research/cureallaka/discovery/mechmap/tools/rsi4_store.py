"""The RSI-4 candidate store and its metrics (HANDOFF-2026-10-13d §7 T3, as the orchestrator split it: T3a = store/rsi4
and runs/RSI-4/metrics.json M1-M4; T3b = M6 and the P6 precision list). No model call, no network: importing
tools/rsi4_resolve.py installs tools/rsi3_guard.py with no host and tools/rsi4_guard.py with no URL.

store/rsi4/ is INERT (P3): no engine, run or registration loads it. A statement store/rsi3 did not admit carries
rsi4.label RSI4_CANDIDATE; store/rsi3's rows, its 42 RSI3_CANDIDATE and 67 RSI1_CANDIDATE rows included, are carried as
built. The build is tools/rsi3_store.py build, unchanged, with resolution v6 in Resolver5S's place
(tools/rsi4_resolve.py build_rsi3) into work/rsi4/build/ (its RSI-3-shaped store and runs files stay in
work/rsi4/build-rsi3-shape/, untracked); this tool then composes store/rsi4 against store/rsi3 and writes the metrics.
- M1: the new statements by kind and cause (the kind and source of the v6 hits resolving their ends; BRIDGE_END when one
  of them came through the bridge), the bridged rows by the RSI-1 diagnosis cause of their bridged mentions
  (tools/rsi1_diagnose.py cause_of over work/rsi1/diag, P4), and the v6 outcomes by bridge class, with SHORT_SYNONYM
  counted both ways (the outcomes v6 relabels, and every short-key outcome; orchestrator ruling for T3a: the others stay
  DRUG_VIA_CHEBI_ONLY, since none reaches a ChEMBL parent), and STEREO_SHADOW (R-STEREO-SHADOW, T3c ruling 1) counted.
- vs_cd65451 (T3c ruling 4): against the T3b build (git show cd65451, blobs pinned by sha256), the statements removed
  and added and the outcomes that changed, by kind and class.
- M2: RSI-1's method (tools/rsi1_store.py m2(), unchanged). M3: against store/rsi3, every statement it admits.
- M4: model calls, spend, requests and bytes; points come from the loop ledger.
- M5 and M6 (T3b, tools/rsi4_pairs.py): runs/RSI-4/new-pairs.json, the P6 precision list with flags F1-F3 and the
  hand-written verdicts of runs/RSI-4/new-pairs-verdicts.json; M6 connectivity (P7) for RSI-1, RSI-3 and RSI-4.

    py -B discovery/mechmap/tools/rsi4_store.py build      # work/rsi4/build, store/rsi4, runs/RSI-4/{metrics,new-pairs}.json
    py -B discovery/mechmap/tools/rsi4_store.py --check    # rebuild offline into a temp dir, compare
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
import rsi4_resolve as rv6  # noqa: E402  (installs rsi3_guard with no host, rsi4_guard with no URL)
import rsi4_pairs as rp  # noqa: E402

rs3s, r4s, rs5, rbr = rv6.rs3s, rv6.r4s, rv6.rs5, rv6.rbr
MM = r4s.MM
WORK_RSI4 = os.path.join(MM, "work", "rsi4")
BUILD = os.path.join(WORK_RSI4, "build")
STORE_RSI4 = os.path.join(MM, "store", "rsi4")
RUNS_RSI4 = os.path.join(MM, "runs", "RSI-4")
LABEL = "RSI4_CANDIDATE"
BRIEF = "discovery/mechmap/HANDOFF-2026-10-13d.md"
TOOLS = ["rsi4_store.py", "rsi4_pairs.py", "rsi4_resolve.py", "rsi4_bridge.py", "rsi4_guard.py", "rsi1_diagnose.py"] + rs3s.TOOLS
STORE_FILES = rs3s.STORE_FILES
WORK_FILES = rs3s.WORK_FILES
PARTS = rs3s.PARTS
cnt = rs3s.cnt


def paths(base):
    return (os.path.join(base, "build"), os.path.join(base, "build-rsi3-shape", "store"),
            os.path.join(base, "build-rsi3-shape", "runs"), os.path.join(base, "names"), os.path.join(base, "caps"))


# ---------------------------------------------------------------- build
def build(base=WORK_RSI4, store_out=STORE_RSI4, runs_out=RUNS_RSI4):
    bridge = rv6.Bridge.load()
    out, mid_store, mid_runs, names_root, cap_dir = paths(base)
    for d in (mid_store, mid_runs, store_out, runs_out):
        os.makedirs(d, exist_ok=True)
    mid = rv6.build_rsi3(bridge, out, mid_store, mid_runs, names_root, cap_dir)
    hits = r4s.read_jsonl(os.path.join(out, "v5-hits.jsonl"))
    compose(out, mid_store, store_out)
    m = metrics(out, store_out, hits, bridge, mid)
    r4s.write_json(os.path.join(runs_out, "metrics.json"), m)
    ix, _ = diag_causes()
    r4s.write_json(os.path.join(runs_out, "new-pairs.json"), rp.new_pairs(out, store_out, hits, lambda h: dcause(ix, h)))
    return m


def compose(out, mid_store, store_out):
    """store/rsi4: the v6 build's store; rows store/rsi3 holds carried as built, the others labelled RSI4_CANDIDATE (the
    RSI-3 build's rsi3 block, which labels anything store/rsi1 lacked, is replaced by the rsi4 block)."""
    rsi3 = {r["stmt_id"] for r in r4s.read_jsonl(os.path.join(rs3s.STORE_RSI3, "statements-b.jsonl"))}
    rows = []
    for r in r4s.read_jsonl(os.path.join(mid_store, "statements-b.jsonl")):
        if r["stmt_id"] not in rsi3:
            b = r.get("rsi3") or {}
            r = {k: v for k, v in r.items() if k not in ("rsi3", "rsi1")}
            r["rsi4"] = {"label": LABEL, "v6_ends": b.get("v5_ends", "NONE_FOUND"), "v4_rules": b.get("v4_rules", [])}
        rows.append(r)
    r4s.write_jsonl(os.path.join(store_out, "statements-b.jsonl"), rows)
    shutil.copyfile(os.path.join(mid_store, "entities.jsonl"), os.path.join(store_out, "entities.jsonl"))
    qc = r4s.read_json(os.path.join(mid_store, "quarantine-counts.json"))
    r4s.write_json(os.path.join(store_out, "quarantine-counts.json"), dict(qc, schema="mechmap/rsi4-quarantine-counts/v1"))
    mm = r4s.read_json(os.path.join(mid_store, "manifest.json"))
    tools = {}
    for t in TOOLS:
        with open(os.path.join(HERE, t), "rb") as f:
            tools[t] = hashlib.sha256(f.read()).hexdigest()[:16]
    br = r4s.read_json(rbr.OUT)
    man = {"schema": "mechmap/rsi4-store/v1", "brief": BRIEF + " T3a", "resolution": rv6.VERSION,
           "inert": "never loaded by any engine, run or registration (P3); statements store/rsi3 did not admit carry "
                    "rsi4.label RSI4_CANDIDATE and reach no map before the unchanged gate judges them",
           "build": "tools/rsi3_store.py build, unchanged, with resolution v6 in Resolver5S's place "
                    "(tools/rsi4_resolve.py build_rsi3); store/rsi3's rows carried as built",
           "admission": mm["admission"],
           "statements_total": len(rows), "new_candidates": sum(1 for r in rows if "rsi4" in r),
           "rsi3_candidates_carried": sum(1 for r in rows if "rsi3" in r),
           "rsi1_candidates_carried": sum(1 for r in rows if "rsi1" in r),
           "raw_build": mm["raw_build"], "sources_sha256": mm["sources_sha256"],
           "bridge_work_files_sha256": {n: d["sha256"] for n, d in sorted(br["work_files"].items())},
           "inputs_sha256": dict(mm["inputs_sha256"], **{
               "store/rsi3/statements-b.jsonl": r4s.sha_lf(os.path.join(rs3s.STORE_RSI3, "statements-b.jsonl")),
               "runs/RSI-4/bridge.json": r4s.sha_lf(rbr.OUT)}),
           "v6_hits_sha256": r4s.sha_lf(os.path.join(out, "v5-hits.jsonl")),
           "tool_versions_sha256_16": tools}
    r4s.write_json(os.path.join(store_out, "manifest.json"), man)


# ---------------------------------------------------------------- metrics
def resolving_hits(r, mrow, by2):
    """[(role, hit)] of the statement ends whose entity a RESOLVED hit names (rsi3_store.resolving_ends, with the hit)."""
    got = []
    for role, end in (("SUBJECT", "subject"), ("OBJECT", "object")):
        eid = r4s.end_entity(r[end]["id"])
        for h in by2.get((str(mrow.get("pmid")), (mrow.get("names") or {}).get(role)), ()):
            if h["state"] == "RESOLVED" and h["id"] == eid:
                got.append((role, h))
                break
    return got


def bridged(h):
    return "unichem" in h["sources"]


def diag_causes():
    """(pmid, name, kind) -> {RSI-1 diagnosis cause} over work/rsi1/diag (tools/rsi1_diagnose.py cause_of), and inputs."""
    import rsi1_diagnose as rd
    ix, inputs = collections.defaultdict(set), {}
    for run in sorted(rd.RUN_FILES):
        p = os.path.join(rd.DIAG, run + "-mentions.jsonl")
        inputs[r4s.rel(p)] = r4s.sha_lf(p)
        for m in r4s.read_jsonl(p):
            ix[(str(m["pmid"]), m["name"], m["kind"])].add(rd.cause_of(m))
    return ix, inputs


def dcause(ix, h):
    c = ix.get((str(h["ctx"]), h["name"], h["kind"]))
    return "+".join(sorted(c)) if c else "NOT_IN_RSI1_DIAGNOSIS"


def m3_against(rows, old, against):
    newk = {r["stmt_id"]: r for r in rows}
    missing, changed, same, ident = [], [], 0, 0
    for r in old:
        a = newk.get(r["stmt_id"])
        if a is None:
            missing.append(r["stmt_id"])
        elif r4s.key_of(a) != r4s.key_of(r):
            changed.append({"stmt_id": r["stmt_id"], "fields": sorted(f for f in r4s.KEY_FIELDS if r4s.key_of(a)[f] != r4s.key_of(r)[f])})
        else:
            same += 1
            ident += a == r
    kept = {b: {"total": sum(1 for r in old if b in r),
                "kept_same_key": sum(1 for r in old if b in r and r["stmt_id"] in newk and r4s.key_of(newk[r["stmt_id"]]) == r4s.key_of(r))}
            for b in ("rsi3", "rsi1")}
    return {"against": against, "key_fields": list(r4s.KEY_FIELDS), "before_admitted": len(old), "same": same,
            "missing": missing, "changed": changed, "regressions": len(missing) + len(changed), "rows_identical": ident,
            "candidates_kept": {"RSI3_CANDIDATE": kept["rsi3"], "RSI1_CANDIDATE": kept["rsi1"]}}


def metrics(out, store_out, hits, bridge, mid):
    rows = r4s.read_jsonl(os.path.join(store_out, "statements-b.jsonl"))
    old = r4s.read_jsonl(os.path.join(rs3s.STORE_RSI3, "statements-b.jsonl"))
    new = [r for r in rows if "rsi4" in r]
    by2, by3 = rs3s.end_hits(hits)
    ment = rs3s.mentions(out)
    ends_of = {r["stmt_id"]: resolving_hits(r, ment.get(r["stmt_id"]) or {}, by2) for r in new}

    def cause(r):
        e = ends_of[r["stmt_id"]]
        return "NO_V6_END" if not e else "BRIDGE_END" if any(bridged(h) for _, h in e) else "NO_BRIDGE_END"
    ends = [(h["kind"], "+".join(h["sources"])) for r in new for _, h in ends_of[r["stmt_id"]]]
    ix, diag_inputs = diag_causes()

    def dcause_(h):
        return dcause(ix, h)
    br_rows = [r for r in new if cause(r) == "BRIDGE_END"]
    br_res = [h for h in hits if bridged(h) and h["state"] == "RESOLVED"]
    # the v6 outcomes, by bridge class (rsi4_bridge.classify over the v5 hit; a hit v6 changed keeps its ChEBI ids in "chebi")
    dv = [h for h in hits if "bridge" in h or h["cls"] == rs5.DRUG_CHEBI]
    cls_of = [(h, bridge.classify(dict(h, cands=h["chebi"]) if "bridge" in h else h)) for h in dv]
    m1 = {"unit": "statements store/rsi4 admits that store/rsi3 did not (RSI4_CANDIDATE); an end counts under the kind "
                  "and source of the v6 hit that resolved its entity; cause BRIDGE_END when one of those hits came "
                  "through the bridge (sources chebi+unichem, via RSI4_UNICHEM)",
          "new_statements": len(new),
          "new_statements_by_cause": cnt(cause(r) for r in new),
          "new_statements_by_run": cnt(r["extraction"]["run_id"] for r in new),
          "new_statements_by_relation": cnt(r["relation"] for r in new),
          "resolved_ends_by_kind_and_source": cnt(f"{k}:{s}" for k, s in ends),
          "new_statements_by_kind_and_source": cnt(f"{k}:{s}" for r in new for k, s in
                                                   sorted({(h["kind"], "+".join(h["sources"])) for _, h in ends_of[r["stmt_id"]]})),
          "bridged_ends_by_kind_and_role": cnt(f"{h['kind']}:{role}" for r in new for role, h in ends_of[r["stmt_id"]] if bridged(h)),
          "bridged_rows_by_diagnosis_cause": {
              "unit": "new statements with a bridged end, by the RSI-1 diagnosis cause of the bridged mention(s) "
                      "(tools/rsi1_diagnose.py cause_of over work/rsi1/diag, joined on pmid, name as written and kind; "
                      "several causes joined with +)",
              "inputs_sha256": diag_inputs, "rows": len(br_rows),
              "by_cause": cnt("+".join(sorted({dcause_(h) for _, h in ends_of[r["stmt_id"]] if bridged(h)})) for r in br_rows)},
          "bridged_outcomes_by_diagnosis_cause": {
              "unit": "(context, name, kind) outcomes v6 RESOLVED via RSI4_UNICHEM, both parts",
              "outcomes": len(br_res), "distinct_ids": len({h["id"] for h in br_res}),
              "by_cause": cnt(dcause_(h) for h in br_res)},
          "v6_outcomes": {"unit": "(context, name, kind) outcomes v5 left UNRESOLVED class DRUG_VIA_CHEBI_ONLY, both parts, "
                                  "by rsi4_bridge.classify (Brief correction C3's classes) and v6's outcome",
                          "outcomes": len(dv),
                          "by_bridge_class": cnt(c for _, (c, _w, _p) in cls_of),
                          "by_bridge_class_and_v6_outcome": cnt(f"{c}:{h['state']}:{h['cls'] or '-'}" for h, (c, _w, _p) in cls_of),
                          "by_kind_source_state_all_steps": cnt(f"{h['kind']}:{'+'.join(h['sources'])}:{h['state']}" + (f":{h['cls']}" if h["cls"] else "")
                                                                for h in hits)},
          "statements_total": {"store_rsi3": len(old), "store_rsi4": len(rows)}}
    ss = [h for h in hits if h["cls"] == rv6.SHORT_SYNONYM]
    sk = [(h, w) for h, (c, w, _p) in cls_of if c == rv6.SHORT_SYNONYM]
    m1["short_synonym"] = {
        "rule": "P5: a ChEBI hit whose normalised key is 3 characters or fewer does not resolve through the bridge",
        "relabelled_by_v6": {"unit": "short-key outcomes the bridge would have decided (UNIQUE_PARENT or SEVERAL_PARENTS "
                                     "without the rule): UNRESOLVED class SHORT_SYNONYM",
                             "outcomes": len(ss), "distinct_keys": len({h["key"] for h in ss}),
                             "by_state_without_rule": cnt(h["without_rule"]["state"] for h in ss),
                             "quarantined_rows": rs3s.quarantine_rows(out, by3, lambda h: h["cls"] == rv6.SHORT_SYNONYM)},
        "all_short_key_outcomes": {"unit": "every DRUG_VIA_CHEBI_ONLY outcome with a short key (bridge.json's SHORT_SYNONYM)",
                                   "outcomes": len(sk), "distinct_keys": len({h["key"] for h, _w in sk}),
                                   "by_class_without_rule": cnt(w for _h, w in sk)},
        "ruling": "orchestrator, T3a: the short-key outcomes the bridge would not decide stay class DRUG_VIA_CHEBI_ONLY; "
                  "none reaches a ChEMBL parent, so the label does not change admission"}
    sh = [h for h in hits if h["cls"] == rv6.STEREO_SHADOW]
    m1["stereo_shadow"] = {
        "rule": "R-STEREO-SHADOW (orchestrator, T3c ruling 1; after P5): a key the bridge would decide does not resolve "
                "through it when another ChEBI id has a names.tsv name whose key equals it once one leading stereo or "
                "isomer descriptor is removed; AMBIGUOUS class STEREO_SHADOW over the ChEBI ids. A descriptor is removed "
                "only to block a match, never to make one",
        "descriptors": rv6.STEREO_LEAD_TEXT, "index": "runs/RSI-3/sources.json chebi_names (names.tsv) only; "
                                                      "compounds.tsv is not indexed (T3c ruling 2)",
        "shadow_index": {"keys": len(bridge.shadow), "chebi_ids": len(set().union(set(), *bridge.shadow.values()))},
        "outcomes": len(sh), "distinct_keys": len({h["key"] for h in sh}),
        "by_kind_and_state_without_rule": cnt(f"{h['kind']}:{h['without_rule']['state']}" for h in sh),
        "shadowing_chebi_ids": len({c for h in sh for c in h["shadow"]}),
        "quarantined_rows": rs3s.quarantine_rows(out, by3, lambda h: h["cls"] == rv6.STEREO_SHADOW)}
    quarantine = {
        rs5.DRUG_CHEBI: {"outcomes": sum(1 for h in hits if h["cls"] == rs5.DRUG_CHEBI),
                         "outcomes_by_bridge_class": cnt(c for h, (c, _w, _p) in cls_of if h["cls"] == rs5.DRUG_CHEBI),
                         "quarantined_rows": rs3s.quarantine_rows(out, by3, lambda h: h["cls"] == rs5.DRUG_CHEBI)},
        rv6.SHORT_SYNONYM: {"outcomes": len(ss), "quarantined_rows": m1["short_synonym"]["relabelled_by_v6"]["quarantined_rows"]},
        rv6.STEREO_SHADOW: {"outcomes": len(sh), "quarantined_rows": m1["stereo_shadow"]["quarantined_rows"]},
        "AMBIGUOUS_VIA_BRIDGE": {"unit": "SEVERAL_PARENTS (STEREO_SHADOW is counted on its own)",
                                 "outcomes": sum(1 for h in hits if bridged(h) and h["state"] == "AMBIGUOUS" and h["cls"] is None),
                                 "quarantined_rows": rs3s.quarantine_rows(out, by3, lambda h: bridged(h) and h["state"] == "AMBIGUOUS"
                                                                          and h["cls"] is None)},
        "rsi3_sections_over_v6_hits": mid["quarantine"]}
    # M2: RSI-1's method and sources (rsi1_store.m2), unchanged
    share, r1 = r4s.m2()
    rsi3_m2 = r4s.read_json(os.path.join(rs3s.RUNS_RSI3, "metrics.json"))["M2"]
    m2 = {"rule": rsi3_m2["rule"], "method": "tools/rsi1_store.py m2(), unchanged", "r1_triples": len(r1),
          "newly_admitted_rsi4": share(new), "newly_admitted_rsi4_with_a_bridged_end": share(br_rows),
          "reference_rsi3_newly_admitted": rsi3_m2["newly_admitted_rsi3"],
          "reference_baseline_store_r3e_admitted": rsi3_m2["baseline_store_r3e_admitted"]}
    # M3: against store/rsi3, every statement it admits (its 42 RSI3 and 67 RSI1 candidates included)
    m3 = m3_against(rows, old, "store/rsi3/statements-b.jsonl")
    m3["vs_store_rsi1"] = {k: v for k, v in m3_against(rows, r4s.read_jsonl(os.path.join(r4s.STORE_RSI1, "statements-b.jsonl")),
                                                        "store/rsi1/statements-b.jsonl").items()
                           if k in ("before_admitted", "regressions", "rows_identical")}
    m3["vs_stores_r3e_r3f"] = mid["M3"]["vs_stores_r3e_r3f"]
    # M4
    src, br = r4s.read_json(os.path.join(RUNS_RSI4, "sources.json")), r4s.read_json(rbr.OUT)
    dl = {"sources_json": {"source": "runs/RSI-4/sources.json (UniChem, terms page, ChEBI compounds.tsv)", "requests": src["requests"], "bytes": src["bytes_downloaded"]},
          "chembl_molecules": {"source": "runs/RSI-4/bridge.json", "requests": br["chembl"]["requests"], "bytes": br["chembl"]["bytes"]}}
    m4 = {"model_calls": 0, "spend_usd": 0, "live_requests_this_build": mid["M4"]["live_requests_this_build"],
          "downloaded": dict(dl, requests_total=sum(d["requests"] for d in dl.values()), bytes_total=sum(d["bytes"] for d in dl.values())),
          "points": None, "points_source": "the loop ledger; per-session estimates in the brief's §10 LOG "
                                           "(COMMON RULES rule 8: hand-typed numbers only in the LOG)"}
    return {"schema": "mechmap/rsi4-metrics/v1", "brief": BRIEF + " T3", "resolution": rv6.VERSION,
            "dev_metrics": "registry/rsi-v1.json dev_metrics", "M1": m1, "quarantine": quarantine, "M2": m2, "M3": m3, "M4": m4,
            "M5": "runs/RSI-4/new-pairs.json (P6 precision list with flags F1-F3 and verdicts; tools/rsi4_pairs.py)",
            "M6": rp.m6(store_out), "vs_cd65451": vs_baseline(rows, hits, m1, ends_of)}


BASELINE = {"commit": "cd65451",  # the T3b build (store/rsi4 and metrics.json as committed there)
            "store/rsi4/statements-b.jsonl": "d9fe6ae70b589bdebcb6523be4c4935a115492ec9a55af0e54122de951140042",
            "runs/RSI-4/metrics.json": "1fa6e1f9d98280270be198410987a4924b3d88675e97caa6cf935fc917fea19f"}


def baseline(path):
    blob = subprocess.run(["git", "show", "%s:./%s" % (BASELINE["commit"], path)], cwd=MM, capture_output=True, check=True).stdout
    if hashlib.sha256(blob).hexdigest() != BASELINE[path]:
        raise SystemExit("baseline is not %s at %s" % (path, BASELINE["commit"]))
    return blob.decode("utf-8")


def vs_baseline(rows, hits, m1, ends_of):
    """vs_cd65451 (T3c ruling 4): statements removed, added and changed against the T3b store, and the outcomes that
    changed, by kind and class. A removed row is quarantined now, so it is explained by joining its paper and end ids
    to the v6 hits whose without_rule id it was."""
    old = {r["stmt_id"]: r for r in (json.loads(x) for x in baseline("store/rsi4/statements-b.jsonl").splitlines() if x.strip())}
    now = {r["stmt_id"]: r for r in rows}
    removed, added = sorted(set(old) - set(now)), sorted(set(now) - set(old))
    changed = sorted(i for i in set(old) & set(now) if r4s.key_of(old[i]) != r4s.key_of(now[i]))
    why = collections.defaultdict(set)
    for h in hits:
        if h.get("without_rule") and h["without_rule"].get("id"):
            why[(str(h["ctx"]), h["without_rule"]["id"])].add(f"{h['kind']}:{h['state']}:{h['cls']}")

    def explain(r):
        pmid = str((r.get("evidence") or {}).get("pmid"))
        got = {c for e in ("subject", "object") for c in why.get((pmid, r4s.end_entity(r[e]["id"])), ())}
        return "+".join(sorted(got)) or "UNEXPLAINED"
    om = json.loads(baseline("runs/RSI-4/metrics.json"))["M1"]["v6_outcomes"]

    def diff(a, b):
        return {k: {"before": a.get(k, 0), "after": b.get(k, 0)} for k in sorted(set(a) | set(b)) if a.get(k, 0) != b.get(k, 0)}
    return {"baseline": "git show %s:discovery/mechmap/{store/rsi4/statements-b.jsonl, runs/RSI-4/metrics.json} "
                        "(sha256 pinned in tools/rsi4_store.py BASELINE)" % BASELINE["commit"],
            "statements": {"before": len(old), "after": len(now), "removed": len(removed), "added": len(added),
                           "changed": len(changed),
                           "removed_by_label": cnt(next((k for k in ("rsi4", "rsi3", "rsi1") if k in old[i]), "-") for i in removed),
                           "removed_by_kind_state_class_of_the_changed_end": cnt(explain(old[i]) for i in removed),
                           "added_by_kind_and_source": cnt(f"{h['kind']}:{'+'.join(h['sources'])}" for i in added
                                                           for _, h in ends_of.get(i, ())),
                           "removed_stmt_ids": removed, "added_stmt_ids": added},
            "outcomes": {"unit": "(context, name, kind) outcomes; before = cd65451's metrics.json M1.v6_outcomes",
                         "by_kind_source_state_class": diff(om["by_kind_source_state_all_steps"], m1["v6_outcomes"]["by_kind_source_state_all_steps"]),
                         "by_bridge_class_and_v6_outcome": diff(om["by_bridge_class_and_v6_outcome"], m1["v6_outcomes"]["by_bridge_class_and_v6_outcome"]),
                         "changed_by_the_rule": cnt(f"{h['kind']}:{h['without_rule']['state']}->{h['state']}:{h['cls']}"
                                                    for h in hits if h["cls"] == rv6.STEREO_SHADOW)}}


# ---------------------------------------------------------------- --check
def check():
    tmp = tempfile.mkdtemp(prefix="mm-rsi4-check-")
    try:
        s, r = os.path.join(tmp, "store"), os.path.join(tmp, "runs")
        build(tmp, s, r)
        out = paths(tmp)[0]
        pairs = [(os.path.join(s, n), os.path.join(STORE_RSI4, n)) for n in STORE_FILES]
        pairs += [(os.path.join(r, n), os.path.join(RUNS_RSI4, n)) for n in ("metrics.json", "new-pairs.json")]
        pairs.append((os.path.join(out, "v5-hits.jsonl"), os.path.join(BUILD, "v5-hits.jsonl")))
        pairs += [(os.path.join(out, p, "work", n), os.path.join(BUILD, p, "work", n)) for p in PARTS for n in WORK_FILES]
        bad = [r4s.rel(b) for a, b in pairs if not os.path.exists(b) or r4s.sha_lf(a) != r4s.sha_lf(b)]
        print("rsi4_store --check:", "identical" if not bad else "DIFFERENT " + ",".join(bad))
        return 0 if not bad else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    a = sys.argv[1:]
    if a[:1] == ["--check"]:
        sys.exit(check())
    if a[:1] == ["build"]:
        m = build()
        m1 = m["M1"]
        print("M1", json.dumps({k: m1[k] for k in ("new_statements", "new_statements_by_cause", "new_statements_by_kind_and_source",
                                                    "statements_total")}))
        print("M1 diagnosis rows", json.dumps(m1["bridged_rows_by_diagnosis_cause"]["by_cause"]),
              "outcomes", json.dumps({k: v for k, v in m1["bridged_outcomes_by_diagnosis_cause"].items() if k != "unit"}))
        print("M1 v6 outcomes", json.dumps(m1["v6_outcomes"]["by_bridge_class_and_v6_outcome"]))
        print("M1 short synonym", json.dumps({k: {x: y for x, y in v.items() if x != "unit"} for k, v in m1["short_synonym"].items()
                                               if isinstance(v, dict)}))
        print("M1 stereo shadow", json.dumps({k: v for k, v in m1["stereo_shadow"].items() if k not in ("rule", "descriptors", "index")}))
        print("quarantine", json.dumps({k: v for k, v in m["quarantine"].items() if k != "rsi3_sections_over_v6_hits"}))
        vs = m["vs_cd65451"]
        print("vs_cd65451 statements", json.dumps({k: v for k, v in vs["statements"].items() if not k.endswith("_ids")}),
              "outcomes", json.dumps({k: v for k, v in vs["outcomes"].items() if k != "unit"}))
        print("M2 new", json.dumps(m["M2"]["newly_admitted_rsi4"]), "bridged", json.dumps(m["M2"]["newly_admitted_rsi4_with_a_bridged_end"]))
        print("M3 regressions", m["M3"]["regressions"], "rows identical", m["M3"]["rows_identical"], "of", m["M3"]["before_admitted"],
              "candidates", json.dumps(m["M3"]["candidates_kept"]), "vs rsi1", json.dumps(m["M3"]["vs_store_rsi1"]),
              "vs r3e/r3f", json.dumps(m["M3"]["vs_stores_r3e_r3f"]))
        print("M4", json.dumps(m["M4"]))
        np = r4s.read_json(os.path.join(RUNS_RSI4, "new-pairs.json"))
        print("M5 pairs", np["pairs_total"], "with rows", np["pairs_with_rows"], "statements", np["statements_behind_pairs"],
              "flags", json.dumps(np["flags_set"]), json.dumps(np["pairs_by_verdict"]), json.dumps(np["statements_by_verdict"]))
        for k in ("RSI-1", "RSI-3", "RSI-4"):
            print("M6", k, json.dumps({x: y for x, y in m["M6"][k].items() if x != "against"}))
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
