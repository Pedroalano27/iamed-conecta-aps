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
    Write-Host "NER de dados pessoais iniciado em 127.0.0.1:8766"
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
