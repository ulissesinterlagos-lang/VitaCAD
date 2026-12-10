[CmdletBinding()]
param(
    [Parameter()]
    [string]$ProjectRoot = 'E:\Novo CAD pessoal\VitaCAD'
)

$ErrorActionPreference = 'Stop'
$KitRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$OverlayRoot = Join-Path $KitRoot 'overlay'

if (-not (Test-Path -LiteralPath $OverlayRoot -PathType Container)) {
    throw "Pasta overlay não encontrada: $OverlayRoot"
}
if (-not (Test-Path -LiteralPath $ProjectRoot -PathType Container)) {
    throw "Raiz do projeto não encontrada: $ProjectRoot"
}

$required = @('main.py', 'core', 'ui', 'model')
$missing = foreach ($item in $required) {
    if (-not (Test-Path -LiteralPath (Join-Path $ProjectRoot $item))) { $item }
}
if ($missing) {
    throw "A pasta informada não parece ser a raiz do VitaCAD. Itens ausentes: $($missing -join ', ')"
}

$sourceFiles = @(Get-ChildItem -LiteralPath $OverlayRoot -File -Recurse)
$conflicts = [System.Collections.Generic.List[string]]::new()

# Preflight completo: não copia nada se houver arquivo diferente no destino.
foreach ($source in $sourceFiles) {
    $relative = $source.FullName.Substring($OverlayRoot.Length).TrimStart([char[]]@('\', '/'))
    $destination = Join-Path $ProjectRoot $relative
    if (Test-Path -LiteralPath $destination -PathType Leaf) {
        $sourceHash = (Get-FileHash -LiteralPath $source.FullName -Algorithm SHA256).Hash
        $destinationHash = (Get-FileHash -LiteralPath $destination -Algorithm SHA256).Hash
        if ($sourceHash -ne $destinationHash) {
            $conflicts.Add($relative)
        }
    }
}

if ($conflicts.Count -gt 0) {
    Write-Host 'Instalação cancelada. Nenhum arquivo foi copiado.' -ForegroundColor Yellow
    Write-Host 'Existem destinos com conteúdo diferente:' -ForegroundColor Yellow
    $conflicts | ForEach-Object { Write-Host "  - $_" }
    Write-Host ''
    Write-Host 'Faça integração manual. Não sobrescreva seu AGENTS.md/opencode.jsonc/.opencode existente.'
    exit 2
}

foreach ($source in $sourceFiles) {
    $relative = $source.FullName.Substring($OverlayRoot.Length).TrimStart([char[]]@('\', '/'))
    $destination = Join-Path $ProjectRoot $relative
    if (-not (Test-Path -LiteralPath $destination -PathType Leaf)) {
        $parent = Split-Path -Parent $destination
        New-Item -ItemType Directory -Path $parent -Force | Out-Null
        Copy-Item -LiteralPath $source.FullName -Destination $destination
        Write-Host "Instalado: $relative"
    } else {
        Write-Host "Já existe e está idêntico: $relative"
    }
}

Write-Host ''
Write-Host 'Kit VitaCAD/OpenCode instalado sem sobrescrever arquivos.' -ForegroundColor Green
Write-Host "Abra: $ProjectRoot\ABRIR_OPENCODE.bat"
Write-Host 'O agente inicial será Plan. Leia docs\continuidade\INICIAR_SESSAO_OPENCODE.md.'
