param([switch]$ParentConfirmed003SafelyClosed)
$ErrorActionPreference = 'Stop'
if (-not $ParentConfirmed003SafelyClosed) { throw 'Blocked: explicit parent confirmation that003 is safely closed is required.' }
if (Get-Process -Name xemu -ErrorAction SilentlyContinue) { throw 'Blocked: an xemu instance is still running. Do not close it automatically.' }
$run = $PSScriptRoot
$env:TEMP = Join-Path $run 'temp'
$env:TMP = $env:TEMP
$argsText = '-config_path "' + (Join-Path $run 'xemu.toml') + '"'
$proc = Start-Process -FilePath 'H:\xemu-win-release\xemu.exe' -ArgumentList $argsText -WorkingDirectory $run -RedirectStandardOutput (Join-Path $run 'stdout.log') -RedirectStandardError (Join-Path $run 'stderr.log') -WindowStyle Normal -PassThru
@{ exe='H:\xemu-win-release\xemu.exe'; arguments=$argsText; pid=$proc.Id; started_utc=(Get-Date).ToUniversalTime().ToString('o') } | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $run 'launch.json') -Encoding UTF8
