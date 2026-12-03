# Plano da noite (03/12, AcolheAPS). Fila de trabalho do /loop

Regra de ouro: seguir edital + ebook + trilha Conecta APS. Toda decisão deve ajudar em Impacto, MVP, IA, Viabilidade, LGPD, Escala ou Pitch.
Documento-mestre agora: `pesquisa/conecta/DOCUMENTO_PRODUTO_v2_eduardo.md` (versão do Eduardo, 03/12 ~02h).
Ajustar regras e prompts só com o conjunto de desenvolvimento; o número final sai de holdout limpo.
Pedro está dormindo: não pedir nada; registrar o que precisar de humano no fim de RESULTADOS_NOITE.md.

## Fila (marcar [x] ao concluir; resultado em RESULTADOS_NOITE.md)
- [x] 1–3. Triagem com Gemini (dev/teste/holdout), ajuste v4, NER de PII integrado
- [x] 4. Holdout2 (90%, 0 emergências perdidas, VALIDA) e LLM local Qwen 7B (87,5%, 0)/3B (descartado)
- [x] 5. Eduardo §5.3: LACUNAS e CONFIRMAÇÃO DE FATOS (paciente/ACS confirmam fatos, nunca a triagem; lacunas com pergunta sugerida para o médico)
- [x] 6. Eduardo §5.4: RASCUNHO DE ORIENTAÇÕES PÓS-TELECONSULTA a partir de transcrição temporária
      itens com trecho de origem + falante; verificação de ancoragem; fala do paciente ≠ decisão médica; não inventar dose/prazo;
      estados rascunho→em revisão→aprovado→envio pendente→enviado/falha; aprovação vinculada à versão (hash);
      edição depois da aprovação invalida; envio sem alteração → confirmação reforçada (servidor checa); envio idempotente;
      descarte da transcrição após gerar (§9.7); auditoria só com metadados
- [x] 7. Teleconsultas sintéticas (agy) com gabarito de itens → avaliar o rascunho (ancoragem, itens inventados, omissões, dose/prazo inventado)
- [x] 8. Voz (§5.1, §8.7): Web Speech API no navegador (STT do relato + TTS das perguntas) com alternativa textual; avaliar Whisper local (faster-whisper) com áudio sintético: erros em negação/números/remédios
- [x] 9. Telas (Codex): voz + confirmação de fatos na tela do paciente; lacunas na revisão; fluxo de rascunho/aprovação/modal na teleconsulta
- [x] 10. Custo por município (tokens reais × preço) e escala
- [x] 11. Rascunhos: resumo de 1 página, roteiro do pitch (8 min), roteiro do vídeo (2 min), atualizar RIPD com §9.7
- [x] 12. Atualizar DECLARACAO_COMPONENTES e o documento do produto com resultados reais

## Precisa de humano (não fazer sozinho)
- João Pedro: limiares de PA, perguntas extras, gabaritos, regra "marcou sim e o texto desmente"
- Pedro: repositório + permissão de commit; ensaiar a demo
