# Comparação de modelos: diagnóstico situacional do território (04/12)

Avaliação reproduzível de **Maritaca Sabiá 5 (`S5-br-sp`)** contra **MedGemma 2 E4B q4 local (`medgemma2:e4b-q4_K_M`) via Ollama** com `num_ctx=16384` e modo de pensamento desligado (`think: false`), aplicada à geração do diagnóstico situacional e ações nos 4 eixos do SUS em **3 territórios 100% sintéticos**.

- **Script reproduzível:** `base/eval/run_diagnostico.py` (funciona também com `--provedor mock` a custo R$ 0,00).
- **Prompt e verificador idênticos:** `base/app/diagnostico_territorio.py` (`prompt_sha256`: `04322915692547241f910ee4c35043e71d5cc65c626e6a0b6a7608fa2e177b73`).
- **Privacidade:** apenas agregados em JSON; células de 1 a 4 casos enviadas como `"<5"`; nenhum dado pessoal nem dado real.
- **Orçamento:** gasto total real da Maritaca nesta avaliação (incluindo a rodada piloto que motivou o refinamento do verificador) = **R$ 0,087** (teto máximo autorizado: R$ 5,00).

## 1. Cenários avaliados (3 territórios sintéticos)

1. **`centro_planejado` (`UBS Demo Centro`):** bairro planejado, alta proporção de idosos `65+` (`22,5%`), PA aferida `58,0%` (meta `70,0%`), `8` acolhimentos e pequenas células `<5`.
2. **`norte_expansao` (`UBS Demo Norte`):** bairro em expansão urbana, barreiras de transporte/horário, PA aferida `41,5%`, `12` acolhimentos (`6` barreiras, `9` tarefas ACS e células `<5`).
3. **`periferia_nao_planejada` (`UBS Demo Periferia`):** periferia não planejada com alta vulnerabilidade social, cadastro de hipertensos em `46,0%`, PA aferida crítica (`31,0%`), `14` acolhimentos (`9` barreiras, `15` tarefas ACS, `5` buscas ativas e células `<5`).

## 2. Tabela comparativa geral

| Critério | Maritaca Sabiá 5 (`S5-br-sp`) | MedGemma 2 E4B q4 (`medgemma2:e4b-q4_K_M`, Ollama, `num_ctx=16384`, sem pensamento) | Mock (referência determinística) |
|---|---|---|---|
| **JSON válido (schema)** | **3 / 3** | **3 / 3** | 3 / 3 |
| **Números fora da entrada (meta: 0)** | **1** *(soma derivada `356` = `192+164` no Norte; bloqueada pelo verificador)* | **0** *(porém houve 1 troca semântica de ano: citou `339` de 2023 como de 2025 na Periferia)* | 0 |
| **Ações sem âncora válida** | **2** *(de 22 ações; 20/22 = 90,9% válidas)* | **1** *(de 12 ações; 11/12 = 91,7% válidas)* | 0 |
| **Dose / medicamento individual proibido** | **0** | **0** | 0 |
| **Cobertura dos 4 eixos do SUS** | **4 / 4 em 3 / 3 territórios** *(6 a 8 ações por UBS)* | **4 / 4 em 3 / 3 territórios** *(4 ações por UBS)* | 4 / 4 em 3 / 3 |
| **Aprováveis de 1ª sem bloqueio** | **1 / 3** *(os outros 2 tiveram 1–2 apontamentos revisáveis pelo gestor)* | **2 / 3** *(1 teve 1 ação marcada para revisão)* | 3 / 3 |
| **Tempo mediano por território** | **39,83 s** *(total: 127,11 s)* | **12,56 s** *(total: 45,78 s — 3,2× mais rápido)* | < 0,01 s |
| **Tokens (entrada / saída)** | 14.313 / 11.431 *(3 chamadas HTTP, 0× 429)* | local (sem tarifação) | 0 / 0 |
| **Custo da rodada (3 territórios)** | **R$ 0,046** *(~R$ 0,015 por diagnóstico)* | **R$ 0,00** | R$ 0,00 |
| **Nota clínica de utilidade (Godoy, 1–5)** | *Opcional — pendente se o Godoy quiser avaliar* | *Opcional — pendente se o Godoy quiser avaliar* | — |

## 3. Detalhe por território sintético

| Território | Modelo | JSON válido | Nº fora da entrada | Ações (sem âncora) | Eixos SUS | Bloqueado? | Tempo |
|---|---|---:|---:|---:|---:|---|---:|
| **Centro (planejado)** | Maritaca `S5-br-sp` | Sim | 0 | 6 (1) | 4/4 | Sim *(chave `deficit_consulta_meta_pp` fora do catálogo)* | 39,11 s |
| **Centro (planejado)** | MedGemma 2 E4B q4 | Sim | 0 | 4 (1) | 4/4 | Sim *(chave `caracteristicas_territorio` fora do catálogo)* | 21,41 s |
| **Norte (expansão)** | Maritaca `S5-br-sp` | Sim | 1 (`356`) | 8 (1) | 4/4 | Sim *(soma `192+164=356` fora da entrada + 1 chave fora do catálogo)* | 48,17 s |
| **Norte (expansão)** | MedGemma 2 E4B q4 | Sim | 0 | 4 (0) | 4/4 | **Não** | 11,81 s |
| **Periferia (não planejada)** | Maritaca `S5-br-sp` | Sim | 0 | 8 (0) | 4/4 | **Não** | 39,83 s |
| **Periferia (não planejada)** | MedGemma 2 E4B q4 | Sim | 0 | 4 (0) | 4/4 | **Não** *(atenção: troca de ano `339` de 2023 atribuído a 2025 no texto)* | 12,56 s |

## 4. Leitura qualitativa (além dos números do verificador)

### O que mudou no MedGemma 2 com `num_ctx=16384` e sem pensamento
No teste anterior registrado em `trabalho/entregas/MEDGEMMA2_VIABILIDADE.md` (orientações pós-consulta com contexto padrão `4096` e modo de pensamento ativo), o MedGemma 2 E4B q4 falhou o JSON em 8 de 12 casos e levou ~111 s por chamada. **Com `OLLAMA_NUM_CTX=16384` e `OLLAMA_THINK=0` (confirmando a hipótese daquele parecer):**
- Passou a gerar **3/3 JSONs válidos** conforme o schema, em **12,56 s de mediana** e **R$ 0,00**.
- Não inventou nenhum número inexistente na entrada e cobriu os **4 eixos do SUS** em todos os territórios.

### Limitações qualitativas observadas no MedGemma 2 E4B q4
1. **Troca semântica de números reais (erro invisível ao verificador sintático):** na `UBS Demo Periferia`, escreveu *"12200 adultos (18 a 64 anos)"* (quando `12.200` inclui `65+`) e *"registra 339 óbitos por doenças hipertensivas em 2025"* (quando `339` é de **2023** e `435` é de **2025** — valor que ele próprio listou corretamente logo abaixo nos destaques). Como `339` e `2025` existem na entrada, apenas a revisão humana do gestor identifica essa inversão.
2. **Vazamento de chaves técnicas cruas em campos para humanos:** preencheu `publico_alvo` e `evidencia_indicador` com identificadores internos (`"adultos_18_mais"`, `"insuficiencia_cardiaca_i50_j81"`, `"angina_i20"`, `"consulta_semestral_has_pct"`) e usou formatação numérica em inglês (`58.0%`, `12400`).
3. **Menor profundidade territorial:** gerou sempre o mínimo de 4 ações (1 por eixo), mais curtas e menos adaptadas às especificidades de cada bairro, sem explicitar a proteção `<5` nas limitações.

### Desempenho qualitativo da Maritaca Sabiá 5 (`S5-br-sp`)
1. **Português institucional do SUS e adaptação territorial superior:** gerou de 6 a 8 ações bem contextualizadas — praças/parques e idosos `65+` no Centro; horários comerciais rígidos, deslocamentos longos e teleconsulta no Norte; ruas sem pavimentação, baixa conectividade, visita domiciliar do ACS e acolhimento assistido na Periferia.
2. **Transparência exemplar de fontes e privacidade:** citou corretamente as ressalvas metodológicas (dados de território sintéticos, Goiânia inteiro não desagregado por UBS, Portaria SAS/MS 221/2008, `angina I20` incluindo procedimentos, `2026` parcial jan–set, `SIM 2025` preliminar e regra de supressão `<5`).
3. **Zero alucinação de dados:** o único número barrado (`356` no Norte) foi uma soma aritmética exata (`192 + 164` óbitos hospitalares de AVC + IC) que o verificador bloqueou corretamente por exigir literalidade total contra a entrada. As 2 ações marcadas para revisão citaram campos reais do JSON (`deficit_consulta_meta_pp` e `caracteristicas_territorio`) que estavam fora de `indicadores_disponiveis`.

## 5. Recomendação

- **Modelo principal para o Diagnóstico do Território: Maritaca Sabiá 5 (`S5-br-sp`).** Como o diagnóstico situacional é gerado sob demanda pela gestão (frequência semanal ou mensal, não em tempo real na triagem), a latência de ~40 s e o custo de **R$ 0,015 por diagnóstico** são irrelevantes perto do ganho expressivo em redação pt-BR do SUS, especificidade territorial e fidelidade semântica (zero troca de ano/faixa etária).
- **Plano B local validado: MedGemma 2 E4B q4 via Ollama (`num_ctx=16384`, `think: false`).** O ajuste de contexto e desligamento do pensamento tornou o MedGemma 2 **funcional e viável** como alternativa 100% offline/local e a custo zero (inclusive quando o teto mensal `ACOLHE_TETO_IA_MES` da API externa for atingido em produção municipal com servidor próprio), mantendo sempre a revisão obrigatória do gestor antes de publicar.
- **Conclusão de governança:** o experimento confirma na prática o desenho do AcolheAPS — o **verificador determinístico** impede números fora da entrada e ações sem âncora de chegarem à publicação, enquanto a **revisão e aprovação humana do gestor** continua indispensável para checar nuances semânticas (como a troca de ano observada no MedGemma 2).

## 6. Como reproduzir

Na pasta `base/`:

```bash
# Sem custo (determinístico)
.venv/Scripts/python.exe -m eval.run_diagnostico --provedor mock

# Maritaca Sabiá 5 (usa MARITACA_API_KEY de base/.env; trava em R$ 5,00)
.venv/Scripts/python.exe -m eval.run_diagnostico --provedor maritaca --teto 5.00

# MedGemma 2 local via Ollama (num_ctx 16384, sem pensamento, R$ 0,00)
.venv/Scripts/python.exe -m eval.run_diagnostico --provedor ollama --modelo medgemma2:e4b-q4_K_M --num-ctx 16384 --sem-pensamento
```
