# Pesquisa de Viabilidade de Implantação e Escalabilidade — AcolheAPS (04/12/2026)

- **Branch:** `pesquisa/viabilidade-escala-bruno` (criada a partir de `origin/dev` `8485efc`)
- **Roteiro:** `trabalho/tarefas_extras/TAREFA_BRUNO_VIABILIDADE_ESCALA.md` (Issue #24 · 10 temas)
- **Material canônico:** `trabalho/tarefas_extras/MATERIAL_CANONICO.md`
- **Critérios da banca:** Viabilidade de implantação (**15 pts**, 3º critério de desempate) + Escalabilidade e sustentabilidade (**10 pts**) = **25/100 pontos**.
- **Legenda:** `oficial` = estatística/norma de órgão oficial ou artigo científico · `medido` = ensaio reproduzível neste repositório com dados sintéticos · `estimado` / `hipótese` = projeção declarada como tal.
- **Data de acesso às fontes externas:** 04/12/2026.

---

## Volta 1 — Realidade das UBS e do paciente médio com hipertensão (Temas 1 e 2)

### Tema 1: Conectividade e equipamento das UBS no Brasil

#### Achados (fontes oficiais, acesso 04/12/2026)
1. **Total de UBS ativas e informatização (Censo Nacional das UBS 2024 — SAPS/MS, Fiocruz e Rede APS/Abrasco — `oficial`):**
   - **44.938 UBS** ativas mapeadas com adesão nacional em 2024; **94,6%** declararam algum acesso à internet e **87,3%** usam prontuário eletrônico (85,3% dos enfermeiros e 85,2% dos médicos).
   - **Gargalo real de qualidade da rede:** apenas **65,2%** das UBS têm internet considerada **adequada** para saúde digital (71,5% no Sul, 67,0% no Sudeste, 65,0% no Nordeste e apenas **49,6%** no Norte). **77,8%** têm rede em todos os consultórios e só **52,2%** dispõem de infraestrutura adequada para webconferências.
   - **Interoperabilidade ainda baixa fora da APS:** 69,8% compartilham dados eletronicamente dentro da própria APS, mas apenas 33,2% com a média complexidade e 7,2% com hospitais.
   - Fontes: [Rede APS / Abrasco — Censo Nacional das UBS 2024](https://redeaps.org.br/) · [Fiocruz — Censo Nacional das UBS](https://portal.fiocruz.br/) (acesso 04/12/2026).
2. **Equipamentos e capacitação (TIC Saúde 2024 — Cetic.br / NIC.br / CGI.br — `oficial`):**
   - **99%** das UBS reportam acesso à internet (97% por cabo/fibra nos estabelecimentos em geral) e **97%** registram dados dos pacientes em sistema eletrônico.
   - Uso de **tablets nas UBS** subiu de 44% (2023) para **53%** (2024), reforçando a viabilidade do modo assistido por ACS.
   - **Alerta de adoção:** apenas **23% dos médicos** e **23% dos enfermeiros** receberam algum treinamento em informática em saúde nos últimos 12 meses.
   - Fontes: [Cetic.br — TIC Saúde 2024](https://cetic.br/pt/pesquisa/saude/) · [CGI.br / NIC.br](https://www.cgi.br/) (acesso 04/12/2026).
3. **Revogação do Informatiza APS (`oficial` — correção importante no dossiê!):**
   - O programa **Informatiza APS** (Portaria GM/MS nº 2.983/2019) foi **formalmente revogado** pela **Portaria GM/MS nº 3.493, de 10 de abril de 2024**, que instituiu a nova metodologia de cofinanciamento da APS (enquanto investimentos de conectividade e saúde digital migraram para o **Programa SUS Digital** e parcerias MS/MCom com recursos do Fust).
   - Fontes: [Ministério da Saúde — Portaria GM/MS nº 3.493/2024](https://www.gov.br/saude/pt-br) (acesso 04/12/2026).

#### O que significa para nós (comparação com o código atual do AcolheAPS)
- **Forças já entregues no build:**
  - **Zero instalação na UBS:** a equipe usa o navegador do computador onde já abre o e-SUS PEC (`base/web/acolhe/` — HTML/CSS/JS puro, sem build pesado).
  - **Alarme 192 síncrono sem rede:** se o paciente marcar "Sim" em sinal de alarme, a tela de emergência (`tel:192`) abre localmente no navegador sem depender de rede nem de TTS (`base/web/acolhe/paciente.js`, testado em `fluxos.cjs`).
  - **Reenvio seguro sob rede oscilante:** o acolhimento gera `chave_idempotencia` em memória (`paciente.js:29`, `main.py:460-470`) para evitar casos duplicados se a conexão oscilar durante o POST.
  - **Falha fechada se a internet externa/LLM cair:** qualquer falha de LLM ou teto atingido salva o relato mascarado e sobe o caso para revisão manual (`main.py:363-377`). Áudios das perguntas fixas (`audio/manifest.json`) não dependem de serviço externo.
  - **Vídeo adaptado a banda restrita:** WebRTC limitado a `640×480` e cai automaticamente para **só áudio** quando não há câmera (`base/web/acolhe/videochamada.js:164, 183, 759`).
- **Buracos e riscos reais identificados:**
  1. **Sem modo offline verdadeiro:** `base/web/acolhe/sw.js` trata apenas notificações Push (sem cache de páginas nem fila offline/Background Sync). Se a UBS perder totalmente a conexão com a VM municipal, a tela web não carrega e o ACS em área rural sem sinal não registra o acolhimento até recuperar rede.
  2. **Quase metade das UBS (47,8%) sem estrutura adequada para webconferência:** ainda falta um botão explícito **"Entrar só com áudio (gasta menos internet)"** antes de iniciar a chamada (`videochamada.js` hoje só entra em só áudio quando não há câmera).
  3. **Dossiê desatualizado sobre Informatiza APS:** `VIABILIDADE_ESCALA_DOSSIE.md` §2 ainda citava *Informatiza APS* como fonte de financiamento ativa — precisa ser corrigido para **novo cofinanciamento APS (Portaria 3.493/2024) + SUS Digital / Fust**.
  4. **Baixa capacitação da equipe (só 23% treinados):** valida a necessidade do guia rápido de 2 minutos (`base/web/acolhe/guia.html`), da interface limpa sem jargão e do treinamento curto de 2 h previsto no piloto.

#### Ação proposta / executada
- **Atualizar `VIABILIDADE_ESCALA_DOSSIE.md`** (na Volta 5 consolidada): remover a citação desatualizada ao Informatiza APS como vigente, incluir os dados do Censo Nacional das UBS 2024 (65,2% internet adequada; 52,2% webconferência) e TIC Saúde 2024 (99% internet, 53% tablets, 23% treinamento), e registrar honestamente no plano de piloto que o modo offline do ACS e o botão explícito "só áudio" são prioridades de campo.

---

### Tema 2: O paciente médio com hipertensão no Brasil e inclusão digital

#### Achados (fontes oficiais, acesso 04/12/2026)
1. **Perfil epidemiológico e socioeconômico da HAS (PNS 2019 — IBGE/MS / SciELO — `oficial`):**
   - Prevalência geral em adultos (18+): **23,9%** (~38,1 milhões de brasileiros; 26,4% mulheres, 21,1% homens).
   - **Forte gradiente etário:** 2,8% (18–29 anos), 20,3% (30–59 anos), **46,9%** (60–64 anos), **56,6%** (65–74 anos) e **62,1%** (75+ anos); ~55% dos idosos têm HAS. Em Goiânia (Vigitel 2023, `trabalho/numeros/numeros_goiania.md`): **24,0%** dos adultos e **68,6%** em 65+ anos; **25,9%** não usam remédio.
   - **Forte gradiente de escolaridade:** **36,6%** entre pessoas **sem instrução ou com fundamental incompleto** (43,3% mulheres, 29,2% homens) vs. 20,4% (fundamental completo/médio incompleto), 15,4% (médio completo/superior incompleto) e 18,2% (superior completo).
   - **Dependência do SUS/UBS:** **66,1%** dos hipertensos são atendidos no SUS e **45,8%** relatam acompanhamento diretamente na **UBS** (com concentração ainda maior nas faixas de menor escolaridade e renda).
   - Fontes: [IBGE — PNS 2019](https://www.ibge.gov.br/estatisticas/sociais/saude/9160-pesquisa-nacional-de-saude.html) · [SciELO / Fiocruz — Hipertensão e desigualdades na PNS 2019](https://www.scielo.br/) (acesso 04/12/2026).
2. **Acesso a internet, smartphone e WhatsApp entre idosos 60+ (PNAD Contínua TIC 2023–2024 IBGE e TIC Domicílios 2024 Cetic.br — `oficial`):**
   - **PNAD Contínua TIC 2024 (IBGE):** uso de internet em pessoas de **60+ anos** saltou para **69,8%** (~24,5 milhões de idosos, ante 66,0% em 2023 e 24,7% em 2016); entre os conectados, **87,9% acessam todos os dias**. A posse pessoal de celular em 60+ chegou a **78,1%**. No conjunto de usuários brasileiros, **>98%** acessam pelo celular, **94,4%** fazem chamadas de voz/vídeo e **91,1%–92,0%** enviam mensagens de texto, voz ou imagem por apps como **WhatsApp**.
   - **TIC Domicílios 2024 (Cetic.br):** confirma **78%** de uso de celular entre 60+ anos, mas evidencia a exclusão residual: dos **29 milhões de desconectados** no Brasil, **48,2% têm 60 anos ou mais**, concentrados em baixa escolaridade (analfabetos / fundamental incompleto) e classes D/E. Além disso, muitos idosos que dizem "não usar a internet" usam **WhatsApp** funcionalmente (indicador ampliado Cetic.br), mas enfrentam barreiras de letramento digital em fluxos com login, senha, formulários longos ou instalação de apps.
   - Fontes: [IBGE — PNAD Contínua TIC 2023/2024](https://www.ibge.gov.br/estatisticas/sociais/trabalho/17270-pnad-continua.html) · [Cetic.br — TIC Domicílios 2024](https://cetic.br/pt/pesquisa/domicilios/) (acesso 04/12/2026).

#### Quem fica de fora — e como o AcolheAPS responde hoje
- **Quem fica de fora do autoatendimento digital:** cerca de **30% dos idosos (60+)** ainda estão desconectados (sobretudo baixa renda D/E e baixa escolaridade, justamente onde a prevalência de HAS chega a **36,6%**), além de idosos conectados que só dominam áudios/mensagens simples no WhatsApp e não conseguem instalar apps ou criar senhas.
- **Como o AcolheAPS reduz a exclusão no build atual:**
  1. **Zero app, zero conta, zero senha:** link pessoal direto no navegador (`cuidado.html#<token>`), entregável pelo balcão, cartaz QR ou WhatsApp/e-mail da UBS (`paciente.js`, `main.py`).
  2. **Modo assistido de 1ª classe (`quem_preenche`: `paciente`, `familiar`, `acs`):** um filho/cuidador ou o **ACS na visita domiciliar** (inclusive aproveitando os 53% de UBS com tablets) preenche em nome da pessoa, preservando a autoria na fila e na revisão (`paciente.html`, `identificacao.py`, `main.py`).
  3. **Via humana garantida sem barreira:** botão **"Prefiro que a equipe me ligue"** (`pedido_humano=True`, `main.py:354-360, 404-408`) permite pular o relato/IA e cria tarefa explícita para a Enfermagem ligar e fazer o acolhimento.
  4. **Baixa escolaridade e baixa visão:** tipografia *Atkinson Hyperlegible Next*, 1 pergunta por tela com ilustrações SVG, botões grandes (`>= 48px`), leitura em voz alta (**"Ouvir"** com áudio neural pré-gerado + fallback TTS), ditado por voz no relato e botão **"Não entendi"** (explicação em linguagem simples) (`paciente.html`, `paciente.js`, `styles.css`).
  5. **Barreira de deslocamento e silêncio:** paciente pode registrar barreira de acesso (transporte, mobilidade, trabalho, cuidador) gerando tarefa ao ACS (`main.py:731-759`); check-in sem resposta vira pendência automática de **busca ativa pelo ACS** (`main.py:558-566`).
- **Buracos e riscos reais:**
  - Ainda **não existe teste com pacientes idosos reais de baixa escolaridade** (somente dados sintéticos e revisão heurística Nielsen/WCAG — edital item 14).
  - A entrega do link por **WhatsApp oficial da UBS** ainda não está automatizada no MVP (hoje o link é copiado ou enviado por e-mail SMTP em `email_retorno.py`; no piloto, a integração com WhatsApp Business institucional ou entrega impressa/QR no balcão será essencial, dado que ~92% usam mensageria e muitos idosos não usam e-mail).
  - **Medo de golpe em links:** precisa manter o aviso antigolpe visível e nome da UBS no topo (`paciente.html`, `cuidado.html`), e o link sempre entregue por canal confiável da própria unidade.

#### Ação proposta / executada
- Consolidar no dossiê os números oficiais atualizados de **PNAD Contínua TIC 2024** (69,8% idosos conectados; 78,1% com celular; ~92% mensageria), **TIC Domicílios 2024** (48,2% dos 29 mi desconectados têm 60+ anos) e **PNS 2019** (36,6% HAS em baixa escolaridade; 66,1% atendidos no SUS), deixando explícita a lacuna de integração com WhatsApp oficial para o piloto.

---

*(Voltas 2 a 5 em andamento — serão acrescentadas nos próximos commits, culminando em "Slide 7 em 30 segundos" e "6 perguntas da banca".)*
