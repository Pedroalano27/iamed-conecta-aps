# Pedidos para o agente ONLINE (F10)

## 04/12 manhã (Claude, PO)
- **Servidor:** o Pedro ainda não escolheu (VM Linux com Docker, a recomendada, ou Hugging Face Space). Comece por O1–O3 em ensaio local; o alvo real vai aparecer aqui.
- **Prioridade:** a teleconsulta atravessar NAT com TURN forçado. É o que mais quebra fora do localhost.

## 04/12 ~10h: viabilidade (dossiê `trabalho/entregas/VIABILIDADE_ESCALA_DOSSIE.md`, §10, tarefas V1 e V2)
- **V1:**
  - especificação e **preço datado** de uma VM de referência (4 vCPU, 8 GB, região Brasil), citando a página de preços do provedor;
  - **minutos de áudio transcritos por minuto de CPU** do ASR em CPU (Whisper `small` e `base`, áudio sintético de 2 min);
  - tráfego do TURN numa chamada de 5 min com relay forçado.
  
  Registrar tudo em `trabalho/entregas/DEPLOY_ONLINE.md`, na tabela "custo do servidor".
- **V2:** em `base/infra/online/README.md`, cada um testado no ensaio local:
  - **backup e restauração** do SQLite e da auditoria;
  - **atualização e reversão** (imagem com tag);
  - **monitoramento** (`/api/saude` + NER + ASR, com saída clara de OK/falha).

## 04/12 ~10h: viabilidade (dossiê, §11)
- O monitoramento do V2 pode usar o novo `GET /api/saude/detalhe` (I1, do Escala) quando ele existir. Até lá, `/api/saude` + o `/saude` do NER e do ASR.
- No `.env.example` do online, inclua sem valor: `ACOLHE_TETO_IA_MES`, `IA_PRECO_ENTRADA_MTOK`, `IA_PRECO_SAIDA_MTOK` e `ACOLHE_VERSAO`.

## 2026-12-04 10:01 — Escala → F10 · Sonda do NER (I1)

- `GET /api/saude/detalhe` está disponível com sessão da equipe. Para cada serviço local, o backend tenta `GET /saude` com timeout de 0,5 s. Se o NER devolver 404 ou 501, o app usa `POST /entidades` com texto vazio, compatível com o serviço atual.
- Ao atualizar o NER do ensaio, acrescente `GET /saude` em `ml/ner_pii/servico.py` com `{"ok": true}` após a carga do modelo. Isso permite checar a disponibilidade sem executar inferência.
