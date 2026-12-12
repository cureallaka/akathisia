"""Continue the funded review without overwriting its rejected first attempt.

Reuses the committed runner and all frozen scientific rules. The earlier
unmeasured reservation continues to count against the same $50 authorization.
"""
import argparse
import hashlib
import json
from pathlib import Path
import urllib.request

import run_final_review as r

ACTIVE = "program/reviews/registrations/FINAL-REVIEW-V1-PILOT-ACTIVE-2.json"
LIVE = r.WORK / "live-2"
SELECTOR = r.ROOT / "program/reviews/current-run-v1.json"
HISTORY = r.ROOT / "program/reviews/results/FINAL-REVIEW-V1-PILOT-ACTIVE.json"
PRIOR = r.WORK / "live"
AUTHORIZATION = "[maintainer authorization, kept private]"


def prepare():
    r.frozen_inputs()
    reg = r.read(r.ROOT / r.ACTIVE)
    prior = r.read(PRIOR / "ledger.json")
    outcome = r.read(PRIOR / "outcome.json")
    if outcome["status"] != "STOP_ACCOUNT_HTTP_402" or any(c.get("request_id") for c in prior["calls"]):
        raise ValueError("successor activation is only for the unexecuted credit-blocked attempt")
    reserve = sum(c.get("cost_usd", c["reserved_usd"]) for c in prior["calls"])
    reg.update(id="FINAL-REVIEW-V1-PILOT-ACTIVE-2", authorization=AUTHORIZATION,
               predecessor_registration_sha256=prior["registration_sha256"],
               predecessor_ledger_sha256=r.digest(prior),
               carried_reservation_usd=reserve,
               effective_new_call_budget_usd=50 - reserve,
               launcher_sha256=r.text_hash(Path(__file__).read_text(encoding="utf-8")),
               continuation_reason="Provider access restored; no model response or semantic result existed in the interrupted attempt. Scientific rules unchanged.")
    dest = r.ROOT / ACTIVE
    if dest.exists() and r.read(dest) != reg:
        raise ValueError("successor activation already exists with different content")
    r.write(dest, reg)
    if HISTORY.exists() and r.read(HISTORY) != r.read(r.REPORT):
        raise ValueError("historical result already frozen")
    r.write(HISTORY, r.read(r.REPORT))
    r.write(SELECTOR, {"schema": "final-review-current-run/v1", "active_registration": ACTIVE,
                      "work_dir": LIVE.relative_to(r.ROOT).as_posix(),
                      "previous_results": [HISTORY.relative_to(r.ROOT).as_posix()]})
    print(json.dumps({"event": "SUCCESSOR_PREPARED_COMMIT_BEFORE_CALLS", "sha256": r.digest(reg),
                      "total_cap_usd": 50, "carried_reservation_usd": reserve, "new_call_budget_usd": 50 - reserve}))


class ContinuedRunner(r.Runner):
    def __init__(self):
        r.ACTIVE, r.LIVE = ACTIVE, LIVE
        super().__init__()
        if self.reg["launcher_sha256"] != r.text_hash(Path(__file__).read_text(encoding="utf-8")):
            raise ValueError("continuation launcher differs from its pre-call commitment")
        prior = r.read(PRIOR / "ledger.json")
        expected = sum(c.get("cost_usd", c["reserved_usd"]) for c in prior["calls"])
        if r.digest(prior) != self.reg["predecessor_ledger_sha256"] or self.reg["carried_reservation_usd"] != expected:
            raise ValueError("previous ledger/reservation changed")

    def spent(self):
        return super().spent() + self.reg["carried_reservation_usd"]

    def preflight(self, stage):
        # Read-only funding check, then the original price/revision preflight.
        for name in ("key", "credits"):
            req = urllib.request.Request("https://openrouter.ai/api/v1/" + name,
                    headers={"Authorization": "Bearer " + self.api_key})
            with urllib.request.urlopen(req, timeout=40) as response:
                value = json.loads(response.read())
            r.write(LIVE / ("account-" + name + ".json"), value)
            data = value["data"]
            available = data.get("limit_remaining") if name == "key" else data["total_credits"] - data["total_usage"]
            if available is not None and available < 50 - self.spent():
                raise ValueError("Insufficient account/key headroom for the remaining authorized cap")
        super().preflight(stage)
        print(json.dumps({"event": "PREFLIGHT_PASS", "stage": stage, "remaining_cap_usd": round(50 - self.spent(), 6)}), flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--prepare", action="store_true")
    ap.add_argument("--run", action="store_true")
    args = ap.parse_args()
    if args.prepare == args.run:
        ap.error("choose --prepare or --run")
    if args.prepare:
        prepare()
    else:
        ContinuedRunner().run()


if __name__ == "__main__":
    main()
