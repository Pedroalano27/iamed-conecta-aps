# Plano de Resposta a Incidentes de Segurança e Privacidade (1 página)

> **Base normativa:** LGPD (Lei nº 13.709/2018, art. 48) e **Resolução CD/ANPD nº 15/2024** (*Regulamento de Comunicação de Incidente de Segurança*, acesso em 04/12/2026).  
> **Escopo:** protocolo operacional do AcolheAPS para um piloto municipal na APS do SUS (no protótipo atual trafegam apenas dados sintéticos).

---

## 1. Quando acionar (critério de relevância — Res. CD/ANPD nº 15/2024, art. 5º)
Qualquer evento confirmado ou suspeito que afete confidencialidade, integridade ou disponibilidade de dados pessoais com potencial de **risco ou dano relevante** aos titulares. Como o AcolheAPS trata **dados sensíveis de saúde** e **dados de idosos**, qualquer vazamento, acesso indevido entre UBS, falha de mascaramento antes do LLM ou adulteração de log aciona este plano.

## 2. Prazos legais obrigatórios
| Marco | Prazo (Res. CD/ANPD nº 15/2024) | Observação |
|---|---|---|
| **Comunicação à ANPD e aos titulares** | **3 dias úteis** a partir da ciência pelo Controlador | Regra geral (município / poder público). Agentes de pequeno porte têm prazo em dobro, mas em saúde pública adota-se 3 dias úteis |
| **Complementação de informações** | **20 dias úteis** a partir da comunicação inicial | Caso a investigação forense ainda esteja em curso no 3º dia útil |
| **Registro interno do incidente** | **Imediato** (mantido por no mínimo 5 anos) | Mesmo para incidentes sem risco relevante |

## 3. Quem faz o quê (cadeia de comando)
| Fase | Responsável | Ações imediatas |
|---|---|---|
| **1. Detecção e Contenção (0–2h)** | **Operador técnico (AcolheAPS / TI do município)** | Isolar o componente afetado; revogar sessões ativas (`/api/logout` / rotação de segredos e PIN/SSO); se envolver LLM, desligar provedor externo (`LLM_PROVIDER=ollama` ou modo manual); preservar evidências sem sobrescrever logs. |
| **2. Perícia e Classificação (2–12h)** | **Operador técnico + Encarregado (DPO)** | Executar verificação de integridade da trilha de auditoria (`GET /api/auditoria` / `audit.verificar_integridade()`); delimitar UBS, período, volume de atendimentos e categorias de dados afetados; verificar se houve envio sem NER (`ner_indisponivel`). |
| **3. Decisão e Notificação (até 3 dias úteis)** | **Controlador (Secretaria Municipal de Saúde) + DPO** | Formalizar comunicação à ANPD (portal oficial) e aos titulares afetados em linguagem clara (quais dados foram afetados, riscos, medidas de contenção e canal da UBS para orientação). |
| **4. Erradicação e Lições Aprendidas (até 20 dias úteis)** | **Operador técnico + DPO + Equipe Clínica** | Corrigir a causa raiz com teste automatizado de regressão, atualizar o RIPD (`RIPD_simplificado.md`) e enviar o relatório complementar à ANPD se aplicável. |

## 4. Como a arquitetura do AcolheAPS ajuda na resposta forense
- **Cadeia de hash SHA-256 (`base/app/audit.py`):** cada linha de `audit.jsonl` inclui o `hash_anterior` e o `hash` do próprio registro. `audit.verificar_integridade()` detecta imediatamente se alguém apagou ou alterou uma linha histórica.
- **Zero conteúdo clínico na auditoria:** mesmo que o log de auditoria seja exposto ou compartilhado na investigação pericial, ele contém apenas metadados (evento, autor, horário, ID do caso e hashes) — não expõe relato, sintomas nem identificação completa.
- **Minimização de superfície:** áudios da teleconsulta existem apenas em RAM (`del audio` após ASR), tokens do paciente são armazenados apenas como hash SHA-256 (`EPISODIOS`) com validade de 7 dias, e o isolamento multi-UBS restringe o raio de impacto à unidade afetada.
