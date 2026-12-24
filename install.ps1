# install.ps1 — Cross-harness installer for Biz Analyst Pro (Windows)
param(
    [ValidateSet("claude", "antigravity", "cursor", "codex", "gemini", "all")]
    [string]$Target = "claude"
)

$ErrorActionPreference = "Stop"
$Source = Join-Path $PSScriptRoot ".claude\skills\data-analysis"
if (-not (Test-Path $Source)) {
    Write-Error "Skill folder not found at $Source"
}

$Targets = @{
    claude      = Join-Path $env:USERPROFILE ".claude\skills\biz-analyst-pro"
    antigravity = Join-Path $env:USERPROFILE ".agents\skills\biz-analyst-pro"
    cursor      = Join-Path $PWD ".cursor\skills\biz-analyst-pro"
    codex       = Join-Path $env:USERPROFILE ".codex\skills\biz-analyst-pro"
    gemini      = Join-Path $env:USERPROFILE ".gemini\skills\biz-analyst-pro"
}

$Selected = if ($Target -eq "all") { $Targets.Keys } else { @($Target) }

foreach ($t in $Selected) {
    $dest = $Targets[$t]
    New-Item -ItemType Directory -Force -Path (Split-Path $dest -Parent) | Out-Null
    if (Test-Path $dest) { Remove-Item -Recurse -Force $dest }
    Copy-Item -Recurse -Path $Source -Destination $dest
    Write-Host "[OK] Installed biz-analyst-pro -> $dest ($t)" -ForegroundColor Green
}
