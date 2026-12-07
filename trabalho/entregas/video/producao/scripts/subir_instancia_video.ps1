# Sobe a instância ISOLADA de gravação do vídeo (porta 8852), a partir do worktree ../wt_video (origin/dev 0b4724a).
# Banco: producao/dados/acolhe_video.db, semeado com a cópia somente leitura do caso do Otávio.
# Uso:
#   ./subir_instancia_video.ps1            -> IA em replay (só respostas já gravadas)
#   ./subir_instancia_video.ps1 -ComIA     -> IA real (Maritaca). A chave é digitada pelo Pedro, oculta, e não é salva.
#   ./subir_instancia_video.ps1 -Semear    -> recria o banco a partir da exportação antes de subir
param([switch]$ComIA, [switch]$Semear, [int]$Porta = 8852)
$ErrorActionPreference = 'Stop'
$prod = Split-Path -Parent $PSScriptRoot
$base = Join-Path $prod '..\..\..\..\..\wt_video\base' | Resolve-Path
$py = 'C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA MED/base/.venv/Scripts/python.exe'
if ($Semear -or -not (Test-Path "$prod/dados/acolhe_video.db")) {
  & $py "$PSScriptRoot/semear_banco.py"
  if ($LASTEXITCODE -ne 0) { Write-Host 'Exportação ausente ou vazia: rode antes o exportar_otavio_vm.sh no Git Bash.'; exit 1 }
}
$env:PYTHON_DOTENV_DISABLED = '1'
$env:ACOLHE_DB = "$prod/dados/acolhe_video.db"
$env:ACOLHE_AUDIT = "$prod/dados/auditoria_video.jsonl"
$env:ACOLHE_DEMO_PIN = '2026'
$env:ACOLHE_LEMBRETES_AUTO = '0'
$env:ACOLHE_PUBLIC_URL = ''
$env:ACOLHE_SMTP_HOST = ''
$env:PII_NER_URL = ''
$env:PII_EXIGIR_NER = '0'
$env:LLM_RECORD_ORIENTACOES = '0'
if ($ComIA) {
  $seg = Read-Host -AsSecureString 'Chave Maritaca (não aparece na tela)'
  $env:MARITACA_API_KEY = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($seg))
  $env:LLM_PROVIDER = 'maritaca'
  $env:LLM_RECORD = '1'          # grava as respostas reais em wt_video/base/data/cache (rastreabilidade do vídeo)
  $env:ACOLHE_USO_IA = '1'
} else {
  $env:LLM_PROVIDER = 'replay'
  $env:LLM_RECORD = '0'
  $env:ACOLHE_USO_IA = '0'
}
Set-Location $base
# Supervisor: se o processo cair ou for encerrado pela produção, sobe de novo com o mesmo ambiente
# (a chave fica só na memória deste terminal). Para restaurar um ponto da gravação, a produção grava
# dados/restaurar.db antes de encerrar o processo. Para parar de vez: Ctrl+C ou criar dados/parar.
while ($true) {
  if (Test-Path "$prod/dados/parar") { Remove-Item "$prod/dados/parar"; break }
  if (Test-Path "$prod/dados/restaurar.db") { Move-Item -Force "$prod/dados/restaurar.db" "$prod/dados/acolhe_video.db" }
  Write-Host "Instância de gravação: http://127.0.0.1:$Porta/static/acolhe/index.html  (IA: $env:LLM_PROVIDER)"
  & $py -B -c "import uvicorn; from app import main; uvicorn.run(main.app, host='127.0.0.1', port=$Porta, access_log=False)"
  Start-Sleep -Seconds 1
}
