# Lightweight monitor for the full-run background job (pwsh-2).
# Appends one compact status line per cycle to swarm/runs/monitor.log:
#   utc | C-files | B-files | checkpoint C count | mid-tier ledger requests | real key usage
# Every 3rd cycle also logs key spend (avoids hammering the endpoint).
# Not part of the pipeline. Delete after use.
$log = "<home>\akathisia\cureallaka\swarm\runs\monitor.log"
$runsB = "<home>\akathisia\cureallaka\swarm\runs\B"
$runsC = "<home>\akathisia\cureallaka\swarm\runs\C"
$ckpt  = "<home>\akathisia\cureallaka\swarm\runs\checkpoint.json"
$ledger = "<home>\akathisia\cureallaka\swarm\ledger.json"

for ($i = 1; $i -le 33; $i++) {
  $nB = 0; $nC = 0
  if (Test-Path $runsB) { $nB = (Get-ChildItem $runsB -Filter *.json).Count }
  if (Test-Path $runsC) { $nC = (Get-ChildItem $runsC -Filter *.json).Count }
  $ck = 0
  try { $j = Get-Content $ckpt -Raw | ConvertFrom-Json; $ck = @($j.falsifyDone).Count } catch {}
  $midReq = 0
  try { $l = Get-Content $ledger -Raw | ConvertFrom-Json; if ($l.tiers.mid) { $midReq = $l.tiers.mid.requests } } catch {}
  $line = "{0} | B={1} C-files={2} ckptC={3} midReq={4}" -f ([DateTime]::UtcNow.ToString('HH:mm')), $nB, $nC, $ck, $midReq
  if ($i % 3 -eq 0) {
    try {
      $key = [Environment]::GetEnvironmentVariable('OPENROUTER_API_KEY','User')
      $r = Invoke-RestMethod -Uri 'https://openrouter.ai/api/v1/key' -Headers @{ Authorization = "Bearer $key" } -TimeoutSec 30
      $line += " | keyUsage={0:N2}" -f $r.data.usage
    } catch { $line += " | keyUsage=ERR" }
  }
  Add-Content -Path $log -Value $line
  Start-Sleep -Seconds 600
}
