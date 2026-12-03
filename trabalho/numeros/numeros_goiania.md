# Números de Goiânia: hipertensão (para o slide do problema)

Fontes públicas DATASUS e MS, baixadas do servidor da equipe. Só usamos **agregados**: nenhum microdado vai para o produto nem para LLM.
Scripts: `numeros_goiania.py`, `vigitel_goiania.py`. Saídas: `numeros_goiania.json`, `vigitel_goiania.json`.

## 1. Quantos hipertensos (Vigitel 2023, autorreferido, peso pós-estratificação `pesorake`)

| | Goiânia (n=800) | Conjunto das capitais |
|---|---|---|
| Adultos com HAS | **24,0%** | 27,9% |
| 18–44 anos | 9,7% | 12,5% |
| 45–64 anos | 34,6% | 41,3% |
| 65+ anos | **68,6%** | 65,1% |
| Hipertensos que usam remédio | 74,1% | 79,0% |

Frase para o pitch: "1 em cada 4 adultos de Goiânia se declara hipertenso; acima de 65 anos são 2 em cada 3."
Ressalva: o dado é autorreferido, então provavelmente subestima. O IC 95% de Goiânia é largo (n=800).

## 2. Internações evitáveis ligadas à HAS, residentes de Goiânia (SIH/SUS, `munic_res`=520870)

Usamos os grupos ICSAP da Portaria SAS/MS 221/2008 ligados à HAS:
- 9 Hipertensão (I10–I11)
- 10 Angina (I20)
- 11 Insuficiência cardíaca (I50, J81)
- 12 Cerebrovasculares (I63–I67, I69, G45–G46)

| Ano | Internações (soma) | % de todas as internações | Valor SUS (R$) | Óbitos hospitalares |
|---|---|---|---|---|
| 2023 | 5.273 | 6,4% | 17,3 mi | 489 |
| 2024 | 4.454 | 5,8% | 15,1 mi | 391 |
| 2025 | **4.969** | 6,2% | **18,2 mi** | **426** |
| 2026 (jan–set, parcial) | 3.600 | 5,9% | 17,2 mi | 340 |

Detalhe de 2025:
- AVC/cerebrovascular: 1.200 internações, R$ 3,1 mi, 192 óbitos
- Insuficiência cardíaca: 1.098 internações, R$ 4,5 mi, 164 óbitos
- Angina: 2.641 internações, R$ 10,6 mi, 69 óbitos
- Hipertensão como diagnóstico principal: só 30 (a HAS aparece como causa das complicações, não como CID principal)

**Goiás inteiro, 2025:** 20.692 internações, R$ 62,4 mi, 1.777 óbitos hospitalares nesses grupos.

Frase para o pitch: "Em 2025, Goiânia teve ~5 mil internações por complicações cardiovasculares que a APS poderia ter evitado: R$ 18 mi do SUS e 426 mortes no hospital."

Ressalvas para falar com honestidade:
- **ICSAP não significa 100% evitável.** É um indicador de efetividade da APS.
- O valor é o pago pela AIH (tabela SUS) e subestima o custo real.
- Angina (I20) inclui internações para procedimento (cateterismo/angioplastia), o que infla o custo desse grupo.
- Usamos só o CID principal.
- 2026 vai até a competência de setembro.

## 3. Óbitos de residentes em Goiânia (SIM, causa básica)

| Ano | Doenças hipertensivas I10–I15 | Cerebrovasculares I60–I69 | Isquêmicas I20–I25 | Todo o aparelho circulatório |
|---|---|---|---|---|
| 2023 | 339 | 689 | 930 | 2.539 (27% de 9.444) |
| 2024 | 386 | 657 | 885 | 2.535 |
| 2025 | 435 | 654 | 859 | 2.594 (26% de 9.790) |

Os dados de 2025–2026 do SIM ainda são preliminares. Óbitos por doença hipertensiva como causa básica cresceram 28% entre 2023 e 2025 (339 → 435).

## 4. Como ligar ao produto (Impacto, 20 pts)

- A população-alvo é grande: ~24% dos adultos, chegando a 69% entre os idosos.
- A falha está no acompanhamento: o desfecho caro aparece como AVC/IC, não como "hipertensão".
- AcolheAPS age antes disso: triagem de alarme, retorno presencial a cada ≤180 dias e check-in com resgate de quem abandona o remédio (~26% dos hipertensos de Goiânia dizem não usar).
- **Não prometer redução de X%.** Dizer: "meta de piloto: medir ICSAP cardiovascular e retorno presencial em 6 meses numa UBS."
