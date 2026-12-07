# Verificação do pitch

## Versão 3: rascunho "(1) (2)" da equipe + pedidos finais (05/12)

Base: `AcolheAPS_pitch.pptx (1) (2).pptx`, com o texto e a estrutura de cada slide do rascunho. Só entrou o que o texto de revisão pediu:

| Slide | O que mudou em relação ao rascunho |
|---|---|
| 1 | Godoy: Medicina, UNIFIMES — Campus Trindade. O resto igual. |
| 2 | Lukac et al., NEJM AI 2025 (PMID 41497288), com selo "evidência externa". 49% virou 49,2%. O texto dos 80%–85% segue a fonte conferida (ANS, item 5.1.1), e não "MS/CONASS". |
| 3 | Motivos da escolha (prevalência, risco cardiovascular, acompanhamento contínuo) e −3,69 mmHg (Grover et al., 2025) como evidência externa, trazidos do slide 8. |
| 4 | Igual ao rascunho. Saiu a linha de estratégia que eu tinha posto. |
| 5 | Resumo clínico pré-consulta, plano de cuidado, resumo longitudinal e uma linha compacta da gestão da UBS. |
| 6 | Selo de fine-tuning do BERTimbau, mensagem de emergência igual à do sistema (`triagem_has.yaml`) e uma linha da IA no pós-consulta e na gestão. |
| 7 | Título do rascunho e o vídeo de 118 s no lugar do placeholder. |
| 8 | Métrica principal: concordância de prioridade e grupo de encaminhamento, 25/40 × 39/40, +35 p.p. Entrou o destino específico, 85% (34/40). Os dois números foram conferidos no JSON da triagem. |
| 9 | Falha fechada, consentimento para transcrição, login demonstrativo com autenticação institucional no piloto. "Nada chega ao paciente sem o médico" virou "orientações da IA só chegam ao paciente após aprovação médica"; as orientações fixas de emergência não esperam aprovação. |
| 10 | 120 pacientes simultâneos, de teste local com IA simulada e sem vídeo. Docker, multi-UBS, provedores intercambiáveis e SOAP/FHIR. Faixa de operação e manutenção. "Não é o custo operacional completo." |
| 11 | Roteiro em quatro passos (validação clínica, operação em sombra, piloto, expansão), métricas de sucesso (acesso, produtividade profissional, segurança, continuidade), marca e a frase final. |

- **Apoios:** ficaram os temas pedidos, de A a K: arquitetura, três de experimentos, custos, segurança e regulamentação, infraestrutura e escala, concorrentes, implantação e piloto, componentes e o plano B do vídeo. Saíram epidemiologia, pós-consulta longitudinal, equidade e proposta de valor.
- **Fontes conferidas nesta rodada:**
  - 25/40, 39/40 e 34/40: `casos_holdout2_gemini.triagem_maritaca.json`;
  - mensagem de emergência: `base/configs/triagem_has.yaml`;
  - fine-tuning: `base/docs/DECLARACAO_COMPONENTES.md`;
  - falha fechada, autenticação demonstrativa e roteiro do piloto: resumo executivo do PR #49 (commit c967604);
  - Lukac: resumo do PubMed, pela API do NCBI.
- **Checagens:**
  - nada sai da tela nem encosta na numeração;
  - o vídeo toca no 1º clique e avança no 2º, sem rede e sem erros;
  - o PPTX tem 11 slides, com as notas certas e nada fora da área. O visual do PPTX não foi revisado.

## Versão final em 11 slides (05/12, manhã)

Base: o rascunho de 11 slides editado no Canva (`AcolheAPS_pitch.pptx (1).pptx`) e a revisão completa da equipe.

### Afiliações, produtividade médica e proposta de valor (05/12)

Pedido do Pedro, repassado pela sessão principal:
- **Slide 1:** "João Pedro de G. Pitaluga · Medicina · UNIFIMES, Campus Trindade". Os outros três aparecem como "Ciência da Computação · CEIA-UFG". O mesmo vale no PPTX.
- **Slide 2:** entrou o ensaio de Lukac et al., NEJM AI, 2025 (PMID 41497288), com selo "literatura" nos três estudos.
  - Conferido no resumo oficial (NCBI E-utilities):
    - ensaio pragmático de 3 grupos, 238 médicos ambulatoriais de 14 especialidades;
    - Nabla: −9,5% no tempo de redação de registros (IC95% −17,2% a −1,8%; p = 0,02);
    - DAX: −1,7% (IC95% −9,4% a +5,9%; p = 0,66).
  - A faixa diz "Nossa métrica prioritária no piloto: tempo de trabalho do profissional por atendimento".
  - Nada diz que o AcolheAPS já reduz tempo.
- **Proposta de valor por ator** (paciente, médico, enfermagem e gestor): não cabia nos slides principais sem desfazer a simplificação. Virou o apoio O, com o texto do resumo executivo (PR #49) e o aviso de que são benefícios esperados.

### Ajuste depois da comparação com o rascunho (05/12)

Saíram os extras que eu tinha posto sem que o rascunho ou a revisão pedissem:
- o apoio O ("Benefícios para o médico");
- a caixa "esperado" do slide 8;
- o logo pequeno no canto dos slides.

O slide 6 voltou ao formato do rascunho (relato da Maria, exemplo em cada etapa, alarme e consulta), com uma única frase a mais sobre o pós-consulta, como a revisão pediu. Ficaram, porque a revisão pediu: gestão da UBS (slide 5), implantação e "Quem opera" (slide 10) e próximos passos (slide 11).

### Fontes novas, conferidas no documento original

| Número | Fonte | Como foi conferido |
|---|---|---|
| **80% a 85%** dos problemas resolvidos por uma APS resolutiva | ANS, Nota Técnica da Consulta Pública 66, item 5.1.1, p. 8 (cita Starfield, Mendes e Almeida et al.) | PDF escaneado; a página 8 foi renderizada e lida. **A fonte é a ANS, não "MS/CONASS"**, como estava no rascunho. |
| **49,2% × 27%** | Sinsky et al., Annals of Internal Medicine, 2016 (57 médicos, EUA) | Conferido antes (PubMed 27595430). O slide diz que é dos EUA. |
| **68,6% rural × 77,5% urbana** | IBGE, PNS 2019, gráfico 22 | Conferido no PDF da PNS. **Pendência antiga resolvida.** |
| **81%** dos idosos só pelo celular | TIC Domicílios 2025, tabela C16A | Conferido antes. |

Os demais números (97,5 / 62,5 / 85% estrito, 0/0, 7/14, 6/11, ~98%, 94,7%, 8/8, 4 de 20, −3,69 mmHg, R$ 0,017 / 0,013 / 31,36, US$ 47,39, 120 simultâneos) não mudaram e seguem a tabela "Números conferidos nas fontes", mais abaixo.

### Revisão visual

- Os PNGs (`preview/`, hoje 26) foram renderizados e olhados em folhas de contato, em duas rodadas.
- **Corrigido:**
  - slide 1: legenda das capturas sobre a numeração;
  - slides 4 e 11: espaço solto antes da pontuação;
  - slide 3: os motivos encostavam na faixa;
  - slide 6: sobrava um terço da tela, então os blocos cresceram;
  - slide 8: título em duas linhas e aviso sobre o card "esperado";
  - slide 10: a faixa "Quem opera" encostava no rodapé.
- **Checagem automática** (`ferramentas/checar_layout.mjs`): nenhum elemento sai da tela nem encosta na numeração nos 11 slides. O único aviso é um falso positivo: a caixa do rodapé do slide 1 ocupa a largura toda, mas o texto fica afastado.

### Vídeo e animações (teste automatizado, offline)

`ferramentas/testar_video.mjs` abre o deck com toda requisição externa bloqueada.

| Passo | Resultado |
|---|---|
| Chegada ao slide 7 | Vídeo parado em 0 s, duração de 118 s, numeração escondida. |
| 1º clique | O vídeo toca (2,4 s depois de 2,5 s de espera). |
| 2º clique | Vai para o slide 8 ("08 / 11") e o vídeo pausa. |
| Voltar | Retorna ao slide 7, com o vídeo pausado. |
| Rede e erros | Nenhuma requisição externa e nenhum erro de JavaScript. |

Na exportação, nenhum erro no console e nenhuma requisição externa.

**Não testei** num projetor ou passador de verdade.

### PPTX (11 slides)

- Conferido com python-pptx:
  - 11 slides, cada um com as notas do slide certo ("SLIDE NN / 11");
  - nenhuma forma fora da área;
  - o vídeo está embutido no slide 7, com um quadro limpo do próprio vídeo como capa;
  - numeração "NN / 11", como no HTML.
- O arquivo tem cerca de 64 MB por causa do vídeo.
- **Visual: não revisado**, porque esta máquina não tem PowerPoint nem LibreOffice.

---

## Rodadas anteriores (12 slides)

## Renderização e revisão visual

- **Exportação:** todos os 23 slides foram renderizados em 1920×1080 pelo Edge (Playwright), com todas as animações reveladas, e exportados para `preview/`.
- **Revisão:** cada PNG foi olhado e corrigido em três rodadas. O que foi corrigido:
  - **Fonte Inter, todos os slides:** não carregava; a regra `latin-ext` escondia as faces normais. Agora as 7 faces locais carregam (conferido com `document.fonts`).
  - **Slide 1:** o lema ficava atrás dos mockups. Diminuí e reposicionei.
  - **Slide 2:** a linha de baixo invadia a faixa do rodapé.
  - **Slide 4:** a faixa "Gestão da UBS" saía da tela.
  - **Slide 6:**
    - as capturas de tamanhos desiguais viraram um carrossel, com um momento grande por clique;
    - no PDF e no PNG, os seis momentos aparecem em grade.
  - **Slide 7:** a coluna da direita transbordava, e o "+35 p.p." ficava sobre a legenda.
  - **Slide 8:** o título ocupava duas linhas e as capturas ficavam ilegíveis. As capturas foram recortadas de novo.
  - **Slides de apoio:** o link "← Índice" caía no lugar errado, porque o CSS do Reveal força `position: relative` nos links.
- **PDF:** o modo de impressão do Reveal (`?print-pdf`) mostrava só o topo das páginas. O PDF agora é montado com as mesmas capturas dos PNGs: 23 páginas, idênticas à tela.

## Revisão do Pedro (05/12, madrugada)

- **Slide 1:** nomes completos e cursos, sem as funções.
- **Novo slide 2 (filas e sobrecarga):**
  - **59,3% e 11,4%:** UPA do Centro-Norte de Goiás. Conferido em `PESQUISA_PITCH.md`.
  - **53,91%:** cobertura da APS em Goiânia. Conferido em `PESQUISA_PITCH.md`.
  - **49,2% e 27,0%:** Sinsky et al., Annals of Internal Medicine, 2016 (PubMed 27595430). Conferido por busca na web nesta sessão; o dado não estava no repositório.
- **Slide 3:** ficam só 24% e 34,5 mi. Os outros dados de hipertensão continuam no apoio.
- **Slide 4:** saíram o "38% nunca acessaram a internet" (também retirado do apoio J), o fluxo comunidade → profissional e o cenário futuro. A fonte do 81% passou a citar só a tabela C16A.
- **Novo slide 9 (para o médico):** o único número é o "4 de 20", da coorte sintética de `test_longitudinal.py`. O tempo poupado aparece como indicador do piloto, sem número.
- **PNGs:** os 25 foram regerados e revisados.
- **PPTX:** tem 12 slides. As notas batem com cada slide e nenhuma forma sai da área. Continua sem revisão visual.

## Marca oficial (05/12, 01h)

- **Kit:** copiado para `midia/marca/`. O MD5 de cada arquivo é igual nos Downloads e no PR #42.
- **Slides 1 e 10:** usam `logo-horizontal-dark.svg` na proporção original, sem recolorir.
- **PPTX:** usa o PNG da mesma versão. Conferi com python-pptx: proporção 3,758, igual a 1928×513, e logo dentro da área do slide.
- **Capturas:** as 16 foram refeitas a partir do código do branch `feat/identidade-visual` (78cb92f), em servidor local nas portas 8855 e 8856. Comparei lado a lado com as antigas: os recortes batem e muda só o cabeçalho, com logo e azul-marinho. A fila também ganhou o filtro "Atendido".

## Animações (teste automatizado, sem rede)

O deck foi aberto em contexto **offline**, com toda requisição que não fosse `file:` bloqueada. Nenhuma requisição externa e nenhum erro de JavaScript. O único 404 é o MP4 da demo, que ainda não existe.

| O que foi testado | Resultado |
|---|---|
| **Barras do slide 7** | 0 px antes dos cliques; 381/381 px depois do 1º clique; 595 px no AcolheAPS depois do 2º. A proporção 62,5 : 97,5 confere. |
| **Contador do slide 2** | Mostrava "13%" a meio caminho e "24%" no fim. |
| **Vídeo do slide 6** | Testado com um vídeo provisório, removido depois do teste. O vídeo é detectado e o plano B some. O 1º clique dá play (tocando em 1,2 s) e o 2º vai para o slide 7. Corrigi um defeito: os fragmentos ocultos do plano B prendiam o segundo clique. |
| **Apoio** | O índice leva a "H" e o link "← Índice" volta ao índice. |
| **Janela do apresentador (S)** | Abre offline, com notas, cronômetro e próximo slide. |
| **Servidor local** (`node servir.mjs`) | Responde 200 em 127.0.0.1:8858. |

**Não testei** num projetor ou passador de verdade. As teclas mapeadas são →, espaço, Page Down, N e Enter.

## PPTX

- **Estrutura:** gerado com PptxGenJS, com 10 slides. Conferi com python-pptx:
  - todos têm notas;
  - o slide 7 tem gráfico de barras nativo;
  - nenhuma forma sai da área do slide.
- **Visual:** **não revisado**. Esta máquina não tem PowerPoint nem LibreOffice para renderizar. Use como cópia editável e abra antes de depender dele.
- **Fonte:** Segoe UI, para não depender de fonte instalada.

## Números conferidos nas fontes

| Número | Onde foi conferido | Situação |
|---|---|---|
| 24,0% Goiânia | `PESQUISA_PITCH.md` (Vigitel 2023, tabela 45) | conferido |
| 34,5 mi sem controle; 38% controlados | `PESQUISA_PITCH.md` (OMS, perfil Brasil 2025, p. 24) | conferido |
| 33,33% consulta e aferição | `PESQUISA_PITCH.md` (Melo e Barros, 2026) | conferido |
| 44,4% adesão | `PESQUISA_PITCH.md` (Coelho et al., 104 estudos) | conferido |
| 38% e 81% (60+) | `PESQUISA_PITCH.md` (TIC Domicílios 2025, C2 e C16A) | conferido |
| **68,6% rural × 77,5% urbana** | IBGE, PNS 2019, gráfico 22 (conferido na versão de 11 slides) | conferido |
| 97,5 / 62,5 / 62,5%; 0/0, 6/11, 7/14 | `RESULTADOS_NOITE.md` e `casos_holdout2_gemini.triagem_maritaca.json` (n = 40, agrupada 97,5, subtriagem 0, imediatos perdidos 0) | conferido |
| Destino estrito 85% | JSON bruto | conferido (no apoio B e nas notas) |
| ~98% recall de nomes | `RESULTADOS_NOITE.md`, tabela NER (98,5%) | conferido |
| 94,7% orientações | `RESULTADOS_NOITE.md` 4.3 (8 consultas, gemini-3.1-flash-lite) | conferido (o slide diz "Gemini") |
| 8/8 × 3/8 | `RESULTADOS_NOITE.md`, conversa guiada com a Maritaca | conferido |
| 4 exceções em 20 pacientes | `base/tests/test_longitudinal.py` (coorte: 16 estáveis + 4 exceções, 100% detectadas) e `base/app/longitudinal.py` (`avaliar_excecoes`) | conferido no código; o teste não foi rodado nesta sessão |
| −3,69 mmHg | `PESQUISA_PITCH.md` (Grover et al., 2025) | conferido; aparece como evidência externa |
| R$ 0,017 e R$ 0,013 | `IMPLANTACAO_PILOTO_CUSTOS.md` e `medicoes/custo_2026-12-04.json` | medido |
| R$ 31,36 | `IMPLANTACAO_PILOTO_CUSTOS.md` (1.600 × 0,017 + 320 × 0,013) | projeção |
| US$ 47,39/mês | `DEPLOY_ONLINE.md` e `IMPLANTACAO_PILOTO_CUSTOS.md` | cotação |
| 120 simultâneos sem erro | `ESCALABILIDADE.md`, "Pacientes simultâneos com IA lenta" | medido em réplica local |
| Docker, FHIR, multi-UBS | `base/Dockerfile`, `base/app/fhir.py`, `IMPLANTACAO_PILOTO_CUSTOS.md` §5 | conferido |
| Fases e indicadores do piloto | `IMPLANTACAO_PILOTO_CUSTOS.md` §3 e §4 | conferido |

## Regras do pedido

- O nome é sempre AcolheAPS.
- Hipertensão aparece como primeira linha de cuidado, com o rodapé exigido no slide 2.
- 4.969 internações e R$ 18,2 mi não aparecem nos slides.
- O que foi medido e o que é projeção estão separados com selos "medido", "projeção", "futuro" e "evidência externa".
- Rodapé obrigatório no slide 7.
- Não há afirmação de funcionamento offline, de validação rural, de conformidade total com a LGPD nem de que a IA elimina alucinações.
- Satélite e energia solar aparecem só como cenário futuro.
- Capturas:
  - todas reais, de servidor local (portas 8855 e 8856), com dados sintéticos;
  - nenhuma interface gerada por IA de imagem;
  - nenhuma foto de pessoa.
- Nada em `base/` foi alterado, e nada foi publicado.

## Gráfico (skill dataviz)

- **Forma:** barras horizontais de 0 a 100%, com rótulo direto nas três barras e eixo único.
- **Cores:** não é paleta categórica, é destaque contra contexto. AcolheAPS em turquesa #5EEAD4; as linhas de base em cinza-azulado #64748B, de propósito.
- **Validador da skill:** o par passa em separação para daltonismo (ΔE 30,2) e em contraste com o fundo. Falha em "faixa de luminosidade" e "croma mínimo", que são critérios de paleta categórica e não se aplicam a destaque com cinza. A identidade nunca depende só da cor: cada barra tem nome e valor escritos.
