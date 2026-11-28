$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new()
$root = [IO.Path]::GetFullPath('G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos')
$build = [IO.Path]::GetFullPath((Join-Path $root 'build'))
$out = [IO.Path]::GetFullPath($PSScriptRoot)
$approval = 'User approved permanent deletion of exactly 15 prior trial ISO files after disclosure of 52.2GB and no Recycle Bin. ISO015, original, saves, sources and verification records must remain.'
$names = @(
 'poc_hangul_001\KungFuChaos_HangulGlyph_PoC_001.iso',
 'poc_menu_001\KungFuChaos_UI63_Dev_001.iso',
 'poc_menu_002\KungFuChaos_UI63_Dev_002.iso',
 'poc_menu_003\KungFuChaos_UI63_Dev_003.iso',
 'poc_ui_667_004\KungFuChaos_UI667_Dev_004.iso',
 'poc_integrated_1010_005\KungFuChaos_Integrated1010_Spacing2_Dev_005.iso',
 'poc_integrated_1010_006\KungFuChaos_Integrated1010_Spacing2_Loading_Dev_006.iso',
 'poc_integrated_1010_007\KungFuChaos_Integrated1010_Spacing2_Loading_Locked_Dev_007.iso',
 'poc_integrated_1010_008\KungFuChaos_Integrated1010_Loading_Locked_HUD11_Dev_008.iso',
 'poc_integrated_1010_009\KungFuChaos_Integrated1010_Loading_Locked_HUD11_MovieGrades5_Dev_009.iso',
 'poc_integrated_1010_010\KungFuChaos_Integrated1010_Loading_Locked_HUD57_Dev_010.iso',
 'poc_integrated_1010_011\KungFuChaos_Integrated1010_HUD62_FallbackPNG_Dev_011.iso',
 'poc_integrated_1010_012\KungFuChaos_Integrated1010_HUD64_BioNames9_Dev_012.iso',
 'poc_integrated_1010_013\KungFuChaos_Integrated1010_HUD64_BioNames9_Exit2_Dev_013.iso',
 'poc_integrated_1014_014\KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_Dev_014.iso'
)
$sizes = @(3478323200,3482789888,3482789888,3480836096,3482265600) + @(3482644480) * 10
$protectedPaths = @(
 (Join-Path $root 'original\Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'),
 (Join-Path $build 'poc_integrated_1014_015\KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_015.iso')
)
function Write-NewJson($path, $obj) {
 $bytes = [Text.Encoding]::UTF8.GetBytes(($obj | ConvertTo-Json -Depth 12) + "`n")
 $f = [IO.File]::Open($path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
 try { $f.Write($bytes,0,$bytes.Length) } finally { $f.Dispose() }
}
function File-State($path) {
 $i = Get-Item -LiteralPath $path
 return [ordered]@{path=$i.FullName;bytes=$i.Length;mtime_utc=$i.LastWriteTimeUtc.ToString('o');attributes=[int]$i.Attributes}
}
if (Test-Path -LiteralPath (Join-Path $out 'BEFORE.json')) { throw 'Already prepared or attempted. Inspect existing results before any retry.' }
if (($names | Select-Object -Unique).Count -ne 15) { throw 'Wrong or duplicate target count.' }
foreach ($dir in @('G:\','G:\Downloads','G:\Downloads\Korean Traslate Project','G:\Downloads\Korean Traslate Project\Games',$root,$build)) {
 $i = Get-Item -LiteralPath $dir
 if ($i.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "Reparse ancestor: $dir" }
}
$targets = @()
for ($n=0; $n -lt $names.Count; $n++) {
 $p = [IO.Path]::GetFullPath((Join-Path $build $names[$n]))
 if (!$p.StartsWith($build+'\',[StringComparison]::OrdinalIgnoreCase) -or $p -in $protectedPaths) { throw 'Target outside exact build scope or protected.' }
 $i = Get-Item -LiteralPath $p
 $d = Get-Item -LiteralPath $i.DirectoryName
 if ($i.PSIsContainer -or $i.Extension -ne '.iso' -or $i.Length -ne $sizes[$n] -or ($i.Attributes -band [IO.FileAttributes]::ReparsePoint) -or ($d.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw "Target identity or type mismatch: $p" }
 $targets += File-State $p
}
$total = [long]0
foreach ($t in $targets) { $total += [long]$t['bytes'] }
if ($total -ne 52233449472) { throw "Unexpected total: $total" }
$allOld = @(Get-ChildItem -LiteralPath $build -Recurse -File -Filter '*.iso' | Where-Object FullName -NotIn $protectedPaths)
if ((($allOld.FullName | Sort-Object) -join "`n") -ne (($targets.path | Sort-Object) -join "`n")) { throw 'Build ISO population differs from exact approved set.' }
$protected = @($protectedPaths | ForEach-Object { File-State $_ })
$records = @(Get-ChildItem -LiteralPath $build -Recurse -File | Where-Object Extension -ne '.iso' | ForEach-Object {
 [ordered]@{path=$_.FullName;bytes=$_.Length;sha256=(Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant()}
})
$freeBefore = (Get-Volume -DriveLetter G).SizeRemaining
Write-NewJson (Join-Path $out 'BEFORE.json') ([ordered]@{utc=[DateTime]::UtcNow.ToString('o');approval=$approval;targets=$targets;total_bytes=$total;protected_iso_metadata=$protected;preserved_build_records=$records;free_bytes=$freeBefore})

# Exact per-file operation only; no recursive delete, Force, ACL edits, settings or elevation.
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class ExclusiveIsoCheck {
 [DllImport("kernel32.dll", CharSet=CharSet.Unicode, SetLastError=true)] static extern IntPtr CreateFileW(string n,uint a,uint s,IntPtr q,uint c,uint f,IntPtr t);
 [DllImport("kernel32.dll")] static extern bool CloseHandle(IntPtr h);
 public static int Check(string p) {
  IntPtr h=CreateFileW(p,0x10000,0,IntPtr.Zero,3,0x00200080,IntPtr.Zero);
  if(h==new IntPtr(-1)) return Marshal.GetLastWin32Error();
  CloseHandle(h); return 0;
 }
}
'@
$deleted = @()
$failures = @()
foreach ($t in $targets) {
 $now = File-State $t.path
 if ($now.bytes -ne $t.bytes -or $now.mtime_utc -ne $t.mtime_utc -or $now.attributes -ne $t.attributes) { $failures += [ordered]@{path=$t.path;reason='Identity changed before deletion';deleted=$false}; break }
 $errorCode = [ExclusiveIsoCheck]::Check($t.path)
 if ($errorCode -ne 0) { $failures += [ordered]@{path=$t.path;reason='Exclusive DELETE-access preflight failed; file may be open or permission denied';win32_error=$errorCode;deleted=$false}; break }
 try {
  Remove-Item -LiteralPath $t.path -ErrorAction Stop
  if (Test-Path -LiteralPath $t.path) { throw 'Still exists after remove.' }
  $deleted += $t
  Write-NewJson (Join-Path $out ('deleted_'+('{0:d2}' -f $deleted.Count)+'.json')) ([ordered]@{utc=[DateTime]::UtcNow.ToString('o');path=$t.path;bytes=$t.bytes;absent=$true})
 } catch {
  $failures += [ordered]@{path=$t.path;reason=$_.Exception.Message;exists_after=(Test-Path -LiteralPath $t.path)}
  break
 }
}
$protectedAfter = @($protectedPaths | ForEach-Object { File-State $_ })
for ($n=0; $n -lt $protected.Count; $n++) {
 foreach ($k in @('path','bytes','mtime_utc','attributes')) { if ($protected[$n][$k] -ne $protectedAfter[$n][$k]) { throw "Protected metadata changed: $k" } }
}
foreach ($r in $records) {
 $i = Get-Item -LiteralPath $r.path
 if ($i.Length -ne $r.bytes -or (Get-FileHash -LiteralPath $r.path -Algorithm SHA256).Hash.ToLowerInvariant() -ne $r.sha256) { throw "Preserved build record changed: $($r.path)" }
}
$remaining = @(Get-ChildItem -LiteralPath $build -Recurse -File -Filter '*.iso' | ForEach-Object {File-State $_.FullName})
$freeAfter = (Get-Volume -DriveLetter G).SizeRemaining
$deletedBytes = [long]0
foreach ($t in $deleted) { $deletedBytes += [long]$t['bytes'] }
$result = [ordered]@{utc=[DateTime]::UtcNow.ToString('o');deleted_count=$deleted.Count;deleted_bytes=$deletedBytes;failures=$failures;remaining_build_iso=$remaining;protected_iso_metadata_unchanged=$true;preserved_build_record_count=$records.Count;all_build_record_hashes_unchanged=$true;free_before=$freeBefore;free_after=$freeAfter;free_delta=$freeAfter-$freeBefore;admin_elevation_used=$false;no_hdd_or_eeprom_access=$true;no_ui_actions=$true;restore_note='Permanently deleted by explicit approval; historical build scripts needing these ISO comparison inputs will require regeneration, not silent recreation.'}
Write-NewJson (Join-Path $out 'RESULT.json') $result
$result | ConvertTo-Json -Depth 8
if ($failures.Count -gt 0) { exit 2 }
