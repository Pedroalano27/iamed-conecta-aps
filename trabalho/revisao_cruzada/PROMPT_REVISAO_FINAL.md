# Revisão final de rumo — 1º IA Med Challenge 2026, Trilha 1, Desafio Conecta APS

Você é um avaliador independente e exigente. Revise o repositório atual como se fosse **um dos jurados**
e também um **engenheiro sênior** antes da entrega. Escreva em português do Brasil.

Queremos **ganhar**. Diga com franqueza se estamos no rumo certo, onde perderíamos pontos e o que fazer
até o congelamento para ganhar o máximo em **cada critério** do edital.

## Regras para você
- **Não edite, crie nem apague nenhum arquivo do projeto.** Só leia. Pode rodar testes que não escrevem em disco:
  `base\.venv\Scripts\python -B -m pytest -q -p no:cacheprovider base\tests`.
- Se a sua sandbox permitir rede local, o app está rodando em `http://127.0.0.1:8765` (mesmo código do repositório).
  Use apenas dados inventados. Login de demonstração: perfil `medico`, `enfermeiro` ou `acs`, PIN `2026`.
  O Jitsi local responde em `http://localhost:8001`.
- Não leia `base/.env` nem nada em `base/infra/jitsi/docker-jitsi-meet/` (senhas geradas localmente).
- Não invente. Toda afirmação sobre o código cita `arquivo:linha`. Toda afirmação sobre as regras cita o
  documento e o item. Separe **evidência** (você viu) de **opinião** (você acha).
- Seja direto: o que está errado, por que custa nota e como corrigir. Sem elogio genérico.

## Fontes oficiais (leia todas)
- **Edital nº 01/2026 (texto integral):** `trabalho/revisao_cruzada/referencias/edital_01_2026.txt`.
  Itens decisivos: 11 (uso de IA), 12 (componentes preexistentes e transparência), 13 (desenvolvimento pela equipe),
  14 (dados, LGPD e segurança do paciente), 16 (MVP e os 4 entregáveis), 17 (apresentação: 8 min + 7 min),
  19 (critérios e desempate), 26 (conduta).
- **Documento do desafio (trilha):** `trabalho/revisao_cruzada/referencias/desafio1_trilha1.txt`.
- **Guia das equipes (ebook):** `trabalho/revisao_cruzada/referencias/ebook_guia_equipes.txt`.
  Atenção à página do MVP: **"Mínimo ≠ incompleto. O fluxo essencial precisa funcionar"** e
  "telas estáticas que não demonstram o funcionamento" não bastam.
- **Ata da reunião de abertura (02/12):** `trabalho/revisao_cruzada/referencias/ata_reuniao_sorteio_02-12.txt`.

Critérios (edital, item 19): impacto em saúde 20 · qualidade e funcionamento do MVP 20 · uso adequado da IA 15 ·
viabilidade de implantação 15 · segurança, ética, LGPD e risco ao paciente 15 · escalabilidade e sustentabilidade 10 ·
pitch e respostas à banca 5. Desempate: impacto, MVP, viabilidade, segurança.

Prazos: congelamento interno **sábado 05/12 às 9h**; entrega oficial **05/12 às 11h** (MVP ou acesso, pitch,
resumo executivo de 1 página, vídeo de até 2 min); apresentações a partir das 13h.

## Regra da equipe para o MVP
O MVP tem de ser **funcional de ponta a ponta**. **Podemos simular dados** (pacientes, relatos, conversas fictícias),
**mas não funcionalidades**. Tudo que a demonstração mostra precisa realmente acontecer no sistema.

## O produto hoje (AcolheAPS)
Acolhimento digital do adulto hipertenso na APS, do primeiro contato ao acompanhamento:
1. **Entrada do paciente** sem conta (`base/web/acolhe/paciente.html`): consentimento, 5 sinais de alarme primeiro
   (SIM em qualquer um → 192 na hora), perguntas com pictogramas e áudio, relato livre opcional.
2. **IA:** o Gemini extrai fatos do relato com trecho literal de origem (`base/app/extract.py`, `llm.py`);
   NER BERTimbau treinado pela equipe mascara nomes e telefones antes do LLM (`ml/ner_pii/`, `base/app/pii.py`).
3. **Regras fixas** (`base/configs/triagem_has.yaml`, `base/app/rules.py`, `triagem.py`) decidem prioridade e local
   (CAB 37, CAB 28, CFM 2.314/2022). A IA só pode **subir** prioridade, nunca baixar.
4. **Equipe** (login de demo por perfil): fila, revisão do caso com motivos e evidências, reclassificação com
   justificativa e papel; auditoria com cadeia de hash (`base/app/audit.py`).
5. **Teleconsulta** (`teleconsulta.html/js`): **vídeo real** num Jitsi hospedado pela própria rede (Docker,
   `base/infra/jitsi/`), sala aberta pelo médico e o paciente entrando pelo link dele; rascunho de orientações
   ancorado na fala do médico; ciclo rascunho → revisão → aprovação → envio.
6. **Link do paciente** (`cuidado.html/js`): token forte por atendimento; mostra só a orientação **enviada**,
   com áudio; check-in Melhorei/Igual/Piorei (piora reabre o caso como prioritário e cria tarefa).
7. **Acompanhamento** (`acompanhamento.html`): tarefas e check-ins.

Leia também: `README.md`, `base/README.md`, `base/docs/DECLARACAO_COMPONENTES.md`, `trabalho/RESULTADOS_NOITE.md`,
`trabalho/entregas/RESUMO_EXECUTIVO_rascunho.md`, `trabalho/entregas/PITCH_E_VIDEO_rascunho.md`,
`trabalho/entregas/RIPD_simplificado.md`, `trabalho/entregas/REVISAO_CLINICA_GODOY.md`,
`trabalho/revisao_cruzada/CONSOLIDADO_2026-12-03.md` (revisão anterior) e `git log --stat -6`.

### O que sabemos que ainda é simulado (confira e ache outros)
- **Transcrição da teleconsulta:** hoje é uma conversa **pré-preparada** carregada por botão, não a fala capturada.
- **Aviso por WhatsApp:** só uma prévia na tela; nada é enviado. O link do paciente em si é real.
- **Agendar check-in / lembretes:** salvo só no navegador (`localStorage`), sem backend.
- **Copiar para o PEC:** copia texto; não integra com prontuário (isso é honesto e aceitável?).

## O plano até o estado final (sábado 9h)
1. **Transcrição real em duas trilhas:** microfone do médico + áudio da aba da chamada (fala do paciente),
   gravados no navegador, transcritos **localmente** com faster-whisper na GPU (sem enviar áudio para fora),
   virando segmentos com falante (médico/paciente) que alimentam o rascunho de orientações já existente.
   Áudio descartado depois da transcrição; consentimento dos dois antes de gravar.
2. **Lembretes e check-in agendado no servidor:** aparecem no link do paciente na data; silêncio vira pendência.
3. **Aviso ao paciente:** decidir entre manter simulado (canal) ou substituir por algo real e honesto.
4. Desligar a gravação de respostas do LLM antes da entrega; números do resumo e do pitch com base nos testes.
5. Entregáveis: vídeo de 2 min, pitch de 8 min, resumo de 1 página, declaração de componentes.

## Responda exatamente nestas seções

### 1. Veredito em 6 linhas
Estamos no rumo certo? Nota total estimada hoje (0–100) e depois do plano. Maior força, maior risco,
e a única mudança que mais aumenta a nota.

### 2. Conformidade com o edital (item por item)
Tabela: item do edital (11, 12, 13, 14, 16, 17, 19, 26) e do ebook → Cumpre / Risco / Descumpre → evidência → o que fazer.
Destaque qualquer coisa que possa **desclassificar** ou custar pontos (ex.: algo apresentado como funcionando que é simulado,
dado real, falta de declaração de componentes ou de uso de IA na construção).

### 3. Jornada do desafio
Tabela: cada item da jornada do documento do desafio e cada "ponto especialmente valorizado" →
Atende / Parcial / Não atende → evidência → o que falta.

### 4. Funcionalidades simuladas
Liste **tudo** que a demo mostra e que não acontece de verdade. Para cada uma: é "dado simulado" (aceitável)
ou "funcionalidade simulada" (precisa virar real)? Como tornar real até sábado 9h, com esforço em horas.

### 5. Critério por critério: apoiar, mudar ou melhorar
Para **cada um dos 7 critérios**: peso · nota estimada hoje · o que já sustenta a nota (manter/apoiar) ·
o que derruba (mudar) · o que acrescentar para ganhar mais (melhorar) · como mostrar isso na demo de 2 min e no pitch.

### 6. Revisão do plano final
O plano acima está certo? O que tirar, o que trocar de ordem, o que falta. Avalie a transcrição em duas trilhas:
riscos técnicos (captura de áudio da aba, eco, GPU de 6 GB, latência), riscos de LGPD e como apresentar.

### 7. Bugs e riscos
Tabela por severidade (Crítico / Alto / Médio / Baixo): problema · `arquivo:linha` · como reproduzir · correção.
Inclua segurança clínica (algo que esconda alarme ou baixe prioridade), segurança do link do paciente e da sala de vídeo,
inconsistências entre telas e API, textos que prometem mais do que o código faz.

### 8. Arguição
Duas perguntas difíceis por perfil de jurado (gestão pública/SUS, assistência em saúde, IA e tecnologia,
iniciativa privada/healthtech, inovação/investimento) e a melhor resposta curta com base no que existe.

### 9. Lista final priorizada
As 10 ações de maior (ganho de nota ÷ esforço) até sábado 9h, com esforço em horas e quem deveria fazer
(engenharia, medicina, UX, pitch).
