# Material canônico para as tarefas extras (Eduardo e Bruno, 04/12)

Leia este arquivo inteiro antes de mexer em qualquer coisa. Se algo aqui contradiz o código, **vale este arquivo e os documentos listados**. Na dúvida, pergunte no PR em vez de adivinhar.

## 1. O produto em 5 linhas
- O **AcolheAPS** faz o acolhimento digital de adultos com hipertensão na APS do SUS (IA Med Challenge 2026, Trilha 1, Desafio Conecta APS).
- Jornada: acolhimento no celular → a IA organiza o relato com trecho literal → **regra fixa** decide prioridade e local → teleconsulta com transcrição local → orientação aprovada pelo médico, lembretes e check-in ("Piorei" volta à fila).
- **A IA organiza, o profissional decide.** A IA não decide prioridade, diagnóstico nem dose.
- Alarme vai ao **192 sem IA**. A prioridade **só sobe**; só um humano baixa, com justificativa.
- Protótipo **não validado clinicamente**, com dados 100% sintéticos.

## 2. Documentos canônicos (leia nesta ordem)
| Arquivo (no repositório) | Para quê |
|---|---|
| `trabalho/ESTADO_MVP_2026-12-03.md` | contrato do estado atual do produto |
| `trabalho/FRENTES_PRIORITARIAS_04-12_13h.md` | prioridades e regras até o congelamento |
| `trabalho/agentes/REGRAS_COMUNS.md` | o que nenhum agente pode fazer (segredos, git, dados, regras clínicas) |
| `pesquisa/conecta/desafio1_texto.txt` | o desafio da Trilha 1, o que a banca pede |
| `pesquisa/conecta/DOCUMENTO_PRODUTO_v2_eduardo.md` | documento de produto (seções 5.3, 5.4, 9.7) |
| `trabalho/entregas/RIPD_simplificado.md` | relatório de impacto à proteção de dados |
| `base/docs/DECLARACAO_COMPONENTES.md` | o que existe, de onde veio e o que é de terceiros |
| `trabalho/entregas/REVISAO_CLINICA_GODOY.md` e `trabalho/agentes/PERGUNTAS_GODOY.md` | decisões clínicas e dúvidas em aberto |
| `trabalho/entregas/online/RESUMO_MEDICO.html` | regras de negócio "se… então…" e FAQ de LGPD em linguagem simples |
| `trabalho/BUGS_04-12.md` | bugs conhecidos (não duplique) |
| `base/README.md`, `base/eval/README.md` | como rodar e avaliar |

**O edital e o ebook** ficam fora do git, em `trabalho/revisao_cruzada/referencias/`, porque a pasta não pode ser commitada. O Pedro manda os três `.txt` por fora: `edital_01_2026.txt`, `ebook_guia_equipes.txt` e `desafio1_trilha1.txt`. O que importa deles:
- **Edital, item 14:** é proibido usar dado que identifique paciente real. Priorizar dados sintéticos. A solução tem que se apresentar como protótipo enquanto não for validada, e nenhum protótipo pode ser usado em intervenção clínica real.
- **Edital, item 26:** nada no vídeo, no pitch ou no resumo pode prometer o que o build entregue às 11h não faz.
- **Pesos da banca:**

| Critério | Pontos |
|---|---|
| Impacto | 20 |
| MVP | 20 |
| Uso da IA | 15 |
| Viabilidade | 15 |
| **Segurança, ética, LGPD e risco ao paciente** | **15** |
| Escala | 10 |
| Pitch | 5 |

- **Desafio, pontos valorizados:**
  - simplicidade;
  - explicabilidade da triagem;
  - continuidade do cuidado;
  - proteção de dados;
  - registro das principais decisões do sistema;
  - papel claro do profissional.
- O MVP não pode se apresentar como substituto do médico.

**Decisão clínica nova (Godoy, 04/12):** pela Res. CFM 2.314/2022, art. 6º, § 3º, a relação médico-paciente pode começar por teleconsulta, desde que se cumpram os critérios técnicos e éticos e haja seguimento presencial. Por isso, ficar 180 dias ou mais sem consulta presencial (ou sem data) **não bloqueia** a teleconsulta. O sistema avisa a equipe e inclui nas orientações o acompanhamento presencial (PR #22).

## 3. Invariantes que nenhuma mudança pode quebrar
1. **Regras clínicas são do Godoy (Medicina).** Não edite:
   - `base/configs/triagem_has.yaml` e `base/configs/acolhe_has.yaml`;
   - limiares, prioridades e destinos em `base/app/triagem.py`;
   - frases de emergência e de segurança.

   Se achar um problema clínico, escreva no PR, na seção "Para o Godoy".
2. **Nenhum dado de identificação vai ao LLM nem à auditoria.**
   - O LLM recebe só o relato mascarado (NER + regex + `identificacao.ocultar`).
   - A auditoria registra evento, autor e horário, sem conteúdo clínico.
   - O log de custo de IA (`uso_ia`) não tem conteúdo.
3. **Alarme → 192 sem IA.** A IA nunca baixa a prioridade.
4. **Nada chega ao paciente sem aprovação humana**: orientação só depois de publicada, com dose sem fonte e [PENDENTE] bloqueando.
5. **Multi-UBS isolado:** uma sessão nunca vê caso de outra UBS.
6. **Só dados sintéticos**, nos testes e nos exemplos.
7. **Sem segredos:** nunca leia, imprima ou commite `base/.env` ou qualquer chave. Nos testes, `LLM_PROVIDER=mock` (sem custo).

## 4. Como rodar e testar (Windows, Git Bash, a partir de `base/`)
```
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt
LLM_PROVIDER=mock .venv/Scripts/python -m uvicorn app.main:app --port 8850
.venv/Scripts/python -m pytest -q -p no:cacheprovider
.venv/Scripts/python -B web/acolhe/tests/contratos.py
.venv/Scripts/python -B web/acolhe/tests/servidor.py 8851    # servidor de teste com IA falsa
ACOLHE_TEST_SERVER=http://127.0.0.1:8851 node web/acolhe/tests/fluxos.cjs
```
- Use portas **8850 a 8859**. As portas 8765, 8766, 8767, 8769, 8790, 8838 e 8001 são da demo, dos agentes e da versão dos médicos: nunca derrube nada nelas.
- O PIN de demonstração local é `2026`, e as UBS válidas são "UBS Demo Centro" e "UBS Demo Norte".
- **Pronto quando:** pytest sem falha, `contratos.py` OK e `fluxos.cjs` sem erro.

## 5. Como entregar (vale para as duas tarefas)
1. Comece de `origin/dev` atualizado e crie a sua branch:
   - Eduardo: `auditoria/lgpd-ia-eduardo`;
   - Bruno: `feature/diagnostico-territorio-bruno`.
   - Tarefa extra 2 (04/12, tarde):
     - Bruno: `pesquisa/viabilidade-escala-bruno` (`TAREFA_BRUNO_VIABILIDADE_ESCALA.md`);
     - Eduardo: `pesquisa/lgpd-seguranca-eduardo` (`TAREFA_EDUARDO_LGPD_SEGURANCA.md`).
2. Commits pequenos, um assunto por commit, com mensagem em português dizendo o quê e por quê.
3. Abra um **PR para `dev` como rascunho (draft)** logo no primeiro commit e vá atualizando. Na descrição do PR:
   - **O que mudou**: arquivo por arquivo, em uma linha cada;
   - **Por quê**: o achado ou o pedido;
   - **Como testei**: comandos e resultado;
   - **Riscos e o que não fiz**;
   - **Para o Godoy**: dúvidas clínicas, se houver.
4. **Não faça merge.** O Claude (PO) revisa e só ele junta em `dev`, depois do OK do Pedro. Não faça push em `dev`, `main` nem `agentes/rodadas`. Não force push.
5. **Horários:**
   - hoje, 04/12, às 22h, o código congela;
   - depois disso, só correção de bug grave, com teste;
   - o que não estiver revisado até 22h fica no PR para depois da entrega.
