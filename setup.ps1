# MotionGuru AI by Chaituverse — Windows Setup Script
$ErrorActionPreference = "Stop"

Write-Host "Setting up MotionGuru AI by Chaituverse..." -ForegroundColor Cyan
if (-not (Test-Path ".venv")) {
    python -m venv .venv
}

.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e ".[dev,vision]"

if (Test-Path "apps\web\package.json") {
    Write-Host "Installing Next.js studio dependencies..." -ForegroundColor Cyan
    Push-Location apps\web
    cmd /c npm install
    Pop-Location
}

Write-Host "Verifying FFmpeg and hardware profile..." -ForegroundColor Cyan
.\.venv\Scripts\motionguru.exe doctor
Write-Host "Setup complete! Run .\start.ps1 to launch API + Web Studio." -ForegroundColor Green
