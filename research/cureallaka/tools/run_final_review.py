"""Execute only the authorized FINAL-REVIEW-V1 calibration and pilot.

Immutable prompts, controls, thresholds and seats come from the committed plan.
Full HTTP responses stay in ignored literature work files; public reports contain
counts, usage and hashes. No patient material or historical verdict is transmitted.
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures
import datetime
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "discovery/mechmap/validation"))
from final_claims import canonical, digest, text_hash, read_display_hashes, display_hashes, assess
from review_registry import load_registrations
from preregister_final_review import messages

PLAN = "program/reviews/registrations/FINAL-REVIEW-V1.json"
ACTIVE = "program/reviews/registrations/FINAL-REVIEW-V1-PILOT-ACTIVE.json"
WORK = ROOT / "discovery/mechmap/work/final-review-v1"
LIVE = WORK / "live"
REPORT = ROOT / "program/reviews/FINAL-REVIEW-V1-results.json"
API = "https://openrouter.ai/api/v1/chat/completions"
AUTHORIZATION = "[maintainer authorization, kept private]"


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, sort_keys=True, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    tmp.replace(path)


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args], timeout=30).decode("utf-8").strip()


def frozen_inputs():
    entry = next(e for e in read(ROOT / "program/reviews/preregistrations.json")["preregistrations"] if e["id"] == "FINAL-REVIEW-V1")
    blob = subprocess.check_output(["git", "-C", str(ROOT), "show", entry["git_commit"] + ":" + PLAN])
    if hashlib.sha256(blob).hexdigest() != entry["file_sha256"].replace("-", ""):
        raise ValueError("committed protocol hash mismatch")
    plan = read_display_hashes(json.loads(blob))
    for path, expected in plan["implementation_sha256"].items():
        if text_hash((ROOT / path).read_text(encoding="utf-8")) != expected:
            raise ValueError("frozen implementation changed: " + path)
    packet, key = read(WORK / "packet.json"), read(WORK / "control-key.json")
    if digest(key) != plan["calibration"]["key_sha256"]:
        raise ValueError("control key mismatch")
    bindings = {b["stmt_id"]: b for b in plan["item_bindings"]}
    if [i["stmt_id"] for i in packet["pilot"]] != plan["pilot"]["item_ids"]:
        raise ValueError("pilot selection changed")
    if len(packet["calibration"]) != 48 or len(packet["pilot"]) != 96:
        raise ValueError("stage size mismatch")
    for stage in ("calibration", "pilot"):
        for item in packet[stage]:
            expected = plan["calibration"]["items_sha256"].get(item["stmt_id"]) if stage == "calibration" else bindings[item["stmt_id"]]["item_sha256"]
            if digest(item["review"]) != item["item_sha256"] or item["item_sha256"] != expected or item["blockers"]:
                raise ValueError("review input mismatch")
            if item["prompt_sha256"] != plan["prompt_sha256"]:
                raise ValueError("prompt mismatch")
            if stage == "pilot" and digest(messages(item)) != bindings[item["stmt_id"]]["request_messages_sha256"]:
                raise ValueError("request messages mismatch")
    return plan, packet, key, entry


def prepare():
    plan, packet, _, entry = frozen_inputs()
    reg = {"schema": "final-claim-review-registration/v1", "id": "FINAL-REVIEW-V1-PILOT-ACTIVE",
           "status": "REGISTERED", "spend_cap_usd": 50, "authorization": AUTHORIZATION,
           "authorization_date": "2026-10-16", "scope": ["calibration", "pilot"],
           "full_panel_authorized": False, "protocol": entry,
           "prompt_sha256": plan["prompt_sha256"], "seats": plan["seats"],
           "excluded_reviewer_families": plan["excluded_reviewer_families"],
           "items": {i["stmt_id"]: i["item_sha256"] for s in ("calibration", "pilot") for i in packet[s]},
           "calibration": plan["calibration"], "pilot": plan["pilot"],
           "execution": plan["execution"], "decision_rule": plan["decision_rule"],
           "runner_sha256": text_hash(Path(__file__).read_text(encoding="utf-8")),
           "concurrency": 4, "uncertain_transport_cost": "Keep the entire call reservation charged against the cap until reconciled; no automatic resume of an ambiguous in-flight call."}
    if (ROOT / ACTIVE).exists() and read(ROOT / ACTIVE) != reg:
        raise ValueError("activation already exists with different content")
    write(ROOT / ACTIVE, reg)
    print(json.dumps({"event": "ACTIVATION_PREPARED_COMMIT_BEFORE_CALLS", "sha256": digest(reg), "authorized_cap_usd": 50}))


def validate_response(response, item, seat, committed_at=0):
    """Validate captured response identity before interpreting its semantic answer."""
    if not isinstance(response, dict) or any(response.get(k) != seat[k] for k in ("model", "provider")):
        return "IDENTITY_DRIFT", None
    if not response.get("id") or not isinstance(response.get("created"), int) or response["created"] <= committed_at:
        return "MISSING_PROVENANCE", None
    choices = response.get("choices")
    if not isinstance(choices, list) or len(choices) != 1:
        return "UNPARSEABLE", None
    choice = choices[0]
    if choice.get("finish_reason") in ("content_filter", "error") or choice.get("message", {}).get("refusal"):
        return "ABSTENTION", None
    if choice.get("finish_reason") == "length":
        return "TRUNCATED", None
    if choice.get("finish_reason") not in ("stop", "end_turn"):
        return "ABSTENTION", None
    try:
        answer = json.loads(choice["message"]["content"])
        if not isinstance(answer, dict) or answer.get("verdict") not in ("SUPPORTED", "NOT_SUPPORTED", "CANNOT_DETERMINE") or not isinstance(answer.get("quote"), str):
            return "UNPARSEABLE", None
    except (ValueError, TypeError, KeyError):
        return "UNPARSEABLE", None
    if answer["verdict"] == "SUPPORTED" and (not answer["quote"].strip() or answer["quote"] not in item["review"]["source_text"]):
        return "INVALID_SUPPORTING_QUOTE", answer
    return "VALID", answer


def calibration_scores(key, results, plan):
    scores = {}
    for seat in plan["seats"]:
        pos = neg = 0
        types = {t: 0 for t in plan["calibration"]["types"]}
        for row in key:
            result = results.get((row["stmt_id"], seat), {})
            answer = result.get("answer") or {}
            correct = result.get("validation") == "VALID" and answer.get("verdict") == row["expected"]
            if row["expected"] == "SUPPORTED":
                pos += correct
            else:
                neg += correct
                types[row["type"]] += correct
        rule = plan["calibration"]["pass"]
        scores[seat] = {"positive_supported": pos, "positive_total": 24,
                        "negative_not_supported": neg, "negative_total": 24,
                        "negative_by_type": types,
                        "passed": pos >= rule["per_seat_positive_supported_min"] and neg >= rule["per_seat_negative_not_supported_min"] and min(types.values()) >= rule["per_seat_each_type_negative_not_supported_min"]}
    return {"passed": all(s["passed"] for s in scores.values()), "seats": scores,
            "biological_accuracy": "NOT_ESTABLISHED_SYNTHETIC_CONTRACT_ONLY"}


def reserve_usd(item, seat):
    return (len(canonical(messages(item)).encode("utf-8")) + 128) * seat["price_input_per_token"] + seat["max_tokens"] * seat["price_output_per_token"]


class Runner:
    def __init__(self):
        self.plan, self.packet, self.key, _ = frozen_inputs()
        self.reg = read(ROOT / ACTIVE)
        self.reg_sha = digest(self.reg)
        self.index = read(ROOT / "program/reviews/registrations.json")
        regs = load_registrations(ROOT, self.index, [])
        if regs.get(self.reg_sha) != self.reg or self.reg["spend_cap_usd"] != 50 or self.reg["scope"] != ["calibration", "pilot"]:
            raise ValueError("activation is not committed/indexed with the authorized scope")
        entry = next(e for e in self.index["registrations"] if e["sha256"] == self.reg_sha)
        self.commit = entry["git_commit"]
        self.committed_at = int(git("show", "-s", "--format=%ct", self.commit))
        if text_hash(Path(__file__).read_text(encoding="utf-8")) != self.reg["runner_sha256"]:
            raise ValueError("runner differs from pre-call commitment")
        if self.reg["seats"] != self.plan["seats"]:
            raise ValueError("seat drift")
        from dotenv import load_dotenv
        load_dotenv(ROOT / ".env", override=False)
        self.api_key = os.environ.get("OPENROUTER_API_KEY")
        if not self.api_key:
            raise ValueError("OpenRouter credential unavailable")
        self.lock = threading.Lock()
        self.stop = threading.Event()
        self.stop_reason = None
        self.ledger = read(LIVE / "ledger.json") if (LIVE / "ledger.json").exists() else {"schema": "final-review-spending-ledger/v1", "registration_sha256": self.reg_sha, "calls": []}
        if self.ledger["registration_sha256"] != self.reg_sha or self.ledger["calls"]:
            raise ValueError("previous execution exists: reconcile before any further calls")
        if (LIVE / "outcome.json").exists():
            raise ValueError("completed/stopped registration cannot be rerun")
        self.results = {}
        self.calibration = None
        self.pilot = {"status": "NOT_RUN", "claims": 0}

    def halt(self, reason):
        with self.lock:
            if not self.stop_reason:
                self.stop_reason = reason
            self.stop.set()

    def preflight(self, stage):
        for name, seat in self.plan["seats"].items():
            with urllib.request.urlopen(seat["pricing_source"]["url"], timeout=45) as r:
                body = r.read()
                data = json.loads(body)
                rows = [e for e in data["data"]["endpoints"] if e.get("tag") == seat["provider_route"]]
                write(LIVE / f"endpoint-{stage}-{name}.json", {"server_date": r.headers.get("Date"), "body": data, "body_sha256": hashlib.sha256(body).hexdigest()})
            if len(rows) != 1:
                raise ValueError("STOP_REQUIRES_NEW_REGISTRATION: endpoint ambiguous/missing")
            row = rows[0]
            if row["name"] != seat["endpoint_revision"] or row["provider_name"] != seat["provider"] or float(row["pricing"]["prompt"]) != seat["price_input_per_token"] or float(row["pricing"]["completion"]) != seat["price_output_per_token"]:
                raise ValueError("STOP_REQUIRES_NEW_REGISTRATION: price/provider revision changed")

    def spent(self):
        return sum(c.get("cost_usd", c["reserved_usd"]) for c in self.ledger["calls"])

    def call(self, stage, item, name):
        seat = self.plan["seats"][name]
        body = {"model": seat["model"], "messages": messages(item), "max_tokens": seat["max_tokens"],
                "reasoning": seat["reasoning"], "response_format": seat["response_format"],
                "provider": seat["provider_policy"], "usage": {"include": True}}
        request_bytes = canonical(body).encode("utf-8")
        for attempt in (1, 2):
            with self.lock:
                if self.stop.is_set():
                    return
                reserved = reserve_usd(item, seat)
                if self.spent() + reserved > self.reg["spend_cap_usd"]:
                    self.stop_reason = "STOP_BUDGET_CAP"
                    self.stop.set()
                    return
                call = {"stage": stage, "stmt_id": item["stmt_id"], "seat": name, "attempt": attempt,
                        "request_sha256": hashlib.sha256(request_bytes).hexdigest(),
                        "reserved_usd": reserved, "status": "IN_FLIGHT"}
                self.ledger["calls"].append(call)
                write(LIVE / "ledger.json", self.ledger)
            dest = LIVE / "responses" / f"{stage}-{item['stmt_id']}-{name}-{attempt}.json"
            response = None
            try:
                req = urllib.request.Request(API, data=request_bytes, headers={"Authorization": "Bearer " + self.api_key,
                         "Content-Type": "application/json", "X-Title": "akathisia-final-review-v1"})
                try:
                    with urllib.request.urlopen(req, timeout=240) as r:
                        raw = r.read()
                        status = r.status
                except urllib.error.HTTPError as exc:
                    raw, status = exc.read(), exc.code
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.with_suffix(".body").write_bytes(raw)
                try:
                    response = json.loads(raw)
                except ValueError:
                    response = None
                write(dest, {"http_status": status, "request_sha256": call["request_sha256"], "response": response,
                             "response_body_sha256": hashlib.sha256(raw).hexdigest()})
                usage = response.get("usage", {}) if isinstance(response, dict) else {}
                cost = usage.get("cost")
                # A non-success error is not assumed free. Retain its complete
                # reservation until reconciled; it still counts against $50.
                if not isinstance(cost, (int, float)) or isinstance(cost, bool) or not math.isfinite(cost) or cost < 0:
                    if status != 200:
                        validation, answer = "TRANSPORT", None
                    else:
                        validation, answer = "MISSING_COST", None
                else:
                    call["cost_usd"] = cost
                    validation, answer = validate_response(response, item, seat, self.committed_at)
                    if cost > reserved + 0.000001:
                        validation = "RESERVATION_OVERRUN"
                    if not all(isinstance(usage.get(k), int) and usage[k] >= 0 for k in ("prompt_tokens", "completion_tokens")):
                        validation = "MISSING_USAGE"
                    if usage.get("completion_tokens", 0) > seat["max_tokens"]:
                        validation = "OUTPUT_LIMIT_OVERRUN"
                with self.lock:
                    call.update(status="COMPLETE", validation=validation, response_file=str(dest.relative_to(ROOT)).replace("\\", "/"),
                                response_sha256=digest(response), request_id=response.get("id") if isinstance(response, dict) else None, usage=usage)
                    write(LIVE / "ledger.json", self.ledger)
                if status in (401, 402, 403):
                    self.halt("STOP_ACCOUNT_HTTP_" + str(status))
                elif validation in ("IDENTITY_DRIFT", "MISSING_PROVENANCE", "MISSING_COST", "MISSING_USAGE", "RESERVATION_OVERRUN", "OUTPUT_LIMIT_OVERRUN"):
                    self.halt("STOP_" + validation)
            except (OSError, TimeoutError) as exc:
                validation, answer = "TRANSPORT", None
                with self.lock:
                    call.update(status="TRANSPORT_UNCERTAIN", validation=validation, error_type=type(exc).__name__)
                    write(LIVE / "ledger.json", self.ledger)
            result = {"validation": validation, "answer": answer, "response": response}
            if validation in ("TRANSPORT", "UNPARSEABLE", "TRUNCATED") and attempt == 1 and not self.stop.is_set():
                time.sleep(2)
                continue
            with self.lock:
                self.results[(item["stmt_id"], name)] = result
                print(json.dumps({"event": "REVIEW", "stage": stage, "seat": name,
                                  "completed": sum(k[0] in {i['stmt_id'] for i in self.packet[stage]} for k in self.results),
                                  "validation": validation, "charged_or_reserved_usd": round(self.spent(), 6)}), flush=True)
            return

    def stage(self, stage):
        self.preflight(stage)
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            futures = [pool.submit(self.call, stage, i, name) for i in self.packet[stage] for name in self.plan["seats"]]
            for future in concurrent.futures.as_completed(futures):
                future.result()

    def run(self):
        status = "STOPPED"
        try:
            self.stage("calibration")
            self.calibration = calibration_scores(self.key, self.results, self.plan)
            write(LIVE / "calibration.json", self.calibration)
            if not self.calibration["passed"]:
                self.halt("STOP_CALIBRATION_FAILED")
            if not self.stop.is_set():
                self.stage("pilot")
                stats = {}
                for name in self.plan["seats"]:
                    rr = [self.results.get((i["stmt_id"], name), {}) for i in self.packet["pilot"]]
                    complete = sum(r.get("validation") in ("VALID", "INVALID_SUPPORTING_QUOTE") for r in rr)
                    provenance = sum(r.get("validation") not in (None, "TRANSPORT", "IDENTITY_DRIFT", "MISSING_PROVENANCE", "MISSING_COST", "MISSING_USAGE", "RESERVATION_OVERRUN", "OUTPUT_LIMIT_OVERRUN") for r in rr)
                    stats[name] = {"parseable_completed": complete, "total": 96,
                                   "complete_provenance": provenance, "passed": complete / 96 >= 0.95 and provenance == 96}
                passed = all(s["passed"] for s in stats.values()) and not self.stop.is_set()
                self.pilot = {"status": "PASSED" if passed else "FAILED", "claims": 96, "seats": stats}
                if passed:
                    receipts = []
                    for i in self.packet["pilot"]:
                        judges = []
                        for name, seat in self.plan["seats"].items():
                            rr = self.results[(i["stmt_id"], name)]
                            response, answer = rr["response"], rr["answer"] or {}
                            judges.append({"seat": name, **{k: seat[k] for k in ("model", "family", "provider")},
                                           "verdict": answer.get("verdict"), "quote": answer.get("quote"),
                                           "unparseable": rr["validation"] == "UNPARSEABLE", "quote_invalid": rr["validation"] == "INVALID_SUPPORTING_QUOTE",
                                           "request_id": response["id"], "response_sha256": digest(response), "response": response})
                        receipts.append({**{k: i[k] for k in ("stmt_id", "claim_sha256", "prompt_sha256", "item_sha256")},
                                         "registration_sha256": self.reg_sha, "judgements": judges})
                    load_registrations(ROOT, self.index, receipts)
                    dest = ROOT / "discovery/mechmap/work/final-claims-v1/receipts.jsonl"
                    if dest.exists() and dest.read_text(encoding="utf-8").strip():
                        raise ValueError("will not overwrite existing receipts")
                    dest.write_text("".join(canonical(r) + "\n" for r in receipts), encoding="utf-8", newline="\n")
                    self.pilot["claim_states"] = dict(collections.Counter(assess(i, receipts, {self.reg_sha: self.reg})[0] for i in self.packet["pilot"]))
                    status = "CALIBRATION_AND_PILOT_COMPLETE"
                else:
                    self.halt("STOP_PILOT_OPERATIONAL_GATE_FAILED")
        except Exception as exc:
            self.halt("STOP_EXECUTION_" + type(exc).__name__)
            # Do not echo network headers, credentials, or biological text.
            write(LIVE / "error.json", {"type": type(exc).__name__, "message": str(exc) if isinstance(exc, ValueError) else "See local transport record; no source text exported."})
        outcome = {"schema": "final-review-outcome/v1", "status": status if not self.stop_reason else self.stop_reason,
                   "registration_sha256": self.reg_sha, "registration_commit": self.commit,
                   "spend_cap_usd": 50, "calibration": self.calibration, "pilot": self.pilot,
                   "full_panel_run": False, "ledger_sha256": digest(self.ledger)}
        write(LIVE / "outcome.json", outcome)
        print(json.dumps({"event": "FINISHED", "status": outcome["status"], "charged_or_reserved_usd": self.spent()}), flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--prepare", action="store_true")
    ap.add_argument("--run", action="store_true")
    args = ap.parse_args()
    if args.prepare == args.run:
        ap.error("choose exactly one of --prepare or --run")
    prepare() if args.prepare else Runner().run()


if __name__ == "__main__":
    main()
