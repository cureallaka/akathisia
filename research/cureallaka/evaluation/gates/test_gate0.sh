#!/usr/bin/env bash
# Gate 0 self-test. Proves the validator still catches what it claims to catch.
#   ./evaluation/gates/test_gate0.sh
set -uo pipefail
cd "$(dirname "$0")/../.."

# Windows installs CPython as `python`, not `python3` -- but it ALSO ships an App Execution
# Alias at WindowsApps/python3.exe which `command -v` finds and which is not an interpreter:
# it prints "Python was not found" and exits non-zero. Resolving on existence alone therefore
# selects a stub, gate0 never runs, and every single rule reports as "no longer fires" -- a
# missing interpreter that looks exactly like a total schema regression. Observed 2026-08-26
# (aka arm); hit here 2026-09-23, where the harness PATH may carry neither python3 nor python.
# So: probe each candidate by actually executing it. (Ported from aka@8f0f42e, T6.)
PY=""
for cand in python3 python py; do
  if command -v "$cand" >/dev/null 2>&1 && "$cand" -c "import sys" >/dev/null 2>&1; then
    PY="$cand"; break
  fi
done
[ -n "$PY" ] || { echo "no working python found (tried python3, python, py)"; exit 2; }

fail=0

echo "== clean vault should pass =="
if "$PY" evaluation/gates/gate0_schema.py --graph graph >/tmp/g0_clean.txt 2>&1; then
  echo "  ok"
else
  echo "  FAIL: gate0 reported errors on graph/"; cat /tmp/g0_clean.txt; fail=1
fi

echo "== bad fixtures should fail, and fire every rule =="
"$PY" evaluation/gates/gate0_schema.py --graph evaluation/gates/fixtures/graph_bad \
  >/tmp/g0_bad.txt 2>&1
rc=$?
if [ "$rc" -eq 0 ]; then
  echo "  FAIL: gate0 passed a vault full of violations"; fail=1
fi
while IFS= read -r line; do
  line="${line%$'\r'}"   # tolerate CRLF checkouts (autocrlf=true on Windows)
  case "$line" in ''|\#*) continue ;; esac
  if ! grep -qF -- "$line" /tmp/g0_bad.txt; then
    echo "  FAIL: rule no longer fires: $line"; fail=1
  fi
done < evaluation/gates/fixtures/expected_bad.txt
[ "$fail" -eq 0 ] && echo "  ok"

echo "== good-graph fixture set should pass (UniProt P28223 accepted; Z99999 rejected) =="
# Added 2026-09-21 with the UniProt-pattern fix: graph_bad proves Z99999 is REJECTED,
# this set proves the OPQ accessions the old pattern rejected (P28223) now PASS.
if "$PY" evaluation/gates/gate0_schema.py --graph evaluation/gates/fixtures/graph_good \
  >/tmp/g0_good.txt 2>&1; then
  echo "  ok"
else
  echo "  FAIL: gate0 rejected the good-graph fixture set"; cat /tmp/g0_good.txt; fail=1
fi

echo
[ "$fail" -eq 0 ] && echo "gate0 self-test PASSED" || echo "gate0 self-test FAILED"
exit "$fail"
