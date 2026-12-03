<#
.SYNOPSIS
    Prepara e sobe o servidor Jitsi Meet local (docker-jitsi-meet) para o AcolheAPS.
.DESCRIPTION
    Idempotente e nao interativo (sem Read-Host), compativel com Windows PowerShell 5.1.
    - Baixa a release estavel oficial do jitsi/docker-jitsi-meet se ainda nao existir.
    - Cria o .env a partir do env.example (sem sobrescrever se ja existir) e gera senhas
      internas aleatorias com System.Security.Cryptography.RandomNumberGenerator.
    - Aplica configuracoes locais do AcolheAPS (portas 8001/8443, America/Sao_Paulo,
      certificado autoassinado, CSP frame-ancestors para iframe local, sem autenticacao
      apenas nesta demonstracao em localhost).
    - Cria os diretorios de configuracao persistente e copia custom-config.js.
    - Executa docker compose up -d.
.PARAMETER IpRede
    Opcional. IP local desta maquina na rede Wi-Fi (ex.: 192.168.1.50) para preencher
    JVB_ADVERTISE_IPS ao criar um novo .env, caso um celular na mesma rede va entrar.
.EXAMPLE
    powershell -ExecutionPolicy Bypass -File base\infra\jitsi\subir_jitsi.ps1
.EXAMPLE
    powershell -ExecutionPolicy Bypass -File base\infra\jitsi\subir_jitsi.ps1 -IpRede 192.168.1.50
#>
param(
    [string]$IpRede = ''
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$scriptDir = $PSScriptRoot
$jitsiDir = Join-Path $scriptDir 'docker-jitsi-meet'
$composeFile = Join-Path $jitsiDir 'docker-compose.yml'
$customConfigOrigem = Join-Path $scriptDir 'custom-config.js'
$utf8SemBom = New-Object System.Text.UTF8Encoding($false)

# ---------------------------------------------------------------------------
# Funcoes auxiliares
# ---------------------------------------------------------------------------

function Write-Info {
    param([string]$Mensagem)
    Write-Host "[AcolheAPS Jitsi] $Mensagem"
}

function Write-ErroFatal {
    param([string]$Mensagem)
    Write-Host ""
    Write-Host "[ERRO] $Mensagem" -ForegroundColor Red
    exit 1
}

function Invoke-Docker {
    param(
        [Parameter(Mandatory = $true)]
        [string[]]$Arguments,
        [switch]$Silent
    )
    # No PowerShell 5.1, docker/docker compose escrevem progresso em stderr;
    # manter ErrorActionPreference='Continue' evita erro falso e permite conferir $LASTEXITCODE.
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

function New-RandomHex {
    param([int]$ByteCount = 16)
    $bytes = New-Object byte[] $ByteCount
    $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    try {
        $rng.GetBytes($bytes)
    } finally {
        $rng.Dispose()
    }
    return (-join ($bytes | ForEach-Object { $_.ToString('x2') }))
}

function Set-EnvValue {
    param(
        [System.Collections.Generic.List[string]]$Lines,
        [string]$Key,
        [string]$Value
    )
    $escapedKey = [regex]::Escape($Key)
    $activePattern = "^$escapedKey=.*$"
    $commentPattern = "^#\s*$escapedKey=.*$"

    for ($i = 0; $i -lt $Lines.Count; $i++) {
        if ($Lines[$i] -match $activePattern) {
            $Lines[$i] = "$Key=$Value"
            return
        }
    }
    for ($i = 0; $i -lt $Lines.Count; $i++) {
        if ($Lines[$i] -match $commentPattern) {
            $Lines[$i] = "$Key=$Value"
            return
        }
    }
    [void]$Lines.Add("$Key=$Value")
}

function Set-EnvPasswordIfEmpty {
    param(
        [System.Collections.Generic.List[string]]$Lines,
        [string]$Key
    )
    $escapedKey = [regex]::Escape($Key)
    for ($i = 0; $i -lt $Lines.Count; $i++) {
        if ($Lines[$i] -match "^$escapedKey=(.*)$") {
            if ([string]::IsNullOrWhiteSpace($Matches[1])) {
                $Lines[$i] = "$Key=$(New-RandomHex -ByteCount 16)"
                return $true
            }
            return $false
        }
    }
    for ($i = 0; $i -lt $Lines.Count; $i++) {
        if ($Lines[$i] -match "^#\s*$escapedKey=(.*)$") {
            $Lines[$i] = "$Key=$(New-RandomHex -ByteCount 16)"
            return $true
        }
    }
    [void]$Lines.Add("$Key=$(New-RandomHex -ByteCount 16)")
    return $true
}

function Get-EnvValue {
    param(
        [string]$EnvPath,
        [string]$Key,
        [string]$DefaultValue
    )
    if (-not (Test-Path $EnvPath)) { return $DefaultValue }
    $escapedKey = [regex]::Escape($Key)
    foreach ($line in [System.IO.File]::ReadAllLines($EnvPath, [System.Text.Encoding]::UTF8)) {
        if ($line -match "^$escapedKey=(.*)$") {
            $val = $Matches[1].Trim().Trim('"').Trim("'")
            if (-not [string]::IsNullOrWhiteSpace($val)) { return $val }
        }
    }
    return $DefaultValue
}

function Resolve-ConfigPath {
    param(
        [string]$BaseDir,
        [string]$RawConfig
    )
    if ([string]::IsNullOrWhiteSpace($RawConfig)) {
        return (Join-Path $scriptDir 'config')
    }
    $caminho = $RawConfig.Trim()
    if ($caminho.StartsWith('~/') -or $caminho.StartsWith('~\')) {
        $caminho = Join-Path $HOME $caminho.Substring(2)
    }
    $caminho = $caminho -replace '/', '\'
    if ([System.IO.Path]::IsPathRooted($caminho)) {
        return [System.IO.Path]::GetFullPath($caminho)
    }
    return [System.IO.Path]::GetFullPath((Join-Path $BaseDir $caminho))
}

function Test-TcpPortInUse {
    param([int]$Port)
    try {
        $conn = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($conn) {
            $procName = 'desconhecido'
            try {
                $proc = Get-Process -Id $conn.OwningProcess -ErrorAction SilentlyContinue
                if ($proc) { $procName = $proc.ProcessName }
            } catch {}
            return [pscustomobject]@{ InUse = $true; Process = $procName; Pid = $conn.OwningProcess }
        }
        return [pscustomobject]@{ InUse = $false; Process = ''; Pid = 0 }
    } catch {
        try {
            $listener = New-Object System.Net.Sockets.TcpListener([System.Net.IPAddress]::Any, $Port)
            $listener.Start()
            $listener.Stop()
            return [pscustomobject]@{ InUse = $false; Process = ''; Pid = 0 }
        } catch {
            return [pscustomobject]@{ InUse = $true; Process = 'outro processo'; Pid = 0 }
        }
    }
}

function Test-UdpPortInUse {
    param([int]$Port)
    try {
        $ep = Get-NetUDPEndpoint -LocalPort $Port -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($ep) {
            $procName = 'desconhecido'
            try {
                $proc = Get-Process -Id $ep.OwningProcess -ErrorAction SilentlyContinue
                if ($proc) { $procName = $proc.ProcessName }
            } catch {}
            return [pscustomobject]@{ InUse = $true; Process = $procName; Pid = $ep.OwningProcess }
        }
    } catch {}
    return [pscustomobject]@{ InUse = $false; Process = ''; Pid = 0 }
}

# ---------------------------------------------------------------------------
# 1) Validacoes iniciais (parametros, Docker Desktop e docker compose)
# ---------------------------------------------------------------------------

if (-not [string]::IsNullOrWhiteSpace($IpRede)) {
    $ipValido = $null
    if (-not [System.Net.IPAddress]::TryParse($IpRede.Trim(), [ref]$ipValido)) {
        Write-ErroFatal "O valor informado em -IpRede ('$IpRede') nao e um endereco IP valido. Exemplo: -IpRede 192.168.1.50"
    }
    $IpRede = $ipValido.IPAddressToString
}

if (-not (Test-Path $customConfigOrigem)) {
    Write-ErroFatal "Arquivo obrigatorio ausente: $customConfigOrigem"
}

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-ErroFatal "Docker nao encontrado no PATH. Instale o Docker Desktop para Windows e tente novamente."
}

Write-Info "Verificando Docker Desktop..."
$dockerInfo = Invoke-Docker -Arguments @('info') -Silent
if ($dockerInfo.ExitCode -ne 0) {
    Write-ErroFatal "Docker Desktop parece estar parado ou inacessivel. Abra o Docker Desktop, aguarde o status 'Engine running' e rode este script novamente."
}

$composeVer = Invoke-Docker -Arguments @('compose', 'version') -Silent
if ($composeVer.ExitCode -ne 0) {
    Write-ErroFatal "'docker compose' nao esta disponivel. Atualize o Docker Desktop para uma versao com Compose v2."
}

# ---------------------------------------------------------------------------
# 2) Download da release estavel oficial do jitsi/docker-jitsi-meet (se faltar)
# ---------------------------------------------------------------------------

if (-not (Test-Path $composeFile)) {
    Write-Info "Baixando a release estavel oficial do jitsi/docker-jitsi-meet do GitHub..."
    [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12

    $apiHeaders = @{
        'User-Agent' = 'AcolheAPS-Jitsi-Setup'
        'Accept'     = 'application/vnd.github+json'
    }

    $tempId = New-RandomHex -ByteCount 4
    $tempZip = Join-Path $env:TEMP "acolhe-docker-jitsi-meet-$tempId.zip"
    $tempExtract = Join-Path $env:TEMP "acolhe-docker-jitsi-meet-$tempId"

    try {
        try {
            $release = Invoke-RestMethod -Uri 'https://api.github.com/repos/jitsi/docker-jitsi-meet/releases/latest' -Headers $apiHeaders -TimeoutSec 30
        } catch {
            Write-ErroFatal "Nao foi possivel consultar a ultima release do jitsi/docker-jitsi-meet no GitHub. Verifique sua conexao com a internet ou firewall/proxy. Detalhe: $($_.Exception.Message)"
        }

        $tagProp = $release.PSObject.Properties['tag_name']
        $tagName = if ($tagProp) { [string]$tagProp.Value } else { '' }
        if ([string]::IsNullOrWhiteSpace($tagName)) {
            Write-ErroFatal "A resposta da API do GitHub nao retornou o nome da tag da release estavel."
        }

        $zipUrl = "https://github.com/jitsi/docker-jitsi-meet/archive/refs/tags/$tagName.zip"
        Write-Info "Release encontrada: $tagName. Baixando pacote..."

        try {
            Invoke-WebRequest -Uri $zipUrl -OutFile $tempZip -UseBasicParsing -Headers @{ 'User-Agent' = 'AcolheAPS-Jitsi-Setup' } -TimeoutSec 120
        } catch {
            $zipballProp = $release.PSObject.Properties['zipball_url']
            $zipballUrl = if ($zipballProp) { [string]$zipballProp.Value } else { '' }
            if (-not [string]::IsNullOrWhiteSpace($zipballUrl)) {
                Write-Info "Tentando URL alternativa da release..."
                Invoke-WebRequest -Uri $zipballUrl -OutFile $tempZip -UseBasicParsing -Headers @{ 'User-Agent' = 'AcolheAPS-Jitsi-Setup' } -TimeoutSec 120
            } else {
                throw
            }
        }

        Write-Info "Extraindo release para base\infra\jitsi\docker-jitsi-meet\..."
        Expand-Archive -Path $tempZip -DestinationPath $tempExtract -Force

        $subpastas = @(Get-ChildItem -Path $tempExtract -Directory)
        if ($subpastas.Count -eq 0) {
            Write-ErroFatal "O arquivo compactado baixado nao contem a pasta esperada do docker-jitsi-meet."
        }
        $raizExtraida = $subpastas[0].FullName
        if (-not (Test-Path (Join-Path $raizExtraida 'docker-compose.yml'))) {
            Write-ErroFatal "A pasta extraida nao contem docker-compose.yml. Download incompleto ou formato inesperado."
        }

        New-Item -ItemType Directory -Path $jitsiDir -Force | Out-Null
        Get-ChildItem -Path $raizExtraida -Force | ForEach-Object {
            Copy-Item -Path $_.FullName -Destination $jitsiDir -Recurse -Force
        }
        Write-Info "Release $tagName instalada em $jitsiDir."
    } catch {
        Write-ErroFatal "Falha ao baixar ou extrair o docker-jitsi-meet: $($_.Exception.Message)"
    } finally {
        if (Test-Path $tempZip) { Remove-Item -Path $tempZip -Force -ErrorAction SilentlyContinue }
        if (Test-Path $tempExtract) { Remove-Item -Path $tempExtract -Recurse -Force -ErrorAction SilentlyContinue }
    }
} else {
    Write-Info "docker-jitsi-meet ja existe em $jitsiDir (mantendo arquivos existentes)."
}

# ---------------------------------------------------------------------------
# 3) Criacao do .env com senhas aleatorias (equivalente ao gen-passwords.sh)
# ---------------------------------------------------------------------------

$envExamplePath = Join-Path $jitsiDir 'env.example'
$envPath = Join-Path $jitsiDir '.env'

if (-not (Test-Path $envExamplePath)) {
    Write-ErroFatal "Arquivo env.example nao encontrado em $jitsiDir."
}

if (-not (Test-Path $envPath)) {
    Write-Info "Criando .env a partir de env.example e gerando senhas internas..."

    $rawEnv = [System.IO.File]::ReadAllText($envExamplePath, [System.Text.Encoding]::UTF8)
    $rawEnv = $rawEnv -replace "`r`n", "`n" -replace "`r", "`n"
    $lines = New-Object System.Collections.Generic.List[string]
    foreach ($l in ($rawEnv.TrimEnd("`n") -split "`n")) {
        [void]$lines.Add($l)
    }

    # Lista oficial de senhas geradas pelo gen-passwords.sh do docker-jitsi-meet
    $passwordKeys = New-Object System.Collections.Generic.List[string]
    @(
        'JICOFO_COMPONENT_SECRET',
        'JICOFO_AUTH_PASSWORD',
        'JVB_AUTH_PASSWORD',
        'JIGASI_XMPP_PASSWORD',
        'JIGASI_TRANSCRIBER_PASSWORD',
        'JIBRI_RECORDER_PASSWORD',
        'JIBRI_XMPP_PASSWORD'
    ) | ForEach-Object { [void]$passwordKeys.Add($_) }

    # Detecta eventuais variaveis adicionais presentes no gen-passwords.sh da release baixada
    $genPassPath = Join-Path $jitsiDir 'gen-passwords.sh'
    if (Test-Path $genPassPath) {
        $genPassTexto = [System.IO.File]::ReadAllText($genPassPath, [System.Text.Encoding]::UTF8)
        $matchesGen = [regex]::Matches($genPassTexto, '(?m)^\s*([A-Z][A-Z0-9_]+)=\$\(generatePassword\)')
        foreach ($m in $matchesGen) {
            $chaveExtra = $m.Groups[1].Value
            if (-not $passwordKeys.Contains($chaveExtra)) {
                [void]$passwordKeys.Add($chaveExtra)
            }
        }
    }

    foreach ($key in $passwordKeys) {
        [void](Set-EnvPasswordIfEmpty -Lines $lines -Key $key)
    }

    # Configuracoes do AcolheAPS para demonstracao local com dados sinteticos
    # CONFIG fora do OneDrive: a pasta guarda chaves TLS e senhas internas e nao deve sincronizar.
    $configFora = (Join-Path $HOME '.jitsi-acolhe-cfg').Replace('\', '/')
    Set-EnvValue -Lines $lines -Key 'CONFIG' -Value $configFora
    Set-EnvValue -Lines $lines -Key 'HTTP_PORT' -Value '8001'
    Set-EnvValue -Lines $lines -Key 'HTTPS_PORT' -Value '8443'
    Set-EnvValue -Lines $lines -Key 'TZ' -Value 'America/Sao_Paulo'
    Set-EnvValue -Lines $lines -Key 'PUBLIC_URL' -Value 'https://localhost:8443'

    # Certificado autoassinado local (sem Let's Encrypt)
    Set-EnvValue -Lines $lines -Key 'ENABLE_LETSENCRYPT' -Value '0'

    # ATENCAO: autenticacao desligada SOMENTE porque roda em localhost para demonstracao.
    # Em producao/piloto municipal, ligar ENABLE_AUTH=1 com AUTH_TYPE=jwt (ver README.md).
    Set-EnvValue -Lines $lines -Key 'ENABLE_AUTH' -Value '0'
    Set-EnvValue -Lines $lines -Key 'ENABLE_GUESTS' -Value '0'

    # Recursos desligados por privacidade e simplicidade na teleconsulta
    Set-EnvValue -Lines $lines -Key 'DEFAULT_LANGUAGE' -Value 'ptBR'
    Set-EnvValue -Lines $lines -Key 'DISABLE_DEEP_LINKING' -Value '1'
    Set-EnvValue -Lines $lines -Key 'ENABLE_RECORDING' -Value '0'
    Set-EnvValue -Lines $lines -Key 'ENABLE_LIVESTREAMING' -Value '0'
    Set-EnvValue -Lines $lines -Key 'ENABLE_TRANSCRIPTIONS' -Value '0'
    Set-EnvValue -Lines $lines -Key 'ENABLE_WELCOME_PAGE' -Value '0'
    Set-EnvValue -Lines $lines -Key 'ENABLE_CLOSE_PAGE' -Value '0'

    # Permite embutimento em iframe a partir do AcolheAPS local (uvicorn 8000 e rodar_demo 8765)
    # e bloqueia embutimento por origens externas. O container web nao envia X-Frame-Options por padrao.
    $cspFrameAncestors = "frame-ancestors 'self' http://127.0.0.1:8000 http://localhost:8000 http://127.0.0.1:8765 http://localhost:8765 http://127.0.0.1:8769 http://localhost:8769;"
    Set-EnvValue -Lines $lines -Key 'CSP_HEADER' -Value $cspFrameAncestors

    if (-not [string]::IsNullOrWhiteSpace($IpRede)) {
        Set-EnvValue -Lines $lines -Key 'JVB_ADVERTISE_IPS' -Value $IpRede
        Write-Info "JVB_ADVERTISE_IPS configurado para $IpRede."
    } else {
        # Adiciona instrucao explicita no final do .env caso o usuario queira conectar um celular na LAN
        [void]$lines.Add('')
        [void]$lines.Add('# AcolheAPS: para testar com um celular na mesma rede Wi-Fi, informe o IP local')
        [void]$lines.Add('# deste computador em JVB_ADVERTISE_IPS (ex.: JVB_ADVERTISE_IPS=192.168.1.50)')
        [void]$lines.Add('# e ajuste PUBLIC_URL para https://<IP>:8443. Consulte base/infra/jitsi/README.md.')
    }

    # Salva em UTF-8 sem BOM e quebras LF para compatibilidade total com Docker Compose / Linux
    $conteudoFinal = ($lines -join "`n") + "`n"
    [System.IO.File]::WriteAllText($envPath, $conteudoFinal, $utf8SemBom)
    Write-Info "Arquivo .env criado em $envPath."
} else {
    Write-Info "Arquivo .env ja existe - preservando senhas e configuracoes existentes."
    if (-not [string]::IsNullOrWhiteSpace($IpRede)) {
        Write-Warning "O parametro -IpRede foi ignorado porque .env ja existe (idempotencia). Para alterar JVB_ADVERTISE_IPS, edite $envPath e rode este script novamente."
    }
}

# Confere se o docker-compose.yml da release baixada repassa CSP_HEADER ao container web
$composeTexto = [System.IO.File]::ReadAllText($composeFile, [System.Text.Encoding]::UTF8)
if ($composeTexto -notmatch 'CSP_HEADER') {
    Write-Warning "O docker-compose.yml baixado nao lista CSP_HEADER explicitamente; confira os cabecalhos HTTP do iframe conforme base\infra\jitsi\README.md."
}

# ---------------------------------------------------------------------------
# 4) Diretorios de configuracao persistente e copia do custom-config.js
# ---------------------------------------------------------------------------

$rawConfigDir = Get-EnvValue -EnvPath $envPath -Key 'CONFIG' -DefaultValue '../config'
$configDir = Resolve-ConfigPath -BaseDir $jitsiDir -RawConfig $rawConfigDir

$subdiretorios = @(
    'web',
    'web\crontabs',
    'web\letsencrypt',
    'web\custom-ca',
    'web\nginx-custom',
    'storage\web',
    'storage\prosody',
    'storage\transcripts',
    'storage\jibri',
    'tmp\web-crontabs',
    'tmp\web-load-test',
    'transcripts',
    'prosody\config',
    'prosody\prosody-plugins-custom',
    'prosody\custom-ca',
    'jicofo',
    'jvb',
    'jigasi',
    'jibri',
    'transcriber'
)

Write-Info "Garantindo diretorios de configuracao em $configDir..."
foreach ($sub in $subdiretorios) {
    $alvo = Join-Path $configDir $sub
    if (-not (Test-Path $alvo)) {
        New-Item -ItemType Directory -Path $alvo -Force | Out-Null
    }
}

# Copia custom-config.js com quebras LF e UTF-8 sem BOM; sinaliza se houve alteracao
$customConfigDestino = Join-Path $configDir 'web\custom-config.js'
$customConfigConteudo = ([System.IO.File]::ReadAllText($customConfigOrigem, [System.Text.Encoding]::UTF8) -replace "`r`n", "`n" -replace "`r", "`n")
$customConfigAlterado = $true
if (Test-Path $customConfigDestino) {
    $atual = [System.IO.File]::ReadAllText($customConfigDestino, [System.Text.Encoding]::UTF8)
    if ($atual -eq $customConfigConteudo) {
        $customConfigAlterado = $false
    }
}
if ($customConfigAlterado) {
    [System.IO.File]::WriteAllText($customConfigDestino, $customConfigConteudo, $utf8SemBom)
    Write-Info "custom-config.js atualizado em $customConfigDestino."
} else {
    Write-Info "custom-config.js ja esta atualizado."
}

# ---------------------------------------------------------------------------
# 5) Verificacao de portas ocupadas (sem bloquear reexecucao idempotente)
# ---------------------------------------------------------------------------

$httpPort = [int](Get-EnvValue -EnvPath $envPath -Key 'HTTP_PORT' -DefaultValue '8001')
$httpsPort = [int](Get-EnvValue -EnvPath $envPath -Key 'HTTPS_PORT' -DefaultValue '8443')
$jvbPort = [int](Get-EnvValue -EnvPath $envPath -Key 'JVB_PORT' -DefaultValue '10000')
$publicUrl = Get-EnvValue -EnvPath $envPath -Key 'PUBLIC_URL' -DefaultValue "https://localhost:$httpsPort"

Push-Location $jitsiDir
try {
    $runningRes = Invoke-Docker -Arguments @('compose', 'ps', '--status', 'running', '--services') -Silent
    $runningServices = @()
    if ($runningRes.ExitCode -eq 0 -and $runningRes.Output) {
        $runningServices = @($runningRes.Output | ForEach-Object { "$_".Trim() } | Where-Object { $_ -ne '' })
    }

    $webJaRodando = $runningServices -contains 'web'
    $jvbJaRodando = $runningServices -contains 'jvb'

    if (-not $webJaRodando) {
        $statusHttp = Test-TcpPortInUse -Port $httpPort
        if ($statusHttp.InUse) {
            Write-ErroFatal "A porta TCP $httpPort (HTTP_PORT) ja esta ocupada pelo processo '$($statusHttp.Process)' (PID $($statusHttp.Pid)). Feche esse processo ou altere HTTP_PORT em $envPath."
        }
        $statusHttps = Test-TcpPortInUse -Port $httpsPort
        if ($statusHttps.InUse) {
            Write-ErroFatal "A porta TCP $httpsPort (HTTPS_PORT) ja esta ocupada pelo processo '$($statusHttps.Process)' (PID $($statusHttps.Pid)). Feche esse processo ou altere HTTPS_PORT em $envPath."
        }
    }

    if (-not $jvbJaRodando) {
        $statusJvb = Test-UdpPortInUse -Port $jvbPort
        if ($statusJvb.InUse) {
            Write-ErroFatal "A porta UDP $jvbPort (JVB_PORT) ja esta ocupada pelo processo '$($statusJvb.Process)' (PID $($statusJvb.Pid)). Feche esse processo ou altere JVB_PORT em $envPath."
        }
    }

    # -----------------------------------------------------------------------
    # 6) Subida dos containers
    # -----------------------------------------------------------------------

    Write-Info "Executando 'docker compose up -d'..."
    $upRes = Invoke-Docker -Arguments @('compose', 'up', '-d')
    if ($upRes.ExitCode -ne 0) {
        Write-ErroFatal "'docker compose up -d' falhou (codigo $($upRes.ExitCode)). Verifique os logs com: cd `"$jitsiDir`"; docker compose logs --tail 50"
    }

    # Se o container web ja estava ativo e custom-config.js mudou, reinicia so o web para reler o arquivo.
    if ($webJaRodando -and $customConfigAlterado) {
        Write-Info "Reiniciando container web para aplicar o custom-config.js atualizado..."
        $restartRes = Invoke-Docker -Arguments @('compose', 'restart', 'web')
        if ($restartRes.ExitCode -ne 0) {
            Write-Warning "Nao foi possivel reiniciar o container web automaticamente. Rode 'docker compose restart web' em $jitsiDir."
        }
    }
} finally {
    Pop-Location
}

Write-Host ""
Write-Host "=================================================================" -ForegroundColor Green
Write-Host " Jitsi Meet local do AcolheAPS iniciado com sucesso." -ForegroundColor Green
Write-Host "=================================================================" -ForegroundColor Green
Write-Host " URL do Jitsi:        $publicUrl"
Write-Host " Porta HTTP -> HTTPS: $httpPort -> $httpsPort | Midia UDP: $jvbPort"
Write-Host " Config persistente:  $configDir"
Write-Host ""
Write-Host " PROXIMO PASSO IMPORTANTE (primeira vez no navegador):"
Write-Host " 1) A demo usa http://localhost:$httpPort (sem certificado). Para HTTPS, abra $publicUrl e aceite o certificado."
Write-Host " 2) Com o FastAPI rodando, abra a pagina de teste:"
Write-Host "    http://127.0.0.1:8000/static/acolhe/jitsi-teste.html"
Write-Host "    (ou http://localhost:8765/static/acolhe/jitsi-teste.html via base\rodar_demo.ps1)"
Write-Host ""
Write-Host " Para derrubar depois:"
Write-Host "    powershell -ExecutionPolicy Bypass -File base\infra\jitsi\derrubar_jitsi.ps1"
Write-Host ""
