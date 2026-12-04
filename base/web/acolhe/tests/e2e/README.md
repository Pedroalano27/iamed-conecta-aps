# E2E do AcolheAPS

Na pasta `base/web/acolhe/tests/e2e`, instale o pacote e o Chromium uma vez.

```powershell
npm.cmd ci
$env:PLAYWRIGHT_BROWSERS_PATH = '.browsers'
npx.cmd playwright install chromium
```

`npm.cmd test` abre um servidor de teste em `127.0.0.1:8830`, sorteia um PIN de ensaio e encerra o servidor no fim. Requer o ambiente Python de `base/.venv`. São usados casos inventados, ASR e IA determinísticos e um WAV gerado localmente. As capturas ficam em `test-results/`.

A suíte padrão roda o alarme de dor no peito e o acolhimento guiado em desktop e com toque em 360×740. Ela verifica o `tel:192` antes de qualquer envio, a confirmação de um fato, o link pessoal, o grifo da evidência e a justificativa exigida para baixar a prioridade. A teleconsulta também verifica que o botão “Piorei” devolve à fila médica um caso concluído.

Para testar a contingência M4, rode os dois perfis locais em sequência, com `E2E_BASE_URL` ausente. O perfil `queda` faz o provedor sintético falhar. O perfil `teto` configura `ACOLHE_TETO_IA_MES=0` e verifica pelo motivo retornado pela API que o limite bloqueou a chamada ao provedor. Cada perfil testa o 192 e o acolhimento em texto com encaminhamento à revisão manual.

```powershell
$env:E2E_RESILIENCIA = 'queda'
npm.cmd test -- --grep 'M4. queda'
$env:E2E_RESILIENCIA = 'teto'
npm.cmd test -- --grep 'M4. teto'
Remove-Item Env:E2E_RESILIENCIA
```

Para um servidor de ensaio já iniciado, passe o endereço em `E2E_BASE_URL` e o PIN correspondente em `E2E_PIN`. Para iniciar o servidor local à parte, rode `& ".venv/Scripts/python.exe" -B web/acolhe/tests/e2e/servidor_e2e.py 8830` na pasta `base`. Ele reaproveita o servidor de teste e calcula as posições dos trechos sintéticos com o mesmo localizador usado na extração. Configure `ACOLHE_PUBLIC_URL` para a mesma origem e mantenha o SMTP desativado para conferir a resposta 503. Para uma instância com ASR real, indique um WAV de fala sintética com `E2E_AUDIO_WAV`. Use apenas a instância isolada da porta 8835, dentro do limite de gasto e frequência da F11, ou o endereço autorizado pela F10.

Para medir o tráfego RTP nos dois sentidos por 60 segundos de cada modo, execute `npm.cmd test -- --grep V4` com `E2E_MEDIR_CONSUMO=1` no ambiente e o alvo local de teste. O resultado em JSON inclui bytes por minuto e MB para 20 minutos, além da duração observada. O cenário de áudio usa o caminho de câmera ausente nos dois navegadores. O número não inclui cabeçalhos, sinalização, retransmissões fora dos contadores RTP ou sobrecarga de TURN.
