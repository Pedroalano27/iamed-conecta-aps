<#
.SYNOPSIS
    Derruba os containers do Jitsi Meet local do AcolheAPS sem apagar as configuracoes.
.DESCRIPTION
    Executa 'docker compose down' na pasta base\infra\jitsi\docker-jitsi-meet\.
    Compativel com Windows PowerShell 5.1. Nao interativo (sem Read-Host).
.EXAMPLE
    powershell -ExecutionPolicy Bypass -File base\infra\jitsi\derrubar_jitsi.ps1
#>

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$scriptDir = $PSScriptRoot
$jitsiDir = Join-Path $scriptDir 'docker-jitsi-meet'
$composeFile = Join-Path $jitsiDir 'docker-compose.yml'

function Invoke-Docker {
    param(
        [Parameter(Mandatory = $true)]
        [string[]]$Arguments,
        [switch]$Silent
    )
    $anterior = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        if ($Silent) {
            $saida = & docker @Arguments 2>&1
            return [pscustomobject]@{ ExitCode = $LASTEXITCODE; Output = $saida }
        } else {
            & docker @Arguments
            return [pscustomobject]@{ ExitCode = $LASTEXITCODE; Output = @() }
        }
    } finally {
        $ErrorActionPreference = $anterior
    }
}

if (-not (Test-Path $composeFile)) {
    Write-Host "[AcolheAPS Jitsi] Pasta docker-jitsi-meet ainda nao existe em $jitsiDir. Nada para derrubar."
    exit 0
}

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Host "[ERRO] Docker nao encontrado no PATH." -ForegroundColor Red
    exit 1
}

$dockerInfo = Invoke-Docker -Arguments @('info') -Silent
if ($dockerInfo.ExitCode -ne 0) {
    Write-Host "[ERRO] Docker Desktop parece estar parado. Abra o Docker Desktop e tente novamente." -ForegroundColor Red
    exit 1
}

Push-Location $jitsiDir
try {
    Write-Host "[AcolheAPS Jitsi] Executando 'docker compose down' em $jitsiDir..."
    $res = Invoke-Docker -Arguments @('compose', 'down')
    if ($res.ExitCode -ne 0) {
        Write-Host "[ERRO] 'docker compose down' falhou (codigo $($res.ExitCode))." -ForegroundColor Red
        exit $res.ExitCode
    }
} finally {
    Pop-Location
}

Write-Host "[AcolheAPS Jitsi] Containers encerrados. O .env e a pasta config/ foram preservados." -ForegroundColor Green
