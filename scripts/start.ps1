Write-Host "================================="
Write-Host " Currency Exchange API"
Write-Host "================================="

if (!(Test-Path "../venv")) {
    Write-Host "Virtual environment not found!"
    exit
}

Write-Host "Activating virtual environment..."
& "../venv/Scripts/Activate.ps1"

Write-Host "Installing dependencies..."
pip install -r ../requirements.txt

Write-Host "Starting server..."
python -m uvicorn app.main:app --reload