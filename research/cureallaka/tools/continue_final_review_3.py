"""Funded continuation with per-call cap accounting and bounded readiness check.

The previous launch stopped before any model call because it required the whole
ceiling as key headroom. This launcher checks one concurrent wave instead; the
unchanged runner reserves every paid request against the combined $50 cap.
"""
import argparse
import json
from pathlib import Path
import urllib.request

import run_final_review as r

ACTIVE = "program/reviews/registrations/FINAL-REVIEW-V1-PILOT-ACTIVE-3.json"
LIVE = r.WORK / "live-3"
PRIOR = r.WORK / "live"
SELECTOR = r.ROOT / "program/reviews/current-run-v1.json"


def prepare():
    r.frozen_inputs()
    reg = r.read(r.ROOT / r.ACTIVE)
    ledger = r.read(PRIOR / "ledger.json")
    if any(c.get("request_id") for c in ledger["calls"]):
        raise ValueError("first attempt unexpectedly contains model responses")
    no_call = r.read(r.WORK / "live-2/outcome.json")
    empty = {"schema": "final-review-spending-ledger/v1", "registration_sha256": no_call["registration_sha256"], "calls": []}
    if r.digest(empty) != no_call["ledger_sha256"]:
        raise ValueError("second attempt was not an empty preflight stop")
    # Materialize the already-bound empty ledger, absent because no call began.
    r.write(r.WORK / "live-2/ledger.json", empty)
    r.write(r.ROOT / "program/reviews/results/FINAL-REVIEW-V1-PILOT-ACTIVE-2.json", {
        "schema": "final-review-preflight-stop/v1", "status": no_call["status"],
        "registration_sha256": no_call["registration_sha256"],
        "model_calls": 0, "measured_cost_usd": 0,
        "reason": "Overly restrictive full-cap headroom check; stopped before any paid request.",
        "outcome_sha256": r.digest(no_call), "ledger_sha256": r.digest(empty)})
    carry = sum(c.get("cost_usd", c["reserved_usd"]) for c in ledger["calls"])
    reg.update(id="FINAL-REVIEW-V1-PILOT-ACTIVE-3",
               authorization="[maintainer authorization, kept private]",
               predecessor_registration_sha256=no_call["registration_sha256"],
               predecessor_outcome_sha256=r.digest(no_call), first_attempt_ledger_sha256=r.digest(ledger),
               carried_reservation_usd=carry, effective_new_call_budget_usd=50 - carry,
               launcher_sha256=r.text_hash(Path(__file__).read_text(encoding="utf-8")),
               headroom_policy="Require one concurrent four-call wave; individual reservations enforce total cap. A key's available balance need not equal the full ceiling.",
               continuation_reason="Provider access restored; two earlier attempts returned no model response. Scientific rules unchanged.")
    if (r.ROOT / ACTIVE).exists() and r.read(r.ROOT / ACTIVE) != reg:
        raise ValueError("activation already exists with different content")
    r.write(r.ROOT / ACTIVE, reg)
    r.write(SELECTOR, {"schema": "final-review-current-run/v1", "active_registration": ACTIVE,
                      "work_dir": LIVE.relative_to(r.ROOT).as_posix(),
                      "previous_results": ["program/reviews/results/FINAL-REVIEW-V1-PILOT-ACTIVE.json", "program/reviews/results/FINAL-REVIEW-V1-PILOT-ACTIVE-2.json"]})
    print(json.dumps({"event": "PREPARED_COMMIT_BEFORE_CALLS", "sha256": r.digest(reg), "remaining_cap_usd": 50 - carry}))


class ContinuedRunner(r.Runner):
    def __init__(self):
        r.ACTIVE, r.LIVE = ACTIVE, LIVE
        super().__init__()
        if self.reg["launcher_sha256"] != r.text_hash(Path(__file__).read_text(encoding="utf-8")):
            raise ValueError("launcher differs from pre-call commitment")
        old = r.read(PRIOR / "ledger.json")
        if self.reg["first_attempt_ledger_sha256"] != r.digest(old) or self.reg["carried_reservation_usd"] != sum(c.get("cost_usd", c["reserved_usd"]) for c in old["calls"]):
            raise ValueError("previous budget accounting changed")

    def spent(self):
        return super().spent() + self.reg["carried_reservation_usd"]

    def preflight(self, stage):
        wave = sum(r.reserve_usd(item, s) for item in self.packet[stage][:2] for s in self.plan["seats"].values())
        for name in ("key", "credits"):
            req = urllib.request.Request("https://openrouter.ai/api/v1/" + name, headers={"Authorization": "Bearer " + self.api_key})
            with urllib.request.urlopen(req, timeout=40) as response:
                value = json.loads(response.read())
            r.write(LIVE / ("account-" + name + ".json"), value)
            d = value["data"]
            available = d.get("limit_remaining") if name == "key" else d["total_credits"] - d["total_usage"]
            if available is not None and available < wave:
                raise ValueError("Account/key headroom cannot cover one concurrent wave")
        super().preflight(stage)
        print(json.dumps({"event": "PREFLIGHT_PASS", "stage": stage, "remaining_cap_usd": round(50 - self.spent(), 6)}), flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--prepare", action="store_true")
    ap.add_argument("--run", action="store_true")
    args = ap.parse_args()
    if args.prepare == args.run:
        ap.error("choose --prepare or --run")
    prepare() if args.prepare else ContinuedRunner().run()
