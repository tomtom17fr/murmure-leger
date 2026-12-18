# Ajoute la consigne de lecture vocale au CLAUDE.md personnel de Claude Code.
$ErrorActionPreference = "Stop"
$dir = if ($env:CLAUDE_CONFIG_DIR) { $env:CLAUDE_CONFIG_DIR } else { Join-Path $env:USERPROFILE ".claude" }
$file = Join-Path $dir "CLAUDE.md"
$utf8 = New-Object System.Text.UTF8Encoding($false)
$rule = [IO.File]::ReadAllText((Join-Path $PSScriptRoot "consigne-claude.md"), $utf8)
$old = ""
if (Test-Path $file) {
    $old = [IO.File]::ReadAllText($file, $utf8)
    if ($old.Contains("## Lecture vocale (Murmure léger)")) {
        Write-Host "La consigne est déjà présente dans $file"
        exit 0
    }
    $copy = "$file.$(Get-Date -Format yyyyMMdd-HHmmss).bak"
    Copy-Item $file $copy
    Write-Host "Copie de l'ancien fichier : $copy"
    $old = $old.TrimEnd() + "`r`n`r`n"
}
New-Item -ItemType Directory -Force $dir | Out-Null
[IO.File]::WriteAllText($file, $old + $rule, $utf8)
Write-Host "Consigne ajoutée à $file" -ForegroundColor Green
