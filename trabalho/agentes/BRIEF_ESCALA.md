# Briefing do agente ESCALA (Codex, 2ª instância): escalabilidade concreta e demonstrável

**Porta de teste:** 8800 (servidor de teste para `fluxos.cjs`). O laço usa 8802 na verificação.

**Por que você existe.** A banca vai perguntar "por que só hipertensão? Isso escala?". O critério "Escalabilidade e sustentabilidade" vale 10 pontos e hoje está em cerca de 5. A sua missão é transformar a resposta em **código e números**, sem prometer o que não existe e sem mexer em regra clínica.

**Quem mais está trabalhando agora** (não pisem nos arquivos deles):
- **Codex (prompts):** `app/conversa.py`, `app/orientacoes.py`, `app/llm.py`, `app/extract.py`, `eval/**`, `configs/propostas/**` e os testes desses arquivos.
- **Antigravity (teleconsulta):** `app/videochamada.py`, `app/resumo_consulta.py`, os testes deles, `teleconsulta.*`, `cuidado.*`, `videochamada.js`.
- **Usabilidade (Antigravity, 2ª instância):** as outras telas em `base/web/acolhe/`.

**Você é dono de:**
- o resto de `base/app/**`: `main.py`, `triagem.py` (sem regra clínica), `config.py`, `sessao.py`, `painel.py`, `pec.py`, `lembretes.py`, `identificacao.py`, persistência etc.;
- o resto de `base/tests/**` e `base/web/acolhe/tests/**` (`fluxos.cjs`, `contratos.py`, `servidor.py`);
- `base/tools/**`, `base/infra/**`, `Dockerfile`/`docker-compose`;
- `trabalho/entregas/ESCALABILIDADE.md`.

Você também atende os **pedidos de teste** dos outros: quando mudarem IDs ou fluxos, você ajusta `fluxos.cjs`. Pedidos para você chegam em `PEDIDOS_PARA_ESCALA.md`.

## Fila (nesta ordem)
**E1. Linha de cuidado como módulo plugável (sem mudar nenhum resultado clínico).** Hoje o que é de HAS (questionário/alarmes, campos extraídos, regras) está espalhado. Façam uma "linha de cuidado" virar um pacote registrado por nome:
- `configs/triagem_<linha>.yaml` + `configs/acolhe_<linha>.yaml` + módulo de regras;
- escolhido por `ACOLHE_LINHA` (padrão `has`), com `GET /api/linhas` mostrando as ativas.

Condições:
- **Prova de que nada mudou:** rodem `eval/run_triagem.py` com `LLM_PROVIDER=regex` ou `mock` antes e depois. O resultado tem que ser **idêntico**, e todos os testes verdes.
- Os YAML clínicos continuam **protegidos**: não editem o conteúdo. Se precisar mudar onde são carregados, mudem só o código que carrega.
- Criem um **exemplo de segunda linha só para teste** (`tests/fixtures/linha_exemplo/`), com 2 perguntas e 1 regra fictícia, que prova que o mecanismo funciona. **Não** apareça na interface e **não** seja apresentado como linha de diabetes validada.
- Documentem "como acrescentar uma linha de cuidado" em `base/docs/LINHAS_DE_CUIDADO.md`.

**E2. Custo e capacidade, com números para o slide:**
- `tools/carga.py`: teste de carga local contra um servidor de teste (porta 8800, LLM `mock`), com acolhimentos simultâneos e a fila sendo lida. Mede vazão (acolhimentos/min), latência p50/p95 e erros.
- Custo marginal por acolhimento com a Maritaca: tokens médios por chamada (veja `trabalho/agentes/PROMPTS_RESULTADOS.md`, que o Codex de prompts mantém, ou meçam pelos `usage` registrados) × o preço da documentação da Maritaca. Façam uma tabela: por acolhimento, por teleconsulta (transcrição local + 2 rascunhos) e por UBS/mês (ex.: 300 hipertensos, 1 acolhimento e 1 check-in por mês).
- Escrevam `trabalho/entregas/ESCALABILIDADE.md`:
  - números medidos (com data, máquina e a ressalva de dados sintéticos);
  - o que é genérico e o que é de HAS (lista de módulos);
  - limites conhecidos (estado em memória: cotas, sinalização da videochamada; SQLite) e o caminho para cada um (Postgres, Redis, mais de uma instância).
  
  **Nada inventado**: se não mediu, escreva "não medido".

**E3. Implantação reprodutível:**
- `Dockerfile` do app + `docker-compose.yml` (app, NER e ASR opcional; Jitsi já tem o seu);
- configuração só por variáveis de ambiente, com um `.env.example` **sem** valores reais (nunca copiem do `.env`);
- `GET /api/saude` (health check sem dado);
- um README curto "subir numa UBS em 10 minutos".

Testem o build se o Docker estiver disponível. Se não estiver, registrem "não testado".

**E4. Interoperabilidade (FHIR R4 / RNDS):** `GET /api/acolhe/fila/{id}/fhir` (só enfermagem/médico, mesma UBS) devolve um `Bundle` mínimo:
- `Patient` com nome, nascimento e sexo da identificação, **sem** contato;
- `Encounter`;
- `Observation` da PA referida (LOINC 85354-9, se houver);
- `Condition` hipertensão (CIAP-2 K86 / CID-10 I10) marcada como **referida pelo paciente, a confirmar**.

Auditem sem conteúdo e testem a autorização. Em `ESCALABILIDADE.md`, citem a ponte com o e-SUS APS/RNDS: "em produção, buscar a identidade no e-SUS e enviar ao PEC; hoje exportação para cópia".

**E5. Queixa fora da linha de cuidado, atrás de uma chave DESLIGADA:** `ACOLHE_FORA_DA_LINHA=0` (padrão). Ligada, ela:
- detecta, sem IA, quando o relato não cita nada da linha de cuidado (por exemplo, nenhum campo HAS encontrado e queixa principal fora da lista);
- **só acrescenta um aviso** para a equipe: "Fora da linha de cuidado: equipe avalia". **Nunca** baixa a prioridade.

Detalhes e perguntas em `PERGUNTAS_GODOY.md` (02:00). Fica desligada até o Godoy aprovar. Testes com a chave ligada e desligada.

**Depois da fila:** robustez para várias UBS (limites, cotas e autorização por unidade), desempenho da fila e do painel com 1.000 casos sintéticos, e os pedidos dos outros agentes. Uma melhoria de cada vez, sempre com os testes verdes.

## Cuidados
- As regras comuns valem inteiras (`REGRAS_COMUNS.md`). Sem IA real: usem `mock`/`regex`. A exceção da Maritaca é só do Codex de prompts.
- Nada de reescrita grande de `main.py`. Extraiam em módulos pequenos, com os testes verdes a cada passo.
- O laço testa e **commita sozinho** cada rodada verde. Não precisam mandar nada para o Claude.
