# run_sweep_chain_fast.ps1 - the 12x-concurrency sweep driver (maintainer directive
# 2026-10-03: concurrency 12, no hourly limit assumed, revert only when the
# maintainer asks). No pre-ask hour meter: the 429 ladder (5/10/20/40/60
# min backoff, same-ask retry, possible_chat_count_cap.json stop) is the guard;
# the latency guard measures per-attempt only. 403/challenge/login stays fatal.
#
# REVERT PROCEDURE (owner-initiated only): stop this chain + runners, then
# Start-Process engine\census\run_sweep_chain.ps1 (the registered variant:
# concurrency 2, --hour-budget 45). Crash-resume makes the switch lossless:
# every ask is checkpointed, completed asks are skipped, no re-asks.
# ASCII only - executed by Windows PowerShell 5.1.
$env:AKAGEN_OE_MCP_SERVER = "<home>\akathisia\openevidence-mcp\dist\server.js"
$env:OPENROUTER_API_KEY = [Environment]::GetEnvironmentVariable('OPENROUTER_API_KEY', 'User')
Set-Location <home>\akathisia\akagen
$chainLog = "engine\census\sweep_chain_fast.log"
Write-Output "[fast-chain] start (12x, no meter): $(Get-Date -Format o)" | Out-File $chainLog -Append -Encoding utf8
node engine/run.mjs --tranche engine/runs/2026-10-02_census_sweep_r1/tranche.json --pace 75 --concurrency 12 --cap "502" *> engine\runs\2026-10-02_census_sweep_r1\chain_r1_fast.log
Write-Output "[fast-chain] r1 exit: $LASTEXITCODE at $(Get-Date -Format o)" | Out-File $chainLog -Append -Encoding utf8
if ($LASTEXITCODE -ne 0) { Write-Output "[fast-chain] r1 ended non-zero - chain stops (chain_r1_fast.log / abort.log / possible_chat_count_cap.json)" | Out-File $chainLog -Append -Encoding utf8; exit $LASTEXITCODE }
node engine/check.mjs --run engine/runs/2026-10-02_census_sweep_r1 *> engine\runs\2026-10-02_census_sweep_r1\post_r1_check.log
Write-Output "[fast-chain] post-r1 doctor exit: $LASTEXITCODE (post_r1_check.log)" | Out-File $chainLog -Append -Encoding utf8
node engine/run.mjs --tranche engine/runs/2026-10-02_census_sweep_r2/tranche.json --pace 75 --concurrency 12 --cap "502" *> engine\runs\2026-10-02_census_sweep_r2\chain_r2_fast.log
Write-Output "[fast-chain] r2 exit: $LASTEXITCODE at $(Get-Date -Format o)" | Out-File $chainLog -Append -Encoding utf8
if ($LASTEXITCODE -eq 0) {
  node engine/check.mjs --run engine/runs/2026-10-02_census_sweep_r2 *> engine\runs\2026-10-02_census_sweep_r2\post_r2_check.log
  Write-Output "[fast-chain] post-r2 doctor exit: $LASTEXITCODE" | Out-File $chainLog -Append -Encoding utf8
  Write-Output "[fast-chain] SWEEP COMPLETE: $(Get-Date -Format o)" | Out-File $chainLog -Append -Encoding utf8
}