# sweep_r2_supervisor.ps1 - maintainer directive 2026-10-03 17:00Z: ignore
# aborts, restart with backoff automatically until the tranche is complete,
# without pausing for review or a revert decision. ASCII only.
$env:AKAGEN_OE_MCP_SERVER = "<home>\akathisia\openevidence-mcp\dist\server.js"
$env:OPENROUTER_API_KEY = [Environment]::GetEnvironmentVariable('OPENROUTER_API_KEY', 'User')
Set-Location <home>\akathisia\akagen
$log = "engine\census\sweep_r2_supervisor.log"
$tranche = "engine/runs/2026-10-02_census_sweep_r2/tranche.json"
Write-Output "[supervisor] start: $(Get-Date -Format o)" | Out-File $log -Append -Encoding utf8
for ($round = 1; $round -le 30; $round++) {
  $pf = "engine\runs\2026-10-02_census_sweep_r2\run.pid"
  if (Test-Path $pf) { Remove-Item $pf -Force -ErrorAction SilentlyContinue }
  Write-Output "[supervisor] round ${round}: firing runner $(Get-Date -Format o)" | Out-File $log -Append -Encoding utf8
  node engine/run.mjs --tranche $tranche --pace 75 --concurrency 24 --cap "502" *> engine\runs\2026-10-02_census_sweep_r2\chain_r2_sup.log
  $code = $LASTEXITCODE
  Write-Output "[supervisor] round ${round} runner exit: $code at $(Get-Date -Format o)" | Out-File $log -Append -Encoding utf8
  if ($code -eq 0) {
    # the runner exits 0 when the queue is drained OR cap reached; check completion
    $done = node -e "const l=require('fs').readFileSync('engine/ledger/asks.jsonl','utf8').trim().split('\n'); const m=new Map(); for (const x of l) { const r=JSON.parse(x); m.set(r.ask_id, r) }; console.log([...m.values()].filter(r=>r.ask_id.startsWith('2026-10-02_census_sweep_r2') && ['extracted','failed','empty'].includes(r.status)).length)"
    Write-Output "[supervisor] banked after round ${round}: $done / 502" | Out-File $log -Append -Encoding utf8
    if ([int]$done -ge 502) { Write-Output "[supervisor] R2 COMPLETE: $(Get-Date -Format o)" | Out-File $log -Append -Encoding utf8; break }
  }
  # non-zero or incomplete: back off 60 s and re-invoke (crash-resume skips banked asks)
  Start-Sleep -Seconds 60
}
Write-Output "[supervisor] end: $(Get-Date -Format o)" | Out-File $log -Append -Encoding utf8

