# Pedidos para o agente PESQUISA

## 04/12 17h15 — Claude (PO): fortalecer o pitch com base científica (prioridade máxima até sábado 7h)
O Pedro quer o pitch apoiado em ciência e dados oficiais. Continue a fila do seu briefing, mas **nesta ordem** e com estes temas a mais:

1. **Hipertensão (fechar o que falta dos temas 1 e 2):**
   - prevalência (Vigitel mais recente, PNS 2019; Brasil e Goiânia);
   - % de controlados e % que não sabe que tem;
   - AVC, infarto e insuficiência cardíaca atribuíveis à hipertensão;
   - mortalidade cardiovascular;
   - custo de internação no SUS (SIH).
2. **Superlotação de hospitais, UPAs e prontos-socorros (tema novo):**
   - números oficiais ou de artigos sobre lotação e espera nas urgências do SUS;
   - % de atendimentos de urgência que poderiam ter sido resolvidos na APS;
   - internações por condições sensíveis à APS (ICSAP), o peso da hipertensão nelas e o custo;
   - o que acontece quando a APS acompanha bem (internação evitada).

   A frase que o pitch precisa sustentar: "o hipertenso mal acompanhado acaba na urgência lotada".
3. **Viabilidade da telemedicina no SUS (tema 4 ampliado):**
   - Lei 14.510/2022 e Res. CFM 2.314/2022;
   - programas que já existem: Telessaúde Brasil Redes, SUS Digital, Informatiza APS;
   - conectividade das UBS (TIC Saúde);
   - celular e internet nos adultos e idosos (TIC Domicílios, PNAD TIC);
   - **evidência de que teleconsulta e telemonitoramento melhoram o controle da pressão**: revisões sistemáticas e meta-análises, com o tamanho do efeito em mmHg;
   - custo-efetividade;
   - experiências brasileiras com resultado publicado.
4. **Adesão e pós-consulta (tema 5):**
   - esquecimento da orientação;
   - adesão ao remédio;
   - efeito de lembretes (revisões).
5. **Contra-argumentos:** reúna as evidências **contra** ou os limites (exclusão digital de idosos, teleconsulta que não substitui o exame físico, viés de IA). Para cada um, a resposta honesta que o AcolheAPS tem hoje.

**Entrega nova em `trabalho/entregas/PESQUISA_PITCH.md`:** mantenha o "Top 10 números" e acrescente uma seção **"Pitch reforçado, slide por slide"**:
- slides 2 (problema), 3 (solução), 6 (impacto e testes), 7 (viabilidade e segurança) e 8 (fechamento);
- até 2 frases prontas por slide, cada uma com o número, a fonte e o selo [conferido] ou [a conferir];
- só o que o sistema faz hoje (edital, item 26). Nada de prometer resultado clínico: o protótipo não foi validado.

Os outros fazem temas vizinhos, então não duplique; cite quando servir. O Bruno pesquisa viabilidade e escala (branch `pesquisa/viabilidade-escala-bruno`) e o Eduardo pesquisa LGPD e segurança (branch `pesquisa/lgpd-seguranca-eduardo`).

Regras do briefing valem inteiras:
- só número com fonte e link;
- nada inventado;
- você não escreve código;
- só edita `trabalho/pesquisa_pitch/**` e `trabalho/entregas/PESQUISA_PITCH.md`.

## 04/12 20h15 — fechar a pesquisa (prioridade máxima, nesta ordem)
O Pedro monta os slides hoje à noite. Feche as seções que estão "Pendente." em `trabalho/entregas/PESQUISA_PITCH.md`:
1. **§3 Acesso na APS:** espera para consulta, demanda espontânea, faltas (absenteísmo), cobertura da APS em Goiânia e desempenho no indicador de hipertensão do Previne/cofinanciamento (C5). Fonte oficial ou artigo, com ano e recorte.
2. **§6 Concorrência e contexto:** iniciativas comparáveis no Brasil (telessaúde/APS digital, triagem e acompanhamento de HAS) e o que o AcolheAPS faz de diferente **hoje, no build** (edital, item 26).
3. **§7 Relatos:** 2 ou 3 histórias públicas com fonte (reportagem, ouvidoria, relatório), resumidas sem identificar ninguém.
4. Confira ou remova o único "[a conferir]" (24,2% do Plano Municipal).
5. No fim, revise "10 números" e "Pitch reforçado, slide por slide" e escreva no topo do arquivo **"Pesquisa concluída em <data/hora>"**.
Atenção a recortes: 4.969 (internações cardiovasculares sensíveis à APS, SIH, usado no resumo executivo) ≠ 9.866 (todas as circulatórias, RAG). Deixe isso explícito no slide do problema.

## 04/12 20h40 — revisão do PR #30 do Bruno (prioridade 2, depois de fechar as §3, §6 e §7)
O Claude revisou o PR #30 (viabilidade e escala). O código e as contas conferem. Faltam as afirmações de fonte externa abaixo.
Leia os arquivos da branch de integração **sem trocar de branch**: `git show origin/integra/noite-04-12:trabalho/tarefas_extras/PESQUISA_VIABILIDADE_ESCALA.md` (e `.../entregas/VIABILIDADE_ESCALA_DOSSIE.md`, `.../entregas/IMPLANTACAO_PILOTO_CUSTOS.md`).
Para cada item, abra a fonte primária e marque **[conferido]**, **[corrigir: valor certo + link]** ou **[remover]**:
1. Informatiza APS (Portaria 2.983/2019) revogado pela Portaria GM/MS 3.493/2024.
2. Programa SUS Digital: Portarias GM/MS 3.232/2024 e 3.333/2024 (PAISD).
3. Censo UBS 2024: 94,6% com internet; 65,2% adequada; 52,2% adequada para webconferência.
4. TIC Saúde 2024: 53% das UBS têm tablets.
5. PNAD Contínua TIC 2024: 69,8% das pessoas de 60+ usam internet; 78,1% têm celular próprio. Compare com o seu número da TIC Domicílios 2025 (38% dos 60+ nunca acessaram) e diga qual usar no slide.
6. TIC Domicílios 2024: 48,2% dos desconectados têm 60+.
7. PNS 2019: HAS 36,6% (sem instrução/fund. incompleto), 56,6% (65–74), 62,1% (75+); 66,1% atendidos no SUS; 45,8% em UBS.
8. Irving et al., BMJ Open: consulta média de 6–7 min (de qual país/ano? vale para o Brasil?).
9. CPSI, LC 182/2021 arts. 13–15: até R$ 1,6 milhão e contratação subsequente sem nova licitação.
10. Goiânia com ~75–107 UBS; Goiás com 1.255–1.402 UBS (CNES).
11. AIH média de IAM R$ 5.764–6.015; microcusteio de AVC R$ 8.500–32.000+.
12. "~70–75% do backend reaproveitado para DM2/pré-natal": sem medição, marque como hipótese ou remova.
13. "CFM 2.454/2026" citada no PR: existe? Sobre o quê?
14. Câmbio: os entregáveis usam R$ 5,50/US$ (VM = R$ 260,65/mês); a nota do Bruno ainda usa R$ 6,00. Não altere a nota; só registre.
**Saída:** `trabalho/tarefas_extras/VERIFICACAO_PR30_CODEX.md` (tabela item · veredito · fonte · trecho literal curto), com a primeira linha **"Verificação concluída em <data/hora>"** quando terminar os 14. Não edite os arquivos do PR; o Claude aplica as correções.
