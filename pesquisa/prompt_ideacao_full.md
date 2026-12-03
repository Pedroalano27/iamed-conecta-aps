Leia o briefing abaixo. Você é um estrategista de hackathon de saúde digital no Brasil, com conhecimento profundo do SUS (APS, ESF, ACS, e-SUS APS/PEC, SISAB, regulação, vigilância, DATASUS) e de IA aplicada. Pode pesquisar na web se tiver acesso; cite fontes e dados concretos (números do Brasil/Goiás quando possível). NÃO edite nem crie arquivos; responda apenas em texto.

Entregue, em português:

1. Para a TRILHA 1 (Atenção Primária e Saúde Digital): 3 ideias de solução.
2. Para a TRILHA 2 (Saúde Pública e Populações Vulneráveis): 3 ideias de solução.

Para CADA ideia:
- Nome curto e problema (com 1–2 dados que provem relevância)
- Usuário principal e fluxo da demo de 8 min (o que a banca vê funcionando)
- Onde e por que a IA é necessária (técnica: LLM, RAG, classificador, visão, previsão etc.)
- Dados que usaria (públicos/sintéticos — nomes concretos de bases)
- Viabilidade de implantação real (custo/UBS, conectividade, integração e-SUS, quem opera)
- Segurança/LGPD/risco ao paciente (salvaguardas concretas, humano no loop, tratamento de alucinação)
- Escalabilidade e modelo de sustentabilidade (quem paga)
- Escopo de MVP construível em 60h por 3 devs + 1 estudante de medicina
- Nota estimada 0–100 nos critérios do edital (detalhada por critério)
- Principal risco de dar errado

3. Uma "arquitetura base" reutilizável que sirva para a maioria das ideias e possa ser preparada ANTES da revelação (sem violar a regra de não trazer solução pronta).
4. Seu TOP 1 para cada trilha, com justificativa.

=== BRIEFING ===
# Briefing — 1º IA Med Challenge 2026 (equipe selecionada)

## O evento
- Hackathon de IA em saúde, Faculdade de Medicina da UFG (Goiânia-GO). Realização: CEIA Saúde (UFG), Liga de IA, Inova FM. Correalização: HUB Goiás e SECTI/Governo de Goiás. Patrocínio: Unimed Goiânia.
- Desafio específico revelado HOJE 02/12 às 20h; equipes sorteadas entre duas trilhas (não escolhem):
  - TRILHA 1 — IA para Atenção Primária e Saúde Digital
  - TRILHA 2 — IA para Saúde Pública e Populações em Situação de Vulnerabilidade
- Desenvolvimento: 02/12 20h até 05/12 11h (~63h). Entregáveis às 11h de 05/12: MVP/demo, pitch, resumo executivo 1 página, vídeo ≤2 min. Pitch presencial: 8 min apresentação+demo + 7 min arguição.
- Permitido: IA generativa, LLMs, agentes, APIs, low-code, modelos open source, componentes preexistentes DECLARADOS. Proibido: solução integral pronta, dados reais identificáveis de pacientes (usar sintéticos, anonimizados, bases públicas). Soluções clínicas devem ser apresentadas como protótipo não validado.
- Kit do desafio pode trazer: problema, contexto clínico/gestão, público-alvo, restrições, dados disponíveis, critérios mínimos.

## Critérios de julgamento (100)
| Critério | Pts |
|---|---|
| Relevância do problema e impacto em saúde | 20 |
| Qualidade e funcionamento do MVP | 20 |
| Uso adequado e pertinente da IA | 15 |
| Viabilidade de implantação | 15 |
| Segurança, ética, LGPD e risco ao paciente | 15 |
| Escalabilidade e sustentabilidade | 10 |
| Qualidade do pitch e respostas à banca | 5 |
Desempate: impacto > MVP > viabilidade > segurança.
Banca: gestão pública/SUS, assistência/gestão em saúde, IA/tecnologia, healthtechs/iniciativa privada, empreendedorismo/investimento.

## Equipe (4)
- 3 graduandos de Ciência da Computação, pesquisadores do CEIA-UFG: nível avançado em programação, web/apps, LLMs/APIs/agentes, ML, pesquisa. Picos: um em low-code/no-code, um em UX/UI, um em negócios.
- 1 estudante de Medicina (conteúdo clínico, SUS).
- Experiência prévia: detecção de alucinações de LLM (Desafio BRACIS 2026/JusBrasil: classificar citações reais/inventadas, ensemble de transformers offline), RAG, benchmarks de LLM.
- Contexto pessoal (justificativa secundária, não central): equipe é de Goiânia; um integrante é do interior da Bahia — vivência com unidades de saúde precárias, distância, falta de profissionais.

## Ferramentas disponíveis no hackathon
Claude Code, Codex, Gemini/Antigravity, APIs de LLM, GPU local (RTX ~8GB), deploy em Vercel/Railway/Streamlit.

## Objetivo desta rodada
Antes da revelação do desafio: gerar um "portfólio" de ideias e planos para AS DUAS trilhas que maximizem TODOS os critérios, sejam construíveis em ~60h por 3 devs + 1 estudante de medicina, e possam ser ADAPTADAS rapidamente ao problema específico revelado. Pensar também em "blocos reutilizáveis" (arquitetura comum) que servem a várias ideias.
