$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$Python = Join-Path (Split-Path $PSScriptRoot -Parent) ".venv\Scripts\python.exe"
if (-not (Test-Path $Python)) {
    $Python = (Get-Command python).Source
}

& $Python -m pip install -r requirements.txt
& $Python -m PyInstaller --noconfirm --clean --onefile --windowed `
    --name GameLibrary `
    --add-data "assets;assets" `
    --collect-all customtkinter `
    --collect-all matplotlib `
    --collect-all psycopg2 `
    __main__.py

Write-Host "Executable created at: $PSScriptRoot\dist\GameLibrary.exe"