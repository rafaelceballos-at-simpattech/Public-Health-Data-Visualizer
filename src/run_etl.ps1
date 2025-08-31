# Script to run the ETL pipeline in the correct order.

Write-Host "Starting ETL pipeline..." -ForegroundColor Green

# --- Step 1: Process death data ---
Write-Host "`n[STEP 1/2] Running etl_defunciones.py to process death data..."
python .\etl_defunciones.py

if ($LASTEXITCODE -ne 0) {
    Write-Error "etl_defunciones.py execution failed. Aborting pipeline."
    exit 1
}
Write-Host "[STEP 1/2] Death data processing completed." -ForegroundColor Green

# --- Step 2: Merge processed data ---
Write-Host "`n[STEP 2/2] Running etl_merge_data.py to merge data..."
python .\etl_merge_data.py

if ($LASTEXITCODE -ne 0) {
    Write-Error "etl_merge_data.py execution failed. Aborting pipeline."
    exit 1
}
Write-Host "[STEP 2/2] Data merge completed." -ForegroundColor Green

Write-Host "`nETL pipeline finished successfully." -ForegroundColor Cyan