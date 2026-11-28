# One-shot cleanup approved by the user on 2026-11-11 (local session):
#   A  consumed trial 006 instance copies (7 files)
#   B1 ISO018 build ISO (not selected; ISO017 is the product baseline)
#   B2 four intermediate *_i420.yuv renders tied to the ISO018/JamBanner/NC-intro verification records
# Deletes ONLY the exact paths below, and only when the file exists with the exact expected size.
# Records, markers, logs and code stay.
$ErrorActionPreference = 'Continue'
$R = 'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos'
$Log = Join-Path $R 'work\cleanup_20261111_004\CLEANUP_LOG.txt'
if (Test-Path -LiteralPath $Log) { Write-Host 'ALREADY_RUN'; exit 1 }
function L($m) { Add-Content -LiteralPath $Log -Value $m -Encoding UTF8; Write-Host $m }
L ("START " + (Get-Date -Format o))
$keep = Join-Path $R 'build\poc_integrated_1014_017\KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_017.iso'
if (-not (Test-Path -LiteralPath $keep) -or (Get-Item -LiteralPath $keep).Length -ne 3486926848) { L 'ABORT: build ISO017 missing or wrong size; nothing deleted'; exit 2 }
L 'KEEP build ISO017 present (3486926848 bytes)'
$orig = Join-Path $R 'original\Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'
if (-not (Test-Path -LiteralPath $orig) -or (Get-Item -LiteralPath $orig).Length -ne 3478323200) { L 'ABORT: original ISO missing or wrong size; nothing deleted'; exit 3 }
L 'KEEP original ISO present (3478323200 bytes)'
$targets = @()
$targets += ,@('work\isolated_en_trial_006\instance\selected017.iso', 3486926848)
$targets += ,@('work\isolated_en_trial_006\instance\xemu.exe', 22258780)
$targets += ,@('work\isolated_en_trial_006\instance\hdd.qcow2', 58458112)
$targets += ,@('work\isolated_en_trial_006\instance\bios.bin', 1048576)
$targets += ,@('work\isolated_en_trial_006\instance\mcpx.bin', 512)
$targets += ,@('work\isolated_en_trial_006\instance\eeprom.bin', 256)
$targets += ,@('work\isolated_en_trial_006\instance\xemu.toml', 1476)
$targets += ,@('build\poc_integrated_1014_018\KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_JamBanner_Dev_018.iso', 3488116736)
$targets += ,@('work\jambanner_native_wmv_candidate_001\corrected_limited_i420.yuv', 96307200)
$targets += ,@('work\jambanner_native_wmv_candidate_001\rendered_i420.yuv', 96307200)
$targets += ,@('work\nc_intro_microsoft_independent_verify_001\independently_rendered_i420.yuv', 244823040)
$targets += ,@('work\nc_intro_microsoft_wmv_candidate_001\rendered_i420.yuv', 244823040)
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
