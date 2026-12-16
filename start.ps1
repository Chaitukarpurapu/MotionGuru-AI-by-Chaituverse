# MotionGuru AI by Chaituverse — Launch Backend API & Next.js Studio
$ErrorActionPreference = "Stop"

Write-Host "Starting MotionGuru FastAPI Backend on http://127.0.0.1:8000 ..." -ForegroundColor Cyan
$api = Start-Process -FilePath ".\.venv\Scripts\python.exe" -ArgumentList "-m", "motionguru", "api", "--port", "8000" -PassThru

Write-Host "Starting MotionGuru Next.js Studio on http://127.0.0.1:3000 ..." -ForegroundColor Cyan
Push-Location apps\web
try {
    cmd /c npm run dev
} finally {
    Pop-Location
    if ($api -and -not $api.HasExited) {
        Stop-Process -Id $api.Id -Force
    }
}
