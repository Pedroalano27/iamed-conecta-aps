# Proposta: Transcrição da Teleconsulta e Geração Assistida de Orientações

## 1. Objetivo

Adicionar ao AcolheAPS uma etapa de **transcrição temporária da teleconsulta** realizada pelo Jitsi para permitir que uma IA gere um **rascunho das orientações pós-consulta**.

O princípio central é:

> A IA organiza o que foi discutido durante a consulta, mas o profissional continua responsável por revisar, editar e aprovar qualquer orientação enviada ao paciente.

A transcrição não deve ser usada para diagnóstico autônomo nem para substituir a decisão do profissional.

---

## 2. Fluxo proposto

```text
Paciente + profissional
        ↓
Teleconsulta pelo Jitsi
        ↓
Transcrição da conversa
        ↓
Identificação das falas por participante
        ↓
IA analisa exclusivamente o conteúdo da consulta
        ↓
Geração de rascunho das orientações
        ↓
Profissional revisa e edita livremente
        ↓
Confirmação explícita
        ↓
Orientação aprovada é enviada ao paciente
        ↓
Transcrição temporária é descartada conforme política definida
```

Exemplo:

```text
Médico:
"Continue tomando a medicação como orientado e quero
que você retorne à unidade daqui a 30 dias."

Paciente:
"Preciso medir a pressão em casa?"

Médico:
"Se conseguir, anote as medidas para trazer no retorno."
```

A IA poderia gerar:

```text
RASCUNHO — NÃO ENVIADO AO PACIENTE

- Manter a medicação conforme orientação do profissional.
- Registrar as medidas de pressão arterial em casa, se possível.
- Retornar à unidade de saúde em aproximadamente 30 dias.
```

O profissional pode alterar, remover ou acrescentar qualquer conteúdo.

---

## 3. Integração com Jitsi

O Jitsi possui suporte a transcrição em tempo real.

Na arquitetura atualmente documentada pelo projeto Jitsi, o **Jitsi Videobridge pode encaminhar separadamente o áudio Opus dos participantes para um serviço de transcrição via WebSocket**. Esse serviço pode utilizar diferentes provedores de Speech-to-Text, incluindo Google Gemini, OpenAI e Deepgram.

A implementação de referência é o `opus-transcriber-proxy`. citeturn535544search0

Arquitetura possível:

```text
                   ┌─ áudio do médico ─────┐
Jitsi Videobridge ─┤                       │
                   └─ áudio do paciente ───┤
                                           ↓
                                opus-transcriber-proxy
                                           ↓
                              serviço de Speech-to-Text
                                           ↓
                                transcrição estruturada
                                           ↓
                                      AcolheAPS
                                           ↓
                                  LLM gera rascunho
                                           ↓
                                   revisão profissional
```

Para uma implementação com maior controle sobre transcrição, privacidade e infraestrutura, a opção preferencial seria **Jitsi self-hosted**.

A IFrame API do Jitsi também permite incorporar a videoconferência diretamente na interface do AcolheAPS. citeturn535544search1

---

## 4. Diferenciação das falas

Sempre que a infraestrutura permitir, a transcrição deve manter a identificação do participante.

Exemplo:

```json
[
  {
    "speaker": "profissional",
    "text": "Quero que você retorne daqui a trinta dias."
  },
  {
    "speaker": "paciente",
    "text": "Preciso continuar medindo a pressão?"
  }
]
```

Essa diferenciação é importante para evitar que uma pergunta ou hipótese apresentada pelo paciente seja interpretada como uma orientação médica.

---

## 5. Geração das orientações

A IA deve receber a transcrição com uma instrução restritiva, por exemplo:

```text
Utilize exclusivamente informações presentes nesta consulta.

Gere um rascunho de orientações ao paciente contendo apenas
condutas, recomendações, retornos e sinais de alerta efetivamente
discutidos pelo profissional.

Não introduza medicamentos, doses, diagnósticos ou condutas
que não estejam explicitamente presentes na conversa.

Caso uma informação esteja incerta, sinalize a incerteza em vez
de completá-la.
```

Idealmente, cada orientação gerada deve poder ser vinculada ao trecho da consulta que a originou.

Exemplo:

```text
Sugestão:
Retornar à UBS em 30 dias.

Origem:
Médico: "Quero que você volte aqui daqui a um mês."
```

Isso mantém o mesmo princípio de **evidência e rastreabilidade** utilizado pelo restante do AcolheAPS.

---

## 6. Revisão humana obrigatória

O texto gerado deve ser apresentado como:

> **Rascunho gerado por IA — ainda não enviado ao paciente.**

O profissional poderá:

- editar qualquer trecho;
- excluir informações;
- adicionar novas orientações;
- descartar completamente o rascunho;
- aprovar o conteúdo final.

Nenhuma orientação deve ser enviada automaticamente.

---

## 7. Confirmação antes do envio

Toda orientação deve exigir confirmação explícita do profissional.

Fluxo normal:

```text
Enviar orientações ao paciente?

Ao confirmar, você declara que revisou o conteúdo
e que ele corresponde às orientações definidas nesta consulta.

[Voltar e revisar]     [Confirmar e enviar]
```

Caso o profissional tente enviar o conteúdo gerado pela IA **sem realizar nenhuma alteração**, deve ser exibido um alerta reforçado:

```text
ATENÇÃO

Você está prestes a enviar ao paciente um texto gerado
por IA sem alterações.

O conteúdo pode conter erros, omissões ou interpretações
incorretas.

Confirme que você leu integralmente e verificou todas
as informações antes do envio.

[Voltar e revisar]

[Li, revisei e confirmo o envio]
```

O objetivo não é obrigar o profissional a alterar o texto, mas impedir a aprovação automática ou sem leitura.

---

## 8. Auditoria

O sistema deve registrar eventos como:

```text
transcription_started
transcription_finished

draft_generated

clinician_opened_draft

clinician_edited:
    true / false

clinician_explicitly_confirmed:
    true

guidance_sent_to_patient
```

Também podem ser registrados:

- versão do modelo utilizado;
- horário;
- profissional responsável;
- identificador do atendimento;
- versão final efetivamente enviada ao paciente.

O log deve registrar o processo de decisão, não necessariamente armazenar permanentemente a transcrição integral.

---

## 9. Privacidade e LGPD

A transcrição da consulta contém **dados pessoais sensíveis de saúde**.

Por isso, a proposta é tratá-la como **dado temporário de processamento**, e não automaticamente como parte permanente do histórico do AcolheAPS.

Para o MVP:

- utilizar apenas pacientes e dados sintéticos;
- informar claramente que há transcrição/uso de IA;
- não utilizar a transcrição para treinamento de modelos;
- evitar gravação permanente de áudio ou vídeo;
- descartar a transcrição após a geração e aprovação do conteúdo, quando tecnicamente possível.

Para produção, será necessário definir formalmente:

- finalidade do tratamento;
- base legal;
- política de retenção;
- política de descarte;
- armazenamento e criptografia;
- contratos com provedores externos;
- existência de cópias em logs ou backups;
- transferência internacional de dados;
- controle de acesso.

Não deve ser prometido simplesmente que a transcrição é "apagada" sem verificar todo o caminho que o dado percorre.

---

## 10. Escopo sugerido para o MVP

Para evitar aumento excessivo do escopo, o MVP pode implementar apenas:

```text
Jitsi
  ↓
obtenção da transcrição
  ↓
envio do texto para o backend
  ↓
LLM gera rascunho
  ↓
tela de revisão
  ↓
confirmação explícita
  ↓
orientação exibida ao paciente
```

Não é necessário, neste momento:

- criar agente de voz dentro da consulta;
- permitir que a IA converse durante a teleconsulta;
- fazer diagnóstico a partir da conversa;
- armazenar vídeo;
- construir prontuário completo;
- automatizar decisões clínicas.

---

## 11. Evoluções futuras

Após validação do MVP, podem ser avaliadas:

1. Jitsi self-hosted com controle completo da infraestrutura;
2. integração direta com `opus-transcriber-proxy`;
3. modelos de STT hospedados localmente;
4. identificação robusta de cada participante;
5. transcrição em tempo real;
6. ligação de cada orientação ao trecho que a originou;
7. geração automática de resumo para o prontuário;
8. integração com e-SUS APS/PEC;
9. políticas institucionais de retenção e descarte;
10. avaliação clínica da qualidade dos resumos e orientações.

---

## 12. Princípio do produto

A proposta não é criar uma IA que realize a consulta.

O objetivo é reduzir o trabalho de transformar uma conversa clínica em informações compreensíveis e acionáveis para o paciente.

O fluxo permanece:

> **profissional conduz a consulta → IA organiza o conteúdo → profissional revisa e decide → paciente recebe somente aquilo que foi aprovado pelo profissional.**

Assim, o uso da IA permanece como **apoio à comunicação e documentação**, mantendo decisão clínica, responsabilidade e supervisão com o profissional de saúde.