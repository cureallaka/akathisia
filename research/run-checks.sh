#!/usr/bin/env bash
# Runs the research checks that pass in a fresh clone. See CHECKS.md for the ones
# that need files this copy leaves out, and why.
#
#   bash research/run-checks.sh
#
# Each check runs from its own directory, the way its own docs say to run it.
# Exits non-zero if any fails, and prints a summary of what passed.
set -uo pipefail
cd "$(dirname "$0")"

python_checks=(
  "cureallaka/annotation test_kit.py"
  "cureallaka/annotation/qa_panel test_qa_panel.py"
  "cureallaka/pipeline/aggregate test_load_profiles.py"
  "cureallaka/pipeline/aggregate test_post_withdrawal.py"
  "cureallaka/pipeline/aggregate test_within_user.py"
  "cureallaka/pipeline/atlas test_bias_probes.py"
  "cureallaka/pipeline/atlas test_features.py"
  "cureallaka/pipeline/extract test_parse_repairs.py"
  "cureallaka/pipeline/extract test_privacy_prescan.py"
  "cureallaka/pipeline/oracle test_oracle.py"
  "cureallaka/product/observatory test_build.py"
  "cureallaka/tools test_check_outputs.py"
  "cureallaka/tools test_crosswalk.py"
  "cureallaka/tools test_final_claims.py"
  "cureallaka/tools test_final_review_preregistration.py"
  "cureallaka/tools test_final_review_results.py"
  "cureallaka/tools test_program_check.py"
  "cureallaka/tools test_program_loop.py"
  "cureallaka/tools test_review_registry.py"
  "akagrid/jobs/lbd_persistent test_lbd.py"
)

node_checks=(
  "akagen/engine/tools test_apply_oracle_results.mjs"
  "akagen/engine/tools test_consensus_vs_gated.mjs"
  "akagen/engine/tools test_operationalize.mjs"
  "akagen/pipeline test_cost_null.mjs"
  "akaprobe/tools test-probe.mjs"
  "cureallaka/swarm/lib test-cache-dir.mjs"
  "cureallaka/swarm test-router-passthrough.mjs"
  "vendor-analysis/research/pathways/audit test-apply.mjs"
  "vendor-analysis/research/pathways/tools test-legacy-rank-write-guard.mjs"
  "vendor-analysis/research/pathways/tools test-rank-v3-evidence.mjs"
)

passed=0
failed=()

run() {
  local runner="$1" dir="$2"
  shift 2
  if output=$(cd "$dir" && "$runner" "$@" 2>&1); then
    passed=$((passed + 1))
    echo "pass  $dir/$1"
  else
    failed+=("$dir/$1")
    echo "FAIL  $dir/$1"
    echo "$output" | tail -20 | sed 's/^/      /'
  fi
}

for check in "${python_checks[@]}"; do
  # shellcheck disable=SC2086
  run python3 $check
done
for check in "${node_checks[@]}"; do
  # shellcheck disable=SC2086
  run node $check
done

echo
echo "$passed passed, ${#failed[@]} failed"
if [ ${#failed[@]} -gt 0 ]; then
  printf '  %s\n' "${failed[@]}"
  exit 1
fi
