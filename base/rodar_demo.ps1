# Sobe o AcolheAPS para teste. Uso (na pasta "IA MED"):
#   powershell -ExecutionPolicy Bypass -File base\rodar_demo.ps1              # IA ao vivo (Gemini), só neste PC
#   powershell -ExecutionPolicy Bypass -File base\rodar_demo.ps1 -Replay      # sem internet: só respostas gravadas
#   powershell -ExecutionPolicy Bypass -File base\rodar_demo.ps1 -Rede        # libera para colegas na MESMA rede Wi-Fi
# Depois abra: http://localhost:8765/static/acolhe/index.html  e clique em "Carregar demo".
# Os dados ficam só em memória: fechar esta janela apaga os casos. Use apenas dados inventados.
param([switch]$Replay, [switch]$Rede)

$raiz = Split-Path -Parent $PSScriptRoot
Set-Location $raiz

# 1) Serviço local que mascara nomes/telefones (NER BERTimbau). Se não subir, o sistema segue só com regex.
$ner = "$raiz\ml\.venv\Scripts\python.exe"
if (Test-Path $ner) {
    Start-Process -WindowStyle Minimized -FilePath $ner -ArgumentList "ml\ner_pii\servico.py"
    Write-Host "Subindo o NER de dados pessoais em 127.0.0.1:8766 (pode levar até 1 minuto)..."
    # Espera o NER responder: sem ele, nomes passam só pela regex e o replay usa a outra variante gravada.
    $nerOk = $false
    for ($i = 0; $i -lt 45 -and -not $nerOk; $i++) {
        try {
            Invoke-RestMethod -Uri "http://127.0.0.1:8766" -Method Post -ContentType "application/json" -Body '{"texto":"teste"}' -TimeoutSec 2 | Out-Null
            $nerOk = $true
        } catch { Start-Sleep -Seconds 2 }
    }
    if ($nerOk) { Write-Host "NER pronto." } else { Write-Warning "NER não respondeu: o sistema segue só com regex (nomes podem não ser mascarados)." }
}

# 1b) Transcrição local da teleconsulta (faster-whisper na GPU). O áudio não sai deste computador.
if (Test-Path $ner) {
    $asrOk = $false
    try { Invoke-RestMethod -Uri "http://127.0.0.1:8767/saude" -TimeoutSec 2 | Out-Null; $asrOk = $true } catch {}
    if (-not $asrOk) {
        Start-Process -WindowStyle Minimized -FilePath $ner -ArgumentList "ml\asr\servico.py"
        Write-Host "Subindo a transcrição local em 127.0.0.1:8767 (carrega o modelo de voz, até 1 minuto)..."
        for ($i = 0; $i -lt 40 -and -not $asrOk; $i++) {
            try { Invoke-RestMethod -Uri "http://127.0.0.1:8767/saude" -TimeoutSec 2 | Out-Null; $asrOk = $true } catch { Start-Sleep -Seconds 2 }
        }
    }
    if ($asrOk) { Write-Host "Transcrição local pronta." } else { Write-Warning "Transcrição local não respondeu: a teleconsulta segue com notas manuais." }
}

# 2) Servidor do AcolheAPS
if ($Replay) { $env:LLM_PROVIDER = "replay"; Write-Host "MODO REPLAY: só funcionam os casos de demo e textos já gravados." }
$hostIp = "127.0.0.1"
if ($Rede) {
    $hostIp = "0.0.0.0"
    $ip = (Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.IPAddress -notlike "127.*" -and $_.IPAddress -notlike "172.*" } | Select-Object -First 1).IPAddress
    Write-Host "Colegas na mesma rede: http://$($ip):8765/static/acolhe/index.html  (o Windows pode pedir para liberar no firewall)"
}
Start-Process "http://localhost:8765/static/acolhe/index.html"
& "$raiz\base\.venv\Scripts\python.exe" -m uvicorn app.main:app --app-dir base --host $hostIp --port 8765
