<#
.SYNOPSIS
    Syncs all skills from ./skills into Antigravity's global skills directory (~/.gemini/config/skills).
#>
param(
    [string]$TargetDir = (Join-Path $env:USERPROFILE ".gemini\config\skills")
)

$ErrorActionPreference = "Stop"
$SourceDir = Join-Path $PSScriptRoot "skills"

if (-not (Test-Path $SourceDir)) {
    Write-Error "Skills directory not found at $SourceDir"
    exit 1
}

New-Item -ItemType Directory -Path $TargetDir -Force | Out-Null

$skills = Get-ChildItem -Path $SourceDir -Directory
foreach ($skill in $skills) {
    $dest = Join-Path $TargetDir $skill.Name
    if (Test-Path $dest) {
        Remove-Item -Path $dest -Recurse -Force
    }
    Copy-Item -Path $skill.FullName -Destination $dest -Recurse -Force
    Write-Host "Installed skill '$($skill.Name)' -> $dest"
}

Write-Host "`nDone. Installed $($skills.Count) skill(s)."
