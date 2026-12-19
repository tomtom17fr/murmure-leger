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

# Archive à publier : application, installation et consigne pour Claude.
$pack = ".\dist\Murmure-leger"
if (Test-Path $pack) { Remove-Item $pack -Recurse -Force }
New-Item -ItemType Directory $pack | Out-Null
Copy-Item .\dist\MurmureLeger $pack -Recurse
Copy-Item .\installer.ps1, .\ajouter-consigne.ps1, .\consigne-claude.md, .\INSTALLATION-PAR-CLAUDE.md $pack
Compress-Archive $pack .\dist\Murmure-leger-windows.zip -Force
Write-Host "Archive : $PSScriptRoot\dist\Murmure-leger-windows.zip" -ForegroundColor Green
Write-Host "Application générée : $PSScriptRoot\dist\MurmureLeger\MurmureLeger.exe" -ForegroundColor Green
