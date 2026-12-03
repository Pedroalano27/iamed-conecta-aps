# Tarefa: aplicar a avaliação de UX do Bruno no frontend do AcolheAPS

Você vai implementar correções de UX no app que está em `base/` (FastAPI + HTML/CSS/JS puro, sem dependências externas). A avaliação completa está em `trabalho/revisao_cruzada/AVALIACAO_UX_BRUNO_texto.md`; leia-a inteira antes de começar. Ela foi feita no commit 5347e27. O código atual (c6cfeb0) já corrigiu H11 (raiz `/` abre o AcolheAPS) e parte de H10 (o campo de usuário agora vem da sessão de login). Confira no código antes de mexer em cada item.

Contexto: projeto do 1º IA Med Challenge 2026 (acolhimento digital de hipertensos na APS). O MVP congela no sábado 05/12, às 9h. Só dados sintéticos.

## Escopo (nesta ordem; pare onde o tempo acabar, mas deixe cada item que tocar funcionando)

1. **Tela do paciente no celular (H1, H2, H9):** recolher o painel de modo durante as perguntas (link/botão "Trocar modo"); trocar o `<select>` de modo por 3 botões (Falar, Digitar, Alguém me ajuda); dar o mesmo peso visual a Sim, Não e Não sei; garantir que as 3 respostas caibam em 375×812 sem rolar. "Prefiro atendimento humano sem IA" precisa de uma confirmação simples antes de enviar.
2. **Fontes do paciente (A1):** nada abaixo de 16px na página do paciente (o aviso "Protótipo…", "Pergunta N de 6", "Passo N de 5", a linha do SAMU 192). Use `em` ou suba a fonte do `html` só nessa página.
3. **Revisão do caso (H5, H7):** decisão sugerida e "Por que esta prioridade?" no topo; lacunas recolhidas numa lista curta (cada pergunta aparece uma vez, sem repetir 3 vezes); nomes de regra (`duvida_dor_peito`, `alarme_nao_respondido` etc.) trocados por frases legíveis na fila e na revisão; "Falante: medico · Fonte: transcricao" com rótulos humanos; o paciente não vê "Acolhimento sintético #id" nem "PA atual: não informada".
4. **Teleconsulta (H4, H6, A3, H16):** a mensagem de erro do "Aprovar" aparece junto ao botão (e recebe foco/aria-live); o texto do modal de confirmação reforçada diz "aprovar", não "enviar" (o texto vem de `base/app/main.py`, perto do endpoint de aprovação: pode alterar só esse texto); a grade empilha em 320px sem rolagem lateral; o espaço do vídeo não ocupa metade da primeira tela.
5. **Ajustes rápidos (H12, H13, H14, H15, A2, A4):** "Modo atualizado…" só aparece quando a pessoa troca de modo; a opção ACS não aparece para baixar prioridade e "Aprovar" fica desativado com [PENDENTE] no texto (o backend continua recusando; é só prevenção na tela); erro do consentimento junto à caixa; "tr?s" → "três" se ainda existir; bordas de campo com contraste ≥ 3:1; a fila preserva o foco do teclado ao atualizar e não anuncia "Atualizado às…" a cada ciclo.
6. **Polimento, se sobrar tempo (V1–V5, A5, H8):** tirar sobrelinhas (`.eyebrow`) que só enfeitam (manter as que informam), tirar as setas "→" decorativas, escala de 5–6 tamanhos de fonte, tela final do paciente mais curta (fatos a confirmar antes da orientação; esconder o botão de via humana e a mensagem velha de modo).

## Fora do escopo (não mexer)

- **H3 ("Marquei Sim por engano")**: é trava de segurança e depende do médico da equipe. Não implemente.
- Nenhuma regra clínica, prioridade, rota de API, autenticação, auditoria ou mascaramento. Do backend, só o texto do modal (item 4).
- O alerta do 192 continua aparecendo na hora, grande, com `role="alert"`. Nada pode atrasar ou esconder esse alerta.
- Não adicionar dependências, fontes ou recursos externos (CDN). Continua offline.
- Não tocar em `base/.env`, `base/data/`, `trabalho/` (exceto o relatório abaixo), nem nos áudios.
- Não fazer commit, push nem criar branch. Deixe as mudanças no working tree; eu reviso o diff.

## Testes (obrigatório rodar ao final e manter verdes)

A partir de `base/` (Windows, Git Bash ou PowerShell):

```
.venv/Scripts/python.exe -m pytest -q
.venv/Scripts/python.exe -B web/acolhe/tests/contratos.py
.venv/Scripts/python.exe -B web/acolhe/tests/servidor.py 8769   # em segundo plano
node web/acolhe/tests/fluxos.cjs
node --check web/acolhe/app.js web/acolhe/paciente.js web/acolhe/teleconsulta.js
```

Hoje: 70 testes no pytest, 5 em contratos, 8 grupos em fluxos. Se mudar IDs ou fluxos do HTML, atualize `fluxos.cjs`/`contratos.py` para refletir o novo comportamento, sem enfraquecer o que eles verificam (especialmente o alarme síncrono, a via humana e o bloqueio por [PENDENTE]). Pare o servidor de teste no fim.

## Entrega

Escreva `trabalho/revisao_cruzada/saida/ux_codex_RELATORIO.md` em português com: cada achado (ID) feito, parcial ou não feito, e por quê; arquivos alterados; resultado dos testes (números); o que precisa de conferência visual no navegador.
