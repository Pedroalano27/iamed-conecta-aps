## Revisão do PR #17: diagnóstico situacional do território

**Veredito: aprovado para entrar em `dev`, com três ajustes pequenos que podem vir depois do merge.** Ficou muito bem encaixado no painel e segue o material canônico.

### O que conferi
- **Testes:** 352 passaram no branch (só fica de fora a falha que já existe em `dev`) e os contratos das páginas dão OK. O PR entra em `dev` sem conflito e também não conflita com o #18 do Eduardo.
- **Números públicos:** Vigitel, ICSAP e SIM batem com `trabalho/numeros/numeros_goiania.md`: 24%, 4.969 internações, R$ 18,2 mi, 426 óbitos hospitalares, 2.641 por angina, 435 óbitos por HAS no SIM e 654 cerebrovasculares.
- **Privacidade:** a IA recebe só agregados. Células de 1 a 4 aparecem como "<5", nada de pessoa entra no JSON e a auditoria registra só id, versão e hash.
- **Segurança da IA:**
  - o verificador bloqueia número fora da entrada, ação sem âncora e dose;
  - só o gestor aprova, com declaração;
  - a publicação verifica de novo;
  - o teto de gasto de IA é respeitado.
- **Isolamento:** todas as rotas usam `sessao.clinico` e a UBS da sessão.
- **Tela:** tudo o que vem da IA passa por `esc()`, os gráficos têm tabela ao lado e há aviso de dados sintéticos. Os prints estão bons.
- **MedGemma × Maritaca:** comparação clara, a um custo de R$ 0,09. A recomendação (S5 principal, MedGemma como plano B local) faz sentido.

### Ajustes (não bloqueiam)
1. **Tempo da Maritaca perto do limite.** A mediana é 40 s, e `_maritaca_json` desiste em 60 s. Com a Maritaca lenta, "Gerar" vai dar 503. Sugestão: mandar à IA um JSON mais enxuto, sem `fontes` e `ressalvas` por extenso, que já estão no prompt de sistema e na tela. Assim cai o tamanho e o tempo. Não mexer no timeout global.
2. **"<5" pode ser deduzido por subtração.** O total de acolhimentos e três das quatro prioridades aparecem; se só uma está como "<5", ela sai da conta. Com dados sintéticos não há risco. Para produção, vale anotar em `limitacoes` (ou no código) que é preciso supressão complementar.
3. **Dois números de óbitos na mesma tela.** O painel mostra 435 (SIM, óbitos por HAS como causa básica); o pitch usa 426 (óbitos hospitalares das ICSAP 2025). Os dois estão certos, mas o rótulo do card deveria dizer "causa básica" para ninguém da banca achar que é divergência.

### Para o Godoy
Vale ele dar a nota de 1 a 5 nas ações de `DIAGNOSTICO_MODELOS.md` antes da apresentação, se der tempo.
