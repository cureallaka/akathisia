# run_sweep_chain.ps1 - the detached Phase-5 generation-1 sweep driver
# (maintainer schedule 2026-10-02/03: day and night, continuous - the pre-ask hour meter was DROPPED by maintainer directive 2026-10-03 (it throttled to 43/h; the 429 ladder is the only guard),
# concurrency 2). Chained: r1 remainder -> doctor -> r2. Any non-zero runner
# exit (abort, possible-chat-count-cap stop) ends the chain. Every runner
# invocation redirects its full output to a per-run chain log - a detached
# failure must be debuggable from disk alone.
# NOTE: ASCII only - this file is executed by Windows PowerShell 5.1, which
# reads UTF-8-no-BOM as ANSI and turns em-dashes into smart quotes (measured
# parse failures, 2026-10-03). Crash-resume: re-invoking the same tranche
# command skips completed asks.
$env:AKAGEN_OE_MCP_SERVER = "<home>\akathisia\openevidence-mcp\dist\server.js"
$env:OPENROUTER_API_KEY = [Environment]::GetEnvironmentVariable('OPENROUTER_API_KEY', 'User')
Set-Location <home>\akathisia\akagen
$chainLog = "engine\census\sweep_chain.log"
Write-Output "[chain] start: $(Get-Date -Format o)" | Out-File $chainLog -Append -Encoding utf8
node engine/run.mjs --tranche engine/runs/2026-10-02_census_sweep_r1/tranche.json --pace 75 --concurrency 2 --cap "502" --hour-budget "45" *> engine\runs\2026-10-02_census_sweep_r1\chain_r1.log
Write-Output "[chain] r1 runner exit code: $LASTEXITCODE at $(Get-Date -Format o)" | Out-File $chainLog -Append -Encoding utf8
if ($LASTEXITCODE -ne 0) { Write-Output "[chain] r1 ended non-zero - chain stops here (see chain_r1.log / abort.log / possible_chat_count_cap.json)" | Out-File $chainLog -Append -Encoding utf8; exit $LASTEXITCODE }
node engine/check.mjs --run engine/runs/2026-10-02_census_sweep_r1 *> engine\runs\2026-10-02_census_sweep_r1\post_r1_check.log
Write-Output "[chain] post-r1 doctor exit: $LASTEXITCODE (post_r1_check.log)" | Out-File $chainLog -Append -Encoding utf8
node engine/run.mjs --tranche engine/runs/2026-10-02_census_sweep_r2/tranche.json --pace 75 --concurrency 2 --cap "502" --hour-budget "45" *> engine\runs\2026-10-02_census_sweep_r2\chain_r2.log
Write-Output "[chain] r2 runner exit code: $LASTEXITCODE at $(Get-Date -Format o)" | Out-File $chainLog -Append -Encoding utf8
if ($LASTEXITCODE -eq 0) {
  node engine/check.mjs --run engine/runs/2026-10-02_census_sweep_r2 *> engine\runs\2026-10-02_census_sweep_r2\post_r2_check.log
  Write-Output "[chain] post-r2 doctor exit: $LASTEXITCODE (post_r2_check.log)" | Out-File $chainLog -Append -Encoding utf8
  Write-Output "[chain] SWEEP COMPLETE: $(Get-Date -Format o)" | Out-File $chainLog -Append -Encoding utf8
}


