Claro — segue em formato `.md`, pronto para copiar.

# Proposta: Acesso do Paciente e Envio Seguro de Orientações

## 1. Objetivo

Permitir que o paciente utilize o AcolheAPS **sem precisar criar uma conta tradicional com usuário e senha**, reduzindo barreiras de acesso.

O paciente informa seus dados de identificação e contato no momento da solicitação do atendimento. Após a consulta, o sistema utiliza **WhatsApp ou e-mail** para avisar que novas orientações estão disponíveis e envia um **link temporário e seguro** para acesso.

O princípio é:

> WhatsApp e e-mail funcionam como canais de comunicação. As informações clínicas completas permanecem no AcolheAPS e, em produção, devem ser registradas também no sistema oficial de prontuário utilizado pela instituição.

---

## 2. Identificação antes do atendimento

Antes de iniciar a solicitação, o paciente informa:

- nome;
- data de nascimento;
- telefone celular;
- e-mail, quando disponível;
- canal preferido de contato:
  - WhatsApp;
  - e-mail;
- quem está preenchendo:
  - o próprio paciente;
  - familiar/acompanhante;
  - ACS;
- consentimentos necessários.

Exemplo:

```text
Identificação para o atendimento

Nome:
[ Maria da Silva ]

Data de nascimento:
[ 12/04/1956 ]

Celular:
[ (62) 99999-9999 ]

E-mail:
[ maria@email.com ]

Como prefere receber avisos?

( ) WhatsApp
( ) E-mail

Quem está preenchendo?

( ) Eu mesmo
( ) Familiar/acompanhante
( ) ACS
```

A proposta é utilizar o termo **“Identificação para o atendimento”**, evitando obrigar o paciente a realizar um cadastro permanente.

---

## 3. Sem conta tradicional do paciente

O paciente não precisa:

```text
Criar usuário
      ↓
Criar senha
      ↓
Confirmar e-mail
      ↓
Fazer login
      ↓
Recuperar senha posteriormente
```

Em vez disso:

```text
Identificação
      ↓
Consentimentos
      ↓
Solicitação de atendimento
      ↓
Criação de episódio
      ↓
Token temporário
```

Cada atendimento gera um **episódio individual**, associado àquele paciente.

---

## 4. Criação de sessão temporária

Após a identificação, o backend cria o episódio e gera um token aleatório.

Exemplo conceitual:

```text
POST /episodes

↓

episode_id: 28491
token: x7Kp92mQv...
expires_at: 05/12/2026 18:00
```

O paciente pode receber um endereço semelhante a:

```text
https://acolheaps.com/a/x7Kp92mQv...
```

Esse endereço permite retornar ao episódio sem exigir usuário e senha tradicionais.

O token deve:

- ser aleatório;
- ter alta entropia;
- possuir validade limitada;
- poder ser revogado;
- estar associado somente ao episódio correspondente.

---

## 5. Envio das orientações pós-consulta

Após a teleconsulta:

```text
Consulta encerrada
        ↓
IA gera rascunho das orientações
        ↓
Profissional revisa
        ↓
Profissional aprova
        ↓
Orientação final é registrada
        ↓
Sistema gera link temporário
        ↓
Paciente recebe aviso
```

O paciente pode receber o aviso por WhatsApp ou e-mail.

---

## 6. Exemplo de mensagem por WhatsApp

```text
Olá, Maria.

As orientações do seu atendimento na UBS já estão disponíveis.

Para visualizar, acesse:

https://acolheaps.com/a/x7Kp92mQv...

Este link possui validade limitada.

Em caso de sintomas graves ou emergência, procure atendimento
imediatamente ou ligue 192.
```

Preferencialmente, o WhatsApp **não deve conter todo o conteúdo clínico**.

Ele funciona principalmente como uma notificação para acesso ao ambiente seguro.

---

## 7. Exemplo por e-mail

```text
Assunto: Orientações do seu atendimento

Olá, Maria.

As orientações referentes ao seu atendimento já estão disponíveis.

Acesse o link abaixo para visualizar:

https://acolheaps.com/a/x7Kp92mQv...

Por segurança, o link possui validade limitada.

Equipe AcolheAPS
```

---

## 8. Evitar enviar informações clínicas completas diretamente

Evitar, quando possível, mensagens como:

```text
"Seu diagnóstico foi X."

"Continue tomando medicamento Y na dose Z."

"Sua pressão está descontrolada."
```

diretamente em notificações de WhatsApp ou e-mail.

Essas mensagens podem aparecer:

- na tela bloqueada;
- em notificações;
- em computadores compartilhados;
- em backups;
- para terceiros que tenham acesso ao aparelho.

O modelo preferencial é:

```text
WhatsApp / e-mail
        ↓
"Existe uma nova orientação disponível"
        ↓
Link seguro
        ↓
AcolheAPS
        ↓
Conteúdo clínico
```

---

## 9. Validação adicional em produção

Para o MVP, o token temporário pode ser suficiente, especialmente utilizando apenas dados sintéticos.

Em produção, recomenda-se adicionar uma segunda verificação.

Exemplo:

```text
Paciente abre o link

↓

Para confirmar sua identidade,
digite o código enviado para seu celular:

[ _ _ _ _ _ _ ]

↓

Acesso às orientações
```

Portanto:

```text
Link temporário
       +
Código OTP
```

O código pode ser enviado por SMS, WhatsApp ou outro canal institucional adequado.

---

## 10. Fluxo completo proposto

```text
PACIENTE

Acessa AcolheAPS
        ↓
Informa identificação
        ↓
Informa telefone/e-mail
        ↓
Escolhe canal preferido
        ↓
Aceita consentimentos
        ↓
Realiza triagem
        ↓
Teleconsulta
        ↓
Profissional aprova orientações


SISTEMA

Gera orientação final
        ↓
Cria link temporário
        ↓
Envia notificação


PACIENTE

Recebe WhatsApp/e-mail
        ↓
Abre link
        ↓
Validação de identidade
        ↓
Visualiza orientações
```

---

## 11. Uso do mesmo canal para acompanhamento

O contato informado também pode ser utilizado para o acompanhamento pós-consulta.

Exemplo:

```text
Dia 0

"Sua orientação pós-consulta está disponível."

[ Acessar orientação ]
```

Alguns dias depois:

```text
Olá, Maria.

A equipe da UBS gostaria de saber como você está
desde o último atendimento.

[ Responder acompanhamento ]
```

O botão leva novamente ao AcolheAPS.

---

## 12. Check-in pós-consulta

O paciente pode responder perguntas simples como:

```text
Como você está desde o atendimento?

( ) Melhor
( ) Igual
( ) Pior
```

Ou utilizar voz/texto:

```text
Conte com suas palavras como você está:

"Não consegui pegar o remédio na farmácia."
```

O sistema pode identificar:

```text
barreira: acesso a medicamento
```

e criar uma tarefa para acompanhamento pela equipe/ACS, conforme o fluxo do AcolheAPS.

---

## 13. Consentimentos

Antes do atendimento, o paciente deve saber quais canais serão utilizados.

Exemplo:

```text
Comunicação

[ ] Concordo em receber avisos relacionados ao meu atendimento
    pelo WhatsApp informado.

[ ] Concordo em receber avisos relacionados ao meu atendimento
    pelo e-mail informado.
```

Também devem permanecer separados os demais consentimentos, quando aplicáveis:

- teleatendimento;
- uso de IA;
- transcrição da consulta;
- participação de cuidador/acompanhante.

---

## 14. Estrutura de dados sugerida

Exemplo conceitual:

```yaml
patient:
  name:
  birth_date:

contact:
  phone:
  email:

preferred_channel:
  whatsapp | email

filled_by:
  patient | caregiver | acs

consents:
  telemedicine:
  ai:
  transcription:
  whatsapp_contact:
  email_contact:

episode:
  episode_id:
  token:
  token_expires_at:
  status:
```

---

## 15. Auditoria

Alguns eventos podem ser registrados:

```text
episode_created

contact_channel_selected:
    whatsapp

guidance_generated

guidance_approved

notification_created

notification_sent

secure_link_opened

otp_verified

guidance_viewed

followup_sent

followup_answered
```

Isso permite saber o que ocorreu durante toda a jornada.

---

## 16. Autenticação dos profissionais

A simplificação de acesso se aplica ao **paciente**, não aos profissionais.

Médicos, enfermeiros, ACS e outros usuários internos devem possuir autenticação e controle de acesso.

Exemplo:

```text
ACS
- auxilia na entrada
- acompanha tarefas
- não realiza decisão clínica

Enfermeiro
- acessa fila
- revisa informações
- realiza atividades compatíveis com sua função

Médico
- realiza teleconsulta
- acessa informações clínicas
- revisa rascunhos
- aprova orientações

Administrador
- gerencia unidades e configurações
```

Cada ação relevante deve estar associada ao profissional responsável.

---

## 17. Escopo sugerido para o MVP

Para o MVP:

### Paciente

- sem criação de conta;
- identificação antes do atendimento;
- telefone/e-mail;
- escolha de canal preferido;
- consentimento;
- token de episódio;
- acesso às orientações por link.

### Profissional

- login simples;
- controle por perfil;
- aprovação das orientações;
- registro no log.

### Comunicação

Para a demonstração, não é obrigatório integrar imediatamente uma API real de WhatsApp.

Pode ser demonstrado:

```text
Orientação aprovada

↓

"Mensagem enviada ao WhatsApp"

↓

Exibir mensagem simulada

↓

Paciente abre link real
```

Posteriormente pode ser integrada uma API oficial de comunicação.

---

## 18. Evolução para produção

Em produção, devem ser avaliados:

1. autenticação por OTP;
2. integração com provedor oficial de WhatsApp;
3. serviço de e-mail institucional;
4. política de validade dos links;
5. revogação de tokens;
6. criptografia;
7. política de retenção;
8. controle de acesso;
9. integração com prontuário/SRES;
10. registro de consentimentos;
11. auditoria de acessos;
12. proteção contra tentativa de acesso indevido.

---

## 19. Princípio da solução

O objetivo é evitar que a necessidade de criar uma conta seja mais uma barreira para acessar a APS.

O modelo proposto é:

> **Paciente se identifica para o atendimento, mas não precisa criar uma conta tradicional.**

E:

> **WhatsApp ou e-mail avisam que existe uma nova informação, enquanto o conteúdo clínico permanece dentro do ambiente seguro do AcolheAPS.**

Fluxo resumido:

```text
Identificação
      ↓
Atendimento
      ↓
Orientação aprovada pelo profissional
      ↓
WhatsApp/e-mail
      ↓
Link temporário
      ↓
Verificação
      ↓
Orientação
      ↓
Acompanhamento
```

Esse modelo reduz atrito para o paciente, mantém a possibilidade de continuidade do cuidado e permite adicionar mecanismos mais fortes de autenticação e integração institucional posteriormente.