# One-shot follow-up cleanup approved by the user on 2026-11-11: trial 004 bios.bin (missed by cleanup_002 array bug) and consumed trial 005 instance copies.
# Deletes ONLY the exact paths below, and only when the file exists with the exact expected size.
$ErrorActionPreference = 'Continue'
$R = 'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos'
$Log = Join-Path $R 'work\cleanup_20261111_003\CLEANUP_LOG.txt'
if (Test-Path -LiteralPath $Log) { Write-Host 'ALREADY_RUN'; exit 1 }
function L($m) { Add-Content -LiteralPath $Log -Value $m -Encoding UTF8; Write-Host $m }
L ("START " + (Get-Date -Format o))
$keep = Join-Path $R 'build\poc_integrated_1014_017\KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_017.iso'
if (-not (Test-Path -LiteralPath $keep) -or (Get-Item -LiteralPath $keep).Length -ne 3486926848) { L 'ABORT: build ISO017 missing or wrong size; nothing deleted'; exit 2 }
L 'KEEP build ISO017 present (3486926848 bytes)'
$targets = @()
$targets += ,@('work\isolated_en_trial_004\instance\bios.bin', 1048576)
$targets += ,@('work\isolated_en_trial_005\instance\bios.bin', 1048576)
$targets += ,@('work\isolated_en_trial_005\instance\mcpx.bin', 512)
$targets += ,@('work\isolated_en_trial_005\instance\eeprom.bin', 256)
$targets += ,@('work\isolated_en_trial_005\instance\selected017.iso', 3486926848)
$targets += ,@('work\isolated_en_trial_005\instance\xemu.exe', 22258780)
$targets += ,@('work\isolated_en_trial_005\instance\hdd.qcow2', 15990784)
$targets += ,@('work\isolated_en_trial_005\instance\xemu.toml', 1476)
L ("TARGET_COUNT " + $targets.Count)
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
