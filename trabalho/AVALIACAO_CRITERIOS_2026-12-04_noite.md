# AcolheAPS: relatório parcial de nota (04/12, ~19h50)

Esta é a mesma verificação de `AVALIACAO_CRITERIOS_2026-12-04_manha.md` (08h30), refeita no checkpoint da noite.

**Fontes:**
- Critérios e pesos: edital 01/2026, item 19.
- Entregáveis: edital, item 16.
- Jornada e pontos valorizados: desafio da Trilha 1.
- Checklist: ebook das equipes.

> **As notas são estimativas nossas, não da banca.** Servem para escolher onde pôr as horas que faltam: código congela às 22h e a entrega é sáb. 11h.

## Conferido agora (verificação cruzada)

| O quê | Resultado |
|---|---|
| Testes em `agentes/rodadas` | pytest **381**, contratos OK, fluxos **14 grupos** |
| Playwright contínuo (8838, IA falsa) | **20 ok · 0 falhas · 4 pulados**; inclui Tab e axe na entrada nova e `?ubs=norte` chegando só na fila da Norte |
| VM pública (`https://35.247.246.81.sslip.io`) | `/api/saude`, `index`, `equipe`, `paciente`, `guia` e `/api/acolhe/ubs` com HTTP 200 em < 0,5 s. Só checagem passiva |
| IA na VM | `LLM_PROVIDER=replay`: respostas gravadas da Maritaca, R$ 0. Texto livre novo não passa por LLM real até alguém pôr a chave |
| PR #29 (Eduardo, issue #25) | Os 5 ajustes conferem com o código: `qwen2.5:7b`, aviso dos 180 dias em `orientacoes.py` e arquivos citados existentes. A Declaração tinha perdido 9 itens feitos na competição; corrigido na branch do PR, com a versão combinada |
| Resumo executivo (PDF) | **Estava errado:** dizia que a teleconsulta só era oferecida com presencial em até 180 dias, contra a decisão do Godoy. Corrigido e regerado em **1 página** (641 palavras) |
| Regra dos 180 dias nos outros lugares | Corrigida em `ARGUICAO.md`, no cartão da barreira (`app.js`) e no texto da tarefa do ACS no ramo da gestante (`triagem.py`, só texto). `RESUMO_EXECUTIVO_rascunho.md` é corrigido pelo PR #29 |
| `IMPLANTACAO_PILOTO_CUSTOS.md` (agente de escala, sem commit) | Contas e âncoras conferidas: R$ 31,36 de IA por UBS/mês, VM a US$ 47,39 e ASR `small` a 1,50 min de áudio por min de CPU |
| Agentes Codex | **Sem cota desde 18h30 (volta às 22h20).** Rodadas 11–16 (pesquisa) e 28–33 (e2e) falharam e commitaram só log. Laços parados |

## 1. Pontuação: manhã × agora × possível na entrega

| Critério | Peso | Manhã | **Agora** | **Possível sáb. 11h** | O que sustenta a nota agora | O que falta para subir |
|---|---:|---:|---:|---:|---|---|
| Relevância e impacto em saúde | 20 | 16 | **17** | 19 | 4.969 ICSAP cardiovasculares em Goiânia (R$ 18,2 mi); pesquisa do pitch conferida (exclusão digital 60+, telemonitoramento −3,69 mmHg); indicadores do piloto declarados como hipótese | **Vídeo** com um paciente do início ao fim |
| Qualidade e funcionamento do MVP | 20 | 17 | **18** | 19 | VM pública com HTTPS (fim do túnel que mudava de URL); entrada separada paciente/equipe com link por UBS; 381 testes + 20 E2E com axe; teleconsulta validada ao vivo | **Seu teste agora no celular real** pela VM (câmera, microfone, link `?ubs=`); decidir Maritaca ou replay na demo |
| Uso adequado da IA | 15 | 13 | **13** | 14 | Triagem Maritaca 97,5% no holdout2 com 0 subtriagem; conversa guiada 8/8 × formulário 3/8; NER 98,4% dos nomes; travas determinísticas | Conversa nas 30 personas e orientações tc01–tc04 com a Maritaca **não foram medidas** (o Codex ficou sem cota). Na banca: "8 casos de dev; o teste fica para o piloto" |
| Viabilidade de implantação | 15 | 12 | **13** | 14 | Custo por UBS com VM rateada; papéis de TI, mantenedor, clínico e encarregado; retenção proposta; VM real no GCP; SOAP/PEC e FHIR | PR #30 do Bruno (viabilidade, em andamento até 22h); slide "quem faz o quê" |
| Segurança, ética, LGPD e risco | 15 | 14 | **14** | 15 | RIPD com risco residual; plano de incidente ANPD 15/2024; testes OWASP LLM; Maritaca descrita com precisão (br-sp, DPA); 192 sem IA; só humano baixa prioridade | **Merge do #29 e do #31** (Declaração de Componentes completa só no `dev` depois disso) |
| Escalabilidade e sustentabilidade | 10 | 8 | **8** | 9 | Multi-UBS isolado; correções de concorrência na auditoria e no check-in; rateio de VM | Painel com p95 de 3,69 s em carga mista ainda **não remedido** depois da correção |
| Pitch e respostas à banca | 5 | 2 | **2** | 5 | Resumo executivo de 1 página pronto; `ARGUICAO.md`; `PESQUISA_PITCH.md`; roteiro de gravação e casos de replay | **Não há slides nem vídeo.** Ensaio cronometrado (8 + 7 min) |
| **Total** | **100** | **~82** | **~85** | **~95** | | |

**Leitura:**
- O código já rende quase tudo o que pode. Os **~10 pontos** que faltam estão em **vídeo, slides e ensaio** (pitch e impacto) e no **teste no celular** (MVP).
- **Desempate** (impacto, MVP, viabilidade e segurança): o vídeo e o teste no celular reforçam os dois primeiros.

## 2. Checklist do ebook ("Antes de enviar")

| Item | Estado |
|---|---|
| MVP funciona de ponta a ponta e os acessos foram testados | 🟡 VM no ar e testes verdes; falta o seu teste no celular real |
| Pitch final preparado e ensaiado em 8 minutos | 🔴 Sem arquivo de slides |
| Resumo executivo de uma página concluído | ✅ `trabalho/entregas/resumo_executivo/AcolheAPS_resumo_executivo.pdf`, corrigido às 19h45 |
| Vídeo de demonstração de até 2 minutos gravado | 🔴 Roteiro pronto: `trabalho/entregas/video/ROTEIRO_GRAVACAO.md` e `CASOS_REPLAY.md` |
| Tecnologias, componentes e fontes declarados | 🟡 Pronto nos PRs #29 e #31; entra no `dev` com o merge |
| Riscos, limites, ética e privacidade revisados | ✅ RIPD, plano de incidente, arguição |
| Quatro entregáveis enviados até 05/12 às 11h | ⏳ |

## 3. PRs e branches

| PR | O quê | Estado |
|---|---|---|
| #29 (Eduardo) | Ajustes da issue #25 + Declaração combinada | Revisado e testado (376 passed, contratos OK). **Aguarda seu OK para merge** |
| #31 (`agentes/rodadas`) | Concorrência na auditoria e no check-in, E2E da entrada nova, custo por UBS, pesquisa do pitch, roteiro do vídeo, resumo executivo corrigido | Testado (381, contratos, fluxos, E2E 20/0). **Aguarda seu OK** |
| #30 (Bruno) | Viabilidade e escala (issue #24), volta 1 de 5 | Rascunho; o próprio PR pede para revisar só depois das 22h |

Os dois primeiros não conflitam em nenhuma ordem de merge. Depois do merge, a VM precisa ser atualizada (`implantar_vm.sh … origin/dev`, a partir da árvore principal) para pegar o cartão da barreira corrigido e as correções de concorrência.

## 4. O que fazer até a entrega, em ordem de pontos por hora

| # | Ação | Critérios | Ganho | Esforço | Quem |
|---|---|---|---:|---|---|
| 1 | Merge do #29 e do #31 e atualização da VM, **antes** dos seus testes | Segurança, MVP | (evita perder) | 15 min | Claude, com seu OK |
| 2 | Teste no celular real pela VM: `index.html?ubs=norte` no celular e `equipe.html` → fila no PC; teleconsulta com câmera e microfone | MVP | +1 | 30 min | Pedro + 1 pessoa |
| 3 | Gravar o vídeo de 2 min (é também o plano B da demo) | Pitch, impacto, MVP | +3 | 2 h | Pedro |
| 4 | 8 slides com os números do resumo executivo | Pitch | +2 | 2 h | Pedro + Eduardo |
| 5 | Revisar e integrar o PR #30 do Bruno depois das 22h (só documentos) | Viabilidade | +1 | 20 min | Claude |
| 6 | Ensaio cronometrado (8 + 7 min) com `ARGUICAO.md` | Pitch | +1 | 1 h | Todos, sáb. 7h–9h |

**Riscos para a banca, com resposta pronta:**
- **Demo em `replay`:** dizer que a demo usa respostas gravadas da Maritaca para não depender de rede e custo. Ligar a Maritaca só se você puser a chave e testar antes.
- **Conversa medida em 8 casos:** limitação declarada; o teste das 30 personas fica para o piloto.
- **Local estrito 82,5% / 77,5%:** dizer o número estrito, não só o agrupado.
- **Tudo sintético:** "evidência de protótipo, não de campo; o piloto mede o resto".
