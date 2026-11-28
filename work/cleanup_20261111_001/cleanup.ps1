# One-shot cleanup approved by the user on 2026-11-11 (categories: consumed trial ISO/xemu copies, build ISO016, ISO008 runtime HDD copies; permanent delete).
# Deletes ONLY the exact paths below, and only when the file exists with the exact expected size.
$ErrorActionPreference = 'Continue'
$R = 'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos'
$Log = Join-Path $R 'work\cleanup_20261111_001\CLEANUP_LOG.txt'
if (Test-Path -LiteralPath $Log) { Write-Host 'ALREADY_RUN'; exit 1 }
function L($m) { Add-Content -LiteralPath $Log -Value $m -Encoding UTF8; Write-Host $m }
L ("START " + (Get-Date -Format o))
$keep = Join-Path $R 'build\poc_integrated_1014_017\KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_017.iso'
if (-not (Test-Path -LiteralPath $keep) -or (Get-Item -LiteralPath $keep).Length -ne 3486926848) { L 'ABORT: selected ISO017 missing or wrong size; nothing deleted'; exit 2 }
L 'KEEP build ISO017 present (3486926848 bytes)'
$targets = @()
foreach ($d in 'isolated_xemu_launch_001','isolated_xemu_launch_003','isolated_entry_trial_001','isolated_en_trial_001','isolated_en_trial_002','isolated_en_trial_003') {
  $targets += ,@("work\$d\instance\selected017.iso", 3486926848)
  $targets += ,@("work\$d\instance\xemu.exe", 22258780)
}
$targets += ,@('build\poc_integrated_1014_016\KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_016.iso', 3486906368)
$targets += ,@('work\local_runtime_iso008_001\hdd.local.qcow2', 1542979584)
$targets += ,@('work\local_runtime_iso008_002\hdd.runtime.qcow2', 1542979584)
$targets += ,@('work\local_runtime_iso008_003\hdd.runtime.qcow2', 1542979584)
$targets += ,@('work\local_runtime_iso008_004\hdd.runtime.qcow2', 1542979584)
$freed = 0
foreach ($t in $targets) {
  $p = Join-Path $R $t[0]; $size = [int64]$t[1]
  if (-not (Test-Path -LiteralPath $p -PathType Leaf)) { L "SKIP_MISSING $($t[0])"; continue }
  $it = Get-Item -LiteralPath $p
  if ($it.Length -ne $size) { L "SKIP_SIZE_MISMATCH $($t[0]) actual=$($it.Length) expected=$size"; continue }
  try { $it.IsReadOnly = $false; Remove-Item -LiteralPath $p -Force -ErrorAction Stop; $freed += $size; L "DELETED $($t[0]) $size" }
  catch { L "FAILED $($t[0]) $($_.Exception.Message)" }
}
L ("FREED_BYTES $freed")
L ("END " + (Get-Date -Format o))
