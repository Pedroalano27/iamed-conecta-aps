# AcolheAPS: guia para testar (15 a 25 minutos)

Obrigado por testar! O AcolheAPS é o protótipo da nossa equipe para o **IA Med Challenge 2026, Trilha 1**.

**O que o sistema faz:**
- organiza o acolhimento de adultos com **pressão alta** na UBS;
- apoia a teleconsulta;
- acompanha o paciente depois da consulta.

**Quem decide é sempre o profissional.** A IA só organiza o texto e aponta de onde tirou cada informação.

## Antes de começar (importante)
- **Endereço:** https://palestinian-cursor-completion-belly.trycloudflare.com
  - O endereço é temporário: se mudar, o Pedro manda o novo.
  - O sistema roda no computador do Pedro, então pode ficar fora do ar se ele desligar o computador.
- **Use só dados inventados.** Não digite nome, CPF, telefone nem informação de um paciente de verdade. Invente tudo.
- **PIN da equipe:** o Pedro manda o PIN separado desta mensagem. É o mesmo para enfermagem, médico(a) e ACS.
- **Aparelho:**
  - celular ou computador, com Chrome, Edge ou Safari atualizados;
  - para a videochamada, use **dois aparelhos**: um faz o papel do paciente e o outro o do médico.

## Roteiro 1: sou o paciente (5 min, no celular)
1. Abra o endereço. Em **Qual é a sua UBS?**, digite um bairro (por exemplo, "Aurora") e toque na UBS. Depois toque em **Começar meu acolhimento**. Quem recebe o link da UBS (cartaz, ACS ou WhatsApp) já cai direto na UBS certa.
2. Leia "Antes de começar", marque a caixa e toque em **Concordar e continuar**.
3. Responda como um paciente inventado. Algumas ideias:
   - **Caso tranquilo:** "Vim renovar a receita do remédio da pressão. Mediu 13 por 8 na farmácia semana passada. Estou bem."
   - **Caso de alarme:** responda "sim" para dor no peito forte ou falta de ar. **O esperado** é aparecer na hora **"Ligue 192"**, sem esperar a IA.
   - **Caso confuso:** escreva como um paciente de verdade escreveria, com erros, áudio ou frases soltas.
4. No fim, confira os fatos que a IA entendeu e corrija o que estiver errado.
5. Anote: **foi fácil? Em que ponto travou?**

## Roteiro 2: sou da equipe (10 min, de preferência no computador)
1. Abra o endereço da equipe (o mesmo, trocando o fim por **equipe.html**; também há o link **Entrada da equipe** no pé da tela inicial).
2. Para já ter casos na fila, toque em **Carregar demo**: isso cria quatro exemplos inventados. Depois toque em **Entrar na fila da equipe**, escolha a UBS e o perfil e digite o PIN.
3. Na **fila**:
   - os casos aparecem por prioridade;
   - abra um caso e veja os **trechos grifados**, que mostram de onde a IA tirou cada informação;
   - tente **reclassificar** a prioridade: o sistema pede uma justificativa.
4. **Perguntas para você**, como profissional:
   - a prioridade sugerida faz sentido?
   - falta alguma informação para decidir?
   - algo está perigoso ou errado?

## Roteiro 3: teleconsulta e orientações (10 min, dois aparelhos)
1. **Médico:** abra um caso liberado para teleconsulta e toque em **Abrir sala**. Depois, toque em **Gerar link para o paciente** e mande o link para o outro aparelho.
2. **Paciente (outro aparelho):** abra o link e espere na sala de espera.
3. **Médico:** admita o paciente.
   - Os dois dão o consentimento para a gravação.
   - Simulem uma consulta curta: troca de remédio, quando voltar, sinais de alerta.
4. **Médico:** toque em **Encerrar**. O sistema monta o **resumo** e o **rascunho de orientações**, cada item com o trecho da conversa de onde veio.
   - Item marcado como **[PENDENTE]** precisa ser revisado: sem isso, não dá para publicar.
   - Toda orientação precisa ter pelo menos um **sinal de alerta**.
5. **Médico:** revise, edite e toque em **Publicar**.
6. **Paciente:** a orientação aparece **só depois** de publicada.
7. **Paciente:** teste o **check-in** ("Melhorei", "Piorei", "Tive dificuldade"). Se marcar **"Piorei"**, o caso volta para a fila da equipe com prioridade.

**Se o vídeo não conectar:** um aparelho no Wi-Fi e o outro no 4G às vezes não se falam, porque esta versão de teste ainda não tem o servidor de retransmissão (TURN). Tente os dois no mesmo Wi-Fi e nos conte.

## Roteiro 4: painel da gestão (2 min)
Com o perfil da equipe, abra o **Painel**. Lá aparecem:
- os totais da fila e o tempo até o atendimento;
- os retornos e o custo de IA do mês.

## Como mandar a sua opinião
Mande ao Pedro, por mensagem (texto ou áudio, como for mais fácil):
1. **Aparelho e navegador** que você usou.
2. **O que quebrou:** passo, o que apareceu e um print, se puder.
3. **O que preocupa clinicamente:** prioridade errada, orientação perigosa, falta de alerta.
4. **Nota de 0 a 10:** você usaria isso na sua UBS? Por quê?
5. **Uma coisa** que você mudaria primeiro.

## Perguntas frequentes
- **A IA decide algo?** Não. Ela organiza e sugere; a prioridade final e a orientação publicada são do profissional. A regra de urgência (192) é fixa e não passa pela IA.
- **Os dados vão para onde?**
  - Nesta versão, ficam no computador do Pedro.
  - Antes de ir para a IA (Maritaca, empresa brasileira), o texto passa por um mascaramento que tira nomes e números de identificação.
- **Quanto custa?**
  - Os testes de vocês custam alguns centavos de IA.
  - Há um teto mensal configurado: se for atingido, o sistema passa os casos para revisão manual em vez de parar.
