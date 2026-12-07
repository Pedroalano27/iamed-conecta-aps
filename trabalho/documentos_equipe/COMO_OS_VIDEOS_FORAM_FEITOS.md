# Como os Vídeos de Demonstração do AcolheAPS Foram Produzidos

Este documento registra todo o processo técnico, editorial e de controle de qualidade usado para produzir os dois vídeos oficiais de demonstração do **AcolheAPS (IA Med Challenge 2026)** em formato **Video-as-Code** — 100% reproduzível, com telas reais da aplicação, zero edição manual destrutiva e isolamento completo do repositório principal.

---

## 1. Entregas Produzidas

Ambas as versões têm exatamente **1 minuto e 58 segundos (`118.000 s`)**, resolução **Full HD (`1920×1080`)**, **`30 FPS`**, vídeo **H.264 (`yuv420p`, `CRF 20`)** e áudio **AAC `48 kHz` estéreo** normalizado no padrão de transmissão **EBU R128 (`-16 LUFS`)**:

| Versão | Arquivo final | Legenda externa (`.srt`) | Proposta editorial |
| :--- | :--- | :--- | :--- |
| **Oficial** | `entrega\AcolheAPS_Demonstracao.mp4` (`59,4 MB`) | `legendas\AcolheAPS_Demonstracao.srt` (`31 blocos`) | Roteiro descritivo oficial, fiel linha a linha ao script aprovado pela equipe, narrado com `pt-BR-ThalitaMultilingualNeural`. |
| **Day in the Life** | `entrega\AcolheAPS_Demonstracao_DayInTheLife.mp4` (`59,4 MB`) | `legendas\AcolheAPS_Demonstracao_DayInTheLife.srt` (`30 blocos`) | Mesmas telas reais da aplicação, mas narradas como a jornada contínua da **Dona Maria Helena** (e contraste de emergência 192 do **Seu Carlos**), com cartões laterais alinhados à história. |

---

## 2. Arquitetura Geral da Pipeline ("Video-as-Code")

Em vez de gravar a tela manualmente e montar cortes em um editor tradicional (onde qualquer mudança de frase, voz ou tela obrigaria a refazer tudo à mão), o vídeo foi estruturado como um **pipeline de código em 5 estágios**:

```mermaid
flowchart LR
    A["Snapshot isolado<br/>origin/dev (579594f)"] --> B["Servidor efêmero<br/>demo_server_v2.py<br/>(porta 8853, :memory:)"]
    B --> C["Captura automatizada<br/>capturar_cenas.mjs<br/>(Playwright + Chrome)"]
    C --> D["Recorte e normalização<br/>FFmpeg 30 FPS / -g 30"]
    E["Roteiros oficial e<br/>Day in the Life"] --> F["Narração + Legendas<br/>gerar_narracao.py<br/>(edge-tts + -16 LUFS)"]
    D --> G["Composição HTML/GSAP<br/>montar_composicao.py<br/>(index.html 1920×1080)"]
    F --> G
    H["Slot 10s opcional<br/>teleconsulta_real_godoy.mp4"] -.-> G
    G --> I["Render determinístico<br/>HyperFrames 0.10.15<br/>(8 workers, PNG)"]
    I --> J["QA Técnico + Visual<br/>ffprobe, volumedetect<br/>e inspeção de frames"]
```

---

## 3. Stack e Ferramentas Utilizadas

| Componente | Ferramenta e versão exata | Papel na produção |
| :--- | :--- | :--- |
| **Runtime JS** | Node.js `v24.18.0` | Execução da captura Playwright e do CLI do HyperFrames. |
| **Automação e gravação de tela** | `playwright-core 1.65.2` + Google Chrome local | Navegação real pela interface do AcolheAPS em viewports de celular (`412×880`) e desktop (`1366×768`), gravando vídeo nativo (`.webm`). |
| **Motor de composição e render** | `hyperframes 0.10.15` (licença `Apache-2.0`, telemetria desativada) + `GSAP 3.15.0` | Renderização frame a frame (`3.540 frames`) de uma página HTML/CSS/GSAP em `1920×1080` com animações suaves, moldura de celular, cartões laterais, legendas e mixagem de áudio. |
| **Síntese de voz (TTS)** | `edge-tts 7.4.2` (Python venv isolado `.venv_audio`) | Geração das faixas de narração em português brasileiro (`pt-BR-ThalitaMultilingualNeural`). |
| **Processamento de vídeo/áudio** | `FFmpeg / FFprobe 9.0.2` | Recorte com precisão de milissegundos, compensação de offset de WebM, normalização `loudnorm` (`-16 LUFS`), detecção de volume (`volumedetect`) e extração de frames de QA. |
| **Aplicação gravada** | Snapshot somente-leitura do AcolheAPS (`origin/dev`, commit `579594f`) | Backend FastAPI real + frontend real (`index.html`, `paciente.html`, `fila.html`, `caso.html`, `teleconsulta.html`, `cuidado.html`, `acompanhamento.html`, `painel.html`) + módulo `longitudinal.py`. |

---

## 4. Etapa a Etapa de Como Tudo Foi Construído

### Etapa 1 — Isolamento seguro do ambiente e dados 100% sintéticos (`scripts/demo_server_v2.py`)

Para garantir **zero impacto no repositório Git do MVP** e **zero custo ou vazamento de credenciais**, foi criada uma pasta independente em `producao_video_acolheaps\`:

1. **Snapshot isolado (`app_snapshot\base\`):** cópia limpa da pasta `base\` da branch `origin/dev` (commit `579594f`, já incluindo o módulo `base/app/longitudinal.py` com gráfico SVG de pressão arterial, plano acompanhável e retorno automático à fila em caso de piora).
2. **Servidor efêmero em memória (`demo_server_v2.py`):**
   - Sobe na porta **`8853`** (fora das portas reservadas do time);
   - Força `ACOLHE_DB=":memory:"`, `PYTHON_DOTENV_DISABLED="1"`, `LLM_PROVIDER="mock"` e `ACOLHE_USO_IA="0"` — portanto nunca lê `.env`, nunca chama LLM externo e nunca grava em disco;
   - Executa as **regras determinísticas reais** do AcolheAPS (triagem, bloqueio de emergência 192 antes de qualquer IA, mascaramento de PII, trava de aprovação quando há `[PENDENTE`, isolamento multi-UBS, trilha de auditoria com hash encadeado e cálculo longitudinal de PA);
   - Injeta um **replay determinístico** para transcrição e rascunhos da teleconsulta alinhado ao roteiro clínico (ex.: *"Doutor, às vezes eu esqueço de medir minha pressão em casa"* → losartana 50 mg, medição 2×/semana, retorno em 30 dias, sinais de alarme 192 e uma pendência real `[PENDENTE: ...]` que bloqueia a aprovação até o médico revisar).
3. **Dados exclusivamente fictícios:** todos os nomes, telefones e relatos são sintéticos (*Maria Helena Teste*, *Carlos Alberto Teste*, *José Augusto Teste*, *Antônia Silva Teste*, *UBS Demo Centro* e *UBS Demo Norte*), e todas as cenas exibem o selo explícito `Protótipo · Dados sintéticos · Replay/Simulação`.

---

### Etapa 2 — Captura automatizada das 15 cenas reais (`scripts/capturar_cenas.mjs`)

Em vez de depender de cliques manuais sujeitos a erro de timing, o script `capturar_cenas.mjs` controla o Chrome real via Playwright em **5 sessões gravadas** (3 em viewport mobile `412×880` e 2 em desktop `1366×768`):

- **Cursor visual e ritmo humano:** injeta um ponteiro circular translúcido (`#0f766e`) que se move suavemente até cada botão, pulsa no clique, digita textos letra a letra (`smoothType`) e rola a página gradualmente (`smoothScroll`).
- **Marcação exata de timestamps:** cada cena registra início e fim no manifesto `capturas_brutas\manifest_cenas.json`. Como o gravador `.webm` do Playwright possui pequena latência de inicialização, o estágio seguinte mede a duração real de cada `.webm` via `ffprobe` e calcula o offset exato (`offset = max_end - duracao_real`) para que nenhum corte comece atrasado ou adiantado.

**Mapa completo das 15 cenas gravadas (`118.0 s` totais):**

| Bloco | Janela | Duração | Layout | O que é capturado na tela real do AcolheAPS |
| :--- | :--- | :---: | :--- | :--- |
| **C01** | `00:00–00:04` | `4.0 s` | Celular | Página inicial, seleção da `UBS Demo Centro` e entrada do paciente sem login. |
| **C02** | `00:04–00:15` | `11.0 s` | Celular | Consentimento, escolha entre falar/digitar/ajuda (familiar ou ACS), identificação de Maria Helena, perguntas rápidas, conversa guiada por IA e PA `130x80`. |
| **C03** | `00:15–00:22` | `7.0 s` | Celular | Extração de fatos clínicos estruturados, clique real em **Confirmar** e geração do link *Meu atendimento*. |
| **C04** | `00:22–00:27` | `5.0 s` | Celular | Sessão separada com outro paciente (*Carlos Alberto Teste*) marcando dor no peito → tela vermelha imediata **Ligue 192 agora**, independente da IA. |
| **C05** | `00:27–00:38` | `11.0 s` | Desktop | Fila priorizada da UBS, evidências grifadas no relato, lacunas destacadas, revisão humana pela enfermagem e elegibilidade para teleconsulta. |
| **C06** | `00:38–00:45` | `7.0 s` | Desktop | Entrada pelo link do paciente, sala de espera, admissão pelo médico e dupla autorização para iniciar transcrição. |
| **C07** | `00:45–00:55` | `10.0 s` | Desktop | **Slot de 10 s sem narração externa**, preparado para receber a gravação real do médico (Godoy) + paciente simulado com áudio original. |
| **C08** | `00:55–01:07` | `12.0 s` | Desktop | Encerramento da teleconsulta, processamento automático da transcrição, geração do resumo clínico e orientações, e clique na **evidência** destacando a fala do médico. |
| **C09** | `01:07–01:18` | `11.0 s` | Desktop | Botão de aprovação travado por `[PENDENTE`, edição real pelo médico removendo a pendência, liberação/aprovação das orientações e exportação em formato **SOAP** para o e-SUS PEC. |
| **C10** | `01:18–01:27` | `9.0 s` | Celular | Orientações aprovadas, plano de cuidado acompanhável (gerado/aprovado via API real `longitudinal.py`) e lembretes agendados no celular do paciente. |
| **C11a + C11b** | `01:27–01:35` | `5.2 + 2.8 s` | Celular → Desktop | Registro domiciliar de PA `132x82` + marcação de tarefa como **Feito** (`C11a`), seguido de corte para o **gráfico SVG real de evolução da PA** (`C11b`). |
| **C12a + C12b** | `01:35–01:42` | `4.0 + 3.0 s` | Celular → Desktop | Registro de PA crítica `184x116` + check-in **Piorei** disparando alerta vermelho (`C12a`), e retorno automático de Maria Helena à fila da UBS como **Prioritário** (`C12b`). |
| **C13** | `01:42–01:49` | `7.0 s` | Desktop | Acompanhamento por exceção (filtro *"Precisa de atenção"*) + abertura do caso com resumo longitudinal e gráfico SVG da curva de PA (`138→134→142→132→184`). |
| **C14** | `01:49–01:56` | `7.0 s` | Desktop | Painel de gestão da UBS → aba **Diagnóstico do Território** (apenas dados agregados) → troca para `UBS Demo Norte` provando isolamento multi-UBS. |
| **C15** | `01:56–01:58` | `2.0 s` | Card final | Encerramento oficial: *AcolheAPS — A IA organiza. O profissional decide. O cuidado continua.* |

---

### Etapa 3 — Narração natural, Storytelling e Legendas (`scripts/gerar_narracao.py`)

1. **Escolha da voz:**
   - O primeiro teste usou `pt-BR-AntonioNeural` (com aceleração de até `+18%` em cenas apertadas), o que soou artificial.
   - Foram geradas amostras comparativas em `narracao\amostras_vozes\` (`pt-BR-ThalitaMultilingualNeural`, `pt-BR-FranciscaNeural` e `en-US-AndrewMultilingualNeural`).
   - A escolhida foi **`pt-BR-ThalitaMultilingualNeural`** (modelo Multilingual HD nativo em `pt-BR`).
2. **Controle fino de ritmo e volume:**
   - Para cada cena, o script tenta primeiro a velocidade **`+0%`** (100% natural). Só incrementa suavemente (`+3%`, `+6%`, ..., até `+15%`) caso o áudio ultrapasse a janela (`dur - 0.28s`).
   - O FFmpeg remove silêncios nas pontas (`silenceremove`), aplica `atempo` apenas em último caso e normaliza cada faixa em **EBU R128 (`loudnorm=I=-16:TP=-1.5:LRA=9`, `48 kHz`, estéreo, `192 kbps`)**.
   - Resultado: **10 de 13 cenas** na versão Oficial rodam em `+0%`, e **11 de 13 cenas** na versão *Day in the Life* rodam entre `+0%` e `+3%` (`atempo=1.00x`).
3. **Aplicação de storytelling na segunda versão (`--versao day_in_the_life`):**
   - Com base no material *9 Problem Slides Archetypes* (`pitchdeckinspo.com`), aplicamos **duas técnicas sem adicionar slides e mantendo 100% de tela do produto**:
     - **Arquétipo 8 (*A day in the life of our customer*):** narração centrada em uma paciente concreta (**Dona Maria Helena**, já presente nas telas gravadas) do pedido de renovação de receita até o alerta de pressão `184×116`, contrastando com **Seu Carlos** no fluxo de emergência 192.
     - **Arquétipo 5 (*The user journey is broken*) em micro-contrastes:** inseridos de forma orgânica nas transições (*"sem enfrentar fila"*, *"o médico não perde tempo digitando do zero"*, *"sem esperar ela parar na UPA"*).
4. **Quebra inteligente de legendas (`.srt` + HTML):**
   - O algoritmo `split_caption_lines(max_chars=72)` divide frases longas buscando equilíbrio visual, priorizando quebras após `.`, `:`, `—` e `,`, e aplicando penalidade alta para nunca encerrar um bloco em conectivos/artigos soltos (`"e"`, `"de"`, `"a"`, `"um"`, `"para"`, etc.).
   - Os tempos de cada sub-bloco são distribuídos proporcionalmente ao número de caracteres sobre a duração real medida via `ffprobe` do áudio daquela cena.

---

### Etapa 4 — Composição Visual e Renderização (`scripts/montar_composicao.py` + HyperFrames)

1. **Normalização dos clipes de vídeo (`cut_and_normalize_clip`):**
   - Cada recorte é re-encodado para `H.264` `30 FPS` com **keyframe a cada 1 segundo (`-g 30 -keyint_min 30`)** para busca exata de frames pelo compositor.
   - Se a captura bruta for ligeiramente mais curta que a janela, o filtro `tpad=stop_mode=clone` congela suavemente o último frame para garantir que nunca apareça tela preta.
   - A flag `--reuse-clips` reaproveita os 16 clipes já recortados em `composicao\projeto_hf\assets\`, permitindo alternar entre versões ou ajustar textos/áudios em segundos.
2. **Composição HTML5/CSS/GSAP (`composicao\projeto_hf\index.html`):**
   - Palco `1920×1080` com fundo escuro em gradiente clínico (`#124546 → #061215`) e barra de progresso contínua no topo (`0% → 100%` em `118.0 s`).
   - **Cenas mobile (`layout="phone"`):** moldura limpa `400×836` sem notch (para não cortar o cabeçalho da aplicação) ao lado de um cartão contextual animado (`side-card`), cujos textos são automaticamente adaptados no modo `day_in_the_life`.
   - **Cenas desktop (`layout="desktop"`):** quadro amplo com zoom GSAP sutil (`1.00 → 1.08–1.18`) para dar dinamismo sem distorcer a leitura.
   - **Legendas integradas (`.caption`):** pílula escura translúcida na base (`max-width: 1760px`, `27px`), mantendo todas as legendas em 1 linha legível.
   - **Integração automática da gravação humana:** se `capturas_brutas\teleconsulta_real_godoy.mp4` existir, o script troca o placeholder de `C07`, aplica `scale/pad` para `1920×1080`, normaliza o áudio original em `-16 LUFS` e habilita `data-has-audio="true"` na cena.
3. **Renderização determinística via HyperFrames:**
   - Comando executado: `npx hyperframes render projeto_hf --fps 30 --crf 20 --video-frame-format png --no-browser-gpu -w 8`.
   - O HyperFrames abre 8 workers headless em paralelo, captura exatamente **3.540 quadros PNG**, mixa todas as trilhas de áudio nos timestamps exatos e gera o MP4 final em ~2 min 15 s por versão.

---

### Etapa 5 — Controle de Qualidade (QA) e Ajustes Feitos

Após cada render, executamos verificação técnica (`ffprobe` + `ffmpeg volumedetect`) e inspeção visual direta de frames extraídos (`qa_frames\` e `qa_frames_day_in_the_life\`). Principais ajustes identificados e corrigidos durante o QA:

1. **Bloqueio real de `[PENDENTE` em `C09`:** o frontend bloqueava o botão de aprovação via `.includes("[PENDENTE")` (marcador `[PENDENTE: ...]`, não `[PENDENTE]`); o script de captura foi ajustado para remover exatamente a linha pendente como faria o médico, demonstrando a liberação real do botão.
2. **Enquadramento do celular:** a moldura foi redimensionada de `428×890` para `400×836` e o notch foi removido para evitar sobreposição com o cabeçalho `AcolheAPS · SAMU 192` e com a barra de legenda inferior.
3. **Posição da etiqueta do slot `C07`:** movida do topo para o canto inferior direito para manter 100% visível a barra de aviso de protótipo/dados sintéticos.
4. **Ritmo em cenas com números longos (`Day in the Life`):** `C04` (`192`) e `C12` (`184 por 116`) inicialmente dispararam aceleração `atempo=1.15x`; as frases foram enxugadas mantendo o mesmo impacto e voltaram à fala natural (`atempo=1.00x–1.03x`).
5. **Quebras de legenda sem conectivos soltos:** o QA visual no frame `t=58s` mostrou uma legenda terminando em `"resumo clínico e"`; o algoritmo `split_caption_lines` foi aprimorado e ambos os vídeos foram re-renderizados com legendas em 1 linha limpa.
6. **Validação técnica final dos dois arquivos:**
   - Duração exata: `118.000000 s` (`3.540` quadros a `30/1 fps`, `1920×1080`, `h264`);
   - Áudio: `aac`, `48000 Hz`, `2 canais`, `mean_volume ≈ -21.0 dB`, `max_volume ≈ -2.2 dB` (sem saturação/clipping).

---

## 5. Estrutura de Pastas do Projeto Audiovisual

```text
C:\Users\Bruno Massahiro\.gemini\antigravity\scratch\producao_video_acolheaps\
├── app_snapshot\base\                  # Cópia isolada de origin/dev (579594f)
├── .venv_audio\                        # Python venv isolado com edge-tts 7.4.2
├── scripts\
│   ├── demo_server_v2.py               # Servidor FastAPI efêmero (porta 8853, :memory:)
│   ├── capturar_cenas.mjs              # Automação Playwright das 5 sessões / 15 cenas
│   ├── gerar_narracao.py               # TTS (Thalita HD) + -16 LUFS + legendas (.srt/JSON)
│   └── montar_composicao.py            # Recorte FFmpeg + gerador de index.html (HyperFrames)
├── capturas_brutas\
│   ├── raw_webm\                       # Vídeos brutos gravados pelo Playwright
│   ├── manifest_cenas.json             # Timestamps de cada cena
│   └── teleconsulta_real_godoy.mp4     # (Opcional) gravação real de 10 s do Godoy
├── narracao\
│   ├── amostras_vozes\                 # Comparativo de 3 vozes pt-BR / Multilingual
│   ├── oficial\                        # MP3s normalizados da versão oficial
│   ├── day_in_the_life\                # MP3s normalizados da versão Day in the Life
│   ├── narracao_timeline_oficial.json
│   └── narracao_timeline_day_in_the_life.json
├── legendas\
│   ├── AcolheAPS_Demonstracao.srt
│   └── AcolheAPS_Demonstracao_DayInTheLife.srt
├── composicao\
│   ├── package.json                    # hyperframes 0.10.15 + playwright-core 1.65.2
│   └── projeto_hf\                     # index.html + assets/ (clipes MP4 e áudios)
├── entrega\
│   ├── AcolheAPS_Demonstracao.mp4
│   └── AcolheAPS_Demonstracao_DayInTheLife.mp4
├── qa_frames\ e qa_frames_day_in_the_life\  # Quadros extraídos para inspeção visual
├── ROTEIRO_GRAVACAO_GODOY.md           # Guia OBS + falas exatas para gravar a chamada real
└── COMO_OS_VIDEOS_FORAM_FEITOS.md      # Este documento
```

---

## 6. Guia Rápido para Reproduzir ou Editar

### A) Alterar texto de narração ou voz e re-renderizar (~2 min, sem recapturar tela)

```powershell
$root = "C:\Users\Bruno Massahiro\.gemini\antigravity\scratch\producao_video_acolheaps"
$py   = "$root\.venv_audio\Scripts\python.exe"
$env:HYPERFRAMES_NO_TELEMETRY = "1"

# Escolha "oficial" ou "day_in_the_life"
$versao = "day_in_the_life"
$saida  = if ($versao -eq "oficial") { "AcolheAPS_Demonstracao.mp4" } else { "AcolheAPS_Demonstracao_DayInTheLife.mp4" }

# 1. Gera narração + legendas (adicione --subs-only se quiser só mexer nas legendas)
& $py "$root\scripts\gerar_narracao.py" --versao $versao --voice pt-BR-ThalitaMultilingualNeural

# 2. Monta a composição reaproveitando os 16 clipes de tela já recortados
& $py "$root\scripts\montar_composicao.py" --versao $versao --reuse-clips

# 3. Renderiza o MP4 final em 1920x1080 30 FPS
Set-Location "$root\composicao"
npx hyperframes render projeto_hf --fps 30 --crf 20 --video-frame-format png --no-browser-gpu -w 8 -o "..\entrega\$saida"
```

### B) Encaixar a gravação real do Godoy (`00:45–00:55`)

1. Salve o vídeo gravado no OBS em `capturas_brutas\teleconsulta_real_godoy.mp4` (opcionalmente defina `$env:GODOY_TRIM_START = "8.5"` se o arquivo contiver a chamada inteira).
2. Rode os passos **2** e **3** acima (não é necessário rodar `gerar_narracao.py` nem `capturar_cenas.mjs`).

### C) Recapturar todas as telas do zero (caso a UI do AcolheAPS mude)

1. Atualize `app_snapshot\base\` com o novo snapshot da branch desejada.
2. Execute `node "$root\scripts\capturar_cenas.mjs"` (sobe e encerra o servidor efêmero `8853` automaticamente).
3. Rode `montar_composicao.py --versao <versao>` **sem** `--reuse-clips` e depois o comando de render do HyperFrames.
