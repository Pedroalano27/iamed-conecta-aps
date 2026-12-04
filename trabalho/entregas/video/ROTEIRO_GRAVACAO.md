# Vídeo do AcolheAPS (até 2:00): roteiro de gravação

**Testado em 04/12, 13h35, na instância de replay:**
- os 3 casos entram com a prioridade certa;
- a sala do Antônio abre, e a da Maria é recusada ("Caso com sinal de alarme");
- o rascunho da Lúcia sai com 2 pendências e 1 item bloqueado, e aprovar com pendência dá erro;
- depois da correção, a orientação é publicada, o paciente a vê, e o "Piorei" volta à fila como **prioritário**.

A IA responde em replay: R$ 0 e sem espera.

## Antes de gravar (5 min)
1. **Suba a instância de gravação** (Git Bash, na raiz "IA MED"):
   ```
   bash trabalho/entregas/video/subir_gravacao.sh
   ```
   - Os links de cada caso ficam em `trabalho/entregas/video/LINKS_GRAVACAO.local.txt`.
   - Para recomeçar do zero, feche com Ctrl+C e rode de novo.
   - Se eu (Claude) já tiver subido a instância, ela está na porta 8781.
2. **Duas janelas lado a lado**, em 1920×1080:
   - à esquerda, a **equipe**: Edge normal com o link da equipe, entrando como **Médico**, PIN `2026`, **UBS Demo Centro**;
   - à direita, o **paciente**: janela de celular, com o DevTools em modo dispositivo (iPhone 12 Pro), numa janela anônima.
3. **OBS:** 1080p e 30 fps. Sem áudio do sistema; a narração vai por cima, gravada depois ou ao vivo.
4. O cabeçalho "Protótipo – dados sintéticos – decisão final é do profissional" precisa aparecer em toda cena: ele é o aviso do item 26 do edital. Não corte essa faixa.
5. Feche o que mostra nome real: abas, notificações, barra de favoritos.

## As cenas

| Tempo | Cena | Tela e ação | Narração |
|---|---|---|---|
| 0:00–0:08 | **Abertura** | Cartão fixo (slide 2 do pitch): 24% · 4.969 · R$ 18,2 mi | "Em Goiânia, um em cada quatro adultos tem hipertensão. Em 2025, foram quase cinco mil internações que a atenção primária poderia evitar." |
| 0:08–0:25 | **1. Alarme sem IA** | **Paciente:** abra `paciente.html` → **Sou paciente** → consentimento → responda **Sim** em dor no peito. Aparece **"Ligue 192 agora"** na hora. *Plano B: abra o link de paciente da **Maria**.* | "Sinal de alarme? O 192 aparece na hora, sem IA no caminho." |
| 0:25–0:50 | **2. Caso típico: a IA organiza, a regra decide** | **Equipe:** fila → **Antônio**. Mostre a PA **130x80** com o trecho grifado, a prioridade **Programado** e **Elegível para teleconsulta**. Clique em **Abrir teleconsulta e orientações** → **Abrir sala de vídeo** (sala de espera). | "A IA lê o relato e mostra de onde tirou cada informação. Quem decide a prioridade é a regra do Ministério, e a teleconsulta só é oferecida quando é seguro." |
| 0:50–1:00 | **3. A IA não abre exceção** | **Equipe:** caso da **Maria** → tente abrir a sala: aparece "Caso com sinal de alarme: oriente ligar 192 agora". Se der tempo, mostre **Reclassificar prioridade** pedindo justificativa. | "Com alarme, não tem teleconsulta. E só um profissional baixa uma prioridade, justificando." |
| 1:00–1:35 | **4. Da consulta à orientação** (acelerar 1,5× a 2× na edição) | **Equipe:** caso da **Lúcia** → **Abrir painel de teleconsulta** → "Sem chamada de vídeo? **Usar uma conversa de exemplo**" → marque a concordância → **Gerar rascunho de orientações**. Mostre: **Conferir trecho** levando à fala; o item **bloqueado**; a pendência **[PENDENTE]** (exame inaudível); **Aprovar** recusado. Deixe só **Retorno** e **Sinais de alerta**, marque a declaração → **Aprovar** → **Combinar check-in** (3 dias) → **Publicar no Meu atendimento**. | "Ao encerrar, a consulta vira resumo e rascunho de orientação, cada item ligado à fala do médico. O que ninguém falou fica bloqueado. O que não deu para ouvir trava a aprovação. Nada chega ao paciente sem o médico aprovar." |
| 1:35–1:42 | **5. O paciente recebe** | **Paciente:** link da **Lúcia** → a orientação aparece com Retorno e Sinais de alerta, mais o botão **Ouvir**. | "A orientação aprovada chega no celular, para ler ou ouvir." |
| 1:42–1:52 | **6. Três dias depois** | Legenda "3 dias depois". **Paciente:** toque em **Piorei**. **Equipe:** atualize a **Fila**: a Lúcia volta como **Prioritário**. | "Três dias depois, ela piorou. O caso volta para a fila, na frente." |
| 1:52–2:00 | **Fecho** | Cartão: holdout de 40 casos **97,5%, 0 emergências perdidas** · NER 98% · **R$ 0,017 por acolhimento**. Embaixo: "AcolheAPS · protótipo não validado clinicamente · dados 100% sintéticos". | "AcolheAPS: a IA organiza, o profissional decide." |

## Dicas de edição
- Corte as esperas; o replay já responde rápido.
- A cena 4 é a mais longa: grave inteira e acelere.
- Legendas grandes, com no máximo 6 palavras por cena: "192 sem IA", "Evidência grifada", "Só o humano baixa", "Nada sem aprovação", "Piorei volta à fila".
- Confira o tempo final: **até 2:00**. Se passar, corte a cena 3 primeiro.
- Exporte em MP4 (H.264) e confira o arquivo no celular antes de enviar.

## Se algo der errado
- **Caso com prioridade diferente:** o script para e avisa. Feche e rode de novo.
- **Sala de vídeo não abre na cena 2:** mostre só o botão e a sala de espera; vídeo de verdade não é necessário.
- **O rascunho da Lúcia não aparece:** a conversa de exemplo tem que ser usada **sem editar as notas**, porque o replay acha a gravação pelo texto exato.
