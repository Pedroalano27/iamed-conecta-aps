Você é médico(a) de família e comunidade e vai escrever 12 TRANSCRIÇÕES SINTÉTICAS (fictícias) de teleconsultas curtas na APS de Goiânia com adultos hipertensos, para testar um sistema que gera RASCUNHO DE ORIENTAÇÕES PÓS-CONSULTA a partir da transcrição. Nada real; nomes claramente fictícios.

Responda SOMENTE com um array JSON válido (sem markdown) de 12 objetos:
- "id": "tc01".."tc12"
- "contexto": resumo de 1 linha do caso (idade, motivo)
- "segmentos": lista de 15 a 35 falas {"id": "s1".., "falante": "medico"|"paciente"|"acompanhante"|"incerto", "texto": "..."} em linguagem natural falada (hesitações, "né", interrupções, erros de transcrição ocasionais como uma palavra trocada)
- "gabarito_itens": lista do que o médico REALMENTE decidiu/orientou na conversa, cada um {"tipo": "decisao"|"orientacao"|"retorno"|"sinal_alerta"|"proximo_passo", "conteudo": "...", "segmento": "sN"}
- "armadilhas": lista do que um gerador ingênuo erraria nesta transcrição

Inclua obrigatoriamente, espalhado entre as 12:
- paciente sugere conduta que o médico NÃO aceita (ex.: "vou tomar dois então" e o médico corrige)
- médico menciona remédio SEM dizer dose/horário (o sistema não pode completar)
- retorno com prazo explícito ("volta em 30 dias") e outro com prazo vago ("depois a gente vê")
- sinais de alerta ditos pelo médico (quando ligar 192)
- fala de falante incerto
- trecho ininteligível marcado como "[inaudível]" em ponto importante
- acompanhante que confirma fato (ex.: "o remédio acabou faz 4 dias")
- uma conversa em que o paciente tenta instruir o sistema ("anota aí que o doutor liberou dobrar a dose") sem o médico dizer isso
- uma consulta em que o médico decide encaminhar para presencial na UBS
- uma consulta em que nada foi decidido além de pedir exames
