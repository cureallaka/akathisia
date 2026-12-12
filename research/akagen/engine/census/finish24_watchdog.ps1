# finish24_watchdog.ps1 - re-armed after the finish24 chain died (an extraction
# API limit killed the chain process, NOT the runner - the runner is mid-429-ladder
# on r2). Waits for the live r2 runner to exit; if 0, runs the post-r2 doctor.
# ASCII only.
$env:AKAGEN_OE_MCP_SERVER = "<home>\akathisia\openevidence-mcp\dist\server.js"
Set-Location <home>\akathisia\akagen
$chainLog = "engine\census\sweep_chain_finish24.log"
Write-Output "[watchdog] armed: waiting for the r2 runner (pid file) to exit: $(Get-Date -Format o)" | Out-File $chainLog -Append -Encoding utf8
while (Test-Path "engine\runs\2026-10-02_census_sweep_r2\run.pid") { Start-Sleep -Seconds 60 }
Write-Output "[watchdog] r2 runner exited: $(Get-Date -Format o)" | Out-File $chainLog -Append -Encoding utf8
node engine/check.mjs --run engine/runs/2026-10-02_census_sweep_r2 *> engine\runs\2026-10-02_census_sweep_r2\post_r2_check.log
Write-Output "[watchdog] post-r2 doctor exit: $LASTEXITCODE (post_r2_check.log)" | Out-File $chainLog -Append -Encoding utf8
if ($LASTEXITCODE -eq 0) { Write-Output "[watchdog] SWEEP COMPLETE: $(Get-Date -Format o)" | Out-File $chainLog -Append -Encoding utf8 }
else { Write-Output "[watchdog] doctor NOT green - state left for review" | Out-File $chainLog -Append -Encoding utf8 }
