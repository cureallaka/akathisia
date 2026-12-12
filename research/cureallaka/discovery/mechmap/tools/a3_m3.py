"""mechmap A3, M3 (discovery/mechmap/HANDOFF-2026-10-20b.md T3; design: discovery/mechmap/A3-DESIGN-s1.md §4.1, §4.2;
brief P5, D-125, D-130): an A3 variant's rsi10 store measured against store/rsi10, by stmt_id and entity id.

    py -B discovery/mechmap/tools/a3_m3.py baseline                                   # prints s1.md §4.1, checks it
    py -B discovery/mechmap/tools/a3_m3.py --variant <a3-1|a3-2> --out <path>         # writes a new M3 file
    py -B discovery/mechmap/tools/a3_m3.py --variant <a3-1|a3-2> --out <path> --check # rebuilt in memory: identical?
    py -B discovery/mechmap/tools/a3_m3.py stages --variant <a3-1|a3-2>               # run1/run2 stage records
    py -B discovery/mechmap/tools/a3_m3.py keys <path> [...]                          # no privacy-gate IDENTITY_KEYS

Reads committed files only by name (store/rsi10, the statements of store/rsi6, rsi8b and rsi9, store/rsi6's
quarantine-counts.json, store/v3's entities, and in a3-2 its statements; pool U) and the variant's outputs under
MM/work/a3/<variant>/ (both runs; a3-2 also a3-1's run 1). a3_pool's P1 hook (a3-2 mode: P4 files and seeds-v1) and its
no-network hook are installed before anything is read, so no closed file can be opened. Writes counts and ids only: no
entity label, no sentence, no key in the privacy gate's IDENTITY_KEYS (checked before writing).

`stages` is D-130 (2)'s stage-record comparison: each stage record of run1 against run2 without its `run` and `seconds`
fields (a3_store.py's own check drops `seconds` only, so it reads false; a3_store.py is not edited).
"""
import ast
import collections
import gzip
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import a3_pool as P  # noqa: E402  (installs nothing on import)
import a3_store as S  # noqa: E402  (installs nothing on import; hashes(), dumps(), write_new())

VERSION = "a3-m3/v1"
SCHEMA = "mechmap/a3-m3/v1"
BRIEF = "discovery/mechmap/HANDOFF-2026-10-20b.md T3"
DESIGN = "discovery/mechmap/A3-DESIGN-s1.md §4.2"
A3_TOOLS = ("a3_pool.py", "a3_store.py", "a3_m3.py")
MARKERS = ("rsi1", "rsi3", "rsi4", "rsi6", "rsi10")
OUTCOMES = ("RESOLVED", "UNRESOLVED", "AMBIGUOUS", "LOOKUP_FAILED")
QC_KINDS = S.QC_KINDS
POOLS = ("U", "v3-not-U", "neither")
STAGE_DROP = ("run", "seconds")
GATE = os.path.join(P.ROOT, "evaluation", "gates", "gate_privacy.py")
STORE = os.path.join(P.MM, "store")
QC_BASE = os.path.join(STORE, "rsi6", "quarantine-counts.json")
CHAIN_STAGES = ("rsi6", "rsi10")
# s1.md §3.2 (CHECKED by A3-D2 and a3_selftest S5): the removed-id set of the store v3 filter
V3_REMOVED_SHA = "65b15da0d7a426d6b39c64b600849071a279d8690ad5c0c88e8c439b40b91a01"
# A3-B2's reading of brief §1 "near the upper bound": half of it or more is flagged for the maintainer
NEAR_SHARE = 0.5

# s1.md §4.1, as A3-D2 recomputed it at 275275b (= brief F3); `baseline` must print exactly these
EXPECTED = {
    "statements": 2172, "distinct_stmt_id": 2172, "entities": 830,
    "by_run_id": {"P3A": 1038, "P3C": 752, "P3E": 300, "P5N": 82},
    "by_first_marker": {"rsi1": 61, "rsi3": 42, "rsi4": 62, "rsi6": 18, "rsi10": 47, "none": 1942},
    "drug_entities": {"total": 169, "U": 42, "v3-not-U": 56, "neither": 71, "u_form_ids": 0},
    "drug_end": {"total": 1517, "U": 635, "v3-not-U": 624, "neither": 258, "two_drug_ends": 0},
    "r3e_outcome": {"DRUG": {"RESOLVED": 3064, "UNRESOLVED": 1001, "AMBIGUOUS": 18},
                    "SMALL_MOLECULE": {"RESOLVED": 484, "UNRESOLVED": 258, "AMBIGUOUS": 37}},
    "r3e_resolved_by_class": {"DRUG": {"CHEMBL": 1604, "V1": 683, "DRUG_UNIVERSE": 519, "RSI4_UNICHEM": 147,
                                       "RSI1_CHEMBL_SPELLING_VARIANT": 57, "V1_NORM": 52, "RSI1_CODE_FORM_VARIANT": 2},
                              "SMALL_MOLECULE": {"V1": 385, "V1_NORM": 95, "TRANSMITTER_ABBREVIATION": 4}},
    "r3f_outcome_field": False, "lookup_failed_keys": 0, "rsi10_quarantine_counts": False, "upper_bound": 882,
}


def cnt(xs):
    return dict(sorted(collections.Counter(xs).items()))


def rel_mm(path):
    return os.path.relpath(path, P.MM).replace(os.sep, "/")


def read_rows(path, key):
    """{key value: (raw line bytes, record)} of a JSONL file, and the number of lines."""
    rows, lines = {}, 0
    with open(path, "rb") as f:
        for raw in f.read().split(b"\n"):
            raw = raw.rstrip(b"\r")
            if not raw.strip():
                continue
            lines += 1
            r = json.loads(raw)
            rows[r[key]] = (raw, r)
    return rows, lines


def line_count(path):
    with open(path, "rb") as f:
        return sum(1 for x in f.read().split(b"\n") if x.strip())


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------- pools and origins (s1.md §4.1 definitions)
class Ref:
    """Pool U's parent and form ids and store v3's entity ids (any kind, unfiltered)."""

    def __init__(self):
        u = read_json(P.U_PATH)["drugs"]
        self.u_parents = {"chembl:" + d["chembl"] for d in u}
        self.u_forms = {"chembl:" + f for d in u for f in d.get("forms") or ()} - self.u_parents
        self.v3 = set(read_rows(P.V3_ENTS, "id")[0])

    def pool(self, i):
        if i in self.u_parents or i in self.u_forms:
            return "U"
        return "v3-not-U" if i in self.v3 else "neither"


def first_marker(r):
    return next((m for m in MARKERS if m in r), "none")


def run_id(r):
    return str((r.get("extraction") or {}).get("run_id"))


def origin(rows, ids):
    ids = sorted(ids)
    return {"n": len(ids), "by_run_id": cnt(run_id(rows[i][1]) for i in ids),
            "by_first_marker": cnt(first_marker(rows[i][1]) for i in ids), "ids": ids}


def drug_ids(ents):
    return {i for i, (_, e) in ents.items() if e.get("kind") == "DRUG"}


def drug_entity_pools(ref, ids):
    out = {p: 0 for p in POOLS}
    for i in ids:
        out[ref.pool(i)] += 1
    out["total"] = len(ids)
    out["u_form_ids"] = len(set(ids) & ref.u_forms)
    return out


def drug_ends(ref, rows, dids):
    """{stmt_id: pool of its DRUG end} for statements with a DRUG end (the subject's if both are), and how many have two."""
    out, two = {}, 0
    for sid, (_, r) in rows.items():
        ends = [x for x in ((r.get("subject") or {}).get("id"), (r.get("object") or {}).get("id")) if x in dids]
        if ends:
            two += len(ends) > 1
            out[sid] = ref.pool(ends[0])
    return out, two


def pool_counts(ends, ids=None):
    sel = [p for s, p in ends.items() if ids is None or s in ids]
    out = {p: sel.count(p) for p in POOLS}
    out["total"] = len(sel)
    return out


def qc_part(path, part):
    """DRUG and SMALL_MOLECULE outcome and lookup-class counts of one part of a quarantine-counts.json."""
    d = (read_json(path).get("parts") or {}).get(part) or {}
    oc = {k: v for k, v in (d.get("mentions_by_kind_and_outcome") or {}).items() if k.split(":")[0] in QC_KINDS}
    lc = {k: v for k, v in (d.get("mentions_by_kind_outcome_lookup_class") or {}).items()
          if k.split(":")[0] in QC_KINDS}
    return oc, lc, "mentions_by_kind_and_outcome" in d


# ---------------------------------------------------------------- baseline (s1.md §4.1)
def baseline_counts(ref):
    rows, lines = read_rows(os.path.join(STORE, "rsi10", "statements-b.jsonl"), "stmt_id")
    ents, _ = read_rows(os.path.join(STORE, "rsi10", "entities.jsonl"), "id")
    dids = drug_ids(ents)
    ends, two = drug_ends(ref, rows, dids)
    oc, lc, _ = qc_part(QC_BASE, "r3e")
    _, _, r3f_field = qc_part(QC_BASE, "r3f")
    de = pool_counts(ends)
    de["two_drug_ends"] = two
    out = {"statements": lines, "distinct_stmt_id": len(rows), "entities": len(ents),
           "by_run_id": cnt(run_id(r) for _, r in rows.values()),
           "by_first_marker": {m: n for m, n in sorted(collections.Counter(first_marker(r) for _, r in rows.values())
                                                       .items(), key=lambda kv: (MARKERS + ("none",)).index(kv[0]))},
           "drug_entities": drug_entity_pools(ref, dids), "drug_end": de,
           "r3e_outcome": {k: {o: oc[f"{k}:{o}"] for o in OUTCOMES if f"{k}:{o}" in oc} for k in QC_KINDS},
           "r3e_resolved_by_class": {k: dict(sorted(((x.split(":")[2], v) for x, v in lc.items()
                                                     if x.startswith(k + ":RESOLVED:")), key=lambda kv: -kv[1]))
                                     for k in QC_KINDS},
           "r3f_outcome_field": r3f_field, "lookup_failed_keys": sum("LOOKUP_FAILED" in k for k in list(oc) + list(lc)),
           "rsi10_quarantine_counts": os.path.exists(os.path.join(STORE, "rsi10", "quarantine-counts.json")),
           "upper_bound": de["v3-not-U"] + de["neither"]}
    return out


def print_baseline(b):
    def j(d):
        return ", ".join(f"{k} {v}" for k, v in d.items())
    de, dn = b["drug_entities"], b["drug_end"]
    print(f"store/rsi10: {b['statements']} statements ({b['distinct_stmt_id']} distinct stmt_id), {b['entities']} entities")
    print("by extraction.run_id:", j(b["by_run_id"]))
    print("by first RSI marker:", j(b["by_first_marker"]))
    print(f"DRUG entities: {de['total']} = {de['U']} U parents + {de['v3-not-U']} in store v3 not U + {de['neither']} "
          f"neither; {de['u_form_ids']} U form ids")
    print(f"statements with a DRUG end: {dn['total']} = U {dn['U']} + v3-not-U {dn['v3-not-U']} + neither "
          f"{dn['neither']} ({dn['two_drug_ends']} with two DRUG ends)")
    print("store/rsi6/quarantine-counts.json parts.r3e mentions_by_kind_and_outcome: "
          + "; ".join(f"{k} {j(v)}" for k, v in b["r3e_outcome"].items())
          + f" (parts.r3f has the field: {b['r3f_outcome_field']}; LOOKUP_FAILED keys {b['lookup_failed_keys']})")
    print("mentions_by_kind_outcome_lookup_class, RESOLVED: "
          + "; ".join(f"{k} {j(v)}" for k, v in b["r3e_resolved_by_class"].items()))
    print(f"store/rsi10 has a quarantine-counts.json: {b['rsi10_quarantine_counts']} "
          "(the rsi10 chain's counts are reported with baseline null)")
    print(f"upper bound: {b['upper_bound']} = {dn['v3-not-U']} + {dn['neither']} statements with a DRUG end outside U")


def cmd_baseline():
    b = baseline_counts(Ref())
    print_baseline(b)
    bad = sorted(k for k in EXPECTED if b.get(k) != EXPECTED[k])
    print("a3_m3 baseline:", "equals s1.md §4.1 (every count)" if not bad else f"DIFFERS from s1.md §4.1 in {bad}")
    sys.exit(1 if bad else 0)


# ---------------------------------------------------------------- run records
def run_dir(variant, k):
    return S.run_root(variant, k)


def stage_records(variant, k):
    run = run_dir(variant, k)
    return {s: read_json(os.path.join(run, s + ".json")) for s in S.STAGES if os.path.exists(os.path.join(run, s + ".json"))}


def stages_equal(variant):
    """D-130 (2): {stage: {equal, differing}} of run1's stage record against run2's, without `run` and `seconds`."""
    a, b = stage_records(variant, 1), stage_records(variant, 2)
    out = {}
    for s in S.STAGES:
        x = {k: v for k, v in (a.get(s) or {}).items() if k not in STAGE_DROP}
        y = {k: v for k, v in (b.get(s) or {}).items() if k not in STAGE_DROP}
        diff = sorted(k for k in set(x) | set(y) if x.get(k) != y.get(k))
        out[s] = {"equal": bool(x) and not diff, "differing": diff}
    return out


def cmd_stages(variant):
    r = stages_equal(variant)
    for s, v in r.items():
        print(f"a3_m3 stages {variant} {s}:", "equal" if v["equal"] else f"DIFFERENT {v['differing']}")
    print(f"a3_m3 stages {variant}: run1 and run2 stage records equal without {list(STAGE_DROP)}:",
          all(v["equal"] for v in r.values()))
    sys.exit(0 if all(v["equal"] for v in r.values()) else 1)


# ---------------------------------------------------------------- comparisons
def compare_rows(base, a3):
    """gained, lost, changed (same key, different bytes) and the changed keys' differing top-level fields."""
    gained, lost = set(a3) - set(base), set(base) - set(a3)
    changed, by_field = set(), collections.Counter()
    for i in set(base) & set(a3):
        if base[i][0] != a3[i][0]:
            changed.add(i)
            x, y = base[i][1], a3[i][1]
            fs = sorted(k for k in set(x) | set(y) if (k in x) != (k in y) or x.get(k) != y.get(k))
            by_field.update(fs or ["_bytes_only"])
    return gained, lost, changed, dict(sorted(by_field.items()))


def statements_section(base, a3):
    gained, lost, changed, by_field = compare_rows(base, a3)
    ch = origin(base, changed)
    ch["by_field"] = by_field
    return {"baseline": len(base), "a3": len(a3), "identical": not (gained or lost or changed),
            "gained": origin(a3, gained), "lost": origin(base, lost), "changed": ch}


def entities_section(base, a3):
    gained, lost, changed, _ = compare_rows(base, a3)
    kinds = sorted({str(e.get("kind")) for _, e in list(base.values()) + list(a3.values())})
    by_kind = {}
    for k in kinds:
        by_kind[k] = {"baseline": sum(str(e.get("kind")) == k for _, e in base.values()),
                      "a3": sum(str(e.get("kind")) == k for _, e in a3.values()),
                      "gained": sum(str(a3[i][1].get("kind")) == k for i in gained),
                      "lost": sum(str(base[i][1].get("kind")) == k for i in lost),
                      "changed": sum(str(base[i][1].get("kind")) == k for i in changed)}
    return {"baseline": len(base), "a3": len(a3), "gained": len(gained), "lost": len(lost), "changed": len(changed),
            "by_kind": by_kind}


def drug_entities_section(ref, base, a3):
    bd, ad = drug_ids(base), drug_ids(a3)
    lost, gained = sorted(bd - ad), sorted(ad - bd)
    relab = sorted(i for i in bd & ad if base[i][1].get("label") != a3[i][1].get("label"))
    now = cnt(str(a3[i][1].get("kind")) if i in a3 else "absent" for i in lost)
    return {"baseline": len(bd), "a3": len(ad), "gained": {"n": len(gained), "ids": gained},
            "lost": {"n": len(lost), "ids": lost, "kind_in_a3": now}, "relabelled": {"n": len(relab), "ids": relab},
            "by_pool": {"baseline": drug_entity_pools(ref, bd), "a3": drug_entity_pools(ref, ad),
                        "gained": drug_entity_pools(ref, gained), "lost": drug_entity_pools(ref, lost)}}


def drug_end_section(ref, base, a3, bents, aents):
    be, btwo = drug_ends(ref, base, drug_ids(bents))
    ae, atwo = drug_ends(ref, a3, drug_ids(aents))
    lost, gained = set(base) - set(a3), set(a3) - set(base)
    b, a = pool_counts(be), pool_counts(ae)
    b["two_drug_ends"], a["two_drug_ends"] = btwo, atwo
    return {"baseline": b, "a3": a, "lost": pool_counts(be, lost), "gained": pool_counts(ae, gained)}, be


def upper_bound_section(st, de):
    bound = de["baseline"]["v3-not-U"] + de["baseline"]["neither"]
    outside = de["lost"]["v3-not-U"] + de["lost"]["neither"]
    share = round(outside / bound, 4) if bound else None
    return {"bound": bound, "bound_is": "baseline statements with a DRUG end outside U (v3-not-U + neither)",
            "lost_with_drug_end_outside_u": outside, "share_of_bound": share,
            "lost_total": st["lost"]["n"], "lost_total_share_of_bound": round(st["lost"]["n"] / bound, 4) if bound else None,
            "near_rule": f"share_of_bound >= {NEAR_SHARE} (A3-B2's reading of brief §1)",
            "flag_for_owner": share is not None and share >= NEAR_SHARE, "adopted": False}


def qc_pairs(before, after):
    out = {}
    for k in QC_KINDS:
        os_ = [o for o in OUTCOMES if f"{k}:{o}" in before or f"{k}:{o}" in after]
        out[k] = {o: [before.get(f"{k}:{o}", 0), after.get(f"{k}:{o}", 0),
                      after.get(f"{k}:{o}", 0) - before.get(f"{k}:{o}", 0)] for o in os_}
    return out


def lookup_cap(lc):
    return {k: lc.get(f"{k}:UNRESOLVED:-:LOOKUP_CAP", 0) for k in QC_KINDS}


def quarantine_section(run, recs):
    boc, blc, _ = qc_part(QC_BASE, "r3e")
    aoc, alc, _ = qc_part(os.path.join(run, "rsi6", "quarantine-counts.json"), "r3e")
    b3f, a3f = qc_part(QC_BASE, "r3f")[0], qc_part(os.path.join(run, "rsi6", "quarantine-counts.json"), "r3f")[0]
    pairs = qc_pairs(boc, aoc)
    bcap, acap = lookup_cap(blc), lookup_cap(alc)
    c6 = recs["rsi6"]["a3_counts"]
    r6 = {"baseline": "store/rsi6/quarantine-counts.json parts.r3e",
          "a3": rel_mm(os.path.join(run, "rsi6", "quarantine-counts.json")) + " parts.r3e",
          **pairs,
          "lookup_class": {k: [blc.get(k, 0), alc.get(k, 0)] for k in sorted(set(blc) | set(alc))},
          "resolved_lost": {k: pairs[k]["RESOLVED"][0] - pairs[k]["RESOLVED"][1] for k in QC_KINDS if "RESOLVED" in pairs[k]},
          "lookup_cap": {k: [bcap[k], acap[k], acap[k] - bcap[k]] for k in QC_KINDS},
          "miss_stops": c6["miss_stops_total"], "miss_stops_by_host": c6["miss_stops"],
          "r3f": {"baseline": b3f, "a3": a3f}}
    q10 = os.path.join(run, "chain10", "build-rsi4-shape", "quarantine-counts.json")
    oc10, lc10, _ = qc_part(q10, "r3e")
    c10 = recs["rsi10"]["a3_counts"]
    r10 = {"baseline": None, "a3": rel_mm(q10) + " parts.r3e",
           "outcome": {k: {o: oc10[f"{k}:{o}"] for o in OUTCOMES if f"{k}:{o}" in oc10} for k in QC_KINDS},
           "lookup_class": dict(sorted(lc10.items())), "lookup_cap": lookup_cap(lc10),
           "miss_stops": c10["miss_stops_total"], "miss_stops_by_host": c10["miss_stops"]}
    return {"rsi6_chain": r6, "rsi10_chain": r10,
            "resolved_lost_means": "RESOLVED before - after, net: the mentions resolved only through the derived pool "
                                   "(per-mention pairing is not available); the UNRESOLVED and AMBIGUOUS deltas beside it"}


def chain_counts(recs, key):
    return {s: recs[s]["a3_counts"][key] for s in CHAIN_STAGES}


# ---------------------------------------------------------------- the second order (a3-2; D-125)
def v3_split():
    """store v3's filter (s1.md §3.2) recomputed with a3_pool's own statement-id rule: (R1-only, in no statement) ids."""
    import items_v2 as iv  # (STATE; imported after the hooks, as a3_pool.v3_keep)
    ents, _ = read_rows(P.V3_ENTS, "id")
    used, used_r1 = set(), set()
    with gzip.open(P.V3_STMTS, "rt", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                r = json.loads(line)
                (used_r1 if (r.get("extraction") or {}).get("route") == "R1" else used).update(P.stmt_ids(r, iv.STATE))
    removed = sorted(set(ents) - used)
    if P.sha_bytes("\n".join(removed).encode("utf-8")) != V3_REMOVED_SHA:
        sys.exit("a3_m3: store v3's removed-id set differs from s1.md §3.2")
    return {i for i in removed if i in used_r1}, {i for i in removed if i not in used_r1}, iv.STATE


def touching(rows, ids, r1_only, unused, state):
    out = {"r1_only": 0, "in_no_statement": 0, "both": 0, "neither": 0}
    for i in ids:
        x = P.stmt_ids(rows[i][1], state)
        a, b = bool(x & r1_only), bool(x & unused)
        out["both" if a and b else "r1_only" if a else "in_no_statement" if b else "neither"] += 1
    out["n"] = len(ids)
    return out


def second_order(base, a3, a31, bents, a3ents, recs, recs1):
    r1_only, unused, state = v3_split()
    info = P.v3_keep()[1]
    lost = set(base) - set(a3)
    inc_gained, inc_lost, inc_changed, inc_fields = compare_rows(a31, a3)
    dl = sorted(drug_ids(bents) - drug_ids(a3ents))
    p_a31, p_a3 = recs1["rsi6"]["a3_counts"]["pools"][0], recs["rsi6"]["a3_counts"]["pools"][0]
    ic = origin(a31, inc_changed)
    ic["by_field"] = inc_fields
    return {
        "seeds": {"ruling": "D-125 (1)", "bound": "UPPER_BOUND",
                  "bound_is": "every seeds-v1 row dropped, the SPEC_6_2 hand list included (choosing rows would open "
                              "the file, brief P1)",
                  "rows_removed": None, "rows_removed_is": "not counted: the file is never opened",
                  "router_calls": chain_counts(recs, "seeds"),
                  "pools_rsi6": {k: [p_a31[k], p_a3[k]] for k in ("seeds_rows", "seed_keys", "seed_ids")}},
        "v3_filter": {"ruling": "D-125 (2)", "kept": info["kept"], "entities": info["entities"],
                      "removed": info["removed"], "removed_sha256": info["removed_sha256"],
                      "removed_r1_only": info["removed_r1_only"], "removed_r1_only_by_kind": info["removed_r1_only_by_kind"],
                      "removed_in_no_statement": info["removed_in_no_statement"],
                      "removed_in_no_statement_by_kind": info["removed_in_no_statement_by_kind"],
                      "router_rows": chain_counts(recs, "v3_rows"),
                      "pools_rsi6": {k: [p_a31[k], p_a3[k]] for k in ("protein_ids", "prot_keys", "family_ids",
                                                                       "fam_keys", "compound_ids", "comp_keys")},
                      "touching_is": "statements with an id (s1.md §3.2 rule) in the removed part: an association, "
                                     "not a traced cause",
                      "lost_vs_baseline_touching": touching(base, lost, r1_only, unused, state),
                      "lost_vs_a3_1_touching": touching(a31, inc_lost, r1_only, unused, state),
                      "changed_vs_a3_1_touching": touching(a31, inc_changed, r1_only, unused, state),
                      "drug_entities_lost": {"n": len(dl), "r1_only": len(set(dl) & r1_only),
                                             "in_no_statement": len(set(dl) & unused),
                                             "neither": len(set(dl) - r1_only - unused)}},
        "third_order": {"ruling": "D-125 (3)", "status": "OUTSIDE_A3_2",
                        "is": "[…])"},
        "against_a3_1": {"a3_1": len(a31), "a3": len(a3), "gained": origin(a3, inc_gained),
                         "lost": origin(a31, inc_lost), "changed": ic},
    }


# ---------------------------------------------------------------- M3
def measured(variant, status):
    run = run_dir(variant, 1)
    if status in ("COMPLETE", "STOPS_RECORDED"):
        return run, "rsi10"
    if status == "STOPPED_AT:rsi10":
        return run, "rsi9"
    sys.exit(f"a3_m3: {variant} build status {status}: nothing to measure")


def m3(variant):
    runs = [run_dir(variant, k) for k in (1, 2)]
    builds = [read_json(os.path.join(r, "build.json")) for r in runs]
    status = builds[0]["status"]
    run, st = measured(variant, status)
    recs, recs2 = stage_records(variant, 1), stage_records(variant, 2)
    ref = Ref()
    base, _ = read_rows(os.path.join(STORE, st, "statements-b.jsonl"), "stmt_id")
    bents, _ = read_rows(os.path.join(STORE, st, "entities.jsonl"), "id")
    a3, _ = read_rows(os.path.join(run, st, "statements-b.jsonl"), "stmt_id")
    a3ents, _ = read_rows(os.path.join(run, st, "entities.jsonl"), "id")

    h1, h2 = S.hashes(runs[0]), S.hashes(runs[1])
    diff = sorted((set(h1) ^ set(h2)) | {p for p in set(h1) & set(h2) if h1[p] != h2[p]})
    cmp_ = read_json(os.path.join(P.WORK, variant, "compare.json"))
    stmts = statements_section(base, a3)
    de, _ = drug_end_section(ref, base, a3, bents, a3ents)
    builds_sha = [b["a3_tools_sha256_lf"] for b in builds] + [r["a3_tools_sha256_lf"] for r in
                                                              list(recs.values()) + list(recs2.values())]
    tools = {}
    for t in A3_TOOLS:
        now = P.sha_lf(os.path.join(HERE, t))
        at = sorted({b.get(t) for b in builds_sha})
        tools[t] = {"now": now} if t == "a3_m3.py" else {"build": at, "now": now, "equal": at == [now]}
    inputs = [os.path.join(STORE, s, n) for s in ("rsi10", "rsi9") for n in ("statements-b.jsonl", "entities.jsonl")]
    inputs += [os.path.join(STORE, s, "statements-b.jsonl") for s in ("rsi6", "rsi8b")]
    inputs += [QC_BASE, P.V3_ENTS, P.U_PATH]
    stages_counts = {}
    for s in S.STAGES:
        stages_counts[s] = {"statements": [line_count(os.path.join(STORE, s, "statements-b.jsonl")),
                                           line_count(os.path.join(run, s, "statements-b.jsonl"))]}
        if s in ("rsi9", "rsi10"):
            stages_counts[s]["entities"] = [line_count(os.path.join(STORE, s, "entities.jsonl")),
                                            line_count(os.path.join(run, s, "entities.jsonl"))]
    doc = {
        "schema": SCHEMA, "tool": VERSION, "brief": BRIEF, "design": DESIGN, "variant": variant,
        "status": {"COMPLETE": "COMPLETE", "STOPS_RECORDED": "COMPLETE_WITH_STOPS"}.get(status, status),
        "inert": "an A3 measurement (brief P6): no store replaced, nothing adopted",
        "measured": {"a3": rel_mm(os.path.join(run, st)), "against": "store/" + st},
        "bounds": {"drug_resolution": "LOWER_BOUND", "losses": "UPPER_BOUND for an online rebuild",
                   "why": "[…])",
                   **({"seeds_part": "UPPER_BOUND (D-125 (1))"} if variant == "a3-2" else {})},
        "determinism": {"files": len(h1), "identical": not diff and builds[0]["status"] == builds[1]["status"] and bool(h1),
                        "differing": diff, "build_status": [b["status"] for b in builds],
                        "compare_json": {"identical": cmp_["identical"], "files": cmp_["files"]},
                        "stage_records_equal_without_run_and_seconds": stages_equal(variant),
                        "sha256": dict(sorted(h1.items()))},
        "stages_counts": stages_counts,
        "statements": stmts,
        "entities": entities_section(bents, a3ents),
        "drug_entities": drug_entities_section(ref, bents, a3ents),
        "drug_end_by_pool": de,
        "upper_bound_882": upper_bound_section(stmts, de),
        "quarantine": quarantine_section(run, recs),
        "cache_misses": {s: {"total": recs[s]["a3_counts"]["cache_misses_total"],
                             "by_host": recs[s]["a3_counts"]["cache_misses"],
                             "miss_stops": recs[s]["a3_counts"]["miss_stops_total"],
                             "miss_stops_by_host": recs[s]["a3_counts"]["miss_stops"],
                             "net_blocked": recs[s]["a3_counts"]["net_blocked"]} for s in CHAIN_STAGES},
        "router": {"calls_by_caller": chain_counts(recs, "drugs_pool"), "u_records": P.u_info()["records"],
                   "u_names": P.u_info()["names"], "u_sha256_lf": P.u_info()["sha256_lf"]},
        "pools": chain_counts(recs, "pools"),
        "v3_reads_outside_router": ({s: {k: n for k, n in recs[s]["a3_counts"]["v3_opens"].items() if " direct " in k}
                                     for s in CHAIN_STAGES} if variant == "a3-2" else None),
        "stops": [dict({"stage": s}, **{k: x[k] for k in ("kind", "line", "n", "ids", "keys", "sha256") if k in x})
                  for s in S.STAGES for x in (recs.get(s) or {}).get("stops") or []],
        "p1_open_attempts": {s: recs[s]["p1_open_attempts"] for s in S.STAGES},
        "closed_modules_loaded": {s: recs[s]["closed_modules_loaded"] for s in S.STAGES},
        "protected_digest_unchanged": {s: recs[s]["protected_digest_before"] == recs[s]["protected_digest_after"]
                                       for s in CHAIN_STAGES},
        "tools_sha256": tools,
        "inputs_sha256": {rel_mm(p): P.sha_lf(p) for p in sorted(inputs)},
    }
    if variant == "a3-2":
        r1 = run_dir("a3-1", 1)
        a31, _ = read_rows(os.path.join(r1, st, "statements-b.jsonl"), "stmt_id")
        doc["second_order"] = second_order(base, a3, a31, bents, a3ents, recs, stage_records("a3-1", 1))
        with open(P.V3_STMTS, "rb") as f:
            doc["inputs_sha256"]["store/v3/statements-b.jsonl.gz"] = P.sha_bytes(f.read())  # binary: raw bytes
        doc["a3_1_inputs_sha256"] = {rel_mm(os.path.join(r1, st, "statements-b.jsonl")):
                                     P.sha_lf(os.path.join(r1, st, "statements-b.jsonl"))}
    return doc


# ---------------------------------------------------------------- identity keys
def identity_keys():
    """The privacy gate's IDENTITY_KEYS, read by ast (never imported)."""
    with open(GATE, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == "IDENTITY_KEYS" for t in node.targets):
            return frozenset(ast.literal_eval(node.value))
    sys.exit("a3_m3: IDENTITY_KEYS not found in the privacy gate")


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


def cmd_keys(paths):
    keys, bad = identity_keys(), 0
    for p in paths:
        h = key_hits(read_json(p), keys)
        bad += bool(h)
        print(f"a3_m3 keys {p}:", "no IDENTITY_KEYS key" if not h else f"IDENTITY_KEYS keys at {h[:10]}")
    sys.exit(1 if bad else 0)


def cmd_m3(variant, out, check):
    if variant not in P.VARIANTS:
        sys.exit(f"a3_m3: variant must be one of {P.VARIANTS}")
    doc = m3(variant)
    h = key_hits(doc, identity_keys())
    if h:
        sys.exit(f"a3_m3: IDENTITY_KEYS keys in the M3 document {h[:10]}")
    b = S.dumps(doc).encode("utf-8")
    st, ub = doc["statements"], doc["upper_bound_882"]
    head = (f"lost {st['lost']['n']}, gained {st['gained']['n']}, changed {st['changed']['n']} of {st['baseline']}; "
            f"DRUG entities lost {doc['drug_entities']['lost']['n']}, gained {doc['drug_entities']['gained']['n']}; "
            f"lost with a DRUG end outside U {ub['lost_with_drug_end_outside_u']} of {ub['bound']} "
            f"(share {ub['share_of_bound']}; flag_for_owner {ub['flag_for_owner']})")
    if check:
        with open(out, "rb") as f:
            same = f.read() == b
        print(f"a3_m3 --check {variant} {out}:", "identical" if same else "DIFFERENT", "|", head)
        sys.exit(0 if same else 1)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    S.write_new(out, b)
    print(f"a3_m3 {variant} -> {out} ({len(b)} bytes, sha256 {P.sha_bytes(b)[:16]}) |", head)


def main():
    a = sys.argv[1:]
    P.install_hook("a3-2")  # the strictest a3 hook: the P4 files and seeds-v1 refuse to open
    P.install_no_network()

    def opt(name):
        if name not in a or a.index(name) + 1 >= len(a):
            sys.exit(__doc__)
        return a[a.index(name) + 1]
    if a == ["baseline"]:
        cmd_baseline()
    elif a[:1] == ["stages"] and len(a) == 3:
        cmd_stages(opt("--variant"))
    elif a[:1] == ["keys"] and len(a) >= 2:
        cmd_keys(a[1:])
    elif a[:1] == ["--variant"] and len(a) in (4, 5) and (len(a) == 4 or a[4] == "--check"):
        cmd_m3(opt("--variant"), opt("--out"), len(a) == 5)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
