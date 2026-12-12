#!/usr/bin/env python
"""P6 overlap builder (mechmap HANDOFF-2026-10-12b T3).

Reads the private claim lists (outside every repo), the registered P5o outputs and the
entity resolution, and writes runs/P6/overlap.json and runs/P6/counts.json containing
ids, labels and counts only (content firewall, brief section 0 rule 8).

Usage:
    py -B runs/P6/build_overlap.py            # build both files
    py -B runs/P6/build_overlap.py --check    # rebuild in memory, compare bytes, exit 1 on drift

Deterministic: no wall-clock timestamps; every iteration is over sorted keys; the only
variable inputs are the private claim files (pinned here by their sha256) and the pinned
P5o outputs (tag p5o-final). Re-run on the same inputs is byte-identical.
"""
import argparse
import hashlib
import json
import os
import sys

DEFAULT_PRIVATE = r"<work>\runs\p6\private"
MAPPING_SET = "ALL_M1"
LABS = ("lab", "cleanslate")
CHAIN_IDS = ("C1", "C2", "C3")
CHAIN_TITLES = {
    "C1": "haloperidol -> indirect-pathway MSNs -> aversive internal state (marker bridge)",
    "C2": "haloperidol -> striatum -> pallidum -> subthalamic nucleus -> parkinsonism",
    "C3": "lasting D2 rise after haloperidol withdrawal -> motor constructs",
}
GAPCATS = (
    "UNASSESSABLE_BY_GATE",
    "ROLE_DRUGS_NO_START",
    "ENGAGEMENT_UNKNOWN",
    "DEFERRED_STATE_SPECIFIC",
    "UNVERIFIED_TRIPLES",
)
LABELS = (
    "MENTIONED_SAME_SIGN",
    "MENTIONED_OPPOSITE_SIGN",
    "MENTIONED_UNSIGNED",
    "NOT_MENTIONED",
)
# Fixed here, never copied from the private files' _meta rows (P6 firewall check 1c).
METHOD = (
    "Per candidate and lab, over the EXACT and RELATED mentions of the candidate id in the private "
    "claim lists: no mention -> NOT_MENTIONED; at least one SAME and no OPPOSITE sign judgement -> "
    "MENTIONED_SAME_SIGN; at least one OPPOSITE and no SAME -> MENTIONED_OPPOSITE_SIGN; otherwise "
    "MENTIONED_UNSIGNED. Per V-B link, pilot chain and gap-register category: ASSERTED when at least "
    "one private claim lists it (ROLE_DRUGS_NO_START also needs a store chembl id found in "
    "registry/drug-universe-v1.json), else NOT_ASSERTED. The judgement rules behind those per-claim "
    "fields are in the private claim files' _meta rows, pinned by inputs.claims_sha256 and not copied "
    "here (content firewall, brief section 0 rule 8)."
)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_claims(private, lab):
    rows = []
    meta = None
    with open(os.path.join(private, "claims-%s.jsonl" % lab), encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            d = json.loads(line)
            if "_meta" in d:
                meta = d["_meta"]
                continue
            rows.append(d)
    return rows, meta


def collect_strings(obj, out):
    if isinstance(obj, str):
        out.add(obj)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            out.add(k)
            collect_strings(v, out)
    elif isinstance(obj, list):
        for v in obj:
            collect_strings(v, out)


def build(mechmap, private):
    res = json.load(open(os.path.join(private, "entity-resolved.json"), encoding="utf-8"))
    claims = {}
    for lab in LABS:
        claims[lab], _meta = read_claims(private, lab)

    cand = json.load(open(os.path.join(mechmap, "runs", "P5O", "candidates.json"), encoding="utf-8"))
    short = json.load(open(os.path.join(mechmap, "runs", "P5O", "shortlist.json"), encoding="utf-8"))
    vb = json.load(open(os.path.join(mechmap, "runs", "P5O", "vb.json"), encoding="utf-8"))
    gaps = json.load(open(os.path.join(mechmap, "runs", "P5O", "gaps.json"), encoding="utf-8"))
    uni_raw = open(os.path.join(mechmap, "registry", "drug-universe-v1.json"), encoding="utf-8").read()
    uni_strings = set()
    collect_strings(json.loads(uni_raw), uni_strings)

    cand_ids = sorted(cand["per_set"][MAPPING_SET].keys())
    failing = short["failing"].get(MAPPING_SET, {})

    # ---- per-candidate, per-lab labels -------------------------------------
    candidates = {}
    label_counts = {lab: {l: 0 for l in LABELS} for lab in LABS}
    mixed_sign = 0
    for cid in cand_ids:
        row = {"p5o": {"standing": None, "failing": list(failing.get(cid, []))}}
        for lab in LABS:
            same = opp = uns = 0
            exact = rel = 0
            for d in claims[lab]:
                for e in d["ents"]:
                    if e["id"] != cid:
                        continue
                    if e["m"] == "EXACT":
                        exact += 1
                    elif e["m"] == "RELATED":
                        rel += 1
                    if e["sr"] == "SAME":
                        same += 1
                    elif e["sr"] == "OPPOSITE":
                        opp += 1
                    else:
                        uns += 1
            n = exact + rel
            if n == 0:
                label = "NOT_MENTIONED"
            elif same > 0 and opp == 0:
                label = "MENTIONED_SAME_SIGN"
            elif opp > 0 and same == 0:
                label = "MENTIONED_OPPOSITE_SIGN"
            else:
                # both signs present, or only direction-less mentions
                label = "MENTIONED_UNSIGNED"
            label_counts[lab][label] += 1
            if n > 0 and same > 0 and opp > 0:
                mixed_sign += 1
            row[lab] = {
                "label": label,
                "mentions": n,
                "mentions_exact": exact,
                "mentions_related": rel,
                "sr_same": same,
                "sr_opposite": opp,
                "sr_unsigned": uns,
            }
        candidates[cid] = row

    # ---- V-B links ----------------------------------------------------------
    vb_ids = [lk["id"] for lk in vb["links"]]
    vb_rows = {}
    for vid in vb_ids:
        vb_rows[vid] = {
            lab: ("ASSERTED" if any(vid in d["vb"] for d in claims[lab]) else "NOT_ASSERTED")
            for lab in LABS
        }

    # ---- pilot chains --------------------------------------------------------
    chain_rows = {}
    for cid_ in CHAIN_IDS:
        num = int(cid_[1:])
        entry = {"title": CHAIN_TITLES[cid_]}
        for lab in LABS:
            hit = any(
                any(str(num) == str(c) for c in d["chain"]) for d in claims[lab]
            )
            entry[lab] = "ASSERTED" if hit else "NOT_ASSERTED"
        chain_rows[cid_] = entry

    # ---- gap-register categories --------------------------------------------
    gap_rows = {}
    gap_dropped = {lab: 0 for lab in LABS}
    for cat in GAPCATS:
        entry = {}
        for lab in LABS:
            hits = [d for d in claims[lab] if cat in d["gapcat"]]
            if cat == "ROLE_DRUGS_NO_START":
                kept = []
                for d in hits:
                    drug_ids = [
                        e["id"]
                        for e in d["ents"]
                        if e["st"] == "STORE" and e["id"] and e["id"].startswith("chembl:")
                    ]
                    if any(
                        any(id_ in s or id_.split(":")[-1] in s for s in uni_strings)
                        for id_ in drug_ids
                    ):
                        kept.append(d)
                    else:
                        gap_dropped[lab] += 1
                hits = kept
            entry[lab] = {
                "verdict": "ASSERTED" if hits else "NOT_ASSERTED",
                "claims": len(hits),
            }
        gap_rows[cat] = entry

    # ---- counts ---------------------------------------------------------------
    counts = {
        "schema": "mechmap/p6/counts/v1",
        "label": "P6-COMPARISON",
        "mapping_set": MAPPING_SET,
        "claims": {lab: len(claims[lab]) for lab in LABS},
        "claims_with_mapped_entity": {
            lab: sum(1 for d in claims[lab] if any(e["m"] != "UNMAPPED" for e in d["ents"]))
            for lab in LABS
        },
        "claims_only_unmapped_entities": {
            lab: sum(1 for d in claims[lab] if all(e["m"] == "UNMAPPED" for e in d["ents"]))
            for lab in LABS
        },
        "entity_mentions": {},
        "comparator_only_entities": {},
        "candidate_labels": {
            MAPPING_SET: {
                **{lab: label_counts[lab] for lab in LABS},
                "candidates": len(cand_ids),
                "candidates_mentioned_by_either_lab": sum(
                    1 for cid in cand_ids
                    if candidates[cid]["lab"]["mentions"] > 0 or candidates[cid]["cleanslate"]["mentions"] > 0
                ),
                "candidates_with_mixed_signs_in_a_lab": mixed_sign,
            }
        },
        "vb_links": {
            lab: {
                "ASSERTED": sum(1 for v in vb_rows.values() if v[lab] == "ASSERTED"),
                "NOT_ASSERTED": sum(1 for v in vb_rows.values() if v[lab] == "NOT_ASSERTED"),
            }
            for lab in LABS
        },
        "chains": {
            lab: {
                "ASSERTED": sum(1 for v in chain_rows.values() if v[lab] == "ASSERTED"),
                "NOT_ASSERTED": sum(1 for v in chain_rows.values() if v[lab] == "NOT_ASSERTED"),
            }
            for lab in LABS
        },
        "gap_categories": {
            lab: {
                "ASSERTED": sum(1 for v in gap_rows.values() if v[lab]["verdict"] == "ASSERTED"),
                "NOT_ASSERTED": sum(1 for v in gap_rows.values() if v[lab]["verdict"] != "ASSERTED"),
            }
            for lab in LABS
        },
        "gapcat_claims_dropped_drug_not_in_universe": gap_dropped,
    }
    for lab in LABS:
        mentions = [e for d in claims[lab] for e in d["ents"]]
        co = sorted({e["k"] for e in mentions if e["st"] == "COMPARATOR_ONLY"})
        counts["entity_mentions"][lab] = {
            "total": len(mentions),
            "mapped_exact": sum(1 for e in mentions if e["m"] == "EXACT"),
            "mapped_related": sum(1 for e in mentions if e["m"] == "RELATED"),
            "unmapped": sum(1 for e in mentions if e["m"] == "UNMAPPED"),
        }
        counts["comparator_only_entities"][lab] = len(co)
    union = sorted(
        set().union(
            *[
                {e["k"] for d in claims[lab] for e in d["ents"] if e["st"] == "COMPARATOR_ONLY"}
                for lab in LABS
            ]
        )
    )
    counts["comparator_only_entities"]["union"] = len(union)

    overlap = {
        "schema": "mechmap/p6/overlap/v1",
        "label": "P6-COMPARISON",
        "rule": "P4 of HANDOFF-2026-10-12b: per P5o candidate id under ALL_M1, per lab, one of "
        "MENTIONED_SAME_SIGN / MENTIONED_OPPOSITE_SIGN / MENTIONED_UNSIGNED / NOT_MENTIONED, with the "
        "candidate's P5o standing beside it; per V-B link, per pilot chain and per gap-register category, "
        "ASSERTED or NOT_ASSERTED. Ids, labels and counts only: no comparator claim, quote, paraphrase or "
        "comparator-only entity name (brief section 0 rule 8).",
        "p5o_standing_note": "shortlist answer NO_CANDIDATE: standing is null for every candidate; the "
        "failure-reason lists are copied from runs/P5O/shortlist.json failing.%s" % MAPPING_SET,
        "inputs": {
            "private_dir": private,
            "claims_sha256": {
                "lab": sha256_file(os.path.join(private, "claims-lab.jsonl")),
                "cleanslate": sha256_file(os.path.join(private, "claims-cleanslate.jsonl")),
            },
            "entity_resolved_sha256": sha256_file(os.path.join(private, "entity-resolved.json")),
            "p5o_pin": "tag p5o-final (runs/P5O candidates.json, shortlist.json, vb.json; gaps.json)",
            "drug_universe": "registry/drug-universe-v1.json",
            "mapping_set": MAPPING_SET,
        },
        "method": METHOD,
        "candidates": {MAPPING_SET: candidates},
        "vb_links": vb_rows,
        "chains": chain_rows,
        "gap_categories": gap_rows,
    }
    return overlap, counts


def render(obj):
    return json.dumps(obj, ensure_ascii=False, indent=1, sort_keys=False) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--private", default=DEFAULT_PRIVATE)
    args = ap.parse_args()
    mechmap = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    overlap, counts = build(mechmap, args.private)
    targets = {
        os.path.join(mechmap, "runs", "P6", "overlap.json"): render(overlap),
        os.path.join(mechmap, "runs", "P6", "counts.json"): render(counts),
    }
    if args.check:
        bad = []
        for path, text in targets.items():
            with open(path, "rb") as f:
                disk = f.read().decode("utf-8")
            if disk != text:
                bad.append(os.path.basename(path))
        if bad:
            print("STALE: %s differ from a fresh rebuild" % ", ".join(bad))
            return 1
        print("OK: overlap.json and counts.json rebuild byte-identically")
        return 0
    for path, text in targets.items():
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print("wrote %s (%d bytes)" % (path, len(text.encode("utf-8"))))
    return 0


if __name__ == "__main__":
    sys.exit(main())