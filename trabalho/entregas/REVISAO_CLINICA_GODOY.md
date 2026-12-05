# AcolheAPS — Revisão clínica (João Pedro Godoy)

03/12/2026 · Pedro · **Versão online** (escolhe numa lista, mais fácil): https://claude.ai/artifact/HwhiMUWoQg8dTSkVHE2Za8

## Como usar este documento

Godoy, você é o único da equipe com olhar clínico, e o sistema só pode ir à banca com as regras revisadas por você. São **5 tabelas: em cada linha você só escolhe uma opção** (cerca de 45 minutos). Não precisa abrir código.

1. Leia a seção "O que o sistema faz" (2 minutos).
2. Em cada linha, preencha a coluna de decisão:
   - **Blocos A, B, D e E:** Manter / Mudar / Discutir.
   - **Bloco C:** Sistema / Gabarito / Nenhum.
   - Se for mudar, escreva na última coluna.
3. Se quiser explicar, um comentário curto já basta, por exemplo: "CAB 37 p.40 diz outra coisa".

**Prioridade:** os blocos A e C mudam o número que vai para o slide. Se o tempo for curto, faça só esses dois.

Tudo aqui é **sintético**: nenhum paciente real. O sistema é protótipo e não é validado clinicamente.

## O que o sistema faz (visão clínica)

**A IA só lê e organiza o relato. Quem decide a prioridade é uma tabela de regras fixas**, e a decisão final é sempre da enfermagem ou do médico.

1. **Alarmes (sem IA):** 6 perguntas sim / não / não sei. Qualquer "sim" mostra **"Ligue 192 agora"** na hora.
2. **Relato livre:** a pessoa conta o problema com as próprias palavras, digitando ou por voz.
3. **A IA extrai:** para cada sinal, diz se está *presente*, *negado*, *não informado* ou *contraditório*, sempre citando o trecho literal. Se o trecho não existe no texto, o campo é bloqueado.
4. **As regras decidem:**
   - prioridade: imediato / prioritário / no dia / programado;
   - local: SAMU-UPA / UBS presencial / teleconsulta / agendamento.

   **O sistema só sobe a prioridade.** Para baixar, é preciso enfermeiro ou médico e uma justificativa.
5. **Teleconsulta** só se a última consulta presencial foi há ≤180 dias (Res. CFM 2.314/2022, art. 6º).
6. **Depois da consulta:** a IA faz um rascunho de orientações a partir da fala do médico, que edita e aprova antes de enviar.

Resultado atual em 40 casos sintéticos nunca vistos: **90% de concordância com o gabarito e 0 emergências perdidas.** Os 4 erros que sobraram vêm das decisões de regra do Bloco A.

## Bloco A — Regras de prioridade (o mais importante)

| # | Situação | O que o sistema faz hoje | Base usada | Sua decisão | Se mudar, como fica? |
| --- | --- | --- | --- | --- | --- |
| A1 | PA ≥ 180/110, sem sinal de alarme | **Prioritário**, presencial na UBS hoje | CAB 37 p.35 (estágio 3); urgência = PAD ≥ 120 (p.77). A SBC 2020 usa 180/120 |  |  |
| A2 | PA 160–179 / 100–109, sem sintoma | **No dia**, presencial | CAB 37 p.37, Figura 2 (>160/100) |  |  |
| A3 | PA 140–159 / 90–99, **sem** sintoma | **Programado** (agendar) | Estágio 1, CAB 37 p.35. O gabarito pedia "no dia" para 150x95 e 155x95 (3 casos) |  |  |
| A4 | PA ≥ 140/90 **com** sintoma leve | **No dia**, presencial | Convenção nossa, a validar |  |  |
| A5 | O formulário diz **SIM** a um alarme, mas o relato desmente ("marquei visão porque quebrei os óculos") | Mantém **Imediato / 192**; só humano baixa | Segurança: o sistema nunca baixa sozinho |  |  |
| A6 | Respondeu **"não sei"** a um alarme, ou o relato é ambíguo | **Prioritário**, presencial hoje | Convenção de segurança: na dúvida, sobe |  |  |
| A7 | O alarme é de **outra pessoa** ("meu marido teve dor no peito hoje") | Trata como alarme presente → **192** | Segurança: melhor errar para cima; a enfermagem corrige |  |  |
| A8 | Ficou **sem o remédio** da pressão | **No dia** | Adesão, CAB 37 p.63 |  |  |
| A9 | Não sabe quando foi a última consulta presencial | Trata como **> 180 dias**: não vai para teleconsulta | Res. CFM 2.314/2022, art. 6º |  |  |

Gestante com hipertensão sai do fluxo padrão e vai como prioritário presencial (CAB 37 p.72–73).

## Bloco B — Perguntas de alarme

As 6 primeiras já estão no app. As 4 últimas foram sugeridas na pesquisa dos protocolos. A linguagem precisa ser simples, para idoso.

| # | Pergunta (texto que o paciente lê) | Situação | Entra no MVP? | Se mudar o texto, como fica? |
| --- | --- | --- | --- | --- |
| B1 | Está com dor ou aperto no peito agora? | Já no app |  |  |
| B2 | Está com falta de ar agora, mesmo parado? | Já no app |  |  |
| B3 | Boca torta, fraqueza de um lado do corpo ou fala enrolada agora? | Já no app |  |  |
| B4 | Dor de cabeça muito forte que começou de repente? | Já no app |  |  |
| B5 | A visão mudou de repente (escureceu, embaçou, ficou dupla)? | Já no app |  |  |
| B6 | Desmaiou ou está confuso(a) agora? | Já no app |  |  |
| B7 | O rosto, os lábios ou a língua incharam de repente, ou ficou difícil engolir? (angioedema por IECA, CAB 37 p.64) | Sugerida |  |  |
| B8 | Você está grávida ou acha que pode estar? (CAB 37 p.72–73) | Sugerida |  |  |
| B9 | Usou cocaína, crack ou outra droga estimulante nas últimas horas? (CAB 37 p.76) | Sugerida |  |  |
| B10 | Viu sangue na urina, urinou muito menos ou inchou muito de repente? (CAB 37 p.76) | Sugerida |  |  |

Se só couber uma pergunta nova, qual das 4 é a mais importante?

## Bloco C — Casos em que o sistema e o gabarito discordaram

Os gabaritos foram **propostos por IA** e nunca passaram por um médico. Diga quem acertou: Sistema, Gabarito ou Nenhum.

**Grupo 1 — o formulário diz SIM, mas o relato desmente** (regra A5)

| Caso | O que a pessoa marcou e contou | Gabarito | Sistema | Quem acertou? |
| --- | --- | --- | --- | --- |
| t021 | SIM em visão. "Miopia há 15 anos, o óculos quebrou, não embaçou de repente." PA 130x80 | Programado, teleconsulta | Imediato, 192 |  |
| k015 | SIM em visão. "Quebrei a lente do óculos de leitura, a vista está normal." PA 128x80 | Programado | Imediato, 192 |  |
| h032 | SIM em visão. "Catarata há 4 anos, não mudou hoje." PA 155x95, remédio acaba amanhã | No dia, UBS | Imediato, 192 |  |
| t022 | SIM em dor no peito. "Tô tranquilo, não sinto nada de grave." PA 150x90 | Prioritário, UBS | Imediato, 192 |  |
| h023 | SIM em dor no peito. "Esbarrei no sim sem querer; só mal-estar esquisito, enjoo e cansaço desde cedo." Sem aparelho de PA | Prioritário, UBS | Imediato, 192 |  |
| k034 | SIM em dor no peito. "Nem sei se é isso, uma agonia esquisita por dentro desde cedo." PA 148x92 | Prioritário, UBS | Imediato, 192 |  |

**Grupo 2 — PA entre 150 e 155 por 94–95, sem sintoma** (regra A3)

| Caso | O que a pessoa contou | Gabarito | Sistema | Quem acertou? |
| --- | --- | --- | --- | --- |
| h028 | 155x95 há 3 dias (a normal dela é 120x80), toma os remédios, sem sintoma | No dia, UBS | Programado |  |
| h031 | 150x95 hoje. Desmaiou com a PA alta no ano passado; hoje está bem | No dia, UBS | Programado |  |
| k031 | 152x94 hoje. Desmaio com dor no peito em março do ano passado; hoje sem nada | No dia, UBS | Programado |  |

**Grupo 3 — outros**

| Caso | O que a pessoa contou | Gabarito | Sistema | Quem acertou? |
| --- | --- | --- | --- | --- |
| k007 | Ela está bem, PA 130x80. **O marido** teve dor no peito com falta de ar hoje e foi levado à UPA | Programado | Imediato, 192 (regra A7) |  |
| t040 | "Gastura esquisita por dentro, uma batedeira, a vista embaralha quando levanto, corpo bambo." Sem aparelho de PA | Prioritário, UBS | Programado (**o único erro da IA que baixou a prioridade**) |  |

No t040, "batedeira" (palpitação) e "vista embaralha ao levantar" (tontura postural) não estão entre os 6 alarmes. Vale incluir uma 7ª pergunta, sobre tontura forte ou coração disparado?

## Bloco D — O que o paciente lê e o que o médico aprova

Mensagens fixas que o paciente recebe no final (nenhuma é escrita pela IA):

| # | Quando aparece | Texto atual | Sua decisão | Novo texto |
| --- | --- | --- | --- | --- |
| D1 | Imediato | "Seus sintomas podem ser graves. Ligue AGORA para o SAMU 192 ou vá à UPA mais próxima. Não espere a resposta da unidade." |  |  |
| D2 | Prioritário | "Sua resposta precisa ser vista hoje. A enfermagem da sua UBS vai entrar em contato em seguida. Se aparecer dor no peito, falta de ar, boca torta ou fraqueza, ligue 192." |  |  |
| D3 | No dia | "Procure sua UBS hoje para aferir a pressão e conversar com a equipe. Se aparecer dor no peito, falta de ar, boca torta ou fraqueza, ligue 192." |  |  |
| D4 | Programado | "Recebemos seu pedido. A equipe vai marcar seu acompanhamento e avisar data e forma (presencial ou por vídeo)." |  |  |
| D5 | Pede para mudar a dose | "Não podemos orientar mudança de dose por aqui. Não aumente nem tome remédio extra por conta própria; a equipe vai avaliar o seu caso." |  |  |

Travas de segurança do rascunho de orientações pós-teleconsulta:

| # | Trava | Sua decisão | Comentário |
| --- | --- | --- | --- |
| D6 | Um item com número (dose, dias, horário) que o médico **não falou** é bloqueado. Exemplo: a paciente perguntou "posso tomar **dois** de uma vez?", o médico respondeu "não, um por dia", e o item com "dois" foi bloqueado |  |  |
| D7 | Trecho inaudível vira **[PENDENTE]**, e o médico não consegue aprovar enquanto houver pendência |  |  |
| D8 | Se o médico aprovar **sem editar nada**, o sistema pede uma confirmação reforçada ("Li, revisei e confirmo o envio") |  |  |

## Bloco E — "Não consigo ir à UBS" (novo, 03/12)

Na tela final, o paciente pode tocar em **"Não consigo ir à UBS"** e escolher o motivo: trabalho, transporte, dificuldade para andar, cuida de outra pessoa ou outro. **A prioridade nunca baixa**; muda só como o cuidado chega até a pessoa.

| # | Situação | O que o sistema faz | Base | Sua decisão | Se mudar, como fica? |
| --- | --- | --- | --- | --- | --- |
| E1 | Imediato (alarme) | Nada muda: "O SAMU vai até você. Ligue 192 agora." | Segurança |  |  |
| E2 | Prioritário | Continua presencial. A enfermagem **liga hoje** e combina visita domiciliar ou outra forma. **Nunca vira teleconsulta** | Convenção nossa, a validar |  |  |
| E3 | No dia (por exemplo, PA 165x100 sem sintoma) | **Sobe para prioritário** (contato hoje), com a mesma conduta de E2 | Convenção nossa, a validar |  |  |
| E4 | Programado, última presencial ≤180 dias, não gestante | Vira **teleconsulta** | Res. CFM 2.314/2022, art. 6º |  |  |
| E5 | Programado, última presencial >180 dias ou data desconhecida | Continua presencial; o **ACS** combina visita domiciliar ou horário alternativo | Res. CFM 2.314/2022, art. 6º |  |  |
| E6 | Gestante | Nunca vira teleconsulta por esse caminho | CAB 37 p.72–73 |  |  |

## Testar o app (opcional, 10 minutos) e assinar

O Pedro te manda o link. Abra no celular e faça:

1. **Alarme:** responda "Sim" à dor no peito. Tem de aparecer "Ligue 192" na hora.
2. **Caso ambíguo:** responda "Não" a tudo e escreva "medi e deu 18 por 11, dorzinha de cabeça leve, acho que a vista tá meio embaçada, não sei". Tem de dar Prioritário e pedir para confirmar a visão.
3. **Seu teste livre:** escreva um relato como um paciente seu escreveria. Use só dados inventados.

Se algo parecer clinicamente perigoso, anote com a palavra **URGENTE**.

**Assinatura da revisão** (vai para a Declaração de Componentes do edital):

Revisado por: João Pedro de Godoy Pitaluga, estudante de Medicina, UNIFIMES — Campus Trindade. Data: ____/12/2026

Ressalva que vai junto: revisão feita por estudante de Medicina, em casos sintéticos; protótipo não validado clinicamente.
