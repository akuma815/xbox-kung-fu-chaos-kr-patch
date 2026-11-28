[CmdletBinding()]
param(
    [string]$SourceImage = $env:KFC_SOURCE_IMAGE
)
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$profilePath = Join-Path $projectRoot 'workspace/config/source_profile.json'
$profile = Get-Content -LiteralPath $profilePath -Raw -Encoding UTF8 | ConvertFrom-Json
if ($profile.schema_version -ne 1 -or $profile.source.sha256 -notmatch '^[a-f0-9]{64}$' -or [long]$profile.source.size_bytes -le 0) {
    throw 'Invalid source profile. No source file was modified.'
}
if ([string]::IsNullOrWhiteSpace($SourceImage)) {
    $localPath = Join-Path $projectRoot 'workspace/config/paths.local.json'
    if (-not (Test-Path -LiteralPath $localPath -PathType Leaf)) {
        throw 'Provide -SourceImage, KFC_SOURCE_IMAGE, or workspace/config/paths.local.json.'
    }
    $local = Get-Content -LiteralPath $localPath -Raw -Encoding UTF8 | ConvertFrom-Json
    $SourceImage = [string]$local.source_image
}
if ([string]::IsNullOrWhiteSpace($SourceImage)) { throw 'Source image path is empty.' }
if (-not [System.IO.Path]::IsPathRooted($SourceImage)) { $SourceImage = Join-Path $projectRoot $SourceImage }
$item = Get-Item -LiteralPath $SourceImage
if ($item.PSIsContainer -or $item.Length -ne [long]$profile.source.size_bytes) {
    throw 'Source size mismatch. Survey baseline was not verified; no file was modified.'
}
$actualHash = (Get-FileHash -LiteralPath $item.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
if ($actualHash -ne $profile.source.sha256) {
    throw 'Source SHA-256 mismatch. Survey baseline was not verified; no file was modified.'
}
[ordered]@{
    result = 'PASS'
    check = 'source_identity_only'
    profile_id = $profile.profile_id
    profile_status = $profile.status
    size_bytes = $item.Length
    sha256 = $actualHash
    verified_utc = (Get-Date).ToUniversalTime().ToString('o')
    limitation = 'Does not establish supported revision, patch build, or runtime behavior.'
} | ConvertTo-Json
