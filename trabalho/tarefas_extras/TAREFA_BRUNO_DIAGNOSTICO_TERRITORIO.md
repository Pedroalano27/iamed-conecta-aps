# Tarefa extra (Bruno + Antigravity): diagnóstico situacional do território, juntando os dados dispersos

**Branch:** `feature/diagnostico-territorio-bruno`. **PR:** rascunho para `dev`.

**Material canônico:** `trabalho/tarefas_extras/MATERIAL_CANONICO.md`, que vale acima de tudo.

## De onde vem o pedido
Ideia do médico parceiro (02/12, 22h), que ficou como "extra" para o final.

Resumo do áudio, transcrito localmente:
- As equipes da APS **não conseguem operacionalizar o diagnóstico situacional** do território onde atuam e, por isso, planejam as ações sem base.
- O diagnóstico precisa juntar dados que hoje estão **dispersos**:
  - território (bairro planejado ou não);
  - vigilância em saúde (do que mais se adoece e mais se morre);
  - internações sensíveis à APS (ICSAP);
  - indicadores do e-SUS APS.
- A IA deve **organizar o diagnóstico com gráficos**, fechar os números e **sugerir ações** para o território: promoção da saúde, prevenção de doença, cura e reabilitação, dentro da integralidade do SUS.

## Como encaixar no AcolheAPS (não é um produto novo)
- O AcolheAPS já tem o **painel da gestão** (`base/app/painel.py`, `base/web/acolhe/painel.html`, rota `GET /api/painel`). O diagnóstico entra **ali**, como uma aba ou seção "Diagnóstico do território", com o foco do produto: **hipertensão e as condições ligadas a ela**.
- **Fontes, todas agregadas e sem nenhum dado de pessoa:**
  1. **Dados públicos já tabulados pela equipe:** `trabalho/numeros/numeros_goiania.json` e `numeros_goiania.md`, com Vigitel 2023 e SIH/SUS ICSAP de Goiânia (internações, valor e óbitos por grupo, 2023 a 2026). São do município inteiro.
  2. **Dados do próprio AcolheAPS, por UBS:** volume de acolhimentos, prioridades, alarmes, barreiras de acesso (tarefas do ACS), "Piorei", adesão às orientações e "Foi fácil?". Já existem no painel.
  3. **Território e e-SUS APS:** não temos dado real por área. Crie um arquivo **sintético e rotulado** por UBS (por exemplo `base/data/territorio/ubs_demo_centro.json` e `ubs_demo_norte.json`), com o formato que o e-SUS e o IBGE dariam: população adscrita, faixa etária, % de hipertensos cadastrados, PA aferida no semestre (indicador C5), bairro planejado ou não. Na tela aparece **"dados de território sintéticos para demonstração"**. Em produção, eles viriam do e-SUS APS e do IBGE.
- **A IA:** recebe **só os agregados**, em JSON, e devolve o diagnóstico em texto curto mais as ações sugeridas, separadas em 4 eixos (promoção, prevenção, cura, reabilitação).
- **Regras da resposta da IA**, no mesmo espírito do resto do produto:
  - **todo número citado no texto tem que existir no JSON de entrada.** Faça um verificador como o de orientações: um número que não existe na entrada bloqueia a publicação;
  - cada ação diz **de qual indicador saiu** (âncora);
  - tudo é **"sugestão para a equipe planejar"**: o gestor revisa, pode editar e aprova. Nada é publicado sem aprovação, e a aprovação vai para a auditoria;
  - nada de dose, diagnóstico de pessoa ou ação clínica individual.
- **Gráficos:** poucos e acessíveis. Barras simples das ICSAP por grupo e por ano, e a PA aferida no semestre contra a meta. Sempre com uma **tabela** ao lado (leitor de tela), sem depender só de cor. Sem biblioteca pesada: SVG ou HTML simples.
- **Privacidade:** só agregados. Esconda células com menos de 5 casos, mostrando "<5". Nada de nome, data de nascimento ou endereço. Isolamento por UBS: a sessão de uma UBS só vê o território dela.
- **Custo:** use o mesmo `uso_ia.py` (teto mensal `ACOLHE_TETO_IA_MES`). Quando o teto é atingido, o painel mostra os números e os gráficos sem o texto da IA.

## Teste de modelos: MedGemma 2 contra Maritaca (pedido do Pedro)
Compare os dois na tarefa de gerar o diagnóstico e as ações:
- **Maritaca Sabiá 5** (`S5-br-sp`, o padrão do projeto, em `base/app/llm.py`). A chave fica **só no seu `base/.env` local**: peça ao Pedro por canal privado, e nunca a commite, imprima nem cole no chat. Gasto máximo de **R$ 5**.
- **MedGemma 2 E4B** local, via Ollama (`ollama pull` do modelo). Leia antes `trabalho/entregas/MEDGEMMA2_VIABILIDADE.md`: no nosso teste ele falhou com o contexto padrão de 4096. Use `num_ctx` de 16384 e o modo de pensamento desligado.
- **Como avaliar:** 3 territórios sintéticos (Centro, Norte e um terceiro "periferia não planejada"), com uma rodada por modelo. Meça:
  - números inventados (meta: 0);
  - ações sem âncora;
  - cobertura dos 4 eixos;
  - JSON válido;
  - tempo;
  - R$.
- Se quiser, o João Pedro (Godoy) avalia a utilidade das ações numa escala de 1 a 5.
- Resultado em `trabalho/tarefas_extras/DIAGNOSTICO_MODELOS.md`, com uma tabela e a recomendação de qual modelo usar.
- **Script:** `base/eval/run_diagnostico.py`, reproduzível, com o provedor `mock` funcionando sem custo.

## Regras que não podem quebrar
- Não mexa no acolhimento, na triagem, nos YAML clínicos nem nas frases de emergência. O diagnóstico é só da gestão e só leitura sobre o resto.
- O painel atual continua igual para quem não abrir a aba nova. Os ids existentes não mudam; os novos começam com `diag-`.
- Nenhum dado individual vai ao LLM. Escreva um teste com o `mock` capturando o prompt: só agregados.
- A suíte inteira continua verde: pytest, `contratos.py` e `fluxos.cjs`.

## Testes mínimos
1. O JSON de agregados não tem nenhum campo de pessoa, e células abaixo de 5 aparecem como "<5".
2. Um número inventado na resposta (`mock`) bloqueia a publicação.
3. Uma ação sem âncora é marcada para revisão.
4. A sessão do Norte não vê o diagnóstico do Centro.
5. Com o teto de gasto atingido, o painel mostra só os números.

## Pronto quando
- O PR mostra:
  - prints da aba no computador e no celular;
  - a tabela MedGemma contra Maritaca;
  - os testes passando;
  - a lista "o que mudou" arquivo por arquivo.
- O Claude revisou e o Pedro aprovou o merge em `dev`.
- Até 22h entra se estiver revisado. Se não, fica para depois da entrega e vira slide de "próximos passos" com os prints.
