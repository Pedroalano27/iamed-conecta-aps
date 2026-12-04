# Subir o AcolheAPS em 30 minutos

Roteiro para uma demonstração com dados sintéticos. Use Docker com contêineres Linux e Compose v2. Na VM, reserve 4 vCPU, 8 GB de RAM, espaço para imagens e modelos e um IPv4 público. O primeiro build e o download do Whisper podem ultrapassar 30 minutos.

Execute os comandos deste guia em `base/infra/online`. A pasta `ml/runs/bertimbau/modelo` deve conter `config.json`, `model.safetensors` e os arquivos do tokenizer, legíveis pelo UID 10001. Se copiar o modelo para outro lugar da VM, configure `NER_MODELO_DIR` com o caminho absoluto.

## Ensaio local

Use o perfil padrão com HTTPS em `https://localhost:9443` e redirecionamento HTTP em `http://localhost:9080`. Use `LLM_PROVIDER=replay`. Passe o PIN e as duas credenciais TURN por variável no processo que chama o Compose. Em PowerShell, os valores de ensaio podem ser inseridos sem exibição no terminal.

```powershell
$env:LLM_PROVIDER = 'replay'
$env:CADDY_TLS = 'tls internal'
$env:TURN_PUBLIC_IP = '127.0.0.1'
$env:TURN_URL = 'turn:127.0.0.1:3478'
foreach ($name in 'ACOLHE_DEMO_PIN','TURN_USER','TURN_PASS') {
    Set-Item -LiteralPath "Env:$name" -Value (Read-Host $name -MaskInput)
}
docker compose -p acolhe-online --env-file .env.example config --quiet
docker compose -p acolhe-online --env-file .env.example up -d --build --wait --wait-timeout 900
```

`Read-Host -MaskInput` usa PowerShell 7. No ensaio local, mantenha entre os valores dos serviços as portas 9080, 9443, 3478 e 49160–49200. Para verificar o certificado local, copie a CA pública do Caddy e confie nela só no perfil de navegador usado no ensaio. Faça isso depois de confirmar que o arquivo veio do contêiner local.

```powershell
docker compose -p acolhe-online --env-file .env.example cp caddy:/data/caddy/pki/authorities/local/root.crt ./acolhe-online-ca.crt
curl.exe --cacert ./acolhe-online-ca.crt -fsSi https://localhost:9443/api/saude
Get-Content -LiteralPath ./monitorar.py -Encoding UTF8 -Raw | docker compose -p acolhe-online --env-file .env.example exec -T app python -
```

Espere `{"ok":true}` e `X-Robots-Tag: noindex, nofollow`. O endereço de loopback do TURN serve para ensaio local de configuração. Para medir mídia por relay use dois dispositivos, em Wi-Fi e 4G, com o servidor acessível por um IPv4 público.

Ao terminar, pare apenas esta pilha e limpe as variáveis do ensaio.

```powershell
docker compose -p acolhe-online --env-file .env.example stop
Remove-Item -LiteralPath 'Env:ACOLHE_DEMO_PIN','Env:TURN_USER','Env:TURN_PASS','Env:LLM_PROVIDER','Env:CADDY_TLS','Env:TURN_PUBLIC_IP','Env:TURN_URL'
```

## VM Linux

Para medir o tráfego e validar backups, use Python 3.9 ou posterior no host.

1. Aponte o DNS para o IPv4 da VM. Use um domínio próprio ou o nome formado pelo IPv4 público seguido de `.sslip.io`. Libere no firewall da nuvem e no host TCP 80 e 443, UDP e TCP 3478 e UDP 49160–49200. Se houver NAT na frente da VM, encaminhe as portas sem trocar os números.
2. No servidor, execute `umask 077` e copie `.env.example` para `.env`. Preencha o PIN próprio e as credenciais de TURN fornecidas pelo responsável. Em `TURN_USER` use um identificador sem dois-pontos. Use credenciais dedicadas à demo.
3. Configure `ACOLHE_PUBLIC_URL` com a origem HTTPS, sem caminho ou barra final. Use `ACOLHE_HTTP_BIND=0.0.0.0`, `ACOLHE_HTTP_PORT=80`, `ACOLHE_HTTPS_PORT=443` e deixe `CADDY_TLS` vazio para o certificado público. Configure `TURN_BIND_IP=0.0.0.0`, `TURN_PUBLIC_IP` com o IPv4 público e `TURN_URL` com `turn:<IPv4-público>:3478`. Use `?transport=tcp` na URL para o ensaio de TCP.
4. Use uma tag própria em `ACOLHE_VERSAO`. Mantenha `LLM_PROVIDER=replay` durante o ensaio. Se o Pedro habilitar Maritaca para a demo, ele configura o provedor, chave, preços e teto no servidor. Para usar e-mail, configure o SMTP com porta explícita e teste com destinatário autorizado. Para Web Push, configure `ACOLHE_VAPID_PEM` antes de ativar `ACOLHE_LEMBRETES_AUTO`.

```sh
dc() { docker compose -p acolhe-online --env-file .env "$@"; }
dc config --quiet
dc up -d --build --wait --wait-timeout 900
dc ps
```

Abra o domínio a partir do celular, confirme que é um contexto seguro e verifique as permissões de câmera e microfone. A partir de um caso sintético elegível, envie o link do paciente e confira a origem e a abertura no 4G.

### Medição de TURN

Use o WebRTC do AcolheAPS com um aparelho no 4G e outro no Wi-Fi. Force `iceTransportPolicy: "relay"` nos dois navegadores e confira no `getStats()` se os dois candidatos do par selecionado são `relay`. Com mídia nos dois sentidos, mantenha a chamada aberta enquanto o comando abaixo coleta 300 segundos. Confira o par selecionado novamente no fim.

```sh
ip route show default
# Substitua ens3 pela interface externa mostrada depois de "dev".
python3 medir_turn.py ens3
```

Registre os bytes de entrada e de saída, o modo da chamada (vídeo ou só áudio) e o transporte até o TURN (UDP ou TCP). Pause outras transferências durante a coleta. A sonda mede todo o tráfego da interface, inclusive sinalização e tráfego de fundo. Se a VM usar NAT 1:1, verifique também se duas alocações do mesmo servidor trocam mídia pelo endereço anunciado. [Estatísticas de interface do Linux](https://docs.kernel.org/networking/statistics.html)

## Monitoramento

A sonda roda a partir do contêiner do app e confere a API, se os intervalos devolvidos pelo NER cobrem cada nome e endereço completos numa frase inventada e se o ASR está pronto em CPU. Exibe `OK` ou `FALHA` por serviço e retorna código 1 se alguma checagem falhar.

```sh
dc exec -T app python - < monitorar.py
```

Use `GET /api/saude` como monitor HTTPS externo. Com a sessão da equipe, `GET /api/saude/detalhe` também informa o estado do SQLite, da cadeia de auditoria, do NER e do ASR, o último erro de IA e a tag em `versao`. Consulte a rota depois da atualização ou reversão para confirmar a tag em execução.

## Reabrir o acesso após manutenção

Na mesma sessão Linux em que definiu `dc`, carregue as funções abaixo. `dc_parar` fecha a entrada pública antes de parar os serviços internos. `dc_reabrir` inicia apenas os serviços internos, aguarda a saúde deles e roda a sonda antes de reabrir o Caddy. O TURN continua ativo durante a manutenção.

```sh
dc_parar() {
  dc stop caddy && dc stop ner asr app
}

dc_reabrir() {
  dc up -d --no-build --pull never --wait --wait-timeout 900 "$@" app ner asr &&
    dc exec -T app python - < monitorar.py &&
    dc up -d --no-deps --no-build --pull never caddy
}
```

Se a parada ou a reabertura falhar, confira `dc ps` e as sondas antes de tentar de novo. Com o Caddy reaberto, confira `GET /api/saude` pela origem HTTPS e verifique a versão e a cadeia de auditoria com a sessão da equipe.

## Backup e restauração

Faça o backup em uma janela sem atendimentos. Pare o Caddy antes do app para fechar a entrada pública. O arquivo compactado contém o volume de estado, inclusive SQLite, seus arquivos auxiliares, a auditoria e a medição de uso de IA quando houver registros. A aplicação confere a cadeia de auditoria do volume parado antes de copiá-lo. O validador confere o gzip, exige arquivos regulares com nomes únicos na raiz do volume e executa `PRAGMA integrity_check` numa cópia temporária do SQLite com seus arquivos de recuperação. A cópia ocupa espaço em disco durante a conferência. Restrinja o acesso ao backup e use um diretório temporário privado no mesmo ambiente protegido que guarda o arquivo. [Verificação de integridade do SQLite](https://sqlite.org/pragma.html#pragma_integrity_check)

Carregue a função que arquiva o estado. Use-a com o app e a entrada pública parados.

```sh
dc_arquivar_estado() (
  umask 077
  destino_backup="$1"
  if dc run --rm -T --no-deps --pull never --entrypoint /bin/sh app -ec '
    python -c "from app.audit import verificar_integridade; raise SystemExit(not verificar_integridade())" || {
      printf "Falha ao conferir a cadeia de auditoria antes do backup.\n" >&2
      exit 1
    }
    exec tar -C /state -czf - .
  ' > "$destino_backup.parcial" &&
    python3 validar_backup.py "$destino_backup.parcial" &&
    mv -- "$destino_backup.parcial" "$destino_backup"; then
    printf 'Backup salvo em %s\n' "$destino_backup"
  else
    printf 'Falha no backup. O arquivo .parcial deve ser descartado.\n' >&2
    exit 1
  fi
)
```

Para um backup de rotina, reabra a entrada depois da tentativa e confira o código de saída.

```sh
backup="estado-$(date +%Y%m%d-%H%M%S).tar.gz"
(
  dc_parar || exit 1
  status_backup=0
  dc_arquivar_estado "$backup" || status_backup=1
  dc_reabrir || exit 1
  exit "$status_backup"
)
```

Restaure em um volume com nome novo para preservar o anterior. Use somente um backup validado, produzido pela própria pilha. Depois de gerar eventos, a listagem deve incluir `audit.jsonl`.

```sh
volume_novo="acolhe-online-recuperacao-$(date +%Y%m%d-%H%M%S)"
python3 validar_backup.py "$backup" &&
  ACOLHE_STATE_VOLUME="$volume_novo" dc run --rm -T --no-deps --pull never --entrypoint /bin/sh app -ec '
    entrada=$(find /state -mindepth 1 -maxdepth 1 -print -quit)
    if [ -n "$entrada" ]; then
      printf "O volume de recuperação já contém arquivos. Escolha outro nome.\n" >&2
      exit 1
    fi
    tar -C /state -xzf -
    python -c "from app.audit import verificar_integridade; raise SystemExit(not verificar_integridade())" || {
      printf "Falha ao conferir a cadeia de auditoria restaurada.\n" >&2
      exit 1
    }
  ' < "$backup"
```

O comando extrai somente em volume vazio e usa a verificação da aplicação para conferir a cadeia de auditoria restaurada. Após o sucesso do comando, encerre as salas abertas, aguarde o fim do processamento de áudio e execute `dc_parar`. Se a parada passar, coloque o nome do volume em `ACOLHE_STATE_VOLUME` no arquivo de configuração e execute `dc_reabrir --force-recreate`. Verifique um caso, um link e a cadeia de auditoria. Para voltar ao volume anterior, repita a parada, recoloque o nome do volume anterior e execute a mesma reabertura.

## Atualização e reversão

1. Anote a tag anterior e conserve as imagens dela. Defina uma tag nova para o build com `ACOLHE_VERSAO="$nova_tag" dc build app ner asr`, usando o valor escolhido em `nova_tag`. Prossiga depois de o build terminar com sucesso.
2. Em uma janela sem chamadas nem áudio em processamento, defina `backup="estado-$(date +%Y%m%d-%H%M%S).tar.gz"` e execute `dc_parar && dc_arquivar_estado "$backup"` com a tag anterior ainda ativa na configuração. Enquanto a entrada estiver fechada, esse backup representa o estado imediatamente anterior à troca. Se a cópia falhar, mantenha a tag anterior e use `dc_reabrir` para retomar o serviço antes de tentar a atualização novamente.
3. Depois do backup, atualize `ACOLHE_VERSAO` na configuração e execute `dc_reabrir --force-recreate`. Recriar juntos os três serviços reaponta NER e ASR para o namespace de rede da nova instância. Abra o navegador após o deploy e confirme a tag em `GET /api/saude/detalhe` e a atualização dos arquivos JS.
4. Para reverter, execute `dc_parar`, volte `ACOLHE_VERSAO` à tag anterior e use `dc_reabrir --force-recreate`. Se o formato dos dados mudou, restaure o backup da janela de troca em volume novo, selecione esse volume e só então reabra. O volume da versão nova preserva os registros posteriores à troca para conferência. Confira o monitoramento e abra um caso antes de retomar a demo.

As redes do Compose usam `172.30.94.0/29` e `172.30.95.0/29`. Se houver sobreposição com a rede da VM, ajuste os endereços do Compose e mantenha `--forwarded-allow-ips` com apenas o novo IP do Caddy. O navegador recebe as credenciais estáticas de TURN para a chamada, então restrinja as cotas e rotacione essas credenciais após a demonstração.
