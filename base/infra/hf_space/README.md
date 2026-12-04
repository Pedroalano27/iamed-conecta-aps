---
title: AcolheAPS
emoji: 🩺
colorFrom: green
colorTo: blue
sdk: docker
app_port: 7860
pinned: false
short_description: Acolhimento digital de hipertensos na APS (protótipo)
---

# AcolheAPS

Protótipo do IA Med Challenge 2026, Trilha 1 (Desafio Conecta APS). Faz o acolhimento digital da pessoa com hipertensão na atenção primária. **A IA organiza, o profissional decide.**

- **Protótipo não validado clinicamente.** Use só dados inventados: não digite dados de pacientes reais.
- Comece por `/static/acolhe/index.html`. O guia de teste está em `/static/acolhe/guia.html` e o resumo para médicos em `/static/acolhe/resumo.html`.
- Os dados ficam só enquanto o Space estiver ligado: a fila zera quando ele reinicia.
- A videochamada não tem servidor TURN. Entre redes diferentes (Wi-Fi e 4G), o vídeo pode não conectar.
