
# Script to install required project dependencies
Write-Host "Checking Python installation..."

# Check if Python is installed
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
	Write-Host "Python is not installed. Downloading and installing Python..."
	$pythonInstaller = "python-installer.exe"
	$pythonUrl = "https://www.python.org/ftp/python/3.11.8/python-3.11.8-amd64.exe"
	Invoke-WebRequest -Uri $pythonUrl -OutFile $pythonInstaller
	Write-Host "Running Python installer..."
	Start-Process -FilePath $pythonInstaller -ArgumentList "/quiet InstallAllUsers=1 PrependPath=1" -Wait
	Remove-Item $pythonInstaller
	Write-Host "Python installed."
} else {
	Write-Host "Python is already installed."
}

# Check if pip is installed
if (-not (Get-Command pip -ErrorAction SilentlyContinue)) {
	Write-Host "pip is not installed. You may need to restart the terminal or install pip manually."
	exit 1
}

Write-Host "Installing Python dependencies..."
pip3 install azure-storage-blob python-dotenv streamlit pandas scikit-learn joblib
Write-Host "Dependencies installed."
