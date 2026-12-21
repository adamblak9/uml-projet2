<#
.SYNOPSIS
    Genere les diagrammes PlantUML du projet (PNG et SVG) :
      - socle obligatoire (Q1 a Q10)        -> diagrams\
      - extension facultative (partie 8, IA) -> extension\diagrams\

.DESCRIPTION
    Pre-requis : Java 17+ (JRE ou JDK) disponible dans le PATH.
    Le fichier tools/plantuml.jar est deja fourni dans le projet.

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File scripts\generate-diagrams.ps1
        Regenere le socle (Q1 a Q10) dans diagrams\.

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File scripts\generate-diagrams.ps1 -Extension
        Regenere l'extension facultative (EXT01 a EXT08) dans extension\diagrams\.

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File scripts\generate-diagrams.ps1 -All -Format png
        Regenere le socle et l'extension, en PNG uniquement.
#>
param(
    [ValidateSet('png', 'svg', 'both')]
    [string]$Format = 'both',

    [switch]$Extension,

    [switch]$All
)

$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $PSScriptRoot
$jar  = Join-Path $root 'tools\plantuml.jar'

if (-not (Test-Path $jar)) { throw "PlantUML introuvable : $jar" }
if (-not (Get-Command java -ErrorAction SilentlyContinue)) {
    throw "Java est introuvable dans le PATH. Installez un JRE/JDK 17 ou superieur (https://adoptium.net)."
}

$targets = @()
if ($All -or -not $Extension) {
    $targets += [pscustomobject]@{
        Label = 'socle (Q1-Q10)'
        Src   = Join-Path $root 'plantuml'
        Out   = Join-Path $root 'diagrams'
    }
}
if ($All -or $Extension) {
    $targets += [pscustomobject]@{
        Label = 'extension IA (EXT01-EXT08)'
        Src   = Join-Path $root 'extension\plantuml'
        Out   = Join-Path $root 'extension\diagrams'
    }
}

$formats = switch ($Format) {
    'png'   { @('png') }
    'svg'   { @('svg') }
    default { @('png', 'svg') }
}

foreach ($t in $targets) {
    if (-not (Test-Path $t.Src)) { throw "Dossier de sources introuvable : $($t.Src)" }
    New-Item -ItemType Directory -Force -Path $t.Out | Out-Null

    $files = @(Get-ChildItem -Path $t.Src -Filter '*.puml' | ForEach-Object { $_.FullName })
    if ($files.Count -eq 0) { throw "Aucun fichier .puml trouve dans $($t.Src)" }

    foreach ($f in $formats) {
        Write-Host "==> [$($t.Label)] generation $($f.ToUpper()) ($($files.Count) sources)..."
        & java -jar $jar -charset UTF-8 "-t$f" -o $t.Out $files
        if ($LASTEXITCODE -ne 0) { throw "Erreur PlantUML lors de la generation au format $f ($($t.Label))." }
    }

    # PlantUML cree des fichiers .cmapx (images map HTML) inutiles ici
    Get-ChildItem -Path $t.Out -Filter '*.cmapx' -ErrorAction SilentlyContinue | Remove-Item -Force

    $nbPng = @(Get-ChildItem -Path $t.Out -Filter '*.png').Count
    $nbSvg = @(Get-ChildItem -Path $t.Out -Filter '*.svg').Count
    Write-Host "Termine [$($t.Label)] : $nbPng PNG et $nbSvg SVG dans $($t.Out)"
}
