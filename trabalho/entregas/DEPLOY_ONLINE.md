# AcolheAPS online · checklist F10

Atualizado na rodada 3, em 04/12/2026. A VM de destino aguarda escolha. O [guia da pilha](../../base/infra/online/README.md) cobre ensaio local, VM Linux, medição de TURN, monitoramento, backup, restauração, atualização e reversão.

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

- A sonda de monitoramento passou com o servidor de teste da API, o NER local e o ASR `small` em CPU, rodado numa porta da F10. Com endereços de teste indisponíveis para NER e ASR, reportou as duas falhas e retornou código 1. A API em `replay` também informou a versão ativa e a integridade do banco e da auditoria em `/api/saude/detalhe`.
- O ensaio de arquivos usou `tar` nativo do Windows. A restauração preservou uma amostra sintética dos três arquivos de estado. O [validador do backup](../../base/infra/online/validar_backup.py) passou com um SQLite sintético em modo WAL e rejeitou gzip truncado, banco corrompido, ausente ou vazio. O Compose resolveu as imagens de app, NER e ASR para duas tags. A troca de imagens, a restauração em volume Docker e a verificação HTTPS no celular seguem pendentes.
- Para concluir o aceite, escolher o alvo, publicar a URL HTTPS fixa, executar a jornada e a chamada em 4G, reiniciar sem perder dados e obter três rodadas consecutivas da F11 contra a URL.
