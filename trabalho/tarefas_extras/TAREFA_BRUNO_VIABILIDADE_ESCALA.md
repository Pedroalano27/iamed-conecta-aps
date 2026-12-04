# Tarefa extra 2 (Bruno + Antigravity): viabilidade de implantação e escalabilidade

**Branch:** `pesquisa/viabilidade-escala-bruno`. **PR:** rascunho para `dev`, atualizado a cada volta.

**Material canônico:** `trabalho/tarefas_extras/MATERIAL_CANONICO.md`, que vale acima de tudo.

## Por quê
- "Viabilidade de implantação" vale 15 pontos e é o 3º critério de desempate. "Escalabilidade e sustentabilidade" vale 10. Juntos, são 25 dos 100 pontos.
- O slide 7 do pitch tem 1 minuto para responder: como implantar, manter e escalar?
- A banca junta gestão pública/SUS, assistência, tecnologia, healthtechs e investimento. Cada um vai cutucar um lado.
- Já temos um dossiê, `trabalho/entregas/VIABILIDADE_ESCALA_DOSSIE.md`. A tarefa é **aprofundar com pesquisa e fechar os buracos**, sem recomeçar do zero.

## O que fazer, em laço, até as 22h de hoje (04/12)
Cada volta do laço:
1. Escolha o próximo tema do roteiro abaixo.
2. Pesquise na web, priorizando fonte oficial ou científica: Ministério da Saúde, e-Gestor AB, SISAB, CNES, DATASUS, IBGE (PNAD TIC), CGI.br (TIC Saúde e TIC Domicílios), IPEA, Fiocruz, ANS, Conass/Conasems, artigos indexados.
3. Compare com o que o AcolheAPS faz **de verdade hoje**. Para isso, leia o código e o dossiê e rode o sistema.
4. Registre a volta em `trabalho/tarefas_extras/PESQUISA_VIABILIDADE_ESCALA.md`:
   - **achado**: um número ou fato, com fonte (link + data de acesso), e "medido" ou "estimado";
   - **o que significa para nós**: força, buraco ou risco;
   - **ação**: o que você mudou ou propõe.
5. Se o buraco tiver correção pequena e segura, corrija:
   - documento: atualize o dossiê, `ESCALABILIDADE.md` ou `IMPLANTACAO_PILOTO_CUSTOS.md`;
   - código: config, script de implantação, medição de carga com dados sintéticos.

   Commit, push e atualização do PR.

## Roteiro de pesquisa (nesta ordem)
**A realidade da UBS e do paciente médio (viabilidade)**
1. **Conectividade e equipamento das UBS:**
   - quantas UBS têm internet e computador (TIC Saúde, Informatiza APS, CNES);
   - o que acontece numa UBS com internet ruim ou que cai: o que o sistema faz hoje e o que deveria fazer.
2. **O paciente médio com hipertensão:**
   - idade, escolaridade e renda;
   - acesso a smartphone e internet (PNAD TIC, TIC Domicílios);
   - uso de WhatsApp;
   - letramento digital de pessoas com 60 anos ou mais.

   Pergunta para fechar: quem fica de fora? E como o sistema ajuda quem fica de fora (acolhimento feito pelo ACS ou pela recepção, alguém preenchendo por outra pessoa, voz)?
3. **Fluxo de trabalho da equipe:**
   - tempo médio de consulta na APS e carga das equipes de Saúde da Família;
   - o AcolheAPS **tira** trabalho ou **põe**? Quantos cliques por caso?
   - integração com o e-SUS APS/PEC: o que fazemos hoje (exportação SOAP/FHIR) e o que falta.
4. **Custo para o município:**
   - refaça a conta do dossiê (IA por UBS por mês, servidor, manutenção);
   - compare com o custo de uma internação por AVC ou infarto (SIH/DATASUS) e com o custo de uma consulta;
   - use o que **medimos**, `trabalho/entregas/medicoes/custo_2026-12-04.json`, e diga o que é estimativa.
5. **Financiamento e caminho de compra no SUS:**
   - como um município paga por isso: o novo cofinanciamento da APS (que substituiu o Previne Brasil), o Programa SUS Digital, o Informatiza APS, consórcios;
   - o que exige uma contratação: licitação, inexigibilidade, marco legal das startups / CPSI;
   - código aberto: o código é nosso e o município pode instalar.
6. **Regulação que afeta a implantação** (só o lado de viabilidade; a LGPD é a tarefa do Eduardo):
   - telessaúde (Lei 14.510/2022, Res. CFM 2.314/2022);
   - IA em saúde (diretrizes do MS, Anvisa: quando um software vira dispositivo médico, SaMD/RDC 657/2022).

**Escala e sustentabilidade**

7. **Do piloto ao estado:** 1 UBS → município (Goiânia) → estado de Goiás. Para cada nível, o número de UBS e de hipertensos cadastrados (`trabalho/numeros/numeros_goiania.md`), a infraestrutura e o custo.
8. **Medição de carga, com dados sintéticos e só no seu computador:**
   - quantos acolhimentos simultâneos o servidor aguenta (`LLM_PROVIDER=mock`, porta 8850-8859);
   - onde é o gargalo: SQLite, NER, ASR, LLM;
   - registre os números e a máquina usada.

   Não rode carga contra a VM pública nem contra a Maritaca.
9. **Dependência de fornecedor:**
   - o que acontece se a Maritaca subir o preço ou cair;
   - trocar de modelo é só mudar variável, mas exige passar no portão de avaliação (`base/eval/README.md`);
   - MedGemma local como plano B (`trabalho/entregas/MEDGEMMA2_VIABILIDADE.md`).
10. **Outras linhas de cuidado:** o que muda para diabetes ou pré-natal (`base/docs/LINHAS_DE_CUIDADO.md`). Diga quanto do sistema se reaproveita.

## Limites da autonomia
- **Pode:**
  - pesquisar na web à vontade;
  - mudar documentos de `trabalho/entregas/` ligados a viabilidade e escala;
  - criar scripts de medição em `base/eval/` ou `trabalho/numeros/`;
  - fazer correções pequenas de infraestrutura com teste.
- **Não pode:**
  - inventar número: todo número tem fonte ou medição, senão é marcado como hipótese;
  - prometer o que o sistema não faz (edital, item 26);
  - mexer em triagem, acolhimento, `base/configs/*.yaml` ou frases de emergência;
  - ler `.env` ou chaves, ou chamar LLM real;
  - fazer merge, ou push fora da sua branch;
  - derrubar serviços nas portas 8765, 8766, 8767, 8769, 8790, 8838 e 8001;
  - rodar teste de carga contra servidor que não seja o seu.
- Mudança de código em mais de 3 arquivos ou que mude o que o usuário vê: descreva no PR e espere a revisão.

## Pronto quando
- `PESQUISA_VIABILIDADE_ESCALA.md` cobre os 10 temas, cada um com fonte e "medido" ou "estimado".
- O dossiê está atualizado com o que mudou.
- O PR descreve o que mudou, arquivo por arquivo.
- No fim do relatório:
  - **"Slide 7 em 30 segundos"**: o texto da fala de viabilidade e escala, só com o que é verdade hoje;
  - **"6 perguntas da banca"**: gestão pública, assistência, tecnologia, healthtech, investimento e uma surpresa. Cada uma com a resposta curta e o arquivo ou a fonte que a prova.
