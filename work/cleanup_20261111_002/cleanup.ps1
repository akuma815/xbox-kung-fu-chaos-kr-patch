# One-shot cleanup approved by the user on 2026-11-11: consumed trial instance copies only (ISO, xemu.exe, HDD, EEPROM, BIOS/MCPX, config).
# Keeps all OUTCOME/marker/log records, code and reviews. Never touches isolated_en_trial_005.
# Deletes ONLY the exact paths below, and only when the file exists with the exact expected size.
$ErrorActionPreference = 'Continue'
$R = 'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos'
$Log = Join-Path $R 'work\cleanup_20261111_002\CLEANUP_LOG.txt'
if (Test-Path -LiteralPath $Log) { Write-Host 'ALREADY_RUN'; exit 1 }
function L($m) { Add-Content -LiteralPath $Log -Value $m -Encoding UTF8; Write-Host $m }
L ("START " + (Get-Date -Format o))
$keep = Join-Path $R 'build\poc_integrated_1014_017\KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_017.iso'
if (-not (Test-Path -LiteralPath $keep) -or (Get-Item -LiteralPath $keep).Length -ne 3486926848) { L 'ABORT: build ISO017 missing or wrong size; nothing deleted'; exit 2 }
L 'KEEP build ISO017 present (3486926848 bytes)'
$targets = @(
@('work\isolated_en_trial_004\instance\bios.bin', 1048576)
  ,@('work\isolated_en_trial_004\instance\mcpx.bin', 512)
  ,@('work\isolated_en_trial_004\instance\eeprom.bin', 256)
  ,@('work\isolated_en_trial_004\instance\selected017.iso', 3486926848)
  ,@('work\isolated_en_trial_004\instance\xemu.exe', 22258780)
  ,@('work\isolated_en_trial_004\instance\hdd.qcow2', 15794176)
  ,@('work\isolated_en_trial_004\instance\xemu.toml', 1476)
  ,@('work\isolated_en_trial_003\instance\bios.bin', 1048576)
  ,@('work\isolated_en_trial_003\instance\mcpx.bin', 512)
  ,@('work\isolated_en_trial_003\instance\eeprom.bin', 256)
  ,@('work\isolated_en_trial_003\instance\hdd.qcow2', 7733248)
  ,@('work\isolated_en_trial_003\instance\xemu.toml', 1476)
  ,@('work\isolated_en_trial_002\instance\bios.bin', 1048576)
  ,@('work\isolated_en_trial_002\instance\mcpx.bin', 512)
  ,@('work\isolated_en_trial_002\instance\eeprom.bin', 256)
  ,@('work\isolated_en_trial_002\instance\hdd.qcow2', 7405568)
  ,@('work\isolated_en_trial_002\instance\xemu.toml', 1476)
  ,@('work\isolated_en_trial_001\instance\bios.bin', 1048576)
  ,@('work\isolated_en_trial_001\instance\mcpx.bin', 512)
  ,@('work\isolated_en_trial_001\instance\eeprom.bin', 256)
  ,@('work\isolated_en_trial_001\instance\hdd.qcow2', 4587520)
  ,@('work\isolated_en_trial_001\instance\xemu.toml', 1476)
  ,@('work\isolated_entry_trial_001\instance\bios.bin', 1048576)
  ,@('work\isolated_entry_trial_001\instance\mcpx.bin', 512)
  ,@('work\isolated_entry_trial_001\instance\eeprom.bin', 256)
  ,@('work\isolated_entry_trial_001\instance\hdd.qcow2', 4521984)
  ,@('work\isolated_entry_trial_001\instance\xemu.toml', 1497)
  ,@('work\isolated_xemu_launch_001\instance\bios.bin', 1048576)
  ,@('work\isolated_xemu_launch_001\instance\mcpx.bin', 512)
  ,@('work\isolated_xemu_launch_001\instance\eeprom.bin', 256)
  ,@('work\isolated_xemu_launch_001\instance\hdd.qcow2', 4521984)
  ,@('work\isolated_xemu_launch_001\instance\xemu.toml', 1497)
  ,@('work\isolated_xemu_launch_003\instance\bios.bin', 1048576)
  ,@('work\isolated_xemu_launch_003\instance\mcpx.bin', 512)
  ,@('work\isolated_xemu_launch_003\instance\eeprom.bin', 256)
  ,@('work\isolated_xemu_launch_003\instance\hdd.qcow2', 4521984)
  ,@('work\isolated_xemu_launch_003\instance\xemu.toml', 1497)
)
$freed = 0
foreach ($t in $targets) {
  if ($t[0] -like '*isolated_en_trial_005*') { L "REFUSED $($t[0])"; continue }
  $p = Join-Path $R $t[0]; $size = [int64]$t[1]
  if (-not (Test-Path -LiteralPath $p -PathType Leaf)) { L "SKIP_MISSING $($t[0])"; continue }
  $it = Get-Item -LiteralPath $p
  if ($it.Length -ne $size) { L "SKIP_SIZE_MISMATCH $($t[0]) actual=$($it.Length) expected=$size"; continue }
  try { $it.IsReadOnly = $false; Remove-Item -LiteralPath $p -Force -ErrorAction Stop; $freed += $size; L "DELETED $($t[0]) $size" }
  catch { L "FAILED $($t[0]) $($_.Exception.Message)" }
}
L ("FREED_BYTES $freed")
L ("END " + (Get-Date -Format o))
