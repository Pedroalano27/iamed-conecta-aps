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

Depois da medição, um envio extra para cada UBS pelo mesmo IP recebeu HTTP 429 com `Retry-After: 59`, confirmando a cota compartilhada. A vazão de 1.875,7 acolhimentos/min é a extrapolação da janela de 1,919 s. Capacidade sustentada em várias UBS, novos acolhimentos concorrendo com leituras do painel, filas com históricos longos, latência de rede externa e demanda simultânea de vídeo, ASR e NER seguem como **não medidas**. [Medição anterior e plano de piloto](IMPLANTACAO_PILOTO_CUSTOS.md#infraestrutura).

## Custo marginal da IA

O ensaio com S5-br-sp registrou **R$ 0,017 por acolhimento** e **R$ 0,013 por teleconsulta** para os dois rascunhos, com transcrição local. Para 300 pessoas que façam um acolhimento e um check-in de rotina no mês, a projeção é de **R$ 5,10 por UBS/mês** em chamadas de acolhimento. O check-in de rotina usa regras locais. Hospedagem, energia, tempo da equipe e uso do tira-dúvidas seguem como **não medidos**. [Medição de tokens](medicoes/custo_2026-12-04.json) · [Tarifa da Maritaca](https://docs.maritaca.ai/en/precos) · [Cenários do piloto](IMPLANTACAO_PILOTO_CUSTOS.md#2-custo-da-ia-por-paciente-e-por-ubs).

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
