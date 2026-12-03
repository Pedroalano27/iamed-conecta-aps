Você é um especialista em APS/SUS e enfermagem de acolhimento ajudando uma equipe de hackathon (protótipo NÃO clínico, dados sintéticos). Leia os arquivos de texto nesta pasta: protocolos/cab37.txt (Caderno de Atenção Básica 37 – Hipertensão Arterial Sistêmica, MS 2013) e protocolos/cab28.txt (CAB 28 vol. I – Acolhimento à Demanda Espontânea). Cada página está marcada como "===== [cab37 | página do PDF N] =====". NÃO crie nem edite arquivos; responda só em texto.

Produto: acolhimento digital de ADULTOS COM HIPERTENSÃO na UBS. O paciente (ou ACS/familiar) responde perguntas FIXAS de alarme e depois faz relato livre; regras determinísticas definem PRIORIDADE (CAB 28: imediato / prioritário / no_dia / programado) e LOCAL separado (samu_upa / presencial_ubs / teleconsulta / agendamento). Princípios: na dúvida sobe prioridade; "não sei" ≠ "não"; Amarelo/prioritário vai por padrão para presencial; paciente crônico >180 dias sem consulta presencial → presencial (Res. CFM 2.314/2022 art. 6º); pedido de ajuste de dose → recusa e humano.

Entregue, citando SEMPRE a página do PDF de onde tirou cada critério (formato: [cab37 p.N] ou [cab28 p.N]); se algo não estiver nos textos e for convenção da equipe, marque [convenção - validar com João Pedro]:

1. LISTA DE PERGUNTAS FIXAS DE ALARME (máx. 10), em linguagem simples para paciente leigo (5º ano), cada uma com: id, texto da pergunta, respostas (sim/não/não sei), o que significa clinicamente, e fonte.
2. CAMPOS que o LLM deve extrair do relato livre (id, descrição, tipo, obrigatório?) — ex.: PA referida (valores), sintomas atuais, tempo de evolução, medicação em uso, adesão/falta de medicamento, última consulta, comorbidades (DM, DRC, AVC prévio), gestação, etc.
3. REGRAS em YAML válido no formato:
regras:
  - id: ...
    descricao: ...
    se: {alarme: [ids], campo: ..., condicao: ...}   # descreva a condição de forma legível
    prioridade: imediato|prioritario|no_dia|programado
    local: samu_upa|presencial_ubs|teleconsulta|agendamento
    mensagem_paciente: "..."   # linguagem simples
    fonte: "[cab37 p.N]"
   Inclua: emergências hipertensivas/sinais de lesão de órgão-alvo, PA muito elevada sem sintomas (urgência vs. pseudocrise), PA elevada com sintomas leves, falta de medicação/renovação, efeito adverso, acompanhamento de rotina, gestante com PA elevada (encaminhar), >180 dias sem consulta presencial, pedido de dose, "não sei" em pergunta de alarme.
4. Pontos do CAB 28 sobre classificação de risco/vulnerabilidade que devemos mostrar na tela de explicação (com páginas).
5. Riscos clínicos e o que um médico da banca criticaria nessas regras.
Seja conservador e preciso; não invente valores de corte que não estejam nos textos (se usar um valor de outra diretriz, diga qual e marque para validar).
