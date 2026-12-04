# AcolheAPS online · checklist F10

Atualizado na rodada 18, em 04/12/2026. O destino aguarda a escolha do Pedro às 16h. O guia da pilha cobre ensaio local, medição de TURN, monitoramento, backup, restauração, atualização e reversão. [Guia da pilha](../../base/infra/online/README.md)

O Compose CLI resolveu as configurações de ensaio e VM. O Caddy 2.11.9 adaptou o Caddyfile nos dois modos. O sandbox devolveu `permission denied` ao acessar o Docker Engine do Desktop. Nenhum contêiner desta pilha subiu. O ensaio isolado na máquina usou Caddy nativo e o servidor de testes com IA simulada.

| Item | Estado | Evidência e correção |
| --- | --- | --- |
| HTTPS e contexto seguro | Ensaio local parcial | Caddy nativo redirecionou HTTP 9080 para HTTPS 9443 com status 308. A cadeia da CA interna foi validada e `GET /api/saude` retornou `{"ok":true}`. Conferir certificado público, câmera, microfone e `window.isSecureContext` no celular. |
| TURN forçado | Ensaio pendente | coturn com autenticação, portas 3478 UDP/TCP e 49160–49200 UDP, e mapeamento IPv4 público do relay. A F11 deve rodar os dois lados em modo `relay`, conferir o par selecionado, áudio bidirecional e tráfego em cinco minutos entre 4G e Wi-Fi. A prova de alocação sozinha é insuficiente. |
| Links públicos e e-mail | Configuração conferida | `ACOLHE_PUBLIC_URL` chega ao app e coincide com a origem do Caddy. O app monta o link com essa origem. Abrir link paciente em 4G e testar entrega separada por SMTP se configurado. |
| Proxy e cota por IP | Configuração conferida | Uvicorn confia apenas em `172.30.94.2`, IP do Caddy. A regra de cota usa `request.client.host`. No ensaio, comparar o limite entre dois clientes e conferir que um cabeçalho encaminhado fornecido pelo cliente não muda a cota. |
| ASR em CPU | Modelos medidos isoladamente | `small` levou 20,70 s e `base` levou 7,28 s em CPU no notebook. Mantido `small` por padrão com volume de modelos. O tempo de “encerrar → pronto” inclui a teleconsulta, o transporte e o processamento do app e segue pendente no Docker. Se ultrapassar cerca de 60 s, ensaiar `base` e conferir a qualidade. |
| NER obrigatório | Configuração e serviço local conferidos | `PII_EXIGIR_NER=1` e bind somente leitura do modelo. O NER já ligado em 8766 identificou `NOME` e `ENDERECO` numa frase inventada. Isso mede o serviço existente. Ainda falta validar o NER do Compose e simular sua indisponibilidade na pilha. |
| Persistência | Ensaio local parcial | SQLite, auditoria e medição de uso da IA compartilham o volume `estado`. Em processos nativos com estado temporário, o reinício em `replay` preservou caso, link e auditoria. O arquivo de backup restaurou SQLite, cadeia da auditoria e medição sintética. Falta repetir com os volumes do Compose. |
| Instância única | Configuração conferida | Um worker Uvicorn. A sinalização e o áudio temporário ficam em memória. |
| Cache do service worker | Código conferido | O `sw.js` só trata Push e clique na notificação. A API entrega os estáticos com `Cache-Control: no-cache`. Falta validar atualização do JS num navegador com cache prévio após trocar a tag. |
| Fuso horário | Configuração conferida | `TZ=America/Sao_Paulo` no app. Conferir a apresentação de data e hora no painel e no lembrete. |
| Exposição | Ensaio local parcial | O Caddy nativo devolveu `noindex, nofollow` e 404 na rota de teste do Jitsi. O Compose desativa o log de acesso do Uvicorn, recusa o PIN padrão e mantém NER e ASR sem portas públicas. A F4 recebeu o pedido de aviso na entrada principal (F10-01). |
| Custo | Preço de referência e caminho de persistência conferidos | O Compose grava a medição em `/state/uso_ia.jsonl`, no volume gravável que sustenta o teto mensal. Ensaio F10 em `replay`, sem chamadas à Maritaca. Pedro define o limite da chave e registra o gasto da demo após escolher o alvo. |
| Jitsi | Configuração conferida | O Compose online usa a chamada WebRTC do próprio AcolheAPS. Jitsi segue como alternativa local. |

## Escolha do link fixo da banca às 16h

| Opção | Pré-requisito para começar | Estimativa de planejamento | Caminho da mídia |
| --- | --- | --- | --- |
| Túnel nomeado no PC | Domínio ativo na Cloudflare, PC ligado, Docker e conector | 30–45 min com imagens, modelos e credencial de relay disponíveis | TURN externo acessado diretamente pelo navegador |
| VM Linux | VM com Docker, IPv4 público, acesso ao DNS e cópia do NER | 60–90 min a partir de uma VM acessível | coturn no IPv4 público da VM |

Os tempos ainda são estimativas. Ativação de conta ou domínio, primeiro build, downloads e propagação do DNS podem estender a janela.

### A. Túnel nomeado no PC

1. Pedro entra na conta Cloudflare que administra o domínio, escolhe um subdomínio exclusivo e cria um túnel em **Networking → Tunnels**. Instale o `cloudflared` no PC com o comando do painel e guarde o token do conector fora do repositório. [Túnel gerenciado no painel](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/get-started/create-remote-tunnel/)
2. Em `base/infra/online`, Pedro prepara o `.env` privado a partir de `.env.example`, com PIN próprio, credencial de TURN externo e `LLM_PROVIDER=replay`. Defina `ACOLHE_PUBLIC_URL=https://<subdomínio>`, `ACOLHE_STATE_VOLUME=acolhe-online-tunel_estado` e `TURN_PUBLIC_IP=127.0.0.1` para a interpolação do Compose base. Use Compose 2.24.4 ou posterior. O arquivo adicional publica a origem em `127.0.0.1:9080`, com coturn local inativo. Use essa instância dedicada para o link fixo. [Regras de mesclagem do Compose](https://docs.docker.com/reference/compose-file/merge/)

   ```powershell
   docker compose -p acolhe-online --env-file .env -f compose.yml -f compose.tunnel.yml config --quiet
   if ($LASTEXITCODE -ne 0) { throw 'Configuração do túnel inválida.' }
   docker compose -p acolhe-online --env-file .env -f compose.yml -f compose.tunnel.yml up -d --build --wait --wait-timeout 900
   if ($LASTEXITCODE -ne 0) { throw 'Pilha do túnel indisponível.' }
   Get-Content -LiteralPath ./monitorar.py -Encoding UTF8 -Raw | docker compose -p acolhe-online --env-file .env -f compose.yml -f compose.tunnel.yml exec -T app python -
   ```

3. Com a sonda em `OK`, Pedro cria a rota **Published application** do subdomínio para `http://127.0.0.1:9080` e confere o CNAME do túnel no DNS. Ative o redirecionamento HTTP → HTTPS e o bypass de cache para esse hostname. Mantenha `CF-Connecting-IP` habilitado. O Caddy usa esse cabeçalho para sobrescrever `X-Forwarded-For`. [DNS do túnel](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/routing-to-tunnel/dns/) · [Cabeçalhos da Cloudflare](https://developers.cloudflare.com/fundamentals/reference/http-headers/) · [Regras de cache](https://developers.cloudflare.com/cache/how-to/cache-rules/settings/)

### B. VM Linux com Docker

1. Pedro cria a VM na conta do provedor ou pede acesso à VM do CEIA, com 4 vCPU, 8 GB, 50 GB de disco e IPv4 público. Aponte o registro A de um subdomínio para esse IPv4 em modo DNS direto ou use o nome `<IPv4-público>.sslip.io`. Abra no host e no provedor TCP 80/443, UDP e TCP 3478 e UDP 49160–49200. [HTTPS automático do Caddy](https://caddyserver.com/docs/automatic-https#overview)
2. Pedro leva a versão aprovada e a pasta do modelo `ml/runs/bertimbau/modelo` para a VM. Prepara o `.env` privado com PIN próprio, credenciais coturn e os valores de origem, portas e relay da seção VM Linux. Use `LLM_PROVIDER=replay` no primeiro aceite. A chave e o teto da Maritaca, VAPID e SMTP são configurados pelo Pedro se esses serviços entrarem na demo. [Configuração da VM](../../base/infra/online/README.md#vm-linux)
3. A partir de `base/infra/online`, suba a pilha e confira a sonda interna. Faça a checagem pública depois de o Caddy emitir o certificado.

   ```sh
   dc() { docker compose -p acolhe-online --env-file .env "$@"; }
   dc config --quiet && dc up -d --build --wait --wait-timeout 900 && dc exec -T app python - < monitorar.py
   ```

### Aceite do endereço

- No 4G, verifique `GET /api/saude` com certificado válido e cabeçalho `X-Robots-Tag: noindex, nofollow`. Gere um link de paciente sintético, confira a origem HTTPS e abra-o num segundo aparelho. Verifique câmera e microfone e compare a cota entre duas redes, incluindo uma requisição com `X-Forwarded-For` fornecido pelo cliente.
- Confira que o link continua abrindo após reiniciar apenas o novo conector, no túnel, ou a nova pilha, na VM. Valide a teleconsulta com relay forçado antes de incluí-la no roteiro ao vivo.
- Para migrar do túnel para a VM mantendo a URL, restaure o volume na VM se precisar preservar links, mantenha `ACOLHE_PUBLIC_URL` e troque a rota do hostname do túnel pelo IPv4 da VM no DNS. Repita o aceite no 4G após a emissão do certificado.

### TURN para o túnel nomeado

O túnel de aplicação leva HTTPS e sinalização. O coturn precisa receber TURN e tráfego de relay pelas portas públicas. Assumir que o UDP usado pelo conector QUIC publica essas portas deixaria o navegador sem relay. Com um relay externo, a mídia vai diretamente do navegador ao TURN. [Protocolos do Cloudflare Tunnel](https://developers.cloudflare.com/tunnel/concepts/routing/) · [Portas do Cloudflare Realtime TURN](https://developers.cloudflare.com/realtime/turn/)

- Se Pedro escolher Cloudflare Realtime TURN, ele cria uma chave TURN no painel e emite uma credencial temporária no servidor. A chave emissora fica no servidor. Para uma demonstração curta, configure uma URL única da resposta em `TURN_URL`, o `username` em `TURN_USER` e a `credential` em `TURN_PASS`, com validade que cubra o ensaio. Comece com UDP e ensaie TLS na 443 separadamente se a rede bloquear UDP. O app atual entrega esse par aos navegadores da sala. Renove as credenciais antes de vencer e recrie a instância em uma janela sem chamadas. Uso contínuo exige emissão temporária integrada ao backend. A referência publicada em 04/12/2026 é US$ 0,05 por GB de saída do relay, quando usado sem o SFU da Cloudflare. [Emissão de credenciais](https://developers.cloudflare.com/realtime/turn/generate-credentials/) · [Preços e transportes](https://developers.cloudflare.com/realtime/turn/)
- Se Pedro escolher coturn próprio, publique o relay em uma VM com IPv4 e configure o app para usar esse endereço. A F11 deve validar ambas as pontas com `iceTransportPolicy: "relay"`, confirmar os candidatos selecionados, mídia nos dois sentidos e tráfego durante cinco minutos entre 4G e Wi-Fi.

## Plano B se a internet cair na apresentação

- [ ] Antes da apresentação, deixe os slides e o MP4 final no notebook e em uma cópia local de reserva. Desligue a rede e ensaie a reprodução completa, incluindo áudio e projeção.
- [ ] Se houver demonstração interativa, deixe uma instância local isolada em `replay` pronta antes do ensaio. Prepare imagens e modelos com antecedência, valide o HTTPS local e repita sem rede o botão **Carregar demo**, o alarme 192 e a fila. Use dados sintéticos e identifique o replay como respostas gravadas.
- [ ] Se o acesso público falhar, reproduza o MP4 local. Use a instância local para perguntas sobre os fluxos que passaram no ensaio sem rede. Mostre a teleconsulta pelo trecho gravado se a chamada estiver indisponível. [Roteiro do vídeo](PITCH_E_VIDEO_rascunho.md#roteiro-da-demo-2-min-com-plano-b-em-vídeo-e-llm_providerreplay)

## Custo do servidor

Valores de referência consultados em 04/12/2026. A estimativa usa 730 horas ligadas por mês, preços públicos sob demanda em dólares e disco com 10 unidades de desempenho por GB.

| Parcela | Referência ou medição |
| --- | --- |
| VM Linux no Brasil | OCI `VM.Standard.E4.Flex`, São Paulo (`sa-saopaulo-1`), 2 OCPUs AMD equivalentes a 4 vCPUs e 8 GB. Compute custa US$ 0,062/h ou **US$ 45,26/mês** (2 × 0,025 + 8 × 0,0015). [Tabela de preços OCI, SKUs B93113 e B93114](https://www.oracle.com/br/a/ocom/docs/corporate/pricing/oracle-paas-and-iaas-global-price-list.pdf#page=54) · [Regiões OCI](https://docs.oracle.com/pt-br/iaas/Content/General/Concepts/regions.htm) |
| Disco | 50 GB de volume balançado a US$ 0,0425/GB-mês, cerca de US$ 2,13/mês. **VM e disco: US$ 47,39/mês** antes de descontos, tributos, backup adicional e IA. [Tabela de preços OCI, SKUs B91961 e B91962](https://www.oracle.com/br/a/ocom/docs/corporate/pricing/oracle-paas-and-iaas-global-price-list.pdf) |
| ASR `small` | 20,70 s de relógio e 79,78 s acumulados de CPU para 120 s de áudio. **1,50 min de áudio/min de CPU** e 5,80 min de áudio por minuto de relógio. |
| ASR `base` | 7,28 s de relógio e 28,06 s acumulados de CPU para 120 s de áudio. **4,28 min de áudio/min de CPU** e 16,49 min de áudio por minuto de relógio. |
| Tráfego TURN | Medição em 4G e Wi-Fi pendente. A [sonda da VM](../../base/infra/online/medir_turn.py) coleta bytes de entrada e saída da interface em 300 s. O cálculo foi conferido com contadores sintéticos. A OCI publica franquia mensal de 10 TB de saída para América do Sul e US$ 0,025/GB acima da franquia. [Tabela de preços OCI, SKU B93455](https://www.oracle.com/br/a/ocom/docs/corporate/pricing/oracle-paas-and-iaas-global-price-list.pdf) |

Benchmark ASR de 04/12 executado diretamente no Windows, Intel Core i7-12650HX, com `faster-whisper` em CPU INT8, quatro threads e os parâmetros de inferência do serviço. Foram usados 120 s de áudios sintéticos em português do projeto, com pausas de 0,5 s. Cada modelo processou o áudio uma vez, com pesos já carregados e consumo integral dos segmentos. A medição de capacidade na VM, o teste de precisão e a carga concorrente ainda precisam ser avaliados.

## Operação e aceite

- Rodada 14. O Compose validou os modos local, VM e túnel e confirmou que a configuração de túnel publica somente a porta de loopback 9080. No Windows, o Caddy nativo encaminhou IPv4 e IPv6 de um conector simulado, sobrescreveu os valores de encaminhamento enviados pelo cliente e devolveu `noindex`. A publicação pelo conector real, o teste de cota de ponta a ponta e o relay em 4G e Wi-Fi aguardam o destino.
- A sonda de monitoramento passou com o servidor de teste da API, o NER local e o ASR `small` em CPU, rodado numa porta da F10. Com endereços de teste indisponíveis para NER e ASR, reportou as duas falhas e retornou código 1. A API em `replay` também informou a versão ativa e a integridade do banco e da auditoria em `/api/saude/detalhe`.
- O ensaio de arquivos usou `tar` nativo do Windows. A restauração preservou uma amostra sintética dos três arquivos de estado. O [validador do backup](../../base/infra/online/validar_backup.py) passou com um SQLite sintético em modo WAL e rejeitou gzip truncado, banco corrompido, ausente ou vazio. O Compose resolveu as imagens de app, NER e ASR para duas tags. A troca de imagens, a restauração em volume Docker e a verificação HTTPS no celular seguem pendentes.
- Rodada 15. O roteiro fecha a entrada pública durante a cópia, extrai em volume vazio e confere a cadeia de auditoria antes de ativar o volume restaurado. Em ensaio nativo, o validador rejeitou entradas duplicadas, links e caminhos fora da raiz. O SQLite com WAL, a auditoria e a medição de IA sintéticos foram restaurados, e a verificação da aplicação detectou a alteração de um registro da auditoria. O bloqueio de volume ocupado e a execução completa do roteiro aguardam o Docker Engine.
- Rodada 16. O roteiro de manutenção aguarda API, NER e ASR e executa a sonda interna antes de reabrir o Caddy após backup, restauração, atualização ou reversão. A sonda do NER exige que os intervalos retornados cubram o nome e o endereço sintéticos por inteiro. A sequência de manutenção ainda precisa ser executada com o Docker Engine.
- Rodada 17. O roteiro confere a cadeia da auditoria antes de compactar e faz o backup da atualização com a entrada fechada até a troca de versão. No ensaio nativo com dados sintéticos, o verificador da aplicação aceitou a cadeia íntegra e bloqueou a cópia depois da alteração de um registro. A validação do SQLite passou no arquivo íntegro. A execução do roteiro completo, incluindo troca e reversão de tag, aguarda acesso ao Docker Engine.
- Para concluir o aceite, escolher o alvo, publicar a URL HTTPS fixa, executar a jornada e a chamada em 4G, reiniciar sem perder dados e obter três rodadas consecutivas da F11 contra a URL.
