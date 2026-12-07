# Pitch do AcolheAPS: como apresentar offline

IA Med Challenge 2026, Trilha 1 (Conecta APS). O pitch tem 11 slides em 7min45s (20/30/25/35/35/45/118/60/35/40/22 s), mais o índice e 11 slides de apoio (A a K) para a arguição.

## O que tem nesta pasta

| Arquivo | Para quê |
|---|---|
| `index.html` | **Versão principal**, animada (Reveal.js 5). Roda sem internet. |
| `AcolheAPS_pitch.pdf` | **Versão de segurança**: 23 páginas (11 slides + índice + 11 apoios), 1920×1080, todas as animações já reveladas. |
| `AcolheAPS_pitch.pptx` | **Versão editável**: PPTX nativo dos 11 slides principais, com texto editável, gráfico nativo, notas e o vídeo embutido no slide 7. Abre no PowerPoint e no Google Slides, e o Canva importa direto (Criar design → Importar arquivo). Ainda não foi revisado visualmente (ver `VERIFICACAO.md`). |
| `preview/` | PNG de cada slide, para revisar rápido. |
| `midia/capturas/` | Capturas reais do app, feitas num servidor local com dados sintéticos. |
| `midia/marca/` | Kit oficial da marca (SVG e PNG, com o `LEIA_ME.md` de uso). Nos slides, que têm fundo escuro, entra o `logo-horizontal-dark`. |
| `midia/video/` | Vídeo da demo (`demo_acolheaps.mp4`, 118 s) e a capa usada no PPTX. |
| `fonte/` | Fonte da apresentação: `slides.html` (conteúdo e notas), `estilo.css` e `deck.js`. |
| `vendor/` | Reveal.js, fontes Inter e Plus Jakarta Sans, com as licenças. Não depende de CDN. |
| `ferramentas/capturas/` | Scripts que sobem o servidor local e refazem as capturas. |

## Para apresentar

1. Copie a pasta `pitch` inteira para o notebook da apresentação, sem tirar nenhuma subpasta.
2. Abra o `index.html` com dois cliques, de preferência no Edge ou no Chrome.
   - Se o navegador bloquear algo vindo de `file://`, use o servidor local abaixo. Ele precisa do Node.js:
     ```powershell
     node servir.mjs
     ```
     Depois abra `http://127.0.0.1:8858/`.
3. Aperte **F** para tela cheia e **S** para abrir a janela do apresentador, com notas, cronômetro e próximo slide.
4. Para avançar, use →, espaço, Page Down ou o passador de slides. O clique do mouse também avança.
   - Cada clique revela uma etapa. As notas de cada slide dizem quantos cliques ele tem.
   - Para voltar, use ← ou Page Up.
5. **Vídeo (slide 7):**
   - O vídeo já está em `midia/video/demo_acolheaps.mp4` e ocupa a área útil do slide.
   - Um clique dá play e o clique seguinte vai para o slide 8. Ao sair do slide, o vídeo pausa.
   - Para trocar por uma versão mais nova, substitua o arquivo com o mesmo nome.
   - Sem o arquivo, aparece sozinho o plano B: seis momentos com capturas reais, um por clique. As mesmas capturas estão no apoio K.
6. **Slides de apoio:**
   - Ficam depois do último slide, na seta para baixo.
   - O índice tem links para A a K (arquitetura, experimentos, custos, segurança e regulamentação, infraestrutura, concorrentes, implantação, componentes e plano B do vídeo), e cada slide tem "← Índice" no canto.
   - **Esc** abre a visão geral de todos os slides.

## Se algo falhar no teatro

- **O navegador não abre o HTML:** abra o PDF em tela cheia (no Edge, F11).
- **O vídeo não toca:** abra o MP4 direto no player do sistema, ou vá ao apoio K (capturas em grade).
- **O projetor não está em 16:9:** o Reveal ajusta a escala sozinho, com faixas pretas nas bordas.

## Para editar e regerar

Precisa do Node.js. As dependências ficam em `node_modules`, que não vai para o git.

```powershell
npm install
```

Depois de editar `fonte/slides.html`, `fonte/estilo.css` ou `fonte/deck.js`, regere o `index.html`:

```powershell
node build.mjs
```

Para refazer os PNGs e o PDF (usa o Edge e o Playwright dos testes E2E do projeto):

```powershell
node exportar.mjs
```

Checagens automáticas (sobreposição com a numeração e teste do vídeo offline):

```powershell
node ferramentas/checar_layout.mjs
```

```powershell
node ferramentas/testar_video.mjs
```

Para refazer o PPTX (antes, gere a capa do vídeo com `node ferramentas/capa_video.mjs`):

```powershell
node gerar_pptx.mjs
```

- **Ícones:** use `{{i:nome}}` no HTML, com nomes do Lucide. O build avisa se um ícone não existir.
- **Notas do apresentador:** ficam em `<aside class="notes">` em cada slide. O PPTX usa as mesmas notas.

## Como as capturas foram feitas

As capturas vêm de um servidor local:
- porta 8855, IA em **replay** (respostas sintéticas gravadas), banco em memória e PIN de demo local;
- porta 8856, para a tela de conversa, com IA **mock**.

Os casos (Antônio, Maria, Lúcia e José) são os casos fictícios do roteiro do vídeo. Nenhuma captura veio da VM pública. Os scripts estão em `ferramentas/capturas/`.

A versão atual das capturas veio do branch `feat/identidade-visual` (PR #42, com o logo no cabeçalho). Para refazer:
1. Extraia o `base/` do branch numa pasta temporária, com `git archive feat/identidade-visual base`.
2. Rode `servidor_pitch.sh` e `servidor_mock.sh` com `BASE_APP` apontando para essa pasta e `PY_APP` para o Python do `.venv`.
3. Rode `cap1.cjs`, `cap2.cjs` e `cap3.cjs`, com `CASOS` e `CAP_OUT` definidos.
4. Rode `python recortar.py <cap> ../../midia/capturas`.
