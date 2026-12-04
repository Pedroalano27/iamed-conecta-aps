# Iniciativas comparáveis e contexto

Conferência em 04/12/2026. Comparação documental de escopo.

| Iniciativa | Escopo documentado |
|---|---|
| **Alô Saúde Floripa**, Florianópolis (SC) | Canal municipal de orientação e triagem a distância. A enfermagem analisa sintomas e orienta o usuário sobre a necessidade de atendimento e o serviço apropriado. [Prefeitura de Florianópolis, portal do serviço](https://servicos.floripa.sc.gov.br/atendimento/servico-info/515) · [Alô Saúde Floripa](https://www.floripa.sc.gov.br/sites/alosaudefloripa/) |
| **PEC e-SUS APS e Meu SUS Digital**, Ministério da Saúde | O agendamento online integra o prontuário à agenda exibida no aplicativo. A solicitação à equipe de referência depende da configuração local e da vinculação do usuário. [Ministério da Saúde, Nota Técnica Conjunta nº 48/2026](https://www.gov.br/saude/pt-br/centrais-de-conteudo/publicacoes/notas-tecnicas/2026/nota-tecnica-conjunta-no-48-2026-seidigi-saps-ms.pdf#page=2) |
| **Monitorização Residencial da Pressão Arterial**, Vitória da Conquista (BA) | Farmácias da Família e equipes de APS emprestam o aparelho. A pessoa mede a pressão em casa, devolve o equipamento e a equipe recebe os resultados avaliados. [Prefeitura de Vitória da Conquista, experiência municipal de MRPA](https://www.pmvc.ba.gov.br/projeto-implementado-pela-prefeitura-garante-1o-lugar-em-evento-nacional-de-saude-realizado-em-sao-paulo/) |

## O que o AcolheAPS demonstra

- **Acolhimento de adultos hipertensos.** A pessoa começa sozinha ou com ajuda do ACS ou familiar. O formulário de alarme aciona a orientação de emergência antes da IA. A IA estrutura o relato, e a equipe vê na fila a evidência grifada que sustenta os fatos extraídos. Regras fixas determinam a prioridade inicial. Quando enfermagem ou medicina reduz a prioridade, a justificativa é registrada. [Estado do MVP, seções 3 e 5](../ESTADO_MVP_2026-12-03.md#3-telas-basewebacolhe) · [Verificação de evidência](../../base/app/extract.py#L102) · [Regras de triagem](../../base/app/triagem.py#L65)
- **Continuidade no mesmo fluxo.** O médico pode abrir a sala para casos elegíveis, revisar o rascunho e publicar a versão aprovada no link do paciente. O check-in de piora devolve o caso à fila. O registro no PEC é manual, com apoio da cópia de texto. [Estado do MVP, seções 3 a 5](../ESTADO_MVP_2026-12-03.md#3-telas-basewebacolhe) · [Tela médica, publicação e cópia](../../base/web/acolhe/teleconsulta.html#L148)
- **Privacidade no fluxo.** O produto aplica mascaramento antes do processamento externo previsto no fluxo, controla acesso por perfil e token e vincula a aprovação ao hash da versão. São salvaguardas demonstráveis do protótipo. Uma avaliação de conformidade com a LGPD depende da operação do piloto e das responsabilidades do controlador. [Estado do MVP, seções 4 e 6](../ESTADO_MVP_2026-12-03.md#6-ia-e-privacidade) · [Mascaramento na extração](../../base/app/extract.py#L117) · [Aprovação por versão](../../base/app/orientacoes.py#L9)
