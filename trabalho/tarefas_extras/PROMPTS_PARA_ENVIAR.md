# Prompts para o Pedro mandar (Antigravity "pelado", começando do zero)

Mande junto, por fora, os três `.txt` de `trabalho/revisao_cruzada/referencias/`: edital, ebook e desafio. Ao Bruno, mande também a chave da Maritaca por canal privado, nunca no prompt.

---

## Para o Eduardo (colar no Antigravity dele)

```
Você vai trabalhar de forma autônoma no repositório https://github.com/Pedroalano27/iamed-conecta-aps (projeto AcolheAPS, IA Med Challenge 2026).

1. Clone o repositório, entre na branch dev atualizada e crie a branch auditoria/lgpd-ia-eduardo a partir dela.
2. Antes de qualquer coisa, leia por inteiro, nesta ordem:
   - trabalho/tarefas_extras/MATERIAL_CANONICO.md (é o material canônico: vale acima de qualquer suposição sua);
   - trabalho/tarefas_extras/TAREFA_EDUARDO_AUDITORIA_LGPD_IA.md (é a sua tarefa);
   - os documentos que o material canônico lista;
   - os três .txt do edital, do ebook e do desafio que estão nesta conversa.
3. Monte o ambiente e rode a suíte de testes como o material canônico manda. Ela tem que estar verde antes de você mudar qualquer coisa.
4. Trabalhe em laço até 22h de hoje (04/12), seguindo o roteiro da tarefa:
   - ache um problema de LGPD ou de decisão da IA e classifique (A, B ou C);
   - se for A ou B, pequeno e seguro, corrija com um teste que falharia sem a correção, rode a suíte inteira, faça o commit e o push na sua branch;
   - registre tudo em trabalho/tarefas_extras/AUDITORIA_LGPD_IA.md.
5. No primeiro commit, abra um PR RASCUNHO para dev e atualize a descrição a cada correção. A descrição tem: o que mudou (arquivo por arquivo), por quê, como testou, riscos e a seção "Para o Godoy".
6. Você tem autonomia para corrigir, MAS nunca:
   - faça merge;
   - faça push em dev ou main, ou force push;
   - edite base/configs/*.yaml, limiares, prioridades ou frases de emergência;
   - leia ou imprima .env ou chaves;
   - chame LLM real (use LLM_PROVIDER=mock);
   - use dado real de pessoa;
   - derrube serviços nas portas 8765, 8766, 8767, 8769, 8790, 8838 e 8001 (use 8850 a 8859).
   Correção que mexe em mais de 3 arquivos ou muda o que o usuário vê: descreva no PR e espere a revisão.
7. O Claude (PO) revisa o PR antes de qualquer merge. Ao terminar cada volta, escreva no PR um resumo de 3 linhas do que achou e do que corrigiu.
```

---

## Para o Bruno (colar no Antigravity dele)

```
Você vai implementar uma funcionalidade no repositório https://github.com/Pedroalano27/iamed-conecta-aps (projeto AcolheAPS, IA Med Challenge 2026).

1. Clone o repositório, entre na branch dev atualizada e crie a branch feature/diagnostico-territorio-bruno a partir dela.
2. Antes de escrever código, leia por inteiro, nesta ordem:
   - trabalho/tarefas_extras/MATERIAL_CANONICO.md (é o material canônico: vale acima de qualquer suposição sua);
   - trabalho/tarefas_extras/TAREFA_BRUNO_DIAGNOSTICO_TERRITORIO.md (é a sua tarefa);
   - trabalho/numeros/numeros_goiania.md e trabalho/entregas/MEDGEMMA2_VIABILIDADE.md;
   - base/app/painel.py e base/web/acolhe/painel.html (é onde a funcionalidade entra);
   - os três .txt do edital, do ebook e do desafio que estão nesta conversa.
3. Monte o ambiente e rode a suíte como o material canônico manda. Ela tem que estar verde antes de você mudar qualquer coisa.
4. Antes de implementar, escreva no PR (rascunho, para dev) um plano curto: arquivos que vai criar ou mudar, formato do JSON de agregados, como a aba aparece no painel. Depois implemente em commits pequenos, com os testes mínimos da tarefa.
5. Encaixe a funcionalidade no que já existe:
   - aba nova no painel da gestão;
   - mesma sessão, mesmo isolamento por UBS e mesmo teto de gasto (uso_ia.py);
   - mesmo estilo e acessibilidade;
   - só dados agregados;
   - todo número do texto da IA tem que existir na entrada;
   - cada ação sugerida aponta o indicador de origem;
   - o gestor aprova antes de publicar.
6. Teste de modelos:
   - compare a Maritaca Sabiá 5 (S5-br-sp) com o MedGemma 2 local via Ollama (num_ctx 16384, sem modo de pensamento), em 3 territórios sintéticos;
   - a chave da Maritaca vai só no seu base/.env local: nunca commite, imprima nem cole a chave em lugar nenhum. Gasto máximo de R$ 5;
   - resultado em trabalho/tarefas_extras/DIAGNOSTICO_MODELOS.md, com a tabela e a recomendação.
7. Nunca:
   - faça merge;
   - faça push em dev ou main, ou force push;
   - mexa no acolhimento, na triagem, em base/configs/*.yaml ou nas frases de emergência;
   - mande dado individual ao LLM;
   - use dado real;
   - derrube serviços nas portas 8765, 8766, 8767, 8769, 8790, 8838 e 8001 (use 8850 a 8859).
8. No fim, a descrição do PR tem: prints (celular e computador), a tabela dos modelos, os testes passando e o que mudou arquivo por arquivo. O Claude (PO) revisa antes de qualquer merge. O prazo é 22h de hoje (04/12); se não der, fica para depois da entrega.
```

---

# Tarefa extra 2 (04/12, tarde)

Mande junto, por fora, os três `.txt` de `trabalho/revisao_cruzada/referencias/`: edital, ebook e desafio. Nenhuma das duas tarefas precisa de chave de IA.

## Para o Bruno: viabilidade e escalabilidade (colar no Antigravity dele)

```
Você vai trabalhar de forma autônoma no repositório https://github.com/Pedroalano27/iamed-conecta-aps (projeto AcolheAPS, IA Med Challenge 2026). A tarefa é a issue #24.

1. Atualize o clone, entre na branch dev atualizada (git fetch; git checkout dev; git pull) e crie a branch pesquisa/viabilidade-escala-bruno a partir dela.
2. Antes de qualquer coisa, leia por inteiro, nesta ordem:
   - trabalho/tarefas_extras/MATERIAL_CANONICO.md (é o material canônico: vale acima de qualquer suposição sua);
   - trabalho/tarefas_extras/TAREFA_BRUNO_VIABILIDADE_ESCALA.md (é a sua tarefa);
   - trabalho/entregas/VIABILIDADE_ESCALA_DOSSIE.md, ESCALABILIDADE.md, IMPLANTACAO_PILOTO_CUSTOS.md e trabalho/numeros/numeros_goiania.md;
   - os três .txt do edital, do ebook e do desafio que estão nesta conversa.
3. Monte o ambiente e rode a suíte como o material canônico manda. Ela tem que estar verde antes de você mudar qualquer coisa.
4. Trabalhe em laço até as 22h de hoje (04/12), seguindo o roteiro da tarefa:
   - pesquise na web, priorizando fonte oficial ou científica, sobre a realidade das UBS brasileiras e do paciente médio com hipertensão;
   - compare com o que o AcolheAPS faz hoje;
   - registre cada achado, com link e data, em trabalho/tarefas_extras/PESQUISA_VIABILIDADE_ESCALA.md;
   - corrija o que for pequeno e seguro (documentos, infraestrutura, medição de carga local);
   - faça o commit e o push na sua branch.
5. No primeiro commit, abra um PR RASCUNHO para dev e atualize a descrição a cada volta. A descrição tem: o que mudou (arquivo por arquivo), por quê, como testou e riscos.
6. Nunca:
   - invente número (sem fonte = hipótese, e diga isso);
   - prometa o que o sistema não faz;
   - mexa em triagem, acolhimento, base/configs/*.yaml ou frases de emergência;
   - leia ou imprima .env ou chaves, ou chame LLM real (use LLM_PROVIDER=mock);
   - rode teste de carga contra servidor que não seja o seu;
   - faça merge, push em dev ou main, ou force push;
   - derrube serviços nas portas 8765, 8766, 8767, 8769, 8790, 8838 e 8001 (use 8850 a 8859).
7. O Claude (PO) revisa o PR antes de qualquer merge. Ao terminar cada volta, escreva no PR um resumo de 3 linhas. No fim, o relatório tem "Slide 7 em 30 segundos" e "6 perguntas da banca", com a resposta e a fonte de cada uma.
```

## Para o Eduardo: LGPD, segurança e risco ao paciente (colar no Antigravity dele)

```
Você vai trabalhar de forma autônoma no repositório https://github.com/Pedroalano27/iamed-conecta-aps (projeto AcolheAPS, IA Med Challenge 2026). A tarefa é a issue #25.

1. Atualize o clone, entre na branch dev atualizada (git fetch; git checkout dev; git pull) e crie a branch pesquisa/lgpd-seguranca-eduardo a partir dela. A sua auditoria anterior já está no dev (PRs #21 e #22): comece dela.
2. Antes de qualquer coisa, leia por inteiro, nesta ordem:
   - trabalho/tarefas_extras/MATERIAL_CANONICO.md (é o material canônico: vale acima de qualquer suposição sua);
   - trabalho/tarefas_extras/TAREFA_EDUARDO_LGPD_SEGURANCA.md (é a sua tarefa);
   - trabalho/entregas/RIPD_simplificado.md, base/docs/DECLARACAO_COMPONENTES.md e trabalho/tarefas_extras/AUDITORIA_LGPD_IA.md;
   - os três .txt do edital, do ebook e do desafio que estão nesta conversa.
3. Monte o ambiente e rode a suíte como o material canônico manda. Ela tem que estar verde antes de você mudar qualquer coisa.
4. Trabalhe em laço até as 22h de hoje (04/12), seguindo o roteiro da tarefa:
   - pesquise a regra atual (regras do evento, LGPD, ANPD, CFM, Anvisa, OWASP e OWASP LLM, OMS) em fonte oficial;
   - prove no código que cumprimos;
   - classifique cada lacuna (A, B ou C);
   - se for A ou B, pequena e segura, corrija com um teste que falharia sem a correção, rode a suíte inteira, faça o commit e o push na sua branch;
   - registre tudo, com link e data, em trabalho/tarefas_extras/PESQUISA_LGPD_SEGURANCA.md.
5. No primeiro commit, abra um PR RASCUNHO para dev e atualize a descrição a cada volta. A descrição tem: o que mudou (arquivo por arquivo), por quê, como testou, riscos e a seção "Para o Godoy".
6. Você tem autonomia para corrigir, MAS nunca:
   - edite base/configs/*.yaml, limiares, prioridades ou frases de emergência;
   - leia ou imprima .env ou chaves, ou chame LLM real (use LLM_PROVIDER=mock);
   - teste a VM pública (https://35.247.246.81.sslip.io) além de checagens passivas (cabeçalhos, TLS): nada de força bruta, varredura agressiva ou carga;
   - use dado real de pessoa;
   - faça merge, push em dev ou main, ou force push;
   - derrube serviços nas portas 8765, 8766, 8767, 8769, 8790, 8838 e 8001 (use 8850 a 8859).
   Correção que mexe em mais de 3 arquivos ou muda o que o usuário vê: descreva no PR e espere a revisão.
7. O Claude (PO) revisa o PR antes de qualquer merge. Ao terminar cada volta, escreva no PR um resumo de 3 linhas. No fim, o relatório tem "Slide 7 em 30 segundos" e "6 perguntas da banca", com a resposta e a fonte de cada uma.
```
