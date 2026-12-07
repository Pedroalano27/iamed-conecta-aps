# Relatório de QA — AcolheAPS_Demonstracao_Final.mp4 (05/12/2026)

## 1. Especificação técnica (medida no arquivo final)
| Item | Exigido | Medido |
|---|---|---|
| Duração | 118 s, nunca acima de 120 s | **118,00 s** |
| Resolução e quadros | 1920×1080, 30 FPS | 1920×1080, 30 FPS CFR |
| Vídeo | H.264 | H.264 High, yuv420p, faixa TV, BT.709 |
| Áudio | AAC | AAC LC, 48 kHz estéreo, 192 kb/s nominal |
| Volume | — | −15,2 LUFS integrado, LRA 4,5 LU, limitador em −1 dBFS |
| Tamanho | — | 33 MB |
| Legendas | SRT e legendas na imagem | 29 blocos, uma linha cada, abaixo de y=962 (fora da área de tela/celular) |

## 2. Frames inspecionados
- `qa/folha_0.png` a `qa/folha_3.png`: um quadro a cada 3,33 s ao longo dos 118 s (36 quadros).
- `qa/f_11.png`, `f_34.5.png`, `f_38.png`, `f_66.png`, `f_100.png`, `f_116.5.png` (em `qa/folha_fix.png`): reconferência depois das correções.
- Antes da montagem, conferi também os quadros-chave de cada cena (C01 em 1,5 e 10 s; C02 em 1,5 e 8; C03 em 2,5 e 10,2; C05 em 2, 5,5, 9, 13 e 18; C06 em 1, 5 e 12,5; C07 em 1,5, 4, 6,5, 8,5 e 12; C08 em 3, 6,5, 9, 12 e 15,5; C09 em 1,5). Esses quadros ficam em `tmp/`.

Corrigido durante o QA:
1. Legendas longas quebravam em duas linhas e cobriam o rodapé do celular. Agora ficam em uma linha só.
2. O fim da C03 mostrava a página da teleconsulta carregando, em branco. O corte foi antecipado e termina no clique em "Abrir teleconsulta e orientações".
3. A C05 exportava as orientações, não o SOAP. Foi gravado o take `C05s_soap`, com a exportação SOAP pela página do caso.
4. Telefone, e-mail e data de nascimento apareciam nas telas da equipe (C03, C05, C07). As cenas foram regravadas com a ocultação na exibição. A primeira versão do script falhava e foi corrigida (escape de regex e nó desconectado); conferi depois da correção.
5. O vídeo saía como yuvj420p (faixa PC). Foi convertido para a faixa TV, BT.709.

Verificado nos quadros:
- Nenhum telefone, e-mail, data de nascimento, link de paciente, token ou notificação visível. Na C04 o link fica coberto e a barra de status fica fora do recorte. Na C01, o trecho de identificação (4,1–4,8 s do take) ficou fora do corte. Nos trechos usados do vídeo do WhatsApp (de 37,5 s em diante), não aparecem o WhatsApp pessoal nem o link.
- O aviso "Protótipo não validado clinicamente · dados sintéticos" aparece em todas as cenas, inclusive na C09. A própria interface também mostra "Protótipo – dados sintéticos".
- As legendas não cobrem botões nem informação clínica.
- A narração e o SRT não contêm as palavras "evita internações", "liga para o SAMU", "integração com o e-SUS" nem "BERTimbau".

## 3. Origem de cada resultado de IA mostrado
| Cena | Resultado | Origem |
|---|---|---|
| C01 | Respostas do assistente na conversa | **Real, ao vivo**: Maritaca na cópia isolada (8852), com as falas reais do Otávio. 8 respostas com `origem: ao_vivo`; a primeira é fixa. Arquivo: `takes/brutos/C01_paciente_respostas_ia.json` |
| C02 | Fatos extraídos | **Real, ao vivo**: extração da mesma sessão, registrada no cache do app às 03:43 |
| C02 | Filtro de dados pessoais | **Registro real da VM**: `ner: "ativo"`, `pii_mascarados: []`. Localmente não há BERTimbau, e o vídeo não diz que a instância local mascarou nada |
| C03 | Ligue 192 / prioridade | **Regras**, sem IA. A instância 8853 roda em replay com `ACOLHE_USO_IA=0` |
| C05 | Transcrição, resumo e orientações | **Reais, da VM** (consulta de 05/12, 35 falas, `origem_llm: ao_vivo`). Não houve replay |
| C05 | Edição e aprovação das orientações | **Revisão humana reproduzida** na cópia isolada. Na VM, o rascunho ainda estava `em_revisao`, com 6 [PENDENTE]. O texto acrescentado segue o que o médico disse (s25–s29) e a mensagem dele ao paciente ("Losartana 50mg e Anlodipino 10mg"); "losartano de 10 miligramas" na transcrição foi tratado como anlodipino 10 mg. **Confirmar com João Pedro de G. Pitaluga (Medicina, UNIFIMES — Campus Trindade) antes de publicar o vídeo** |
| C05 | SOAP | **Regras** (`app/pec.py`), em cópia manual |
| C06 | Plano de cuidado | **Regras** (`origem: deterministico`) |
| C06 | Resposta "Quando eu tenho que voltar na UBS?" | **Real, ao vivo**: `origem: ao_vivo`, `fora_do_texto: false`, cita o trecho aprovado sobre a regra dos 180 dias (CFM 2.314/2022) |
| C07 | Aferições, dificuldade e "Piorei" | **Simulação** (salto temporal rotulado na tela e na narração). As classificações (normal, elevada, atenção) e a volta à fila vêm das **regras** do app |
| C07 | Síntese longitudinal | **Real, ao vivo**, via API (`origem: ao_vivo`). Salva em `dados/resumo_longitudinal_ia.json`; o cartão mostra trechos literais |
| C08 | Diagnóstico do território | **Real, ao vivo** (`origem_llm: ao_vivo`), gerado e aprovado pela tela. Os dados de entrada são agregados: território sintético + Vigitel/SIH públicos |

Comprovante: `qa/uso_ia_instancia_isolada.jsonl` é o registro de uso de IA do próprio app na instância isolada (provedor maritaca, sem chave). Ele lista 13 chamadas reais: conversa ×8, acolhimento (extração) ×1, dúvida sobre as orientações ×1, resumo longitudinal ×1 e diagnóstico do território ×2.

Nenhum mock é apresentado como IA. O fallback `_gerar_mock_deterministico` não foi usado.

## 4. Desvios conscientes do briefing
- **C09**: a frase final narrada dura cerca de 5,5 s e não cabe nos 3 s da cena. A narração começa em 112,4 s, sobre o fim da C08, e os cortes de imagem seguem exatamente o cronograma (C09 de 115 a 118 s).
- **C07 e C08**: o "gestor" que aprova o diagnóstico usa a sessão demo do médico, porque o protótipo exige perfil clínico. A trilha de auditoria registra "Diagnóstico do território aprovado pelo gestor".
- A fila e o painel incluem 12 casos sintéticos "… Teste" para que o acompanhamento por exceção (1 de 13) faça sentido.

## 5. Conformidade com as regras de segurança
- Nenhuma chave, senha ou PIN online foi lida, impressa ou digitada por mim. O Pedro digitou a chave da Maritaca no prompt seguro do script, e o PIN 2026 é só da instância local.
- A VM foi acessada só em leitura (exportação rodada pelo Pedro, `mode=ro`); nada foi alterado nem reiniciado lá.
- `base/configs/*.yaml`, as regras clínicas e o código do MVP não foram editados. Todo o trabalho ficou em `trabalho/entregas/video/producao/` e no worktree `../wt_video`.
- Os serviços protegidos (8765, 8766, 8767, 8769, 8001, 8790, 8838, 8855), o Jitsi e o laço `e2e_continuo.sh` não foram tocados. Não rodei testes de carga.
- Não fiz commit, push nem PR.
