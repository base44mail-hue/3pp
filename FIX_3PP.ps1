# 3++ ULTIMATE REPAIR & INSTALLER
# This script fixes common issues like "Restricted" execution policy and missing profiles.

Write-Host "--- 3++ Repair Tool ---" -ForegroundColor Cyan

# 1. Fix Execution Policy for the current session and user
Write-Host "Step 1: Unlocking PowerShell..." -ForegroundColor White
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser -Force
Write-Host "Success: PowerShell is now unlocked for 3++!" -ForegroundColor Green

# 2. Ensure C:\3pp exists and is populated
$homeDir = "C:\3pp"
if (-not (Test-Path $homeDir)) {
    Write-Host "Step 2: Creating home directory at $homeDir..." -ForegroundColor White
    New-Item -Path $homeDir -ItemType Directory -Force | Out-Null
}

# 3. Copy files from current directory to C:\3pp
$currentDir = Get-Location
Write-Host "Step 3: Copying files to $homeDir..." -ForegroundColor White
$filesToCopy = @("3pp.py", "ThreePlusPlus.psm1", "3pp.bat")
foreach ($file in $filesToCopy) {
    if (Test-Path (Join-Path $currentDir $file)) {
        Copy-Item (Join-Path $currentDir $file) (Join-Path $homeDir $file) -Force
        Write-Host "  -> Copied $file" -ForegroundColor Gray
    }
}

# 4. Configure PowerShell Profile
Write-Host "Step 4: Configuring your PowerShell Profile..." -ForegroundColor White
$profilePath = $PROFILE
$profileDir = Split-Path -Parent $profilePath
if (-not (Test-Path $profileDir)) {
    New-Item -Path $profileDir -ItemType Directory -Force | Out-Null
}
if (-not (Test-Path $profilePath)) {
    New-Item -Path $profilePath -ItemType File -Force | Out-Null
}

$modulePath = "C:\3pp\ThreePlusPlus.psm1"
$importLine = "Import-Module `"$modulePath`" -Force"

if ((Get-Content $profilePath) -notcontains $importLine) {
    Add-Content -Path $profilePath -Value "`n# --- 3++ Global Language Module ---`n$importLine`n# ------------------------------------"
    Write-Host "Success: 3++ added to your profile!" -ForegroundColor Green
} else {
    Write-Host "3++ was already in your profile." -ForegroundColor Yellow
}

# 5. Load the module right now
Write-Host "Step 5: Loading 3++ into current session..." -ForegroundColor White
Import-Module $modulePath -Force

Write-Host "`n--- REPAIR COMPLETE! ---" -ForegroundColor Cyan
Write-Host "You can now type '3pp' or '3ppc' to start coding!" -ForegroundColor Green
Write-Host "If it still doesn't work, RESTART PowerShell." -ForegroundColor Yellow
