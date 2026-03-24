# 3++ Global PowerShell Installer
# This script installs 3++ globally for the current user.

$scriptDir = $PSScriptRoot
if ($null -eq $scriptDir) { $scriptDir = Get-Location }
$3ppPy = Join-Path $scriptDir "3pp.py"
$pythonExe = (Get-Command python -ErrorAction SilentlyContinue).Source

if (-not $pythonExe) {
    Write-Host "Error: Python is not installed or not in your PATH." -ForegroundColor Red
    exit
}

# 1. Add to User PATH for CMD and general use
$currentPath = [Environment]::GetEnvironmentVariable("PATH", "User")
if ($currentPath -notlike "*$scriptDir*") {
    $newPath = "$currentPath;$scriptDir"
    [Environment]::SetEnvironmentVariable("PATH", $newPath, "User")
    Write-Host "Added $scriptDir to User PATH." -ForegroundColor Green
}

# 2. Add to PowerShell Profile for native functions and cmdlets
$profilePath = $PROFILE
if (-not (Test-Path $profilePath)) {
    New-Item -Path $profilePath -ItemType File -Force | Out-Null
}

$modulePath = Join-Path $scriptDir "ThreePlusPlus.psm1"

$functionContent = @"

# --- 3++ Global Language Command (Cmdlet) ---
Import-Module "$modulePath" -Force
# --------------------------------------------
"@

if ((Get-Content $profilePath) -notcontains "Import-Module `"$modulePath`"") {
    Add-Content -Path $profilePath -Value $functionContent
    Write-Host "3++ Cmdlets added to PowerShell Profile ($profilePath)." -ForegroundColor Green
}

Write-Host "`nInstallation Successful!" -ForegroundColor Green
Write-Host "1. RESTART your terminal (CMD or PowerShell)." -ForegroundColor Cyan
Write-Host "2. Type '3pp' to start coding!" -ForegroundColor White
