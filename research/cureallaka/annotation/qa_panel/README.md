# annotation/qa_panel — the standing cross-family QA panel (tooling only)

Maintainer ruling 2026-09-25 #2: at least two model families judge the same rows blind, an arbiter
from a third family resolves disagreements, an unresolved row is INSUFFICIENT, every pass is
pre-registered. `register.py` writes `registrations/<batch>.json` (hashes, model ids, families,
prompt sha, commit — never rows); `driver.py` validates and renders per-seat inputs into the
gitignored `work/` (dry run; `--run` refuses: box A1 authorises no model call, and A2's cap is
unset); `kappa.py` reports Cohen's κ per field, counts only. A panel pass is model judgement,
never adjudication. Tests: `py -B annotation/qa_panel/test_qa_panel.py` (synthetic rows only).
