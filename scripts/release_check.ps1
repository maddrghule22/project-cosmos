$ErrorActionPreference = "Stop"
Write-Host "=== COSMOS Release Verification ==="
& .venv\Scripts\python.exe --version
& .venv\Scripts\python.exe -m pytest tests/validation tests/evaluation tests/algorithm tests/backend tests/integration -q
Push-Location app\frontend
npm run build
Pop-Location
Write-Host "=== Release Verification Passed ==="
