# Validação do AcolheAPS v2

Todos os arquivos novos e alterados ficam em `web/acolhe/`. O front-end continua em HTML/CSS/JS puro, sem dependências externas. O backend não foi alterado.

## Executar

A partir de `base/`, com as dependências já existentes do backend e Node.js 22 ou superior:

```powershell
.venv/Scripts/python.exe -B web/acolhe/tests/contratos.py
```

Para os testes dos handlers, abra o servidor de teste em um terminal:

```powershell
.venv/Scripts/python.exe -B web/acolhe/tests/servidor.py 8769
```

Em outro terminal:

```powershell
node web/acolhe/tests/fluxos.cjs
node --check web/acolhe/app.js
node --check web/acolhe/paciente.js
node --check web/acolhe/teleconsulta.js
```

O servidor usa endpoints e regras reais com extração/LLM determinísticos e auditoria apenas em memória. Não chama provedores nem grava em `data/`. `-B` evita criar caches Python fora desta pasta. Não executar o servidor de teste como serviço de produção. `ACOLHE_TEST_SERVER` permite escolher outra URL local para o teste Node.

## Cobertura executada

- Cinco testes de estrutura HTML e contratos: IDs, labels e recursos locais; fatos/autoria/lacunas; via humana e alarme; aprovação por versão, idempotência e descarte; recusa de transcrição e erro 503.
- Oito grupos de handlers: ausência de reconhecimento de voz; via humana e autoria; ditado pt-BR e falha de TTS; troca de modos preservando respostas; quatro ações factuais; alarme síncrono; modal, foco e cancelamento; aprovação, pendências, edição/desfazer/salvar, falha/repetição do envio, cópia aprovada e descarte; demo com os três casos, revisão e auditoria.
- Sintaxe dos três scripts de produção com `node --check`.

Os handlers usam um DOM mínimo em memória. Isso testa as decisões e requisições do código real, sem comprovar renderização, acessibilidade do navegador ou qualidade do áudio.

## Conferência manual pendente

O ambiente bloqueou a validação visual no Chrome com “Computer Use was not approved to use Google Chrome”. Conferir em navegador real:

- Layout no celular, zoom de 200%, navegação por teclado e leitor de tela.
- Captura com microfone permitido/negado, silêncio, interrupção do ditado e revisão de números/negações.
- TTS real e repetição de perguntas/mensagem final sem impedir respostas de alarme.
- Dialog nativo: foco inicial em Voltar, Tab/Shift+Tab presos, Esc cancelando e foco devolvido.
- Permissão de clipboard e alternativa de cópia manual da versão aprovada.
- Expiração da transcrição não enviada após 15 minutos. Gerar com sucesso a remove imediatamente; só os trechos vinculados ficam até o descarte explícito. Exclusão na aplicação não comprova exclusão em provedores.

Quando a IA retorna 503, a interface oferece texto manual e nova tentativa a partir de notas. Não existe endpoint para criar uma versão manual aprovada sem geração; o texto manual segue o fluxo de registro do serviço no PEC até a API voltar. A interface não apresenta esse texto como aprovado nem habilita seu envio pelo protótipo.

O perfil `.browser-profile/` é um artefato descartável da tentativa de iniciar o navegador de teste, ignorado no Git. Sua remoção foi bloqueada pela política de comandos do ambiente.
