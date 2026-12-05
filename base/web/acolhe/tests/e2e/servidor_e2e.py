"""Servidor de teste com fixtures para revisão de evidências no navegador."""

import os
import sys
from pathlib import Path
from runpy import run_path


if __name__ == "__main__":
    porta = int(sys.argv[1])
    os.environ.update(ACOLHE_PUBLIC_URL=f"http://127.0.0.1:{porta}", ACOLHE_SMTP_HOST="", ACOLHE_SMTP_FROM="")
    run_path(str(Path(__file__).resolve().parents[1] / "servidor.py"))
    import uvicorn
    from app import conversa, main, orientacoes
    from app.extract import localizar

    extrair_sintetico = main.extrair

    def extrair_com_posicoes(task, texto, contexto):
        resultado = extrair_sintetico(task, texto, contexto)
        for campo in resultado["campos"]:
            campo["posicao"] = localizar(campo["evidencia"], resultado["texto"])
        return resultado

    main.extrair = extrair_com_posicoes

    completar_sintetico = orientacoes.complete_json
    retorno = "Passe na unidade em sete dias"

    def completar_notas_longas(sistema, texto, esquema, **kwargs):
        # A evidência vem do fim das notas coladas. Um corte anterior deixa o rascunho sem o item.
        prefixo = "[n1] (medico) Transcrição longa de teste."
        notas = next((linha for linha in texto.splitlines() if linha.startswith(prefixo)), "")
        if not notas:
            return completar_sintetico(sistema, texto, esquema, **kwargs)
        itens = [{"tipo": "retorno", "texto_paciente": f"{retorno}.",
                  "segmento": "n1", "evidencia": retorno}] if notas.endswith(f"{retorno}.") else []
        return {"itens": itens, "pendencias": []}, "teste"

    orientacoes.complete_json = completar_notas_longas

    completar_duvida_sintetica = conversa.complete_json

    def completar_duvida(sistema, texto, esquema, **kwargs):
        if texto.endswith('\nO estacionamento da UBS fica aberto aos domingos?\n"""'):
            return {
                "resposta": "O estacionamento da UBS abre aos domingos.",
                "trecho_usado": "Estacionamento aberto aos domingos",
                "fora_do_texto": False,
            }, "teste"
        return completar_duvida_sintetica(sistema, texto, esquema, **kwargs)

    conversa.complete_json = completar_duvida
    uvicorn.run(main.app, host="127.0.0.1", port=porta, log_level="error")
