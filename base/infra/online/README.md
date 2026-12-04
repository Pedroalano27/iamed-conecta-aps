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
```

Espere `{"ok":true}` e `X-Robots-Tag: noindex, nofollow`. O endereço de loopback do TURN serve para ensaio local de configuração. Para medir mídia por relay use dois dispositivos, em Wi-Fi e 4G, com o servidor acessível por um IPv4 público.

Ao terminar, pare apenas esta pilha e limpe as variáveis do ensaio.

```powershell
docker compose -p acolhe-online --env-file .env.example stop
Remove-Item -LiteralPath 'Env:ACOLHE_DEMO_PIN','Env:TURN_USER','Env:TURN_PASS','Env:LLM_PROVIDER','Env:CADDY_TLS','Env:TURN_PUBLIC_IP','Env:TURN_URL'
```

## VM Linux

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

Abra o domínio a partir do celular, confirme que é um contexto seguro e verifique as permissões de câmera e microfone. A partir de um caso sintético elegível, envie o link do paciente e confira a origem e a abertura no 4G. Force `iceTransportPolicy: "relay"` nos dois navegadores do ensaio e confira no `getStats()` se os candidatos do par selecionado são `relay`. Cronometre cinco minutos e registre a diferença dos contadores da interface da VM com a chamada isolada, distinguindo tráfego recebido e enviado. Se a VM usar NAT 1:1, verifique também se duas alocações do mesmo servidor trocam mídia pelo endereço anunciado. O ensaio de TURN deve usar WebRTC próprio.

## Monitoramento

A verificação abaixo roda a partir do contêiner do app e usa uma frase inventada para checar o NER. No Compose, o NER usa uma sonda TCP porque o serviço atual só implementa `POST /entidades`. Configure o monitor HTTPS externo para `GET /api/saude`.

```sh
dc exec -T app python - <<'PY'
import json
from urllib.request import Request, urlopen

ner = Request(
    "http://127.0.0.1:8766/entidades",
    data=json.dumps({"texto": "Meu nome é Maria da Silva e moro na Rua das Flores."}).encode(),
    headers={"Content-Type": "application/json"},
)
checks = [
    ("API", "http://127.0.0.1:8080/api/saude", lambda r: r.get("ok") is True),
    ("NER", ner, lambda r: any(e.get("tipo") == "NOME" for e in r.get("entidades", []))),
    ("ASR", "http://127.0.0.1:8767/saude", lambda r: r.get("ok") is True and r.get("dispositivo") == "cpu"),
]
failed = False
for name, request, check in checks:
    try:
        with urlopen(request, timeout=10) as response:
            ok = check(json.load(response))
    except (OSError, ValueError):
        ok = False
    print(name, "OK" if ok else "FALHA")
    failed |= not ok
raise SystemExit(int(failed))
PY
```

## Backup e restauração

Faça o backup em uma janela sem atendimentos. Pare o app e os dois serviços que compartilham sua rede. O arquivo compactado contém todo o volume de estado, inclusive SQLite, os eventuais arquivos auxiliares do SQLite e a auditoria. Restrinja o acesso ao backup.

```sh
umask 077
backup="estado-$(date +%Y%m%d-%H%M%S).tar.gz"
dc stop ner asr app
if dc run --rm -T --no-deps --entrypoint tar app -C /state -czf - . > "$backup"; then
  tar -tzf "$backup"
else
  echo 'Falha ao criar backup'
fi
dc up -d --wait --wait-timeout 900
```

Restaure em um volume com nome novo para preservar o anterior. Use somente um backup produzido pela própria pilha. Confirme que a listagem contém `acolhe.db` e, depois de gerar eventos, `audit.jsonl`.

```sh
tar -tzf "$backup"
volume_novo="acolhe-online-recuperacao-$(date +%Y%m%d-%H%M%S)"
ACOLHE_STATE_VOLUME="$volume_novo" dc run --rm -T --no-deps --entrypoint tar app -C /state -xzf - < "$backup"
```

Após a extração bem-sucedida, coloque o nome do volume em `ACOLHE_STATE_VOLUME` no arquivo de configuração e recrie os serviços com `dc up -d --force-recreate --no-build --wait --wait-timeout 900`. Verifique um caso, um link e a cadeia de auditoria. Para voltar ao volume anterior, volte a configuração do volume e recrie os serviços. As salas abertas e o áudio em memória precisam ser encerrados antes da manutenção.

## Atualização e reversão

1. Faça o backup e anote a tag anterior. Defina uma tag nova em `ACOLHE_VERSAO` e execute `dc build app ner asr`. Conserve as imagens anteriores.
2. Execute `dc up -d --force-recreate --no-build --wait --wait-timeout 900` e repita o monitoramento. Recriar juntos os três serviços reaponta NER e ASR para o namespace de rede da nova instância. Abra o navegador após o deploy e confirme que os arquivos JS sendo servidos são os da nova tag.
3. Se precisar reverter, defina a tag antiga e execute `dc up -d --force-recreate --no-build --pull never --wait --wait-timeout 900`. Se mudou o formato dos dados, restaure também o backup anterior em um volume novo. Confira o monitoramento e abra um caso antes de retomar a demo.

As redes do Compose usam `172.30.94.0/29` e `172.30.95.0/29`. Se houver sobreposição com a rede da VM, ajuste os endereços do Compose e mantenha `--forwarded-allow-ips` com apenas o novo IP do Caddy. O navegador recebe as credenciais estáticas de TURN para a chamada, então restrinja as cotas e rotacione essas credenciais após a demonstração.
