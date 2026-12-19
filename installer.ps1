# Installe Murmure léger pour l'utilisateur courant, sans droits d'administrateur.
# À lancer depuis l'archive extraite. Une nouvelle exécution met à jour l'application ;
# les réglages et la clé Azure sont conservés.
$ErrorActionPreference = "Stop"
$source = Join-Path $PSScriptRoot "MurmureLeger"
$target = Join-Path $env:LOCALAPPDATA "Programs\MurmureLeger"
$exe = Join-Path $target "MurmureLeger.exe"
$log = Join-Path $env:APPDATA "MurmureLeger\murmure-leger.log"
if (-not (Test-Path (Join-Path $source "MurmureLeger.exe"))) {
    throw "MurmureLeger.exe absent : lancer ce script depuis l'archive Murmure-leger-windows.zip extraite."
}

# 1. Application
$running = Get-Process MurmureLeger -ErrorAction SilentlyContinue
if ($running) { $running | Stop-Process -Force; $running | Wait-Process -Timeout 10 -ErrorAction SilentlyContinue }
if (Test-Path $target) { Remove-Item $target -Recurse -Force }
New-Item -ItemType Directory -Force (Split-Path $target) | Out-Null
Copy-Item $source $target -Recurse
Write-Host "[1/4] Application copiée dans $target"

# 2. Consigne lue par Claude Code
& (Join-Path $PSScriptRoot "ajouter-consigne.ps1")
Write-Host "[2/4] Consigne en place"

# 3. Démarrage avec Windows
$p = Start-Process $exe -ArgumentList "--demarrage-auto" -Wait -PassThru
if ($p.ExitCode -ne 0) { throw "Démarrage avec Windows : échec, voir $log" }
Write-Host "[3/4] Démarrage avec Windows activé"

# 4. Lancement, confirmé par une nouvelle ligne du journal
function Get-StartCount { if (Test-Path $log) { @(Select-String -Path $log -Pattern "lecture\] d.marr.e").Count } else { 0 } }
$before = Get-StartCount
Start-Process $exe -WorkingDirectory $target
$ok = $false
foreach ($i in 1..120) { if ((Get-StartCount) -gt $before) { $ok = $true; break }; Start-Sleep -Milliseconds 250 }
if (-not $ok) { throw "L'application n'a pas démarré, voir $log" }
Write-Host "[4/4] Application lancée"
Write-Host "INSTALLATION REUSSIE" -ForegroundColor Green
Write-Host "Journal : $log"
