# Resume after RUN_ASR_001 was aborted at 17:33 KST by a console window-CLOSE event
# (large-v3 352/765 saved, all 352 JSON verified parseable). infer skips existing outputs.
# Steps: infer large-v3 (remaining) -> infer medium.en -> summarize. Below-normal priority, no console window.
$ErrorActionPreference = 'Continue'
$D = 'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\director_speech_asr_001'
$PY = 'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\local_asr_tooling_001\venv\Scripts\python.exe'
$Log = Join-Path $D 'RUN_ASR_002.log'
if (Test-Path -LiteralPath $Log) { Write-Host 'ALREADY_RUN'; exit 1 }
Set-Location -LiteralPath $D
function L($m) { Add-Content -LiteralPath $Log -Value $m -Encoding UTF8 }
L ("START " + (Get-Date -Format o))
foreach ($step in @(@('infer','large-v3'), @('infer','medium.en'), @('summarize'))) {
  L ("=== " + ($step -join ' ') + " ===")
  $out = Join-Path $D ('_step_' + ($step -join '_') + '.out')
  $err = Join-Path $D ('_step_' + ($step -join '_') + '.err')
  $p = Start-Process -FilePath $PY -ArgumentList (@('-B','run_asr.py') + $step) -WorkingDirectory $D -NoNewWindow -PassThru `
       -RedirectStandardOutput $out -RedirectStandardError $err
  try { $p.PriorityClass = 'BelowNormal' } catch {}
  $p.WaitForExit()
  Get-Content -LiteralPath $out -Encoding UTF8 | ForEach-Object { L $_ }
  Get-Content -LiteralPath $err -Encoding UTF8 | Where-Object { $_ -notmatch 'DeprecationWarning|_asdict\(\)' } | ForEach-Object { L $_ }
  Remove-Item -LiteralPath $out, $err -Force
  L ("EXIT " + $p.ExitCode)
  if ($p.ExitCode -ne 0) { L 'STEP_FAILED'; break }
}
L ("END " + (Get-Date -Format o))
