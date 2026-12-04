# AcolheAPS — três casos em replay para o vídeo

Use uma instância local só para a gravação, na porta **8781**, com banco em memória. As respostas vêm das gravações sintéticas já versionadas em [`base/data/demo_cache`](../../../base/data/demo_cache/). Mantenha a indicação de simulação na tela quando mostrar a transcrição preparada.

## Iniciar a instância

Abra um PowerShell na raiz do projeto e execute o bloco abaixo. O app usa só o cache versionado, com a configuração local de segredos desabilitada e a auditoria em um arquivo temporário separado. Use apenas os casos fictícios do roteiro.

```powershell
Set-Location base
$env:PYTHON_DOTENV_DISABLED = '1'
$env:LLM_PROVIDER = 'replay'
$env:LLM_RECORD = '0'
$env:LLM_RECORD_ORIENTACOES = '0'
$env:PII_NER_URL = ''
$env:PII_EXIGIR_NER = '0'
$env:ACOLHE_DB = ':memory:'
$env:ACOLHE_AUDIT = Join-Path ([IO.Path]::GetTempPath()) ('acolhe-video-' + [guid]::NewGuid().ToString('N') + '.jsonl')
$env:ACOLHE_LEMBRETES_AUTO = '0'
$env:ACOLHE_USO_IA = '0'
$env:ACOLHE_DEMO_PIN = '2026'
$env:ACOLHE_PUBLIC_URL = ''
@'
from app import llm, main
import uvicorn

llm.CACHE = llm.DEMO_CACHE
uvicorn.run(main.app, host="127.0.0.1", port=8781, access_log=False)
'@ | & './.venv/Scripts/python.exe' -B -
```

## Preparar os três casos

Depois que o servidor estiver pronto, execute este bloco uma vez em outro PowerShell na raiz. Ele usa as entradas exatas de **Carregar demo** e imprime os links de cada caso e do respectivo paciente. Abra a página da equipe e entre como **Médico**, PIN local de demonstração `2026`, na UBS padrão. Abra os links do paciente em uma janela privada.

```powershell
Set-Location base
$env:PYTHON_DOTENV_DISABLED = '1'
@'
import httpx
from tools.gravar_demo import CASOS, corpo

with httpx.Client(base_url="http://127.0.0.1:8781", trust_env=False) as cliente:
    perguntas = cliente.get("/api/acolhe/perguntas").raise_for_status().json()
    print(f"Equipe: {cliente.base_url}static/acolhe/index.html")
    for nome, indice, prioridade in [("A - Antonio", 3, "programado"),
                                     ("B - Maria", 2, "imediato"),
                                     ("C - Lucia", 0, "no_dia")]:
        dados = corpo(CASOS[indice], list(perguntas["alarmes"]))
        caso = cliente.post("/api/acolhe/entrada", json=dados).raise_for_status().json()
        if caso["erro_ia"] or caso["prioridade"] != prioridade:
            raise SystemExit(f"{nome}: resultado diferente do esperado. Confira a instancia de replay.")
        print(f"{nome}: {cliente.base_url}static/acolhe/caso.html?id={caso['id']}")
        print(f"  Meu atendimento: {cliente.base_url}static/acolhe/cuidado.html#{caso['token_paciente']}")
'@ | & './.venv/Scripts/python.exe' -B -
```

## Gravar as cenas

1. **Antônio, renovação de receita.** Na revisão, mostre a pressão `130x80`, a prioridade **Programado** e a indicação **Elegível para teleconsulta**. Entre em **Abrir teleconsulta e orientações** e clique em **Abrir sala de vídeo**. Use o link de Antônio se a cena mostrar a entrada do paciente. A abertura da sala está verificada por API. Áudio e vídeo entre navegadores precisam de ensaio à parte.
2. **Maria, dor no peito.** Abra o **Meu atendimento** da Maria para mostrar **Ligue 192 agora**. No painel médico do mesmo caso, mostre a restrição da sala. O alarme do formulário define o 192 antes da leitura do relato pela IA.
3. **Lúcia, pós-atendimento presencial.** Abra **Abrir painel de teleconsulta** pela revisão para usar o editor de orientações. Em **Notas manuais e transcrição alternativa**, expanda **Sem chamada de vídeo? Usar uma conversa de exemplo**, carregue a conversa de exemplo, marque a concordância encenada e deixe as notas vazias. Clique em **Gerar rascunho de orientações**. Confira os trechos de retorno e sinais de alerta. O exame inaudível aparece como pendência. Use no texto final os trechos confirmados de retorno e alerta, omita o exame por falta de confirmação e mantenha a orientação de ligar 192. Marque a declaração de revisão integral, clique em **Aprovar** e depois em **Publicar no Meu atendimento**. Combine um check-in para três dias à frente. Abra ou atualize o link da Lúcia para mostrar a orientação publicada. Na cena «3 dias depois», clique em **Piorei** e atualize a **Fila** da equipe. O mesmo caso reaparece como **Prioritário**, com o registro de piora. O check-in pode ser respondido na hora do ensaio, sem mudar o relógio.

Use a conversa de exemplo apenas com o caso da Lúcia. O replay encontra a gravação pela transcrição e pelas notas exatas. Os nomes dos casos são fictícios. Ao terminar, pressione `Ctrl+C` na janela do servidor. Um novo processo começa com a fila vazia.
