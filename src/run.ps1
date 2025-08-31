# Script to run the full pipeline: setup, ETL, model training, and prediction

Write-Host "Running setup.ps1 to install dependencies..." -ForegroundColor Cyan
powershell -ExecutionPolicy Bypass -File .\setup.ps1

Write-Host "Running ETL pipeline (run_etl.ps1)..." -ForegroundColor Cyan
powershell -ExecutionPolicy Bypass -File .\run_etl.ps1

Write-Host "Running neural_network.py to train the model..." -ForegroundColor Cyan
python .\neural_network.py
if ($LASTEXITCODE -ne 0) {
    Write-Error "neural_network.py execution failed. Aborting pipeline."
    exit 1
}

Write-Host "Running predict.py to demonstrate prediction..." -ForegroundColor Cyan
python .\predict.py
if ($LASTEXITCODE -ne 0) {
    Write-Error "predict.py execution failed. Aborting pipeline."
    exit 1
}

Write-Host "All steps completed successfully!" -ForegroundColor Green
