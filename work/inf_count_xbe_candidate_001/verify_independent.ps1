# Independent verifier: uses .NET SHA1, not Python builder functions.
$ErrorActionPreference='Stop'
$d=$PSScriptRoot
$r=Split-Path (Split-Path $d -Parent) -Parent
$source=[IO.File]::ReadAllBytes((Join-Path $r 'extracted\disc\default.xbe'))
$final=[IO.File]::ReadAllBytes((Join-Path $d 'default.development.xbe'))
if($source.Length -ne $final.Length){throw 'Size mismatch'}
if((Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $r 'extracted\disc\default.xbe')).Hash.ToLower() -ne 'ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'){throw 'Source mismatch'}
$base=[BitConverter]::ToUInt32($final,0x104)
$count=[BitConverter]::ToUInt32($final,0x11c)
$table=[BitConverter]::ToUInt32($final,0x120)-$base
if($count -ne 15){throw 'Section count'}
$sections=@()
for($i=0;$i -lt $count;$i++){
 $h=$table+56*$i
 $off=[BitConverter]::ToUInt32($final,$h+12);$size=[BitConverter]::ToUInt32($final,$h+16)
 if([long]$off+$size -gt $final.Length){throw 'Range'}
 $stream=[IO.MemoryStream]::new()
 $lengthBytes=[BitConverter]::GetBytes([uint32]$size)
 $stream.Write($lengthBytes,0,4);$stream.Write($final,$off,$size);$stream.Position=0
 $sha=[Security.Cryptography.SHA1]::Create();$digest=$sha.ComputeHash($stream);$sha.Dispose();$stream.Dispose()
 for($j=0;$j -lt 20;$j++){if($digest[$j] -ne $final[$h+36+$j]){throw 'Digest mismatch'}}
 $sections+=@{index=$i;digest=[Convert]::ToHexString($digest).ToLower();offset=$h+36}
}
$changed=[Collections.Generic.List[int]]::new()
for($i=0;$i -lt $source.Length;$i++){
 if($source[$i] -ne $final[$i]){
  if(-not (($i -ge 0x390 -and $i -lt 0x3a4) -or ($i -ge 0x126722 -and $i -lt 0x126747))){throw 'Unregistered difference'}
  $changed.Add($i)
 }
}
if($changed.Count -ne 53){throw 'Difference count'}
$unit=[Convert]::ToHexString($final[0x126722..0x126746]).ToLower()
if($unit -ne '31c9894b0489f039e8731a9090906683380d750a668378020a7503ff430483c00239e872e9'){throw 'Code mismatch'}
$result=@{result='PASS';method='Independent .NET SHA1 section verification and complete byte comparison';sections=$sections;changed_offsets=$changed.ToArray();output_sha256=(Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $d 'default.development.xbe')).Hash.ToLower();signature_bytes_preserved=$true;game_run=$false}
$json=($result|ConvertTo-Json -Depth 8)
$dest=Join-Path $d 'independent_verification.json'
if(Test-Path -LiteralPath $dest){throw 'Preserve existing evidence'}
[IO.File]::WriteAllText($dest,$json,[Text.UTF8Encoding]::new($false))
Write-Output 'PASS: 15 section digests; 53 changed bytes in only two allowed ranges; exact final code.'
