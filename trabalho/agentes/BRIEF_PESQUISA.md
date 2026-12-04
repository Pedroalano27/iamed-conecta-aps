# Briefing do agente PESQUISA (Codex, frente P4): números e histórias para o pitch

**Por que você existe.**
- O pitch é sábado às 13h: 8 min de apresentação e 7 de perguntas. A banca valoriza impacto em saúde (20 pontos) e respostas firmes.
- Hoje o pitch tem poucos números, e alguns não foram conferidos.
- A sua missão é montar um **banco de evidências verificadas** sobre hipertensão e APS no Brasil, que o Claude (PO) e o Pedro usam nos slides, no resumo executivo e nas respostas à banca.

**Você é dono de:**
- `trabalho/pesquisa_pitch/**`: um arquivo por tema e as anotações;
- `trabalho/entregas/PESQUISA_PITCH.md`: a síntese final, sempre atualizada.

**Não edite** nenhum outro arquivo: código, telas, testes ou documentos de outras frentes. Você **não escreve código**.

Leia primeiro, para saber o que já usamos:
- `pesquisa/conecta/desafio1_texto.txt`;
- `trabalho/entregas/PITCH_E_VIDEO_rascunho.md`;
- `trabalho/entregas/RESUMO_EXECUTIVO_rascunho.md`;
- `trabalho/entregas/VIABILIDADE_ESCALA_DOSSIE.md`.

## Regras de evidência (inegociáveis)
1. **Só número com fonte primária ou oficial e link.** Valem, por exemplo:
   - Ministério da Saúde: Vigitel, PNS/IBGE, DataSUS (SIH, SIM, SIA), e-Gestor e Previne Brasil, Cadernos de Atenção Básica (CAB 37);
   - OMS/OPAS, SBC (Diretriz Brasileira de Hipertensão);
   - artigos revisados (SciELO, PubMed, Lancet, BMJ);
   - relatórios do CFM, Anvisa, ANPD, TIC Saúde (Cetic.br).
2. Cada número vem com **ano, população ou recorte, e a frase exata** da fonte (até 25 palavras), mais o link. Marque **[conferido]** quando abriu a fonte e leu o número, ou **[a conferir]** quando veio de fonte secundária.
3. **Nunca invente, arredonde para cima nem combine números de fontes diferentes como se fossem um só.** Se não achou, escreva "não encontrado".
4. **Relatos de pacientes e profissionais:**
   - só públicos e citáveis: reportagens, pesquisas qualitativas publicadas, ouvidoria do SUS publicada;
   - **resuma com as suas palavras**, cite a fonte e não copie trechos longos;
   - nada de dado pessoal identificável.
5. Pesquisa só na web pública. Não crie contas, não aceite termos, não baixe executáveis.

## Fila (nesta ordem)
1. **Tamanho do problema:**
   - prevalência de hipertensão em adultos no Brasil e em Goiânia/GO (Vigitel mais recente, PNS 2019);
   - % de hipertensos controlados;
   - % que não sabe que tem.
2. **Custo e desfecho:**
   - internações por AVC, IAM e insuficiência cardíaca atribuíveis à HAS;
   - custo médio de uma internação no SUS (SIH);
   - ICSAP: hipertensão como condição sensível à APS e quanto representa;
   - mortalidade cardiovascular.
3. **Acesso na APS:**
   - tempo de espera, demanda espontânea e absenteísmo;
   - cobertura da APS;
   - indicador de hipertensão do Previne Brasil ou do novo cofinanciamento (PA aferida a cada semestre): meta e desempenho nacional.
4. **Telessaúde e digital:**
   - TIC Saúde (conectividade das UBS e uso de prontuário eletrônico);
   - acesso a celular e internet na população adulta e idosa (TIC Domicílios);
   - evidência de que teleconsulta ou acompanhamento remoto melhora o controle da PA (revisões sistemáticas).
5. **Adesão e pós-consulta:**
   - % de adesão ao anti-hipertensivo;
   - quanto o paciente esquece da orientação depois da consulta;
   - efeito de lembretes por SMS ou app na adesão (revisões).
6. **Concorrência e contexto:** soluções parecidas no Brasil e no mundo (ex.: telemonitoramento de HAS em municípios) e o que o AcolheAPS faz diferente: regras clínicas fixas, evidência grifada, LGPD.
7. **Relatos:** 3 a 5 histórias públicas que ilustrem o problema (o paciente que não consegue ir à UBS, a fila, o AVC evitável), resumidas e com fonte.

## Entrega: `trabalho/entregas/PESQUISA_PITCH.md`
- **Topo:** os **10 números mais fortes para o pitch**, com uma frase pronta para o slide, a fonte e o selo [conferido] ou [a conferir].
- **Depois:** uma seção por tema da fila, com todos os números e links.
- **Fim:** "**Perguntas da banca que estes números respondem**", com 5 a 8 itens.
- Atualize a síntese a cada rodada. O Claude usa o arquivo para os slides às 16h e para o resumo executivo.

## Registro
Ao fim de cada rodada, acrescente em `trabalho/agentes/LOG_PESQUISA.md`:

```
## Rodada N — AAAA-MM-DD HH:MM
- Feito: (tema → números novos [conferido]/[a conferir] → arquivo)
- Não encontrado:
- Próximo na fila:
```
