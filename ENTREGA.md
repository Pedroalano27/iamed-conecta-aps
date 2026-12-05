# Entrega oficial · AcolheAPS · versão 0.1

**1º IA Med Challenge 2026 · Trilha 1 (IA para Atenção Primária e Saúde Digital) · Desafio Conecta APS**

Prazo: 05/12/2026, 11h (edital, item 9). O que estiver neste repositório e nos arquivos enviados até esse horário é a versão oficial.

> Protótipo **não validado clinicamente**. Todos os casos, falas e transcrições são **sintéticos**. A IA organiza, apoia e prioriza; quem decide é o profissional de saúde. Não é diagnóstico nem substitui o profissional.

## Os quatro entregáveis (edital, item 16)

| # | Entregável | Onde está | Situação |
|---|---|---|---|
| I | MVP ou acesso à demonstração | Online: https://35.247.246.81.sslip.io (nesta versão piloto, as telas da equipe aceitam qualquer PIN; a tela de login avisa). Código: este repositório. Para rodar local sem chave de API, veja o [README](README.md#rodar-windows-powershell-na-raiz-do-repo). | Enviado |
| II | Apresentação do pitch | Enviada à organização pelo formulário oficial em 05/12/2026. Fica fora do repositório por causa do tamanho do vídeo embutido. | Enviado |
| III | Resumo executivo de uma página | [`entrega/Resumo_Executivo_AcolheAPS.pdf`](entrega/Resumo_Executivo_AcolheAPS.pdf). A fonte editável é [`entrega/resumo_executivo.html`](entrega/resumo_executivo.html). | Enviado |
| IV | Vídeo de até 2 minutos | Enviado à organização pelo formulário oficial em 05/12/2026 (MP4 de até 2 minutos, por link). Fica fora do repositório por causa do tamanho. | Enviado |

Documentos de apoio:
- Declaração de componentes, tecnologias, modelos, APIs e fontes (item 12): [`base/docs/DECLARACAO_COMPONENTES.md`](base/docs/DECLARACAO_COMPONENTES.md).
- RIPD preliminar: [`trabalho/entregas/RIPD_simplificado.md`](trabalho/entregas/RIPD_simplificado.md).
- Plano de incidente LGPD: [`trabalho/entregas/PLANO_INCIDENTE_LGPD.md`](trabalho/entregas/PLANO_INCIDENTE_LGPD.md).
- Implantação, piloto e custos: [`trabalho/entregas/IMPLANTACAO_PILOTO_CUSTOS.md`](trabalho/entregas/IMPLANTACAO_PILOTO_CUSTOS.md).
- Escalabilidade: [`trabalho/entregas/ESCALABILIDADE.md`](trabalho/entregas/ESCALABILIDADE.md).
- Fontes dos números do pitch, marcadas como conferidas ou a conferir: [`trabalho/entregas/PESQUISA_PITCH.md`](trabalho/entregas/PESQUISA_PITCH.md).
- Revisão clínica: [`trabalho/entregas/REVISAO_CLINICA_GODOY.md`](trabalho/entregas/REVISAO_CLINICA_GODOY.md).

## O desafio pede, o MVP mostra (Documento do Desafio, Trilha 1)

| Pedido do desafio | Onde está no AcolheAPS |
|---|---|
| Entrada digital e coleta estruturada | `paciente.html`. Acolhimento por texto, voz ou com familiar/ACS, conversa guiada (`app/conversa.py`) e extração com evidência literal (`app/extract.py`). O paciente confere os fatos. |
| Triagem e priorização assistidas por IA, com critérios transparentes e revisão humana | Regras fixas com fonte por limiar (`configs/triagem_has.yaml`, `app/triagem.py`). Fila com evidências grifadas e lacunas (`fila.html`, `caso.html`). A prioridade é definida pelas regras, não pela IA; baixar a prioridade exige profissional e justificativa. |
| Encaminhamento para teleatendimento ou presencial | Destino calculado (teleconsulta, UBS ou SAMU/UPA), com aviso da regra presencial de 180 dias da CFM 2.314/2022. Alarme mostra “Ligue 192 agora” antes de qualquer IA. |
| Resumo clínico antes ou durante a teleconsulta | Resumo pré-consulta na teleconsulta e resumo longitudinal (`app/longitudinal.py`). |
| Apoio à decisão sem substituir o profissional | Rascunhos de resumo e orientações ancorados na fala (`app/resumo_consulta.py`, `app/orientacoes.py`). Dose ou remédio sem fonte fica bloqueado; pendências travam a aprovação; só o médico aprova. |
| Plano após a consulta: orientações, lembretes, sinais de alerta e reavaliação | Plano de cuidado derivado das orientações aprovadas, lembretes Web Push e e-mail, registro de PA com gráfico, check-in “Piorei” que devolve o caso à fila, assistente de dúvidas ancorado no que o médico orientou e acompanhamento por exceção (`cuidado.html`, `acompanhamento.html`). |
| Privacidade, consentimento, segurança e registro de decisões | Consentimento e aviso de IA, NER BERTimbau mais regex antes do LLM, concordância dos dois antes de transcrever, ASR local com áudio descartado, auditoria com cadeia de hash (`app/audit.py`), isolamento por UBS e teto de gasto de IA. |
| Gestão (valorizado: viabilidade) | Painel da UBS e diagnóstico do território só com agregados; a IA sugere ações ancoradas em indicadores e a equipe da UBS (enfermagem ou médico) aprova; um perfil próprio de gestor entra no piloto (`app/diagnostico_territorio.py`). |

**Limite conceitual respeitado:** nenhuma tela apresenta o sistema como diagnóstico ou como substituto do profissional. Todas as telas trazem o aviso “Protótipo – dados sintéticos – decisão final é do profissional”.

## Checklist das regras do edital (verificado em 05/12/2026)

| Item do edital | Regra | Como cumprimos |
|---|---|---|
| 4 | Equipe de 3 ou 4 pessoas, com estudante da saúde e integrante de tecnologia | 4 integrantes: um estudante de Medicina (UNIFIMES — Campus Trindade) e três de Computação (CEIA-UFG). |
| 9 | Nenhuma alteração no MVP depois das 11h de 05/12 | A versão 0.1 é congelada na branch `homolog` e depois na `main`. Nada é alterado depois do prazo. |
| 11 | Uso de IA permitido e estimulado | Ferramentas de desenvolvimento declaradas (Claude Code, Codex CLI e Antigravity/Gemini), sempre com revisão humana. |
| 12 | Declarar componentes preexistentes, tecnologias, modelos, APIs, fontes e o que foi feito durante o evento | [`DECLARACAO_COMPONENTES.md`](base/docs/DECLARACAO_COMPONENTES.md). O esqueleto genérico anterior a 02/12, 20h, está separado do que foi feito na competição. |
| 13 | O desenvolvimento é da equipe; mentores não executam parte da solução | Código feito pela equipe com apoio de agentes de IA (declarados). Nenhum mentor ou pessoa externa escreveu código. |
| 14 | Nada de dados identificáveis de pacientes reais; protótipo sinalizado; nenhum uso clínico real | Só dados sintéticos (casos, falas e transcrições); AnonyMED-BR na parte sintética pública; DATASUS, SIH, SIM e Vigitel só em agregados. Varredura dos arquivos versionados sem segredos nem dados pessoais reais (CPFs só sintéticos, dentro dos testes de mascaramento). Aviso de protótipo em todas as telas. As pessoas que aparecem nas gravações da teleconsulta são integrantes da equipe e consentiram. |
| 16 | MVP funcional, não só ideia ou slides | Jornada de ponta a ponta funcionando online. Testes automatizados: 425 testes de backend, contratos, 14 grupos de fluxos e uma suíte Playwright (24 cenários passando e 4 pulados, que exigem modos especiais do servidor: resiliência e servidor externo de ensaio). |
| 16 e ebook | Resumo executivo de uma página, sem anexos e sem dados identificáveis | PDF de uma página no modelo do ebook (problema, solução, IA, impacto, viabilidade e próximos passos). Traz só os nomes dos integrantes. |
| 19 | Critérios de julgamento | Impacto (01), MVP (02), uso da IA (03), viabilidade (05), segurança, LGPD e risco (05) e escalabilidade (uma instância para várias UBS; custo medido de R$0,017 por acolhimento). |
| 26 | Nada de plágio, falsificação ou uso irregular de dados | Números com fonte e marca de conferido ou a conferir. Métricas só de testes sintéticos, rotuladas como evidência de protótipo e não de campo. |

## Versões
- **v0.1 (05/12/2026):** versão submetida. Ponto de restauração: branch `homolog`. Fluxo: `dev` → `homolog` → `main`.
