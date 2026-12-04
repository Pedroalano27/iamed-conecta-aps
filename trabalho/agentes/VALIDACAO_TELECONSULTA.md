# Validação da teleconsulta de ponta a ponta

Contrato em `TELECONSULTA_E2E.md`. Tudo com **dados fictícios**.

## A. Validação automatizada feita pelo Claude (04/12, madrugada)
- **Como foi:**
  - Duas abas do navegador embutido em `127.0.0.1:8765`, com o app ao vivo (ASR local na 8767 e Maritaca S5).
  - Aba 1: médico logado com o PIN de demonstração. Aba 2: paciente pelo link *Meu atendimento* do caso.
  - O microfone de cada aba foi trocado por uma **fala sintética inédita**, a voz local Microsoft Maria. São dois arquivos intercalados, com a fala do médico numa aba e a do paciente na outra.
  - Roteiro: seu Antônio (fictício), PA de 17 por 10 em casa e esquecimento do remédio. O médico mantém a hidroclorotiazida e acrescenta a losartana 50 mg duas vezes ao dia, orienta pouco sal e medir a pressão por 5 dias, explica o 192 e combina exames e retorno com a enfermagem em 2 semanas.
  - Os arquivos ficam em `base/web/acolhe/_validacao/` (fora do git).
- **Resultado:** caso fictício `e5338220`, todos os critérios OK (seção C).

## B. Passo a passo com o celular (Pedro, pelo túnel HTTPS)
1. **No computador:**
   - abra `https://<túnel>/static/acolhe/fila.html` e entre como **Médico(a)** (PIN de demonstração);
   - abra um caso **elegível para teleconsulta** (por exemplo, PA de estágio 1 sem sintomas);
   - vá em **Teleconsulta** e clique em **Abrir sala de vídeo**.
2. **No celular:**
   - abra o link *Meu atendimento* do caso (`https://<túnel>/static/acolhe/cuidado.html#<token>`);
   - responda **Sim, eu concordo** à transcrição;
   - toque em **Entrar na consulta por vídeo**. A tela diz que você está na **sala de espera**.
3. **No computador:**
   - aparece "O paciente está na sala de espera". Clique em **Admitir paciente**;
   - clique em **Sim, concordo**. O aviso **Transcrição ligada** aparece nas duas telas e o relógio de gravação começa.
4. **A consulta:** leiam um dos roteiros abaixo, cada um no seu aparelho. Use fone no computador, para a voz do médico não vazar na trilha do paciente.
5. **Clique em Encerrar consulta.** Acompanhe as etapas transcrevendo → gerando → pronto. Aparecem sozinhos:
   - a transcrição, com médico e paciente separados;
   - o **Resumo da consulta (só para você)**;
   - as **Orientações para o paciente**.
6. **Confira cada item** em "Conferir trecho" e edite os dois textos. Salve o resumo. Nas orientações, marque a declaração e clique em **Aprovar** e depois em **Publicar no Meu atendimento**.
7. **No celular** (sem recarregar), as orientações aprovadas aparecem no mesmo link em até cerca de 10 s.

## Roteiros sintéticos inéditos (2–3 min, ler em voz alta)
**Roteiro 1: dona Lurdes, renovação com dúvida de horário**
- M: Boa tarde, dona Lurdes. Como a senhora está?
- P: Tô bem, doutora. Vim renovar a receita da losartana. Mas tomo à noite e às vezes esqueço.
- M: A pressão em casa tem dado quanto?
- P: Uns catorze por nove.
- M: Alguma dor no peito, falta de ar ou mudança na vista? — P: Não.
- M: Vamos manter a losartana cinquenta miligramas, mas tome de manhã, junto com o café, um comprimido. Renovo a receita por seis meses.
- M: Caminhe trinta minutos por dia, se puder. Retorno com a enfermeira em três meses.

**Roteiro 2: seu Joaquim, tontura ao levantar**
- P: Doutor, quando eu levanto da cama fico tonto uns segundos.
- M: Começou depois de algum remédio novo?
- P: Depois que começaram o anlodipino, há duas semanas.
- M: Desmaiou, caiu ou teve falta de ar? — P: Não.
- M: Levante devagar: sente na cama um minuto antes de ficar de pé. Meça a pressão sentado e em pé por três dias.
- M: Vou pedir para a enfermeira ligar para o senhor na sexta. Se desmaiar, ligue 192.

**Roteiro 3: dona Cida, sem remédio há uma semana**
- P: Acabou meu remédio há uma semana e eu não consegui ir buscar.
- M: Qual remédio a senhora toma? — P: Enalapril, de manhã e de noite.
- M: Teve dor de cabeça forte, dor no peito ou fraqueza? — P: Só dor de cabeça leve.
- M: Retire hoje o enalapril dez miligramas na farmácia da UBS, um comprimido de manhã e um à noite.
- M: Se a dor de cabeça ficar muito forte, de repente, ligue 192. Retorno em quinze dias.

## C. O que conferir (critérios de aceite)
| # | Critério | Como conferir | Resultado 04/12 (abas sintéticas) |
|---|---|---|---|
| 1 | Mesma sala, dispositivos diferentes | Vídeo dos dois lados conectado | **OK.** Duas abas, WebRTC conectado nos dois sentidos |
| 2 | Gravação só depois da concordância dos dois, com as duas falas | "Transcrição ligada" nas duas telas; transcrição com médico e paciente | **OK.** Gravação só começou depois das duas concordâncias; pedaços das duas trilhas chegaram (HTTP 200) |
| 3 | Ao encerrar, transcreve e vincula sozinho | Nenhum download, importação ou colagem | **OK.** Encerrar → transcrevendo → gerando → pronto em cerca de 30 s, sem download nem colagem; "áudio descartado" |
| 4 | Dois rascunhos com conferência por trecho | Resumo do médico + orientações, com "Conferir trecho" | **OK.** Resumo com motivo, pontos, decisões e pendências, cada item com trecho, falante e minuto; orientações com 2 itens [PENDENTE] (dose da hidroclorotiazida; quais exames) que travam a aprovação |
| 5 | Médico edita e aprova | Salvar o resumo; aprovar e publicar as orientações | **OK.** Resumo salvo como versão 2 (editado); orientações aprovadas e publicadas (versão 2) |
| 6 | Paciente só vê depois de aprovado, no mesmo link | Antes de publicar, nada no link; depois, aparece sozinho | **OK.** Antes de publicar, `orientacao: null` no link; depois, "As orientações do médico chegaram" em cerca de 10 s, sem recarregar |
| 7 | Fluxo completo numa chamada real | Tudo acima numa só chamada | **OK em abas sintéticas.** Falta repetir com dois aparelhos reais pelo túnel (seção B) |
| + | Sala de espera | O paciente espera até o médico admitir | **OK.** Paciente ficou na espera; sinais de vídeo recusados (409) até o médico clicar em Admitir |

### Conferências extras (04/12, 02h40)
- **Exportação para o PEC:** o texto traz "Teleconsulta — resumo do médico (versão 2, editado pelo médico)".
- **Auditoria:** cadeia de hashes íntegra. São 16 tipos de evento desse caso (concordância, gravação iniciada, sala de espera, admissão, encerramento, transcrição local, rascunhos, resumo salvo, publicação, exportação…), **sem nenhum conteúdo clínico** (busca por "losartana", "hidroclorotiazida", "17 por 10" e o nome: zero ocorrências).
- **ASR:** depois da validação, o serviço passou a separar falas por pausa de 1 s ou mais (antes, frases distantes viravam uma linha só) e reconhece "UBS" (antes saía "UDS"). Na trilha do médico, 10 falas separadas, 4,1 s de processamento para 108 s de áudio em CPU.
- **Testes automatizados:** pytest 256 aprovados; contratos OK; 11 grupos de fluxos de tela OK.

### Limites desta validação
- Abas no mesmo computador, com fala sintética no lugar do microfone. Eco, ruído e rede móvel só aparecem no teste com celular (seção B).
- A alternativa Jitsi só aparece para o paciente depois da admissão (conferido ao vivo às 03h). O servidor Jitsi local, porém, não tem lobby próprio; no piloto, ativar o lobby ou usar só a sala própria (WebRTC), que é o caminho padrão.
