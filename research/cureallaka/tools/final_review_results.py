"""Derive a counts-only execution report; never fabricate usage after an error."""
import collections
import json
import math
from pathlib import Path

from run_final_review import ROOT, WORK, LIVE, REPORT, PLAN, ACTIVE, read, write, digest, display_hashes, read_display_hashes, canonical, messages


def summarize(root=ROOT):
    live = root / LIVE.relative_to(ROOT)
    plan = read_display_hashes(read(root / PLAN))
    outcome = read(live / "outcome.json")
    ledger = read(live / "ledger.json")
    reg = read(root / ACTIVE)
    if ledger["registration_sha256"] != digest(reg) or outcome["registration_sha256"] != digest(reg) or outcome["ledger_sha256"] != digest(ledger):
        raise ValueError("run outcome/ledger binding mismatch")
    rows = ledger["calls"]
    stages = {}
    for stage in ("calibration", "pilot"):
        stats = {}
        for seat in plan["seats"]:
            calls = [c for c in rows if c["stage"] == stage and c["seat"] == seat]
            usage = [c for c in calls if isinstance(c.get("cost_usd"), (int, float))]
            stats[seat] = {"attempts": len(calls), "retries": sum(c["attempt"] > 1 for c in calls),
                           "responses_with_usage": len(usage),
                           "prompt_tokens": sum(c["usage"].get("prompt_tokens", 0) for c in usage) if usage else None,
                           "completion_tokens_including_reasoning": sum(c["usage"].get("completion_tokens", 0) for c in usage) if usage else None,
                           "reported_cost_usd": round(sum(c["cost_usd"] for c in usage), 8) if usage else None}
        stages[stage] = stats
    http = collections.Counter()
    for c in rows:
        if c.get("response_file"):
            captured = read(root / c["response_file"])
            if digest(captured["response"]) != c["response_sha256"]:
                raise ValueError("captured response hash mismatch")
            http[str(captured["http_status"])] += 1
    reported = [c for c in rows if "cost_usd" in c]
    unmeasured = [c for c in rows if "cost_usd" not in c]
    measured_total = round(sum(c["cost_usd"] for c in reported), 8) if reported else None
    unresolved_reserve = round(sum(c["reserved_usd"] for c in unmeasured), 8)
    n_cal = len({(c["stmt_id"], c["seat"]) for c in rows if c["stage"] == "calibration" and c.get("request_id")})
    n_pilot = len({c["stmt_id"] for c in rows if c["stage"] == "pilot" and c.get("request_id")})
    calibration = {"status": "PASSED" if outcome.get("calibration", {}).get("passed") else "FAILED" if n_cal == 96 else "NOT_EVALUABLE",
                   "completed_seat_responses": n_cal, "required_seat_responses": 96,
                   "synthetic_contract_only": True, "biological_accuracy": "NOT_ESTABLISHED"}
    if n_cal == 96:
        calibration["scores"] = outcome["calibration"]["seats"]
    estimate = {"status": "NOT_UPDATED_NO_MEASURED_MODEL_USAGE", "currency": "USD",
                "previous_planning_estimate": plan["budget"]["calibration_plus_entire_ready_store"],
                "full_panel_authorized": False,
                "reason": "No completed model response or token/cost usage was returned. An HTTP rejection is not a zero-token calibration observation.",
                "sampling_limit": "Pilot is enriched for 30 repaired claims and paper-balanced; synthetic controls do not estimate biological accuracy or full-store workload."}
    # Only calculate a usage-based projection after an actual completed pilot.
    if outcome["pilot"]["status"] == "PASSED" and all(stages["pilot"][s]["responses_with_usage"] >= 96 for s in plan["seats"]):
        packet = read(root / WORK.relative_to(ROOT) / "packet.json")
        pilot_bytes = sum(len(canonical(messages(i)).encode("utf-8")) for i in packet["pilot"])
        pilot_ids = {i["stmt_id"] for i in packet["pilot"]}
        remaining = [i for i in packet["main"] if i["stmt_id"] not in pilot_ids]
        remaining_bytes = sum(len(canonical(messages(i)).encode("utf-8")) for i in remaining)
        mean_projection = high_projection = 0
        detail = {}
        for name, seat in plan["seats"].items():
            first = [c for c in rows if c["stage"] == "pilot" and c["seat"] == name and c["attempt"] == 1 and "cost_usd" in c]
            tok_per_byte = sum(c["usage"]["prompt_tokens"] for c in first) / pilot_bytes
            outputs = sorted(c["usage"]["completion_tokens"] for c in first)
            avg_out = sum(outputs) / len(outputs)
            p95_out = outputs[math.ceil(.95 * len(outputs)) - 1]
            retry_multiplier = stages["pilot"][name]["attempts"] / 96
            expected = (remaining_bytes * tok_per_byte * seat["price_input_per_token"] + len(remaining) * avg_out * seat["price_output_per_token"]) * retry_multiplier
            high = (remaining_bytes * tok_per_byte * seat["price_input_per_token"] + len(remaining) * p95_out * seat["price_output_per_token"]) * max(1.1, retry_multiplier)
            mean_projection += expected; high_projection += high
            detail[name] = {"prompt_tokens_per_message_byte": tok_per_byte, "mean_output_tokens": avg_out,
                            "p95_output_tokens": p95_out, "observed_retry_multiplier": retry_multiplier,
                            "remaining_expected_usd": round(expected, 4)}
        estimate.update(status="UPDATED_FROM_PILOT_USAGE", remaining_claims=len(remaining),
                        additional_expected_usd=round(mean_projection, 4),
                        additional_p95_scenario_usd=round(high_projection, 4),
                        suggested_additional_cap_usd=5 * math.ceil(high_projection * 1.2 / 5),
                        projected_total_including_this_run_usd=round((measured_total or 0) + mean_projection, 4),
                        per_seat=detail, reason="Input projected by native tokens/message byte; output mean and p95 scenarios include reasoning and observed retries. Scenarios are not confidence intervals or guaranteed caps.")
    account = {}
    if (live / "account-credits.json").exists():
        d = read(live / "account-credits.json")["data"]
        account["balance_status"] = "NEGATIVE" if d["total_credits"] - d["total_usage"] < 0 else "NONNEGATIVE"
    if (live / "account-key.json").exists():
        d = read(live / "account-key.json")["data"]
        left = d.get("limit_remaining")
        account["key_headroom_covers_approved_cap"] = left is None or left >= 50
    return {"schema": "final-review-results/v1", "status": outcome["status"],
            "registration_commit": outcome["registration_commit"], "registration_sha256": digest(reg),
            "protocol_commit": reg["protocol"]["git_commit"], "spend_authorized_usd": 50,
            "actual_model_responses": sum(bool(c.get("request_id")) for c in rows),
            "attempts": len(rows), "http_status_counts": dict(http),
            "billing": {"measured_cost_usd": measured_total, "calls_with_measured_cost": len(reported),
                        "unmeasured_calls": len(unmeasured), "unreconciled_reservation_usd": unresolved_reserve,
                        "cap_accounted_usd": round(sum(c.get("cost_usd", c["reserved_usd"]) for c in rows), 8),
                        "reservation_is_not_a_charge": True},
            "account": account, "stage_usage": stages, "calibration": calibration,
            "pilot": outcome["pilot"], "full_panel_estimate": estimate,
            "biological_accuracy": "NOT_ESTABLISHED", "new_clinical_evidence": False,
            "inputs_sha256": {"ledger": digest(ledger), "outcome": digest(outcome)},
            "output_routes": {"theory_discrimination": "theory.json", "layered_data": "sources.json", "translation_access": "translation.json"},
            "next_action": "Resolve the provider-side HTTP 402 rejection within the approved $50; preserve this interrupted attempt and commit a successor activation before identical-rule execution." if outcome["status"] == "STOP_ACCOUNT_HTTP_402" else "Follow the committed calibration/pilot stop rules; no full-panel execution without a separate authorization."}


if __name__ == "__main__":
    result = summarize()
    write(REPORT, display_hashes(result))
    print(json.dumps({"status": result["status"], "actual_model_responses": result["actual_model_responses"], "billing": result["billing"]}))
