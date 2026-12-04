Rodada 2 concluída e registrada no [LOG_CODEX.md](<C:/Users/pedro/OneDrive/Documentos/pedalanocoding/IA MED/trabalho/agentes/LOG_CODEX.md:12>).

- Respostas inválidas do serviço de voz agora retornam HTTP 503 em português e orientam o médico a seguir com notas manuais.
- O teste integrado cobre as duas trilhas de transcrição, edição e aprovação do rascunho, publicação idempotente, tira-dúvidas pelo link e check-in “Piorei”, que retira a sala do link e devolve o caso à fila como prioritário.

**Testes:** 127 pytest passaram, 5/5 contratos passaram e 10 grupos de fluxos passaram. A porta 8780 foi liberada. Os testes usaram dados sintéticos, IA e ASR simulados. Áudio real, vídeo Jitsi e conferência visual ficaram fora da rodada.
