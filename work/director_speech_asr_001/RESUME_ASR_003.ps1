# Continuation of RESUME_ASR_002: large-v3 finished 765/765 (INFER_DONE, 0 errors) but ExitCode read back empty
# because the process handle was not cached, so the step was misjudged as STEP_FAILED. Fixed here.
# Steps: infer medium.en -> summarize. Below-normal priority, no console window.
$ErrorActionPreference = 'Continue'
$D = 'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\director_speech_asr_001'
$PY = 'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\local_asr_tooling_001\venv\Scripts\python.exe'
$Log = Join-Path $D 'RUN_ASR_003.log'
if (Test-Path -LiteralPath $Log) { Write-Host 'ALREADY_RUN'; exit 1 }
Set-Location -LiteralPath $D
function L($m) { Add-Content -LiteralPath $Log -Value $m -Encoding UTF8 }
L ("START " + (Get-Date -Format o))
foreach ($step in @(@('infer','medium.en'), @('summarize'))) {
  L ("=== " + ($step -join ' ') + " ===")
  $out = Join-Path $D ('_step_' + ($step -join '_') + '.out')
  $err = Join-Path $D ('_step_' + ($step -join '_') + '.err')
  $p = Start-Process -FilePath $PY -ArgumentList (@('-B','run_asr.py') + $step) -WorkingDirectory $D -NoNewWindow -PassThru `
       -RedirectStandardOutput $out -RedirectStandardError $err
  $null = $p.Handle  # cache handle so ExitCode is available after exit (RESUME_ASR_002 defect)
  try { $p.PriorityClass = 'BelowNormal' } catch {}
  $p.WaitForExit()
  Get-Content -LiteralPath $out -Encoding UTF8 | ForEach-Object { L $_ }
  Get-Content -LiteralPath $err -Encoding UTF8 | Where-Object { $_ -notmatch 'DeprecationWarning|_asdict\(\)' } | ForEach-Object { L $_ }
  Remove-Item -LiteralPath $out, $err -Force
  L ("EXIT " + $p.ExitCode)
  if ($p.ExitCode -ne 0) { L 'STEP_FAILED'; break }
}
L ("END " + (Get-Date -Format o))
