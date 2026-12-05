# Escalabilidade do AcolheAPS

O MVP separa casos por UBS e permite registrar linhas de cuidado pelo backend. A linha ativa é escolhida por `ACOLHE_LINHA` e consultada em `GET /api/linhas`. HAS é a linha disponível no produto. Uma segunda linha, com duas perguntas e uma regra fictícia, exercita o mecanismo nos testes. Cada nova linha requer configuração, regras próprias e validação clínica. [Guia de linhas de cuidado](../../base/docs/LINHAS_DE_CUIDADO.md).

| Comum às linhas | Específico de HAS |
| --- | --- |
| Registro da linha no episódio (`linhas.py`, `main.py`), identificação, sessão e isolamento por UBS (`identificacao.py`, `sessao.py`) | Formulário e campos de extração (`triagem_has.yaml`, `acolhe_has.yaml`) |
| Persistência, auditoria, pipeline de mascaramento e verificação de evidência (`persistencia.py`, `audit.py`, `pii.py`, `extract.py`) | Regras de prioridade e destino e interpretação de PA (`triagem.py`), perguntas e filtros do fluxo de HAS (`conversa.py`) |
| Estrutura da fila, painel, check-in, vídeo e aprovação de orientações. A aplicação usa os resultados da linha para definir elegibilidade e exibir as ações correspondentes. | Conteúdo clínico, critérios de elegibilidade e códigos de hipertensão da exportação FHIR. Adaptar e testar telas e textos antes de ativar outra linha. |

O aviso experimental de queixa fora da linha HAS fica desligado por padrão (`ACOLHE_FORA_DA_LINHA=0`), à espera da revisão clínica. Em teste, a API da equipe sinaliza menções explícitas a diarreia, dor nas costas, gripe ou ansiedade em relatos mascarados sem menções reconhecidas da linha. O aviso se restringe à revisão da equipe e a classificação segue as regras vigentes.

## Capacidade medida localmente

Ensaio de 04/12/2026 às 04:49 BRT em Windows 11 com Intel Core i7-12650HX, uma instância da API em `127.0.0.1:8800`, SQLite e auditoria JSONL temporários. O ensaio prepara 1.000 acolhimentos sintéticos de uma UBS pelo fluxo do backend com LLM `mock` e NER desligado. Depois alterna 30 leituras HTTP sequenciais em cada rota, conferindo os IDs da fila, o total do painel e a integridade da auditoria. A preparação fica fora da janela medida. Reproduzir em `base` com `.venv/Scripts/python.exe -B tools/carga.py --fila-painel`. [Script de carga](../../base/tools/carga.py).

| Rota com 1.000 casos | Leituras bem-sucedidas | p50 | p95 | Erros |
| --- | ---: | ---: | ---: | ---: |
| `GET /api/acolhe/fila` | 30 | 334 ms | 422 ms | 0 |
| `GET /api/painel` | 30 | 289 ms | 333 ms | 0 |

Às 05:13 BRT, na mesma máquina e configuração, o ensaio dividiu 1.000 casos sintéticos em 600 na UBS Demo Centro e 400 na UBS Demo Norte. Duas sessões simultâneas, uma por UBS, alternaram 30 leituras de cada rota por unidade. Cada requisição também enviou a outra UBS no parâmetro `ubs`. As 120 respostas respeitaram a unidade da sessão. O ensaio conferiu os IDs e a UBS de cada caso na fila, o total distinto no painel de cada UBS e a integridade da auditoria. Reproduzir em `base` com `.venv/Scripts/python.exe -B tools/carga.py --multi-ubs`.

| UBS e rota em leitura simultânea | Casos na UBS | p50 | p95 | Erros em 30 leituras |
| --- | ---: | ---: | ---: | ---: |
| Centro, fila | 600 | 541 ms | 720 ms | 0 |
| Centro, painel | 600 | 466 ms | 575 ms | 0 |
| Norte, fila | 400 | 499 ms | 602 ms | 0 |
| Norte, painel | 400 | 516 ms | 619 ms | 0 |

Às 05:21 BRT, na mesma máquina e configuração, um ensaio partiu de filas vazias e alternou 60 POSTs sintéticos entre duas UBS, com até 8 envios simultâneos e uma sessão lendo a fila de cada unidade. Os 60 casos foram criados em 1,919 s, com 30 em cada UBS. As sessões iniciaram 21 leituras durante os envios e as filas respeitaram a unidade de cada sessão mesmo com a outra UBS no parâmetro `ubs`. A conferência final confirmou os IDs de cada unidade. Reproduzir em `base` com `.venv/Scripts/python.exe -B tools/carga.py --entradas-multi-ubs --acolhimentos 60 --concorrencia 8`.

| Operação durante o envio | Respostas bem-sucedidas | p50 | p95 | Erros |
| --- | ---: | ---: | ---: | ---: |
| Entrada, duas UBS | 60 | 229 ms | 308 ms | 0 |
| Fila, Centro | 11 | 198 ms | 268 ms | 0 |
| Fila, Norte | 10 | 196 ms | 265 ms | 0 |

Depois da medição, um envio extra para cada UBS pelo mesmo IP recebeu HTTP 429 com `Retry-After: 59`, confirmando a cota compartilhada. A vazão de 1.875,7 acolhimentos/min é a extrapolação da janela de 1,919 s. [Medição anterior e plano de piloto](IMPLANTACAO_PILOTO_CUSTOS.md#infraestrutura).

Às 05:37 BRT, na mesma máquina, o ensaio misto partiu de 600 casos sintéticos no Centro e 400 no Norte. Com até 8 envios simultâneos, criou 60 acolhimentos em 15,596 s e iniciou 28 leituras de fila e painel enquanto os envios estavam em andamento. As leituras usaram a sessão de cada UBS e enviaram a outra unidade no parâmetro `ubs`. Os painéis chegaram a 628 casos no Centro e 427 no Norte durante a carga. Na conferência final, os IDs das filas e os totais dos painéis corresponderam aos 630 casos do Centro e aos 430 do Norte, com a cadeia de auditoria íntegra. Depois da janela medida, as duas sondas extras pelo mesmo IP receberam HTTP 429 com `Retry-After: 45`. Reproduzir em `base` com `.venv/Scripts/python.exe -B tools/carga.py --carga-mista --acolhimentos 60 --concorrencia 8`.

| Operação com a base de 1.000 casos | Respostas bem-sucedidas | p50 | p95 | Erros |
| --- | ---: | ---: | ---: | ---: |
| Entrada, duas UBS | 60 | 2.049 ms | 2.238 ms | 0 |
| Fila, Centro | 9 | 1.966 ms | 2.301 ms | 0 |
| Painel, Centro | 5 | 3.300 ms | 3.688 ms | 0 |
| Fila, Norte | 9 | 1.988 ms | 2.266 ms | 0 |
| Painel, Norte | 5 | 3.264 ms | 3.661 ms | 0 |

A vazão de 230,8 acolhimentos/min extrapola a janela medida. Um primeiro ensaio com a mesma carga levou 19,804 s e também terminou sem erros. O volume pequeno de leituras limita a interpretação dos percentis. Filas com históricos longos, latência de rede externa e demanda simultânea de vídeo, ASR e NER seguem como **não medidas**.

### Etapas do painel sob carga

Às 05:44 BRT de 04/12/2026, o ensaio instrumentado na mesma configuração criou 60 acolhimentos em 20,381 s e registrou 18 leituras de fila e 12 de painel, todas sem erros. A conferência final nos painéis confirmou 630 e 430 casos, com auditoria íntegra. Reproduzir em `base` com `.venv/Scripts/python.exe -B tools/carga.py --carga-mista --acolhimentos 60 --concorrencia 8 --detalhar-painel`.

| Tempo no servidor nas 12 leituras do painel | p50 | p95 |
| --- | ---: | ---: |
| Cópia dos casos da UBS | 541 ms | 2.257 ms |
| Leitura e filtro dos registros da auditoria por UBS | 453 ms | 2.026 ms |
| Segunda leitura da auditoria e verificação da cadeia de hashes | 104 ms | 151 ms |
| Requisição inteira no servidor | 3.376 ms | 4.672 ms |

A cópia e o filtro incluíram a espera por acesso ao estado compartilhado. O ensaio mediu o tempo decorrido dessas etapas, incluindo contenção e escalonamento entre threads. Os percentis foram calculados por etapa e não podem ser somados. Com 12 leituras, o p95 corresponde ao máximo observado. A separação entre espera pelo bloqueio e tempo de processamento de cada etapa segue como **não medida**.

### Painel após as otimizações de leitura

Às 12h43 e 12h45 BRT de 04/12/2026, a mesma máquina repetiu o ensaio misto instrumentado com 60 entradas, até oito envios simultâneos e 1.000 casos iniciais nas duas UBS. As mudanças adiam a abertura de uma transação até encontrar check-ins vencidos e usam uma única leitura da cadeia de auditoria para filtrar os eventos da UBS e verificar os hashes. A integridade continua sendo verificada em toda a cadeia. A sessão de cada UBS confirmou os 630 e 430 casos esperados, com zero erros nas duas rodadas.

| Operação | Antes p50 / p95 | Depois p50 / p95 | Respostas antes / depois |
| --- | ---: | ---: | ---: |
| Painel no servidor, duas UBS | 2.430 / 4.533 ms | 2.452 / 3.453 ms | 12 / 14 |
| Painel HTTP, Centro | 2.337 / 4.304 ms | 2.481 / 3.091 ms | 6 / 7 |
| Painel HTTP, Norte | 2.497 / 4.543 ms | 2.463 / 3.504 ms | 6 / 7 |
| Entrada HTTP, duas UBS | 1.936 / 2.800 ms | 1.836 / 2.153 ms | 60 / 60 |

O p95 do painel no servidor caiu 24% neste par de ensaios. Com essas amostras, o p95 é a maior latência observada. A janela de envios foi de 15,474 s antes e 13,954 s depois. A cópia dos casos da UBS e o filtro dos registros ainda concorrem pela trava de estado durante os envios. Reproduzir com `tools/carga.py --carga-mista --detalhar-painel --acolhimentos 60 --concorrencia 8`.

### Quantas UBS cabem em uma VM

A VM de referência da F10 tem 4 vCPUs, 8 GB e 50 GB de disco. No notebook, o ASR CPU `small` processou 1,50 min de áudio por minuto acumulado de CPU em uma amostra sintética de 120 s. Para dimensionar o piloto, a estimativa destina o equivalente a 2 vCPUs ao ASR durante 20 dias de 8 h. Isso dá `2 × 20 × 8 × 60 × 1,50 = 28.800` minutos de áudio por mês. Os cenários supõem um acolhimento por pessoa no mês e teleconsulta para 20%. Cada teleconsulta de 20 min pode gerar duas trilhas completas, somando 40 min de áudio para processar. [VM e ensaio de ASR da F10](DEPLOY_ONLINE.md#custo-do-servidor).

| Cenário mensal por UBS | Teleconsultas | Minutos de áudio por UBS | UBS por VM pelo orçamento de ASR | Acolhimentos/min na média de expediente, somando as UBS |
| --- | ---: | ---: | ---: | ---: |
| 300 pessoas acompanhadas | 60 | 2.400 | 12 | 0,38 |
| 1.600 pessoas acompanhadas | 320 | 12.800 | 2 | 0,33 |

Como referência para a API, o ensaio local misto com duas UBS e 1.000 casos criou 60 acolhimentos em 15,596 s, com p95 de 2,24 s na entrada e até 3,69 s no painel, sem erros. A média de chegadas ao longo do expediente esconde picos. O ensaio usou IA simulada e NER desligado. Os valores de 12 e 2 UBS são estimativas de orçamento mensal de CPU. A capacidade da pilha completa na VM segue como **não medida**, incluindo CPU compartilhada com NER, filas em horário de pico, transcrições simultâneas, memória e tráfego TURN. [Rateio de custos](IMPLANTACAO_PILOTO_CUSTOS.md#custo-mensal-por-ubs-com-servidor-rateado).

### Ensaio complementar de estresse de concorrência e diagnóstico de gargalo (04/12, porta 8854)

Às 19h52–20h00 BRT de 04/12/2026, em Windows 11 Pro com AMD Ryzen 7 7800X3D (8 núcleos / 16 threads, 30,9 GB RAM, Python 3.11.9), foram repetidos os cenários em porta isolada (`--porta 8854`, `LLM_PROVIDER=mock`, NER desligado) e acrescentados dois ensaios de estresse de concorrência (`--concorrencia 30` em fila vazia e `--concorrencia 24` em carga mista sobre 1.000 casos). Todos os 6 ensaios concluíram com **0 erros**, isolamento multi-UBS intacto, cadeia de auditoria íntegra e `HTTP 429` confirmado nas sondas pós-carga.
> Este ensaio rodou sobre o `dev` de 04/12 (`8485efc`), **antes** das otimizações de leitura do painel descritas acima. O gargalo de `_ultimo_hash()` continua no código. Repetir depois do merge para medir o efeito somado.

| Cenário (`tools/carga.py --porta 8854`) | Base | Concorrência | Duração | Entrada p50 / p95 | Fila p50 / p95 | Painel p50 / p95 |
|---|---:|---:|---:|---:|---:|---:|
| `--entradas-multi-ubs` (60 POST) | 0 | 8 | 0,998 s | 120 / 171 ms | 90–95 / 131–146 ms | — |
| `--entradas-multi-ubs` (60 POST, estresse) | 0 | 30 | 1,084 s | 465 / 564 ms | 204–465 / 440–605 ms | — |
| `--fila-painel` (30 leituras cada) | 1.000 | 1 | — | — | 302 / 357 ms | 276 / 339 ms |
| `--multi-ubs` (600 Centro + 400 Norte) | 1.000 | 2 | — | — | 427–441 / 506–509 ms | 435–440 / 622–627 ms |
| `--carga-mista --detalhar-painel` (60 POST) | 1.000 | 8 | 18,362 s | 2.275 / 2.780 ms | 2.139–2.200 / 2.597–2.869 ms | 2.928–3.156 / 3.439–3.929 ms |
| `--carga-mista --detalhar-painel` (60 POST, estresse) | 1.000 | 24 | 14,364 s | 4.860 / 5.995 ms | 2.727–4.257 / 4.716–5.099 ms | 6.230–6.642 / 6.665–6.853 ms |

- **Gargalo comprovado no código (`app/audit.py:18-48`):** na mesma concorrência (`c=8`), passar de 0 para 1.000 casos multiplicou em **18,4×** a duração dos 60 POSTs (0,998 s → 18,362 s). A causa direta é que `audit.registrar()` segura `_TRAVA` e chama `_ultimo_hash()` → `listar(1)` → `LOG.read_text()`, lendo e fatiando o arquivo `audit.jsonl` inteiro a cada evento gravado (`O(N)` por escrita). Somado à trava única do SQLite (`BEGIN IMMEDIATE`, `PRAGMA secure_delete = ON`) e à cópia profunda em `_copiar_fila`, elevar a concorrência para `c=24` levou o painel a **p95 de 6,85 s** (`copia_casos` p95 = 3.064 ms; `leitura_e_filtro_auditoria` p95 = 2.692 ms).
- **Ação arquitetural objetiva para piloto multi-UBS:** antes de ultrapassar alguns milhares de eventos acumulados, substituir a leitura completa em `_ultimo_hash()` (ou migrar estado e auditoria para **PostgreSQL** transacional + **Redis**). Detalhes completos em [PESQUISA_VIABILIDADE_ESCALA.md](../tarefas_extras/PESQUISA_VIABILIDADE_ESCALA.md).

## Custo marginal da IA

O ensaio com S5-br-sp registrou **R$ 0,017 por acolhimento** e **R$ 0,013 por teleconsulta** para os dois rascunhos, com transcrição local. Para 300 pessoas que façam um acolhimento e um check-in de rotina no mês, a projeção é de **R$ 5,10 por UBS/mês** em chamadas de acolhimento. O check-in de rotina usa regras locais. Hospedagem, energia, tempo da equipe e uso do tira-dúvidas seguem como **não medidos**. [Medição de tokens](medicoes/custo_2026-12-04.json) · [Tarifa da Maritaca](https://docs.maritaca.ai/en/precos) · [Cenários do piloto](IMPLANTACAO_PILOTO_CUSTOS.md#2-custo-da-ia-por-paciente-e-por-ubs).

## Pacientes simultâneos com IA lenta (04/12, 22h50)

**Pergunta.** Com um só processo, como na VM, a espera pela IA atrasa quem está usando o resto do sistema?

**Ensaio.** [`base/tools/estresse_ia_lenta.py`](../../base/tools/estresse_ia_lenta.py), numa réplica local da VM:
- 1 worker e NER real com falha fechada;
- Maritaca simulada com **5 s** por resposta;
- cada paciente faz 2 turnos de conversa e envia o acolhimento;
- ao mesmo tempo, 3 pessoas da equipe leem fila e painel a cada 0,5 s.

| Pacientes ao mesmo tempo | Threads | `/api/saude` p95 | Fila p95 | Painel p95 | Conversa p95 | Erros |
|---:|---:|---:|---:|---:|---:|---:|
| 30 | 40 (padrão) | 23 ms | 51 ms | 172 ms | 6,6 s | 0 |
| 60 | 40 (padrão) | **4,5 s** | **5,2 s** | **5,1 s** | 11,5 s | 0 |
| 60 | **200** | 40 ms | 152 ms | 202 ms | 7,2 s | 0 |
| 120 | 200 | 2,3 s | 740 ms | 2,4 s | 10,9 s | 0 |

**O que mudou.** Com 40 threads, 60 conversas esperando a IA ocupavam todas, e fila, painel e checagem de saúde entravam na mesma espera. Agora o app sobe com **200 threads**, configurável por `ACOLHE_THREADS`; thread parada esperando rede custa pouco.

**Leitura.**
- Com **60 pacientes simultâneos** num worker, a equipe não sente a IA, e o tempo da conversa é o da própria IA.
- Com 120, não há erro, mas a CPU vira o limite.
- Falhas passageiras da Maritaca (rede, 429 e 5xx) agora têm até 2 novas tentativas com espera curta. Timeout e chave inválida falham na hora.

**Limite.** Ensaio local, com IA simulada. Na VM, um turno de conversa com a Maritaca levou de 3,8 a 10 s nos testes de 04/12; resumo e orientações, com respostas mais longas, demoram mais.

## Limites e caminho de expansão

| Limite do MVP | Próximo passo para um piloto maior |
| --- | --- |
| SQLite com um processo responsável pelas escritas e cópias do estado em memória. Fila e painel percorrem os casos. O painel lê e verifica a auditoria JSONL. | Migrar estado e auditoria para PostgreSQL com transações e índices por UBS. Paginar a fila e medir a agregação de indicadores com volumes representativos. |
| Cotas por IP e sinalização WebRTC ficam em memória por processo. As trilhas temporárias de áudio também ficam na instância que as recebeu. | Compartilhar cotas e sinalização com Redis e expiração. Preservar a afinidade da sessão de áudio durante a chamada e o descarte ao encerrá-la. Repetir os ensaios com mais de uma instância antes de ampliar o piloto. |
| O ambiente de demonstração oferece duas UBS e login por PIN. | Integrar a identidade da equipe ao município, vincular perfis às UBS e repetir o ensaio com mais unidades e novos acolhimentos em paralelo. |

Cada IP tem até 60 requisições por minuto na entrada e outras 60 compartilhadas entre a conversa do acolhimento e a ajuda com perguntas. O limite usa o IP reconhecido pelo servidor, de modo que pessoas na mesma rede podem dividir a cota mesmo escolhendo UBS diferentes. Quando a cota se esgota, o formulário ainda pode mostrar o 192 e a conversa pode devolver a pergunta fixa ou o alerta pelas regras locais. O tira-dúvidas da orientação aprovada exige o token do episódio e fica fora dessas duas cotas.

## Interoperabilidade

`GET /api/acolhe/fila/{id}/fhir` exporta um `Bundle` FHIR R4 com o paciente sem contato, o acolhimento, a PA referida quando disponível e a condição de hipertensão a confirmar para a linha HAS. Atribui o relato ao paciente quando há declaração explícita no texto preenchido por ele. O acesso é de enfermagem ou medicina da mesma UBS e o registro de auditoria leva o ID do caso. O SOAP permanece disponível para cópia manual no PEC. Em produção, buscar a identidade no e-SUS APS, preparar o envio ao PEC e validar o modelo aplicável e o credenciamento para a RNDS. A exportação atual foi testada localmente. A homologação RNDS segue pendente. [FHIR R4](https://hl7.org/fhir/R4/bundle.html) · [Guia oficial de integração da RNDS](https://fhir.saude.gov.br/pt-BR/integracao.html).

## Implantação local

O Docker Compose define uma instância da API, NER com o BERTimbau fornecido à parte e ASR opcional por CPU. SQLite e auditoria ficam em volume persistente. A configuração Compose foi validada com e sem o perfil de ASR. O endpoint `GET /api/saude` foi verificado localmente. Build das imagens, inicialização dos contêineres e tempo de instalação **não testados** nesta rodada por falta de acesso ao Docker. [Roteiro de instalação](../../base/infra/ubs/README.md).
