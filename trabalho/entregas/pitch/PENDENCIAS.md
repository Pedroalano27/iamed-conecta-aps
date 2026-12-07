# Pendências para a equipe confirmar antes das 11h

## Alta prioridade

1. **Gabarito da triagem (slide 8).**
   - O JSON bruto `casos_holdout2_gemini.triagem_maritaca.json` ainda traz o aviso "Gabarito PROPOSTO por modelo (Codex); precisa de revisão do estudante de Medicina".
   - `RESULTADOS_NOITE.md` diz que as linhas de base foram refeitas com o gabarito revisado pelo Godoy.
   - O Godoy precisa confirmar que o gabarito do holdout 2 é o revisado.
2. **Vídeo (slide 7).**
   - Está no deck o `AcolheAPS_Demonstracao_Definitivo.mp4` dos Downloads (118 s), copiado como `midia/video/demo_acolheaps.mp4`.
   - Se o Otávio gerar uma versão mais nova, substituam o arquivo com o mesmo nome. Para o PPTX, rodem `node ferramentas/capa_video.mjs` e `node gerar_pptx.mjs`.
3. **PPTX.**
   - Não foi revisado visualmente, porque não há PowerPoint nem LibreOffice nesta máquina. Abram e confiram antes de usar.
   - Ao importar no Canva, o vídeo embutido pode não vir junto. Nesse caso, insiram o MP4 separado no slide 7.

## Média prioridade

4. **Correção de fonte.** O rascunho atribuía os 80%–85% a "MS/CONASS". O documento conferido é a nota técnica da ANS (Consulta Pública 66, item 5.1.1, p. 8). O slide e as notas citam a ANS.
5. **94,7% das orientações** foi medido com Gemini (gemini-3.1-flash-lite), não com a Maritaca da demo. O slide diz "Gemini".
6. **4 de 20 (slide 8).** Conferido em `base/tests/test_longitudinal.py`, mas o teste não foi rodado nesta sessão:
   ```powershell
   cd base; .venv\Scripts\python.exe -m pytest tests/test_longitudinal.py -q
   ```

## Resolvido nesta versão

- **Equipe (slide 1):** Godoy aparece como Medicina, UNIFIMES — Campus Trindade. Os demais seguem como no rascunho.

- **PNS 68,6% × 77,5%:** conferido no gráfico 22 da PNS 2019.
- **Logo e capturas:** kit oficial e capturas do branch `feat/identidade-visual`.
- **Componentes preexistentes:** declarados nas notas do slide 9 e no apoio J.

## Para lembrar na fala

- **Tempos (11 slides):** 20 + 30 + 25 + 35 + 35 + 45 + 118 + 60 + 35 + 40 + 22 s = 7min45s. Ensaiem com cronômetro.
- **Slide 2:** o estudo do Lukac é evidência externa. Os 49,2% (Sinsky) e os 9,5% (Lukac, ferramenta Nabla; a outra, DAX, não teve redução significativa) vêm de estudos nos EUA, não do AcolheAPS. Não digam que o AcolheAPS já reduz filas ou tempo; isso é indicador do piloto.
- **Slide 8:** 39/40 é a concordância de prioridade e grupo de encaminhamento. O destino específico é 85% (34/40).
- **Slide 10:** R$ 31,36 é só a IA, não o custo operacional completo. Os 120 simultâneos vêm de um teste local com IA simulada e sem vídeo.
- **Slide 9:** o login atual é demonstrativo; a autenticação institucional entra no piloto.
- **Roteiro de falas:** as notas trazem apresentador, tempo, mensagem central, cliques e fontes.
