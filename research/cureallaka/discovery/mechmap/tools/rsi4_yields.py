"""RSI-4 yields (HANDOFF-2026-10-13d §7 T4 step 2, with the orchestrator's T4 additions): measured yields written
back to registry/targets.json. Counts only; offline; runs under the guard tools/rsi4_store.py installs (no host).

    py -B discovery/mechmap/tools/rsi4_yields.py [--check]   # writes targets.json; --check rebuilds and compares

The base is targets.json as committed at 6ef3d2a (read with git show, sha256 pinned), so --check is stable after the
write. Each measured entry gains yield {basis, n, hits, rows_est, other_end_open_share, command, sha, date, ...} and
expected_rows = rows × hits / n × (1 − other_end_open_share), a null share counted as 0 (an upper bound). Three entries
are new (DRUG_VIA_CHEBI_ONLY, RESOLVED_NOT_ROUTED, R1_COVERAGE_DRUGS). No other field of an existing entry changes;
`rank` keeps the upper-bound order of method.sort, and the list is re-sorted by expected_rows (fields.expected_rows).
The external audits are read from the loop's audits folder, each pinned by sha256: a changed audit makes --check fail.
"""
import collections
import gzip
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi4_store as r4st  # noqa: E402  (installs rsi4_guard with no host)
import rsi3_store as rs3s  # noqa: E402
import rsi1_store as r4s  # noqa: E402

MM = r4s.MM
ROOT = os.path.normpath(os.path.join(MM, "..", ".."))
TARGETS = os.path.join(MM, "registry", "targets.json")
BASE = {"commit": "6ef3d2a", "path": "discovery/mechmap/registry/targets.json",
        "sha256": "420abc29e92f7c621f7e00130b6483a76b707af68303945c6c9bb7766f039a2a"}
DATE = "2026-10-13"
TOOL = "py -B discovery/mechmap/tools/rsi4_yields.py --check"
AUDITS = "<work>/audits/"
EXT = {"non-entity": ("non-entity/audit.json", "57960b52f3a76cc4e7568afc01a4ed0d0410756d86a6ff10ba5fc5e8a6adbb8c"),
       "r1-coverage": ("r1-coverage/audit.json", "cf7acd89a21a88e5f056b58235825b2e773cc16398e2aa8884ca6b2653544378"),
       "drug-identity": ("drug-identity/audit.json", "36b6eb8226b412b84ce1678e2cd96c73ce303c31e849c8c3b3efd15e42f8e0b4")}
REPO = {"rsi3": "runs/RSI-3/metrics.json", "rsi4": "runs/RSI-4/metrics.json", "places": "runs/PLACES-AUDIT/audit.json"}


def sha_raw(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def ext(name):
    rel, pin = EXT[name]
    p = AUDITS + rel
    got = sha_raw(p)
    if got != pin:
        sys.exit(f"rsi4_yields: {p} sha256 {got} is not the pinned {pin} (the audit changed since T4 read it)")
    return r4s.read_json(p), p, got


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, check=True).stdout


def last_commit(*rel):
    return git("log", "-1", "--format=%h", "--", *("discovery/mechmap/" + r for r in rel)).decode().strip()


def base_targets():
    raw = git("show", f"{BASE['commit']}:{BASE['path']}")
    if hashlib.sha256(raw).hexdigest() != BASE["sha256"]:
        sys.exit("rsi4_yields: base targets.json does not match its pinned sha256")
    return json.loads(raw.decode("utf-8"))


def share(k, n):
    return round(k / n, 4) if n else None


def yld(basis, n, hits, rows_est, open_share, command, sha, **extra):
    return dict({"basis": basis, "n": n, "hits": hits, "rows_est": rows_est, "other_end_open_share": open_share,
                 "command": command, "sha": sha, "date": DATE}, **extra)


def expected(rows, y):
    if not y["n"]:
        return None
    return round(rows * y["hits"] / y["n"] * (1 - (y["other_end_open_share"] or 0)), 2)


# ---------------------------------------------------------------- measurements
def rsi3_rows_by_cause():
    """RSI-3's admitted statements (RSI3_CANDIDATE) by the RSI-1 diagnosis cause of their v5-resolved end(s): the join
    tools/rsi4_store.py M1 uses (resolving_hits over work/rsi3/build, diag_causes, dcause)."""
    out = rs3s.BUILD
    hits = r4s.read_jsonl(os.path.join(out, "v5-hits.jsonl"))
    by2, _ = rs3s.end_hits(hits)
    ment = rs3s.mentions(out)
    ix, inputs = r4st.diag_causes()
    new = [r for r in r4s.read_jsonl(os.path.join(rs3s.STORE_RSI3, "statements-b.jsonl")) if "rsi3" in r]
    c = collections.Counter()
    for r in new:
        e = r4st.resolving_hits(r, ment.get(r["stmt_id"]) or {}, by2)
        c["+".join(sorted({r4st.dcause(ix, h) for _, h in e})) or "NO_V5_END"] += 1
    inputs = dict(inputs, **{r4s.rel(os.path.join(out, "v5-hits.jsonl")): r4s.sha_lf(os.path.join(out, "v5-hits.jsonl"))})
    return len(new), dict(sorted(c.items())), inputs


def store_drugs_without_r1():
    """DRUG entities of store/rsi4 with no R1 record of store v3 at either end (rsi1_store.m2's R1 reading)."""
    r1_ends = set()
    with gzip.open(os.path.join(MM, "store", "v3", "statements-b.jsonl.gz"), "rt", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if (r.get("extraction") or {}).get("route") == "R1":
                r1_ends.update((r4s.end_entity(r["subject"]["id"]), r4s.end_entity(r["object"]["id"])))
    drugs = [e["id"] for e in r4s.read_jsonl(os.path.join(MM, "store", "rsi4", "entities.jsonl")) if e.get("kind") == "DRUG"]
    return len(drugs), sum(1 for d in drugs if d not in r1_ends)


def r1_frame(audit):
    """The r1-coverage audit's 'none anywhere' frame (its ids: its rule and its live ChEBI links) re-counted on the
    current store with the audit's drug rule: chembl: ids that are a subject or object of store/rsi4/statements-b.jsonl."""
    drugs = set()
    for r in r4s.read_jsonl(os.path.join(MM, "store", "rsi4", "statements-b.jsonl")):
        drugs.update(e for e in (r["subject"]["id"], r["object"]["id"]) if e.startswith("chembl:"))
    ids = set(audit["1_without_r1"]["none_anywhere_ids"])
    return len(ids), len(ids & drugs), sorted(ids - drugs), len(set(audit["2_sample"]["drawn_order"]) - drugs)


def measure():
    m3 = r4s.read_json(os.path.join(MM, REPO["rsi3"]))
    m4 = r4s.read_json(os.path.join(MM, REPO["rsi4"]))
    pa = r4s.read_json(os.path.join(MM, REPO["places"]))
    ne, ne_p, ne_sha = ext("non-entity")
    rc, rc_p, rc_sha = ext("r1-coverage")
    di, di_p, di_sha = ext("drug-identity")
    sha3 = last_commit(REPO["rsi3"], "store/rsi3/statements-b.jsonl")
    sha4 = last_commit(REPO["rsi4"])
    y, new = {}, {}

    # NO_REGISTERED_NAME: RSI-3's cycle (rows it admitted whose v5 end was diagnosed NO_REGISTERED_NAME)
    n3, by_cause, inputs3 = rsi3_rows_by_cause()
    h = sum(v for k, v in by_cause.items() if "NO_REGISTERED_NAME" in k.split("+"))
    y["NO_REGISTERED_NAME"] = ("rows", yld(
        "CYCLE", None, h, h, 0.0, TOOL, sha3,
        n_basis="the target's rows (RSI-1 diagnosis); hits = RSI3_CANDIDATE statements whose v5-resolved end is a mention "
                "the RSI-1 diagnosis gives this cause; admitted rows already passed their other end, so the share is 0",
        rsi3_candidates=n3, rsi3_candidates_by_diagnosis_cause=by_cause, inputs_sha256=inputs3,
        note="RSI-4's bridge admitted further rows with this cause; they are counted once, under DRUG_VIA_CHEBI_ONLY"))

    # PLACE_NOT_IN_SLICE and VARIABLE_WITHOUT_PLACE: runs/PLACES-AUDIT/audit.json
    b = pa["B_place_not_in_slice"]
    b1 = b["buckets"]["1_NORMALISES_TO_SLICE"]
    sh = share(b1["rows_other_end_still_unresolved"], b1["rows"])
    y["PLACE_NOT_IN_SLICE"] = ("rows", yld(
        "AUDIT", b["place_not_in_slice_rows"], b1["rows"], round(b1["rows"] * (1 - sh)), sh, pa["command"],
        last_commit(REPO["places"]), source=REPO["places"] + " B_place_not_in_slice",
        hits_basis="bucket 1_NORMALISES_TO_SLICE (normalisation alone reaches exactly one slice entry); bucket 3 "
                   "(index-unique ids outside the slice) needs a slice change and is not a hit",
        other_end_open_share_basis="bucket 1 rows whose other end is still unresolved in store rsi1",
        rows_by_bucket={k: v["rows"] for k, v in b["buckets"].items()}))
    c = pa["C_variable_without_place"]
    alt = c["alternative_counting_places_and_resolved_REGION_or_CELL_POPULATION_ends"]
    y["VARIABLE_WITHOUT_PLACE"] = ("rows", yld(
        "AUDIT", c["rows"], alt["EXACTLY_ONE"], alt["EXACTLY_ONE"], None, pa["command"], last_commit(REPO["places"]),
        source=REPO["places"] + " C_variable_without_place",
        hits_basis="rows whose paper's stored extraction resolves exactly one place, counting places and resolved "
                   "REGION or CELL_POPULATION ends (the audit's stricter count; chosen as the conservative one)",
        hits_primary_rule=c["split"]["EXACTLY_ONE"]["rows"],
        other_end_open_share_basis="not measured: the audit records no other-end state for these rows (null counts as 0)",
        caveat="paper-level only: no stored statement carries a figure, table or section (the audit's NOT RECORDED)"))

    # CODE_FORM_NOT_FOUND and STEREO_OR_ISOMER_FORM: the drug-identity audit's samples
    bs, oe = di["b_CODE_FORM_NOT_FOUND"]["iexact_variant_sample"], di["other_end"]
    bridged_rows = m4["M1"]["bridged_rows_by_diagnosis_cause"]["by_cause"]
    bridged_out = m4["M1"]["bridged_outcomes_by_diagnosis_cause"]["by_cause"]
    sh_b = share(oe["b_rows"]["other_end_open_rows (UNRESOLVED+AMBIGUOUS)"], di["b_CODE_FORM_NOT_FOUND"]["rows"])
    y["CODE_FORM_NOT_FOUND"] = ("rows", yld(
        "SAMPLE", bs["names"], bs["matched_exactly_one_parent"], 0, sh_b, di["b_CODE_FORM_NOT_FOUND"]["cmd"],
        di["repo"]["head_at_start"], source=di_p + " b_CODE_FORM_NOT_FOUND.iexact_variant_sample", source_sha256=di_sha,
        unit="names (hyphen/space variants of code names searched in ChEMBL)",
        other_end_open_share_basis="group b rows whose other end is UNRESOLVED or AMBIGUOUS (the audit's other_end)",
        this_cycle={"rsi4_bridged_rows_with_this_cause": bridged_rows.get("CODE_FORM_NOT_FOUND", 0),
                    "counted_under": "DRUG_VIA_CHEBI_ONLY"}))
    cs = di["c_STEREO_OR_ISOMER_FORM"]["chembl_chebi_par_id_sample"]
    usable = sum(v for k, v in cs["classes"].items() if not k.startswith("FILTER_IGNORED"))  # ids; the audit: 0/3 usable
    sh_c = share(oe["c_rows"]["other_end_open_rows (UNRESOLVED+AMBIGUOUS)"], di["c_STEREO_OR_ISOMER_FORM"]["rows"])
    y["STEREO_OR_ISOMER_FORM"] = ("rows", yld(
        "SAMPLE", cs["names"], 0 if not usable else None, 0, sh_c, di["c_STEREO_OR_ISOMER_FORM"]["cmd"],
        di["repo"]["head_at_start"], source=di_p + " c_STEREO_OR_ISOMER_FORM.chembl_chebi_par_id_sample",
        source_sha256=di_sha, unit="names", sample_classes=cs["classes"],
        other_end_open_share_basis="group c rows whose other end is UNRESOLVED or AMBIGUOUS (the audit's other_end)",
        this_cycle={"rsi4_bridged_outcomes_with_this_cause": bridged_out.get("STEREO_OR_ISOMER_FORM", 0),
                    "rsi4_bridged_rows_with_this_cause": bridged_rows.get("STEREO_OR_ISOMER_FORM", 0)}))

    # NON_ENTITY_PHRASE: the non-entity audit (orchestrator, T4)
    ny = ne["yield"]
    y["NON_ENTITY_PHRASE"] = ("rows", yld(
        ny["basis"], ny["n"], ny["hits"], ny["rows_est"], ny["other_end_open_share"], ny["command"], ny["sha"],
        source=ne_p, source_sha256=ne_sha, other_end_open_share_basis=ny["other_end_open_share_basis"],
        bucket_ii_rows=ne["split"]["buckets"]["ii"]["rows"],
        bucket_ii_needs_registered_vocabulary_change=ny["bucket_ii_needs_registered_vocabulary_change"]))

    # new: DRUG_VIA_CHEBI_ONLY (this cycle)
    dq = m3["quarantine"]["DRUG_VIA_CHEBI_ONLY"]
    q4 = m4["quarantine"]
    hb = m4["M1"]["new_statements_by_cause"].get("BRIDGE_END", 0)
    new["DRUG_VIA_CHEBI_ONLY"] = (
        {"rank": None, "target": "DRUG_VIA_CHEBI_ONLY", "family": "ENTITY", "diagnosis_scope": "RSI3_QUARANTINE_CLASS",
         "rows": dq["quarantined_rows"]["rows"],
         "rows_basis": "runs/RSI-3/metrics.json quarantine.DRUG_VIA_CHEBI_ONLY (R3 rows with a touched mention, both parts)",
         "outcomes": dq["outcomes"]},
        yld("CYCLE", dq["quarantined_rows"]["rows"], hb, hb, 0.0, "py -B discovery/mechmap/tools/rsi4_store.py --check; " + TOOL,
            sha4, hits_basis="RSI4_CANDIDATE statements with a bridged end (runs/RSI-4/metrics.json M1)",
            hits_by_diagnosis_cause=bridged_rows,
            rows_left_by_class={k: q4[k]["quarantined_rows"]["rows"] for k in ("DRUG_VIA_CHEBI_ONLY", "SHORT_SYNONYM", "STEREO_SHADOW")},
            note="realised by RSI-4 (inert candidates, unjudged); admitted rows already passed their other end"))

    # new: RESOLVED_NOT_ROUTED (RSI-3, a bound)
    nr = m3["quarantine"]["RESOLVED_NOT_ROUTED"]
    rr = nr["quarantined_rows"]
    other = sum(rr["by_reason"].get(k, 0) for k in ("AMBIGUOUS_SUBJECT", "AMBIGUOUS_OBJECT", "UNMAPPED_READOUT"))
    sh_r = share(other, rr["rows"])
    new["RESOLVED_NOT_ROUTED"] = (
        {"rank": None, "target": "RESOLVED_NOT_ROUTED", "family": "ENTITY", "diagnosis_scope": "RSI3_QUARANTINE_CLASS",
         "rows": rr["rows"],
         "rows_basis": "runs/RSI-3/metrics.json quarantine.RESOLVED_NOT_ROUTED (rows with a NO_ROUTE small-molecule end)",
         "outcomes": sum(nr["outcomes_by_kind_and_source"].values()), "distinct_ids": nr["distinct_ids"],
         "blocked_on": "[…])"},
        yld("BOUND", rr["rows"], rr["rows"], round(rr["rows"] * (1 - sh_r)), sh_r, TOOL, sha3,
            hits_basis="every row (a bound: a perfect route admits at most these)",
            other_end_open_share_basis="rows whose quarantine reason is an AMBIGUOUS end or an unmapped readout, which "
                                       "cannot be the NO_ROUTE (UNRESOLVED) end: a lower bound on the open share, so "
                                       "rows_est is an upper bound", rows_by_reason=rr["by_reason"]))

    # new: R1_COVERAGE_DRUGS (orchestrator, S8 ruling: the full r1-coverage audit; unit rows = new drug->target edges)
    drugs, without = store_drugs_without_r1()
    frame_then, frame_now, gone, sample_gone = r1_frame(rc)
    ry, ex = rc["yield"], rc["3_extrapolation"]
    new["R1_COVERAGE_DRUGS"] = (
        {"rank": None, "target": "R1_COVERAGE_DRUGS", "family": "R1_COVERAGE", "diagnosis_scope": "STORE_COVERAGE",
         "rows": frame_now,
         "rows_unit": "drugs of the audit's frame (no target edge anywhere); expected_rows is in rows: new drug->target edges",
         "rows_basis": "the r1-coverage audit's none_anywhere_ids (its rule, its live ChEBI links, at " + ry["sha"][:7]
                       + ") still a subject or object of store/rsi4/statements-b.jsonl (its drug rule); " + TOOL,
         "frame_at_audit": frame_then, "frame_ids_left_store": gone, "sample_ids_left_store": sample_gone,
         "store_drugs": drugs, "store_drugs_without_r1": without},
        yld(ry["basis"], ry["n"], ry["sample_edges"], ry["rows_est"], None, ry["command"], ry["sha"][:7],
            source=rc_p, source_sha256=rc_sha, counted=ry["counted"],
            unit="n in sampled drugs, hits in new edges over them, so rows x hits / n is the audit's N x mean estimator",
            hits_basis="the sample's new (drug, store/rsi4 entity) edges (the audit's sample_edges)",
            drugs_with_edges_in_sample=ry["hits"], drugs_with_edges_est=ry["drugs_with_edges_est"],
            drugs_with_edges_95=ry["drugs_with_edges_95"], rows_est_frame=ex["frame"], rows_est_95=ry["rows_est_95"],
            rows_est_95_bootstrap=ry["rows_est_95_bootstrap"], rows_est_by_source=ry["rows_est_by_source"],
            sample_seed=rc["2_sample"]["seed"], ci_note=ry["ci_note"],
            other_end_open_share_basis="not applicable: a hit already requires a store entity at the target end",
            supersedes={"chembl-mech audit": ex["comparison_chembl_mech"]}))
    return y, new


def build():
    d = base_targets()
    y, new = measure()
    targets = []
    for t in d["targets"]:
        if t["target"] in y:
            rows_key, v = y[t["target"]]
            if v["n"] is None:
                v["n"] = t[rows_key]
            t = dict(t, **{"yield": v, "expected_rows": expected(t[rows_key], v)})
        targets.append(t)
    for name, (entry, v) in new.items():
        targets.append(dict(entry, **{"yield": v, "expected_rows": expected(entry["rows"], v)}))
    measured = sorted((t for t in targets if t.get("expected_rows") is not None), key=lambda t: -t["expected_rows"])
    rest = [t for t in targets if t.get("expected_rows") is None]
    fields = dict(d["fields"], **{
        "yield": "a measured yield: basis CYCLE (rows an RSI cycle admitted) | AUDIT (a counts-only audit of every row) | "
                 "SAMPLE (a sample; n and hits in its unit) | BOUND (an upper bound); n, hits, rows_est (the source's own "
                 "estimate), other_end_open_share (share of hit rows whose other end stays open; null = not measured), "
                 "command, sha (the commit or audit head it was measured at), date",
        "expected_rows": "rows × hits / n × (1 − other_end_open_share), null share as 0. The list is sorted by it, "
                         "descending (ties keep rank order); entries without a yield follow in rank order: unmeasured, "
                         "not zero. rank keeps method.sort's upper-bound order. CYCLE yields are realised, not "
                         "remaining; R1_COVERAGE_DRUGS's rows are its frame's drugs and its hits are edges, so its "
                         "expected_rows is in rows (new drug->target edges) like every other entry's"})
    out = {}
    for k, v in d.items():
        if k == "targets":
            out["yields"] = {"built": f"{DATE}, RSI-4 T4 (discovery/mechmap/HANDOFF-2026-10-13d.md); $0, offline",
                             "command": TOOL, "base": BASE,
                             "external_audits_sha256": {AUDITS + rel: pin for rel, pin in EXT.values()}}
        out[k] = fields if k == "fields" else v
    out["targets"] = measured + rest
    return json.dumps(out, indent=1, ensure_ascii=True) + "\n", out


def main():
    text, out = build()
    for t in out["targets"]:
        if "yield" in t:
            v = t["yield"]
            print(f"{t['target']}: rows {t['rows']} basis {v['basis']} n {v['n']} hits {v['hits']} rows_est {v['rows_est']} "
                  f"share {v['other_end_open_share']} expected_rows {t['expected_rows']} sha {v['sha']}")
    if "--check" in sys.argv[1:]:
        with open(TARGETS, encoding="utf-8") as f:
            ok = f.read().replace("\r\n", "\n") == text
        print("rsi4_yields --check: " + ("identical" if ok else "DIFFERENT"))
        sys.exit(0 if ok else 1)
    with open(TARGETS, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("rsi4_yields: wrote", r4s.rel(TARGETS))


if __name__ == "__main__":
    main()
