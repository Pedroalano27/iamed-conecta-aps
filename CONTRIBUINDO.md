# Como contribuir com o AcolheAPS (até o congelamento de sábado 05/12, 9h)

## Branches
| Branch | Para quê |
|---|---|
| `main` | Versão entregue. Recebe a `dev` no sábado, 7h. Ninguém commita direto. |
| `dev` | **Base de trabalho de todo mundo.** Só recebe PR revisado. |
| `agentes/rodadas` | Onde os agentes (Codex e Antigravity) salvam as rodadas, cada uma com os testes verdes. Entra na `dev` em **lotes** (PR "Lote dd/mm hh"), depois da revisão do Claude. |
| `<nome>/<tarefa>` | A sua branch. Ex.: `eduardo/teste-celular`. |

## Passo a passo (pessoas do time)
1. Atualize e crie a sua branch **a partir da `dev`**:

```powershell
git fetch origin
```

```powershell
git switch -c eduardo/minha-tarefa origin/dev
```

2. Antes de mexer, leia `trabalho/agentes/REGRAS_COMUNS.md`. Ali estão:
   - quem é dono de cada arquivo (quatro agentes trabalham em quase tudo à noite);
   - as regras clínicas protegidas;
   - os testes obrigatórios.

3. Rode os testes na pasta `base` (pytest, `contratos.py` e `fluxos.cjs`, como está em `REGRAS_COMUNS.md`).

4. Abra o PR **para a `dev`**. O Claude revisa e faz o merge.

5. Prefira tarefas com fronteira clara, para não colidir com os agentes:
   - teste do fluxo inteiro no celular;
   - entregáveis (vídeo, resumo executivo, RIPD);
   - uma tela combinada antes.

## Nunca
- Commitar `base/.env` (chaves) nem dado real de paciente. Só dados sintéticos.
- Mexer em `base/configs/triagem_has.yaml` / `acolhe_has.yaml` sem o OK do João Pedro (Godoy).

## Rodar local
Precisa do seu próprio `base/.env`. As chaves não vão pelo git; peça ao Pedro os nomes das variáveis e use as suas chaves. O PIN de demonstração da equipe é `ACOLHE_DEMO_PIN`, padrão 2026. Sem o modelo do filtro de nomes (NER, fora do git), o app avisa "filtro de nomes fora do ar". Isso é esperado na sua máquina.
