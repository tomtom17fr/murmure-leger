# Génère dist\MurmureLeger\MurmureLeger.exe. Crée l'environnement Python au premier passage.
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
function Test-Exit($step) { if ($LASTEXITCODE -ne 0) { throw "$step : échec (code $LASTEXITCODE)" } }

$py = ".\.venv\Scripts\python.exe"
if (-not (Test-Path $py)) {
    python -m venv .venv
    Test-Exit "Création de l'environnement Python"
}
& $py -m pip install --disable-pip-version-check -r requirements.txt
Test-Exit "Installation des dépendances"

# Une application en cours d'exécution verrouille son propre fichier.
Get-Process MurmureLeger -ErrorAction SilentlyContinue | Stop-Process -Force

& $py -m PyInstaller --noconfirm --clean --windowed --name MurmureLeger `
    --icon assets\murmure.ico `
    --collect-all winrt `
    --hidden-import keyring.backends.Windows `
    --hidden-import pystray._win32 `
    run.pyw
Test-Exit "Génération"
Write-Host "Application générée : $PSScriptRoot\dist\MurmureLeger\MurmureLeger.exe" -ForegroundColor Green
