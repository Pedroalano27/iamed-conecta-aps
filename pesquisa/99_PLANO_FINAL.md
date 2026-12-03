# IA Med Challenge 2026: plano consolidado

*Pesquisa feita por três agentes (Codex/GPT-6.1 Sol, Antigravity/Gemini 4 Neon XHigh e Claude). Cada um gerou 6 ideias e depois avaliou as dos outros como banca cética. Este documento junta o consenso. Os detalhes completos estão nos arquivos `10–12_ideias_*` e `20–22_avaliacao_*`.*

---

## 1. Veredito em uma linha

**Os três agentes, independentemente, chegaram ao mesmo TOP 1 nas duas trilhas.**

| Trilha | TOP 1 (consenso 3/3) | Plano B | Plano C |
|---|---|---|---|
| **1. APS e Saúde Digital** | **Encaminha Auditável**: qualifica encaminhamentos da APS para a especialidade com evidência verificável | **Registro Fiel**: consulta → nota estruturada (SOAP/CIAP-2) com verificação de alucinação | **Retoma Território**: busca ativa de crônicos/faltosos com o ACS |
| **2. Saúde Pública e Vulneráveis** | **Vínculo TB**: continuidade do tratamento de tuberculose na população em situação de rua | **Radar/Sentinela Arbo**: vigilância de dengue → plano de ação territorial | **Elo Gestante**: sífilis na gestação/pré-natal de vulneráveis |

Notas que as avaliações cruzadas deram às versões fundidas e enxutas:

| Ideia | Codex | Gemini | Claude |
|---|---|---|---|
| Encaminha Auditável | 89 | 90 | 86 |
| Vínculo TB | 88 | 89 | 83 |

**Atenção:** a convergência é um bom sinal, mas os três receberam o mesmo briefing. Ela não prova impacto real. **O kit das 20h manda:** se vier com dataset ou foco diferente, troquem para o plano B ou C.

---

## 2. A tese que une tudo (nosso diferencial)

> **"IA que mostra de onde tirou cada informação e que diz 'não sei' em vez de inventar."**

- É a experiência real de vocês: **detecção de alucinação (BRACIS/JusBrasil)** e RAG.
- Ataca os 15 pts de **Segurança/Ética** e os 15 pts de **Uso pertinente de IA**, critérios em que a maioria das equipes vai ser fraca.
- **O "momento uau" da demo (ideia do Gemini, aprovada pelos três):** ao vivo, alguém injeta um exame ou fato inventado no caso, e o sistema **não preenche o campo e mostra "sem evidência no texto"**.
- **Cuidado (alerta do Codex e do Claude):** não prometam que "o verificador garante segurança". O discurso certo é "mostramos a evidência, o profissional decide, e medimos nossos erros".

---

## 3. Arquitetura base: pode ser preparada ANTES das 20h (declarar como preexistente)

Pipeline comum: **entrada (texto/voz) → filtro de dados pessoais → extração estruturada (JSON) → busca no protocolo com citação (RAG) → verificação de evidência → tela de revisão lado a lado → aprovação humana → exportação + log de auditoria.**

| Bloco | Preparar hoje (genérico) |
|---|---|
| Front | Next.js ou Streamlit com tela de "texto original ↔ campos extraídos com trecho grifado" |
| Back | FastAPI + chamadas ao LLM com saída JSON validada (Pydantic) |
| RAG | Ingestão de PDF com página e seção, busca híbrida (BM25 + embeddings), resposta sempre citando a fonte |
| Verificador | Checagem de que cada campo tem trecho de suporte; NLI local opcional (ex.: mDeBERTa-xnli na RTX) |
| Regras | Motor de regras em YAML para red flags e critérios fixos (nada clínico crítico decidido pelo LLM) |
| Segurança | Filtro de dados pessoais por regex, aviso de "protótipo não validado", log de quem aprovou o quê |
| Avaliação | Script que roda N casos e calcula acertos, omissões e alucinações bloqueadas (gera o slide de métricas) |
| Deploy | Railway/Vercel + modo local offline + gravação de backup |
| Docs | Templates de pitch, resumo de 1 página e roteiro do vídeo de 2 min |

**Não pode ser preparado antes:** protocolos específicos, casos sintéticos do tema e telas do problema. Isso é feito depois das 20h.

---

## 4. TOP 1 Trilha 1: Encaminha Auditável

**Problema:** encaminhamentos incompletos voltam da regulação (retrabalho) e alongam a fila. Em Goiás, o absenteísmo na rede estadual é de **26% nas consultas e 34% nos exames** (SES-GO, só rede estadual). Fila de especialidade é uma prioridade federal (programa "Agora Tem Especialistas", Portaria 7.273/2025).

**Promessa:** "Transformamos o que o médico já escreveu num encaminhamento completo e verificável, mais fácil de regular."

**Recorte do MVP:** **1 especialidade** (sugestão: ortopedia, dor crônica de joelho) usando o **Protocolo Estadual de Regulação Ambulatorial de Goiás 2024**. Ampliar para 2 só se sobrar tempo.

**Telas:**
1. **Caso:** texto sintético da consulta, especialidade e versão do protocolo.
2. **Revisão:** cerca de 8 campos (queixa, duração, exame físico, exames feitos, tratamento prévio, pergunta ao especialista...), cada um com o trecho de origem grifado. Itens faltantes aparecem como "pendente" com a referência no protocolo. Red flag determinístico pode **subir prioridade, nunca bloquear**.
3. **Documento aprovado + auditoria:** antes e depois, exportação em texto para colar no PEC/SISREG e em JSON, e histórico de aprovação.
4. *(Para a banca)* **Métricas:** 30 casos sintéticos (10 de desenvolvimento e 20 de teste, incluindo casos-armadilha), comparando com um checklist sem IA.

**Ponto de divergência resolvido:** o Gemini queria a IA sugerindo prioridade de regulação. O Codex e o Claude cortaram isso por risco clínico. **Decisão: a IA não decide prioridade nem se deve encaminhar. Ela só organiza e evidencia.**

---

## 5. TOP 1 Trilha 2: Vínculo TB

**Problema:** na população em situação de rua, a TB tem **41,9% de interrupção do tratamento e só 28,5% de cura** (Boletim TB MS, mar/2026, desfechos 2024, preliminar). Em Goiás foram **~1.050 casos novos em 2024**, com **17,3% de interrupção** (boletim SES-GO). Goiânia tinha **4 equipes de Consultório na Rua** em 2024 (PMS 2026–2029).

**Promessa:** "Transformamos relatos dispersos e barreiras sociais em ações de acompanhamento, com responsável e retorno registrado."

**Recorte do MVP:** uma equipe de Consultório na Rua, **20 pessoas fictícias** em tratamento e 5 barreiras (transporte, contato perdido, mudança de território, documentação, horário).

**Telas:**
1. **Carteira:** quem está com acompanhamento pendente, por regras explícitas.
2. **Registro de encontro (celular, funciona offline):** relato por texto (voz se der tempo), **sem CPF e sem biometria**.
3. **Revisão e plano:** a IA extrai evento, data, barreira e contradições com relatos anteriores. O profissional confirma e atribui a ação (CRAS, Centro POP, transporte...).
4. **Acompanhamento:** tarefas abertas e concluídas e barreiras "sem solução" visíveis.

**Pontos de divergência resolvidos:**
- **Sem modelo preditivo de abandono.** O Gemini propôs LightGBM no SINAN-TB. Codex e Claude mostraram que o SINAN só tem o desfecho final, o que geraria **vazamento** e números frágeis. Se a banca perguntar: "preferimos não atribuir probabilidade frágil a pessoas vulneráveis".
- **Sem reconhecimento facial nem matching automático de pessoas.** Eticamente ruim para essa população.
- **Regra de ouro:** "disse que tomou" **nunca** vira "dose diretamente observada".

---

## 6. Divisão de papéis (vale para qualquer ideia)

| Pessoa | Papel |
|---|---|
| **Dev IA** | Extração, RAG, verificador, script de avaliação e métricas |
| **Dev Front/UX (Bruno)** | Telas de revisão com evidência, mobile/offline e vídeo |
| **Dev Back/Negócio (Eduardo)** | API, regras, auditoria, deploy, custo, modelo de negócio e resumo executivo |
| **Med (João Pedro)** | Recorte clínico, leitura do protocolo, autoria dos 30 casos sintéticos e casos-armadilha, narrativa e respostas clínicas |
| **Pedro** | Integração/low-code, coordenação e garantia de que algo funciona de ponta a ponta cedo |

*(Ajustem: um dos três devs acumula o papel de "Dev IA".)*

## 7. Cronograma (horas a partir de 02/12 20h)

| Janela | Entrega |
|---|---|
| H0–4 (até ~0h) | Ler kit, escolher usuário e decisão, **congelar o recorte**, ir dormir |
| H4–16 | **Um caso funcionando de ponta a ponta** (feio, mas funcionando) |
| H16–30 | Revisão, persistência e tratamento de falhas |
| H30–42 | Rodar a avaliação nos casos reservados e corrigir |
| H42–50 | Deploy, modo offline e **gravar o vídeo** |
| H50–60 | Pitch, resumo de 1 página e 2 ensaios cronometrados |
| **05/12 até ~9h** | **Entregar tudo** (o prazo é 11h, não arrisquem) |

Turnos de sono obrigatórios. Quem apresenta precisa estar descansado.

## 8. Regra das primeiras 90 minutos após as 20h

1. **O kit trouxe dataset?** Se sim, ele define o recorte, e talvez o plano B (Radar/vigilância) passe à frente.
2. **Qual é o usuário exigido?** Médico, ACS, gestor ou paciente.
3. **Quais são os critérios mínimos/eliminatórios?**
4. Encaixar no TOP 1, B ou C da trilha sorteada. **Nunca forçar a ideia favorita contra o enunciado.**

Adaptação rápida por tema (o núcleo entrada → evidência → revisão → ação → retorno se mantém):
- **Saúde mental:** encaminhamento APS→CAPS/RAPS. Sem triagem autônoma de suicídio.
- **Idosos:** referência e contrarreferência, polifarmácia, retornos com cuidador.
- **Indígenas:** ~95% dos indígenas de GO vivem em área urbana (dado do Gemini, conferir). Navegação e continuidade, sem assumir idioma ou cultura.
- **Vacinação:** reconciliação de histórico + busca ativa. Histórico ausente ≠ não vacinado.
- **Saúde bucal:** encaminhamento APS→CEO.
- **Materno-infantil:** vira Elo Gestante (sem bot de emergência para a gestante).
- **Crônicos:** vira Retoma Território.

## 9. Pitch (8 min), mapeado nos critérios

| Min | Bloco | Critério |
|---|---|---|
| 0–1 | Problema com 1 número forte + uma história real (vivência de vocês com UBS precária; o interior da Bahia entra aqui como justificativa de que o problema é nacional) | Impacto 20 |
| 1–4 | **Demo ao vivo**, incluindo o "momento uau" da alucinação bloqueada | MVP 20 + IA 15 |
| 4–5 | Métricas em casos de teste (inclusive onde erra) | IA 15 |
| 5–6 | Segurança: humano decide, evidência visível, sem dados reais, LGPD art. 11, Res. CFM 2.454/2026 | Segurança 15 |
| 6–7 | Implantação: quem usa, custo por caso, como entra no fluxo (sem prometer integração com PEC já pronta) | Viabilidade 15 |
| 7–8 | Escala: outros municípios/especialidades; quem paga (SMS, SES, CEIA, Unimed para a rede própria) | Escala 10 |

## 10. Perguntas difíceis (top 5 de cada)

**Trilha 1**
1. *"Por que não um formulário com campos obrigatórios?"* A informação já existe em texto livre. Comparamos com checklist sem IA, e o ganho é não redigitar com fidelidade.
2. *"Vai reduzir a fila?"* Ainda não demonstramos isso. Medimos qualidade e retrabalho; a fila também depende de oferta.
3. *"O verificador pode deixar passar uma alucinação?"* Pode. Por isso ele não certifica nada: mostra evidência e o médico aprova.
4. *"Já integra com PEC/SISREG?"* Não. Exporta texto/JSON revisado; integração exige homologação.
5. *"Quem validou clinicamente?"* Ninguém ainda. É protótipo com curadoria acadêmica; a implantação exige validação.

**Trilha 2**
1. *"A IA resolve falta de transporte ou comida?"* Não. Ela organiza e garante que a barreira tenha responsável e retorno; barreira sem recurso fica visível como "sem solução".
2. *"Por que é melhor que uma planilha?"* Interpreta relatos, negações e contradições e gera a passagem de caso entre profissionais.
3. *"Por que não preveem quem vai abandonar?"* Os dados públicos não permitem validação temporal honesta; não rotulamos pessoas vulneráveis com probabilidades frágeis.
4. *"E a privacidade de quem está na rua?"* Sem CPF, sem biometria; o encaminhamento social não expõe o diagnóstico de TB.
5. *"Funciona sem internet?"* A captura e a consulta funcionam offline; a interpretação pela IA espera conexão.

## 11. Números: o que pode ir pro slide e o que não pode

**Confirmados (usar com fonte e data):** TB na população de rua com 41,9% de interrupção e 28,5% de cura (MS 2026, preliminar) · TB em GO com ~1.050 casos novos em 2024 · absenteísmo de 26%/34% (rede estadual GO) · Vigitel 2024: hipertensão 29,7%, diabetes 12,9% (capitais) · sífilis congênita em GO: 514 casos em 2024 · Res. CFM 2.454/2026 · LGPD art. 11 · Portaria 3.493/2024 (alterada pela 10.994/2026).

**Não usar sem conferir na fonte primária:** "filas até 30% menores", TeleNordeste −9,4% (é relativo e não se aplica à IA), 1.536 UBS em GO, "28% de faltas na APS de Goiânia", 414 óbitos por dengue em 2024 (preliminar), custo por UBS em R$, "meta OMS de cura ≥85%" (a meta atual é ≥90% de sucesso terapêutico).

## 12. Checklist para HOJE antes das 20h

- [ ] Repo criado, todos com acesso, esqueleto (seção 3) rodando localmente e com deploy
- [ ] Chaves de API testadas e com crédito
- [ ] Baixar PDFs: Protocolo de Regulação Ambulatorial GO 2024, Manual de Recomendações TB (MS), Plano de Contingência de Arboviroses GO, Protocolo de Sífilis SES-GO
- [ ] João Pedro: ler o recorte de ortopedia/joelho do protocolo e o fluxo de TDO do manual de TB
- [ ] Templates de pitch, resumo e roteiro de vídeo prontos
- [ ] Lista de componentes preexistentes para declarar (regra 12)
- [ ] Todos na reunião às 20h com caderno: dataset, usuário, critérios mínimos
