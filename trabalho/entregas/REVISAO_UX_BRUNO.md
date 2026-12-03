# AcolheAPS — Revisão de UX e acessibilidade (Bruno)

03/12/2026 · Pedro · Versão online, com status clicável: https://claude.ai/artifact/8Fbh9NakzvguQB2yUdUvAs

## Missão

Bruno, a trilha diz com todas as letras que vai valorizar a **"simplicidade da experiência do usuário"** e a **"demonstração clara do papel do profissional"**. Sua missão é deixar as telas simples o bastante para **uma senhora de 67 anos, com pouca escolaridade, no celular** fazer o acolhimento sozinha. Também é sua missão deixar claro, nas telas da equipe, quem decide o quê.

O prazo para mudar o MVP é **05/12, 9h**: depois da entrega das 11h, nada mais muda.

**Pode mudar à vontade:** textos, ordem dos elementos, tamanhos, cores, espaçamento, ícones, foco, leitura por voz, mensagens de erro. Tudo isso está em `base/web/acolhe/`, em HTML, CSS e JS puros, sem biblioteca.

**Não pode mudar sem falar com o Pedro:**

- **As travas de segurança:**
  - o "Sim" num alarme mostra "Ligue 192" **na hora, sem passar pela IA**;
  - a prioridade só baixa com papel + justificativa;
  - nada é aprovado com [PENDENTE] no texto;
  - o modal de confirmação reforçada continua existindo.
- **O backend** (`base/app/`) e os nomes dos campos que a tela manda para a API.
- **Os avisos obrigatórios:** "Protótipo, dados sintéticos, decisão final é do profissional", "SAMU 192" e "Confirmar um fato não valida a triagem". Pode reescrevê-los mais simples, mas não pode tirá-los.

Depois de mudar, rode os testes automáticos (seção "Como rodar"). Eles pegam se alguma trava de segurança quebrou.

## A jornada em uma imagem

![Jornada do AcolheAPS](img/jornada.png)

A IA atua em só duas telas:
- **Paciente:** a IA organiza o relato.
- **Teleconsulta:** a IA faz o rascunho das orientações.

Nas outras telas, quem decide é a regra fixa ou o profissional. O desvio para o 192 acontece antes de qualquer IA, por isso precisa ser o elemento mais visível do app.

## Como rodar e onde mexer

**Opção 1 — no PC do Pedro:** abra o link que ele mandar. Os dados ficam só na memória do servidor: se ele reiniciar, clique em **"Carregar demo"** na tela inicial.

**Opção 2 — na sua máquina (pelo repositório):**

1. Clone o repositório.
2. Crie o ambiente uma vez:

```powershell
cd base; python -m venv .venv; .venv\Scripts\pip install -r requirements.txt; cd ..
```

3. Suba o app:

```powershell
powershell -ExecutionPolicy Bypass -File base\rodar_demo.ps1 -Replay
```

O `-Replay` roda **sem chave de API e sem internet**, usando respostas gravadas.
- **Funcionam:** a demo e o relato de exemplo.
- **Texto novo:** cai no aviso "IA indisponível". Vale testar esse aviso também.

O endereço é `http://localhost:8765/static/acolhe/index.html`.

| Tela | Arquivos | Quem usa |
| --- | --- | --- |
| Início e demo | `index.html` | Equipe, banca |
| Paciente | `paciente.html`, `paciente.js` | Paciente, familiar ou ACS, no celular |
| Fila | `fila.html` | Enfermagem |
| Revisão do caso | `caso.html` | Enfermagem |
| Teleconsulta e orientações | `teleconsulta.html`, `teleconsulta.js` | Médico |
| Acompanhamento e auditoria | `acompanhamento.html` | Equipe, gestor |
| Estilo e código comum | `styles.css`, `app.js` | — |

**Testes automáticos** (rode na pasta `base` depois de cada mudança):

```powershell
.venv\Scripts\python.exe -B web\acolhe\tests\contratos.py
```

**Testes de fluxo:**
1. Em outro terminal, suba o servidor de teste: `.venv\Scripts\python.exe -B web\acolhe\tests\servidor.py 8769`.
2. Rode `node web\acolhe\tests\fluxos.cjs`.

Hoje passam os 5 testes de contrato e os 8 grupos de fluxo.

## As 10 heurísticas de Nielsen nas nossas telas

Pontos que notei testando as telas na noite de 03/12. São um ponto de partida, não uma lista fechada: acrescente linhas à vontade.

| # | Heurística | O que já está bom | O que melhorar (sugestão) | Status |
| --- | --- | --- | --- | --- |
| 1 | Visibilidade do estado do sistema | Barra "Passo 1 de 5" no paciente; estados do rascunho (Em revisão → Aprovado → Enviado) | Enquanto a IA processa (3–10 s), mostrar "Organizando seu relato…" bem visível; conferir se o aviso de espera está claro no celular | A revisar |
| 2 | Correspondência com o mundo real | Perguntas de alarme em linguagem leiga | Esconder do paciente o código "Acolhimento sintético #f6e40fbf"; trocar "Sua resposta precisa ser vista hoje" por "A equipe da sua UBS vai te chamar hoje"; na revisão, trocar nomes de regra ("pa_muito_alta") por frases | A revisar |
| 3 | Controle e liberdade | Botão "Voltar" em cada passo; trocar o modo sem perder respostas | Deixar "Corrigir" uma resposta de alarme tão fácil quanto responder | A revisar |
| 4 | Consistência e padrões | Mesmas cores de prioridade em fila, revisão e teleconsulta | A tela inicial diz "5 telas", mas o menu tem 6; padronizar os rótulos "Ausente" e "Não informado", que aparecem juntos e se contradizem | A revisar |
| 5 | Prevenção de erros | "Sim" a um alarme vai direto ao 192; aprovar com pendência é bloqueado | O campo do médico vem preenchido com "medico-demo" e o texto digitado gruda nele ("medico-demodra-demo"); usar placeholder em vez de valor | A revisar |
| 6 | Reconhecer em vez de lembrar | Os fatos para confirmar aparecem com o valor que a IA leu | O modo de entrada é um menu suspenso (`select`); para idoso, trocar por 3 botões grandes com ícone (Falar / Digitar / Alguém me ajuda) | A revisar |
| 7 | Flexibilidade e eficiência | Modo assistido para ACS e familiar | Na fila, um filtro rápido "só urgentes" para a enfermeira | A revisar |
| 8 | Estética e minimalismo | Visual limpo e calmo | A confirmação de fatos mostra 6 fatos × 4 botões = 24 botões. Mostrar só os fatos incertos e os principais (PA, motivo), um por vez; na revisão, recolher os campos "não informado" | A revisar |
| 9 | Ajudar a reconhecer e recuperar erros | "IA indisponível" cai no formulário, sem travar | Mensagens de erro na linguagem do paciente, dizendo o que fazer em seguida | A revisar |
| 10 | Ajuda e documentação | Textos de apoio em cada passo | Um "Como funciona?" de 3 linhas para o paciente: quem vê, que a IA só organiza, que o 192 continua valendo | A revisar |

## Acessibilidade para idoso (WCAG 2.2 AA + prática)

O público é adulto hipertenso, muitas vezes idoso: em Goiânia, 68,6% dos idosos têm hipertensão (Vigitel 2023). Pense em visão reduzida, tremor nas mãos, pouca familiaridade com o celular e leitura lenta.

**Ver e ler**

- [ ] Texto do paciente com pelo menos **18 px**, e nada abaixo de 16 px
- [ ] Contraste do texto de no mínimo **4,5:1** (WCAG 1.4.3)
- [ ] As cores de prioridade nunca são a única pista: a palavra sempre vai junto ("Imediato")
- [ ] A página funciona com zoom de 200% no celular, sem rolagem lateral (WCAG 1.4.4 e 1.4.10)

**Tocar**

- [ ] Botões com no mínimo **48 × 48 px** e espaço entre eles; Sim / Não / Não sei são o ponto mais crítico (WCAG 2.5.8)
- [ ] "Sim" e "Não" bem separados, para um toque errado não mandar ao 192 sem querer, nem o contrário
- [ ] Nada depende de arrastar, gesto ou toque duplo

**Entender**

- [ ] Uma pergunta por tela, frases curtas e sem sigla ("UBS" pode; "PA" vira "pressão")
- [ ] Teste de leitura com alguém de 60+ anos da sua família: anote onde a pessoa travou
- [ ] A mensagem final diz **o que fazer agora** e **quem vai ligar**

**Ouvir e falar**

- [ ] "Ouvir de novo" em toda pergunta, com a voz pt-BR do navegador
- [ ] Microfone com estado claro ("Ouvindo…" / "Parei de ouvir"), e o texto reconhecido aparece para a pessoa conferir
- [ ] Aviso curto: no modo voz, o áudio passa pelo serviço do navegador

**Leitor de tela e teclado** (para a banca de tecnologia)

- [ ] Ordem do Tab lógica, com foco visível
- [ ] O modal de confirmação fecha com Esc e devolve o foco
- [ ] Todo botão e campo tem nome acessível; faça um teste rápido com o TalkBack (Android) ou o Narrador (Windows)
- [ ] O alerta "Ligue 192" é anunciado na hora (`role="alert"`)

## Prioridades até a entrega

Na demo, a banca vê 2 minutos de tela. Comece pelo que ela vai ver, nesta ordem:

1. **Tela do paciente no celular:**
   - botões grandes;
   - 3 botões de modo em vez do menu suspenso;
   - uma pergunta por tela;
   - confirmação de fatos enxuta (heurísticas 6 e 8).
2. **Alerta "Ligue 192":** tem de ser impossível não ver, com o número clicável (`tel:192` já existe).
3. **Revisão da enfermagem:**
   - a decisão e o "por quê" no topo;
   - campos vazios recolhidos;
   - nomes de regra em português.
4. **Teleconsulta:** o item bloqueado e o [PENDENTE] precisam saltar aos olhos, porque são o momento "a IA não inventa" da demo.
5. **Fila:** as cores de prioridade sempre acompanhadas da palavra.

Já corrigido na madrugada: a leitura em voz alta só dispara sozinha no modo voz, e a mensagem falsa "não foi possível ler em voz alta" não aparece mais.

Ainda aberto: o campo do médico vem preenchido e gruda no texto digitado (linha 5 da tabela de heurísticas).

**Como trabalhar no repositório:**
1. Crie um branch (`ux/tela-paciente`, por exemplo).
2. Faça commits pequenos.
3. Abra um Pull Request e marque o Pedro.
4. Antes de abrir o PR, rode os testes.
