# run_sweep_chain_finish24.ps1 - the 24x-concurrency sweep finisher (maintainer
# directive 2026-10-03: raise concurrency to 24 and finish r1 and r2;
# supersedes the 12x chain). No pre-ask hour meter; the 429 ladder
# (5/10/20/40/60 min, same-ask retry) is the guard; the latency guard measures
# per-attempt only. 403/challenge/login stays fatal.
# REVERT (owner-initiated only): stop chain + runners; relaunch
# engine\census\run_sweep_chain.ps1 (concurrency 2, --hour-budget 45).
# Crash-resume is lossless: completed asks are skipped, no re-asks.
# ASCII only - executed by Windows PowerShell 5.1.
$env:AKAGEN_OE_MCP_SERVER = "<home>\akathisia\openevidence-mcp\dist\server.js"
$env:OPENROUTER_API_KEY = [Environment]::GetEnvironmentVariable('OPENROUTER_API_KEY', 'User')
Set-Location <home>\akathisia\akagen
$chainLog = "engine\census\sweep_chain_finish24.log"
Write-Output "[finish24] start (24x, no meter): $(Get-Date -Format o)" | Out-File $chainLog -Append -Encoding utf8
node engine/run.mjs --tranche engine/runs/2026-10-02_census_sweep_r1/tranche.json --pace 75 --concurrency 24 --cap "502" *> engine\runs\2026-10-02_census_sweep_r1\chain_r1_finish24.log
Write-Output "[finish24] r1 exit: $LASTEXITCODE at $(Get-Date -Format o)" | Out-File $chainLog -Append -Encoding utf8
if ($LASTEXITCODE -ne 0) { Write-Output "[finish24] r1 ended non-zero - chain stops (chain_r1_finish24.log / abort.log / possible_chat_count_cap.json)" | Out-File $chainLog -Append -Encoding utf8; exit $LASTEXITCODE }
node engine/check.mjs --run engine/runs/2026-10-02_census_sweep_r1 *> engine\runs\2026-10-02_census_sweep_r1\post_r1_check.log
Write-Output "[finish24] post-r1 doctor exit: $LASTEXITCODE (post_r1_check.log)" | Out-File $chainLog -Append -Encoding utf8
node engine/run.mjs --tranche engine/runs/2026-10-02_census_sweep_r2/tranche.json --pace 75 --concurrency 24 --cap "502" *> engine\runs\2026-10-02_census_sweep_r2\chain_r2_finish24.log
Write-Output "[finish24] r2 exit: $LASTEXITCODE at $(Get-Date -Format o)" | Out-File $chainLog -Append -Encoding utf8
if ($LASTEXITCODE -eq 0) {
  node engine/check.mjs --run engine/runs/2026-10-02_census_sweep_r2 *> engine\runs\2026-10-02_census_sweep_r2\post_r2_check.log
  Write-Output "[finish24] post-r2 doctor exit: $LASTEXITCODE" | Out-File $chainLog -Append -Encoding utf8
  Write-Output "[finish24] SWEEP COMPLETE: $(Get-Date -Format o)" | Out-File $chainLog -Append -Encoding utf8
}