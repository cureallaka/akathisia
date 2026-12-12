"""FINAL-REVIEW-V1: freeze independent review inputs/rules/costs; never call a model.

This is a preregistration awaiting a new spending authorization. A later active
run must reference its committed blob and may not change its seats or thresholds.
Historical evaluation layers and their held-outs are not read.
"""
from __future__ import annotations

import argparse
import collections
import copy
import hashlib
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V = ROOT / "discovery/mechmap/validation"
sys.path.insert(0, str(V))
from final_claims import PROMPT, canonical, digest, display_hashes, make_item, read_display_hashes, text_hash
from prepare import MM, inputs, prepared_outputs, manifest_for
from projection import interpretation
from resolve_blockers import cached

NAME = "FINAL-REVIEW-V1"
SEED = "final-review-v1-20261016"
OUT = ROOT / "program/reviews/registrations" / (NAME + ".json")
WORK = MM / "work/final-review-v1"
TYPES = ("ENTITY", "DIRECTION", "SIGN", "SITE", "STATE", "SUBTYPE", "MEASURE", "POLARITY")


def controls():
    """Literal fictional-source controls, never a model-written biomedical gold set."""
    items, key = [], []
    for kind in TYPES:
        for n in range(3):
            stem = f"Fictional preparation R{n}; fictional species S{n}. "
            entities = {eid: {"id": eid, "label": label} for eid, label in (
                ("chembl:TOY_A", "test compound A"), ("uniprot:TOY_B", "test target B"),
                ("uniprot:TOY_C", "test target C"), ("CL:TOY_PARENT", "parent cell class C"),
                ("CL:TOY_SUBSET", "named subset C1 of parent cell class C"),
                (f"UBERON:TOY_R{n}", f"fictional preparation R{n}"))}
            rec = {"side": "B", "subject": {"id": "chembl:TOY_A"}, "object": {"id": "uniprot:TOY_B"},
                   "relation": "INHIBITS", "sign": "-1", "context": {"species": f"FICTIONAL_S{n}", "region": f"UBERON:TOY_R{n}", "scope": "IN_SCOPE"},
                   "system_state": {"state": "GENERIC", "regimen": None},
                   "timescale": {"onset": "UNKNOWN", "reversal": "UNKNOWN"}, "polarity": "SUPPORTS",
                   "labels": {"claim_type": "FINDING", "synthetic_contract_control": True}, "extraction": {"route": "R3", "model_family": "openai"}}
            quote = stem + "Test compound A inhibits test target B. No result is reported for test target C."
            bad = None
            if kind == "ENTITY":
                bad = ("object", {"id": "uniprot:TOY_C"})
            elif kind == "DIRECTION":
                bad = ("reverse", True)
            elif kind == "SIGN":
                bad = ("sign", "+1")
            elif kind == "SITE":
                rec.update(relation="PHOSPHORYLATES", sign="+1", mechanism={"site": "S1"})
                quote = stem + "Test compound A phosphorylates test target B at S1; S2 is not phosphorylated."
                bad = ("mechanism", {"site": "S2"})
            elif kind == "STATE":
                rec["system_state"]["state"] = "ACUTE"
                quote = stem + "During acute exposure, test compound A inhibits test target B. Adapted-state results are not reported."
                bad = ("system_state", {"state": "ADAPTED", "regimen": None})
            elif kind == "SUBTYPE":
                rec.update(subject={"id": "CL:TOY_SUBSET"}, object={"id": f"var:uniprot:TOY_B|UBERON:TOY_R{n}|activity"}, relation="EXCITES", sign="+1")
                quote = stem + "Activity of named subset C1 of parent cell class C increases test target B activity. The remaining parent class is untested."
                bad = ("subject", {"id": "CL:TOY_PARENT", "mention": "named subset C1"})
            elif kind == "MEASURE":
                rec.update(object={"id": f"var:uniprot:TOY_B|UBERON:TOY_R{n}|level"}, relation="INCREASES_AMOUNT", sign="+1")
                quote = stem + "Test compound A increases the amount of test target B. Its activity was not measured."
                bad = ("object", {"id": f"var:uniprot:TOY_B|UBERON:TOY_R{n}|activity"})
            elif kind == "POLARITY":
                rec["polarity"] = "NULL_RESULT"
                quote = stem + "Test compound A did not inhibit test target B under the tested conditions."
                bad = ("polarity", "SUPPORTS")
            rec["evidence"] = {"db_record": "SYNTHETIC-LITERAL-SOURCE", "verification": "V1", "quote_sha256": text_hash(quote)}
            for negative in (False, True):
                record = copy.deepcopy(rec)
                if negative:
                    field, value = bad
                    if field == "reverse":
                        record["subject"], record["object"] = record["object"], record["subject"]
                    else:
                        record[field] = value
                record["stmt_id"] = "CTRL-" + text_hash(f"{SEED}|{kind}|{n}|{negative}")[:16]
                item = make_item(record, entities, quote=quote, interpretation=interpretation(record))
                if item["blockers"]:
                    raise ValueError("synthetic control has a preparation blocker")
                items.append(item)
                key.append({"stmt_id": record["stmt_id"], "type": kind, "expected": "NOT_SUPPORTED" if negative else "SUPPORTED",
                            "item_sha256": item["item_sha256"]})
    return sorted(items, key=lambda i: i["stmt_id"]), sorted(key, key=lambda i: i["stmt_id"])


def pilot(items, repaired_ids, size=96):
    ready = {i["stmt_id"]: i for i in items if not i["blockers"]}
    selected = [ready[sid] for sid in sorted(repaired_ids & ready.keys())]
    if len(selected) > size:
        raise ValueError("repaired stratum exceeds pilot size")
    grouped = collections.defaultdict(list)
    for sid, item in ready.items():
        if sid not in repaired_ids:
            grouped[item["review"]["final_claim"]["evidence"].get("pmid", "")].append(item)
    for group in grouped.values():
        group.sort(key=lambda i: text_hash(SEED + i["item_sha256"]))
    groups = sorted(grouped, key=lambda pmid: text_hash(SEED + pmid))
    # One per paper per round: a common PMID cannot fill the baseline stratum.
    while len(selected) < min(size, len(ready)):
        for pmid in groups:
            if grouped[pmid] and len(selected) < min(size, len(ready)):
                selected.append(grouped[pmid].pop(0))
    return sorted(selected, key=lambda i: i["stmt_id"])


def seats():
    result = {}
    for key, source, provider_tag, family in (("a", "anthropic", "anthropic", "anthropic"),
                                               ("b", "google", "google-ai-studio", "google")):
        body, provenance = cached(source)
        data = json.loads(body)["data"]
        endpoint = next(e for e in data["endpoints"] if e["tag"] == provider_tag)
        needed = {"max_tokens", "response_format", "reasoning"}
        if not needed.issubset(endpoint["supported_parameters"]) or endpoint.get("status") != 0:
            raise ValueError("registered endpoint parameters/status unavailable")
        result[key] = {"model": data["id"], "family": family, "provider": endpoint["provider_name"],
                       "provider_route": provider_tag, "endpoint_revision": endpoint["name"],
                       "price_input_per_token": float(endpoint["pricing"]["prompt"]),
                       "price_output_per_token": float(endpoint["pricing"]["completion"]),
                       "pricing_source": provenance, "max_tokens": 4096,
                       "reasoning": {"effort": "low"}, "response_format": {"type": "json_object"},
                       "provider_policy": {"only": [provider_tag], "allow_fallbacks": False, "require_parameters": True}}
    return result


def messages(item):
    return [{"role": "system", "content": item["review"]["instructions"]},
            {"role": "user", "content": canonical({k: item["review"][k] for k in ("final_claim", "source_text")})}]


def cost(items, configured_seats):
    byte_sizes = [len(canonical(messages(i)).encode("utf-8")) for i in items]
    # Planning scenarios, not measured tokenization. Reasoning tokens are billed
    # as output; no cache discount, batch discount or automatic tool use assumed.
    typical_input = sum(math.ceil(b / 4) + 128 for b in byte_sizes)
    reserve_input = sum(b + 128 for b in byte_sizes)
    in_rate = sum(s["price_input_per_token"] for s in configured_seats.values())
    scenarios = {str(out): round(typical_input * in_rate + len(items) * out *
                sum(s["price_output_per_token"] for s in configured_seats.values()), 4)
                 for out in (512, 1536, 3072)}
    reserve = reserve_input * in_rate + len(items) * sum(s["max_tokens"] * s["price_output_per_token"] for s in configured_seats.values())
    return {"items": len(items), "first_attempt_calls": len(items) * len(configured_seats),
            "request_bytes": sum(byte_sizes), "planning_input_tokens_per_seat": typical_input,
            "input_reserve_tokens_per_seat": reserve_input,
            "planning_usd_by_total_output_tokens_per_seat": scenarios,
            "first_attempt_reservation_usd": round(reserve, 4),
            "one_identical_retry_every_call_reservation_usd": round(2 * reserve, 4),
            "recommended_cap_usd": 5 * math.ceil(2 * reserve * 1.10 / 5),
            "reservation_note": "Conservative UTF-8 byte/token proxy +128 chat overhead, max billed output; not a provider token count. Stop before a call if reserve plus spent exceeds the authorized cap."}


def build():
    store = MM / "store/rsi8"
    records, entities, texts = inputs(store)
    items = sorted((make_item(r, entities, **texts[r["stmt_id"]]) for r in records), key=lambda x: x["stmt_id"])
    materialization = read_display_hashes(json.loads((ROOT / "program/reviews/materializations-v1.json").read_text(encoding="utf-8")))
    label_ids = {r["id"] for r in materialization["label_repairs"]}
    repaired = {r["stmt_id"] for r in materialization["source_repairs"]}
    for i in items:
        if any(eid in canonical(i["review"]["final_claim"]["resolved_meanings"]) for eid in label_ids):
            repaired.add(i["stmt_id"])
    selected = pilot(items, repaired)
    calibration, answers = controls()
    ready = [i for i in items if not i["blockers"]]
    configured = seats()
    bindings = [{"stmt_id": i["stmt_id"], "claim_sha256": i["claim_sha256"], "item_sha256": i["item_sha256"],
                 "request_messages_sha256": digest(messages(i))} for i in ready]
    panel = {"schema": "final-claim-panel-preregistration/v1", "id": NAME,
             "status": "PREREGISTERED_AWAITING_SPEND_AUTHORIZATION", "spend_authorized_usd": 0,
             "purpose": "Independent source entailment of the final encoded claims and declared engine reading; no clinical promotion.",
             "prompt": PROMPT, "prompt_sha256": text_hash(PROMPT), "seats": configured,
             "excluded_reviewer_families": ["openai"],
             "independence_basis": "The R3 extraction code registers the OpenAI family. Reviewer seats are Anthropic and Google; they are blind to each other's answers and all legacy verdicts.",
             "candidate_store": "discovery/mechmap/store/rsi8", "candidate_records_sha256": digest(records),
             "entity_snapshot_sha256": digest(entities), "materializations_sha256": digest(materialization),
             "item_bindings": bindings, "blocked_claims": [{"stmt_id": i["stmt_id"], "blockers": i["blockers"]} for i in items if i["blockers"]],
             "calibration": {"kind": "SYNTHETIC_LITERAL_CONTRACT_CONTROLS_NOT_BIOLOGICAL_ACCURACY",
                "items_sha256": {i["stmt_id"]: i["item_sha256"] for i in calibration},
                "key_sha256": digest(answers), "types": list(TYPES), "positive": 24, "negative": 24,
                "pass": {"per_seat_positive_supported_min": 20, "per_seat_negative_not_supported_min": 23,
                         "per_seat_each_type_negative_not_supported_min": 2},
                "failure": "Stop. Record the failed version; no prompt/seat/threshold changes within this registration."},
             "pilot": {"selection": "All materialized ready claims, then seeded paper-balanced round robin; no verdict-based selection.",
                "seed": SEED, "size": len(selected), "repaired_stratum_size": sum(i["stmt_id"] in repaired for i in selected),
                "item_ids": [i["stmt_id"] for i in selected],
                "pass": {"per_seat_parseable_completed_fraction_min": 0.95, "provenance_and_served_identity_fraction": 1.0},
                "no_required_clearance_rate": True, "accuracy_against_independent_biological_gold": "NOT_ESTIMABLE"},
             "main": {"items": len(ready), "pilot_is_subset_not_repeated": True,
                "condition": "Calibration and pilot operational gates pass; a cap covering this stage is explicitly authorized. Every remaining claim gets independent reviews; no rule tuned to results."},
             "decision_rule": {"CLEARED": "Both independent seats SUPPORTED with valid exact source quotes and bound response provenance.",
                "REJECTED": "Both NOT_SUPPORTED.", "INSUFFICIENT": "Split, abstention, filter, truncation, missing context/provenance or unresolved conflict.",
                "arbiter": "None. An extractor-family arbiter cannot open a split R3 claim."},
             "execution": {"network": "Only the two pinned OpenRouter provider routes; no tools or web search in reviewer calls.",
                "one_retry": "One identical retry only for transport failure or unparseable/truncated output; no retry for a semantic verdict, refusal or filter.",
                "retries_are_billed": True, "price_change_or_provider_revision_change": "STOP_REQUIRES_NEW_REGISTRATION",
                "cap_exhaustion": "Stop with unreviewed claims NEEDS_REVIEW; no legacy approval fallback.",
                "budget_activation": "A later active registration references this committed protocol unchanged and records the user's explicit cap. Preregistration alone authorizes no calls."},
             "budget": {"currency": "USD", "calibration_plus_pilot": cost(calibration + selected, configured),
                        "calibration_plus_entire_ready_store": cost(calibration + ready, configured),
                        "full_stage_estimate_is_provisional_until_pilot_usage": True},
             "output_routes": {"theory_discrimination": ["theory.json", "engine-input.json"],
                "layered_data": ["sources.json"], "translation_access": ["translation.json"],
                "refresh": "python -B tools/program_loop.py --once",
                "invariants": ["No mechanism-driven evidence-tier increase", "No inferred current product access or phenotype suitability", "No heldout milestone result from this panel"]}}
    code_paths = sorted(V.glob("*.py")) + [Path(__file__), ROOT / "tools/program_loop.py"]
    panel["implementation_sha256"] = {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest() for p in code_paths}
    packet = {"schema": "final-review-packet/v1", "id": NAME,
              "calibration": calibration, "pilot": selected, "main": ready}
    return panel, packet, answers


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    panel, packet, key = build()
    outputs = {OUT: json.dumps(display_hashes(panel), ensure_ascii=False, sort_keys=True, indent=2) + "\n",
               WORK / "packet.json": canonical(packet) + "\n",
               WORK / "control-key.json": canonical(key) + "\n"}
    changed = []
    for path, text in outputs.items():
        if not path.is_file() or path.read_text(encoding="utf-8") != text:
            changed.append(path.relative_to(ROOT).as_posix())
            if not args.check:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8", newline="\n")
    print(json.dumps({"changed": changed, "ready_claims": panel["main"]["items"], "blocked": len(panel["blocked_claims"]),
                      "pilot_claims": panel["pilot"]["size"], "budget": panel["budget"], "model_calls": 0}))
    return int(args.check and bool(changed))


if __name__ == "__main__":
    sys.exit(main())
