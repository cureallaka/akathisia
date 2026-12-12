"""Read review registrations only from their committed, pre-call Git snapshots."""
import json
import re
import subprocess
from pathlib import Path

from final_claims import digest


def load_registrations(root, index, receipts):
    if index.get("schema") != "final-claim-review-index/v1":
        raise ValueError("unsupported final-review registration index")
    registered, committed_at = {}, {}
    for entry in index.get("registrations", []):
        commit, path = entry["git_commit"], entry["path"]
        if not re.fullmatch(r"[0-9a-f]{40}", commit) or not re.fullmatch(
                r"program/reviews/registrations/[A-Za-z0-9_.-]+\.json", path):
            raise ValueError("review registration must name a committed registration under program/reviews/registrations")
        def git(*args):
            return subprocess.check_output(["git", "-C", str(Path(root)), *args], timeout=30).decode("utf-8")
        reg = json.loads(git("show", f"{commit}:{path}"))
        sha = entry["sha256"]
        if digest(reg) != sha or reg.get("status") != "REGISTERED":
            raise ValueError("registration hash/status mismatch")
        if reg.get("schema") != "final-claim-review-registration/v1" or not isinstance(
                reg.get("spend_cap_usd"), (int, float)) or reg["spend_cap_usd"] <= 0:
            raise ValueError("live registration lacks an explicit positive review budget")
        registered[sha] = reg
        committed_at[sha] = int(git("show", "-s", "--format=%ct", commit).strip())
    for receipt in receipts:
        sha = receipt.get("registration_sha256")
        if sha not in registered:
            continue
        for judge in receipt.get("judgements") or []:
            created = (judge.get("response") or {}).get("created")
            if not isinstance(created, int) or created <= committed_at[sha]:
                raise ValueError("review response is missing its creation time or predates registration")
    return registered
