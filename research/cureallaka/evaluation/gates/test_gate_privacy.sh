#!/usr/bin/env bash
# Privacy gate self-test. Proves the gate still catches what it claims to catch.
#   bash evaluation/gates/test_gate_privacy.sh
set -uo pipefail
cd "$(dirname "$0")/../.."

# Windows installs CPython as `python`, not `python3` -- but it ALSO ships an App Execution
# Alias at WindowsApps/python3.exe which `command -v` finds and which is not an interpreter:
# it prints "Python was not found" and exits non-zero. Resolving on existence alone therefore
# selects a stub and the self-test reports "no python found" on machines where only the `py`
# launcher resolves. Probe each candidate by actually executing it. (Ported from
# aka@8f0f42e, T6, 2026-09-23.)
PY=""
for cand in python3 python py; do
  if command -v "$cand" >/dev/null 2>&1 && "$cand" -c "import sys" >/dev/null 2>&1; then
    PY="$cand"; break
  fi
done
[ -n "$PY" ] || { echo "no working python found (tried python3, python, py)"; exit 2; }

F=evaluation/gates/fixtures
fail=0

echo "== a clean aggregate export should pass =="
if "$PY" evaluation/gates/gate_privacy.py --target "$F/publish_good" \
     --corpus "$F/corpus_fake" >/tmp/pg_good.txt 2>&1; then
  echo "  ok"
else
  echo "  FAIL: gate blocked a clean export"; cat /tmp/pg_good.txt; fail=1
fi

echo "== a leaky build should be blocked, and fire every rule =="
"$PY" evaluation/gates/gate_privacy.py --target "$F/publish_bad" \
  --corpus "$F/corpus_fake" >/tmp/pg_bad.txt 2>&1
rc=$?
if [ "$rc" -eq 0 ]; then
  echo "  FAIL: gate passed a build full of leaks"; fail=1
fi
while IFS= read -r line; do
  line="${line%$'\r'}"   # tolerate CRLF checkouts
  case "$line" in ''|\#*) continue ;; esac
  if ! grep -qF -- "$line" /tmp/pg_bad.txt; then
    echo "  FAIL: rule no longer fires: $line"; fail=1
  fi
done < "$F/expected_privacy_bad.txt"
[ "$fail" -eq 0 ] && echo "  ok"

echo "== identifiers must never be echoed in full =="
if grep -qF "100012345678901" /tmp/pg_bad.txt || grep -qF "fixture@example.com" /tmp/pg_bad.txt; then
  echo "  FAIL: gate output leaked a full identifier it was reporting"; fail=1
else
  echo "  ok"
fi

echo
[ "$fail" -eq 0 ] && echo "privacy gate self-test PASSED" || echo "privacy gate self-test FAILED"
exit "$fail"
