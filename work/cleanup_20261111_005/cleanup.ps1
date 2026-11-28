# One-shot cleanup approved by the user on 2026-11-11 (local session):
#   read-only backup of H:\xemu-win-release\xbox_hdd.qcow2. The user confirmed the H: original is intact,
#   so this backup copy is no longer needed. H: is NOT read or hashed here (protected boundary).
# The ACTIVE save HDD (current_cache_cleanup_001\xbox_hdd_cache_excluded.qcow2, referenced by xemu.toml) is kept.
$ErrorActionPreference = 'Continue'
$R = 'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos'
$Log = Join-Path $R 'work\cleanup_20261111_005\CLEANUP_LOG.txt'
if (Test-Path -LiteralPath $Log) { Write-Host 'ALREADY_RUN'; exit 1 }
function L($m) { Add-Content -LiteralPath $Log -Value $m -Encoding UTF8; Write-Host $m }
L ("START " + (Get-Date -Format o))
$active = Join-Path $R 'work\current_cache_cleanup_001\xbox_hdd_cache_excluded.qcow2'
if (-not (Test-Path -LiteralPath $active -PathType Leaf)) { L 'ABORT: active save HDD missing; nothing deleted'; exit 2 }
L ("KEEP active save HDD present (" + (Get-Item -LiteralPath $active).Length + " bytes)")
$targets = @()
$targets += ,@('work\current_cache_cleanup_001\xbox_hdd_original_backup.qcow2', 1542979584)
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
