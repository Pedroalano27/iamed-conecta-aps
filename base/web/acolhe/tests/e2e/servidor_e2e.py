"""Servidor de teste com posições da evidência calculadas para a revisão no navegador."""

import os
import sys
from pathlib import Path
from runpy import run_path


if __name__ == "__main__":
    porta = int(sys.argv[1])
    os.environ.update(ACOLHE_PUBLIC_URL=f"http://127.0.0.1:{porta}", ACOLHE_SMTP_HOST="", ACOLHE_SMTP_FROM="")
    run_path(str(Path(__file__).resolve().parents[1] / "servidor.py"))
    import uvicorn
    from app import main
    from app.extract import localizar

    extrair_sintetico = main.extrair

    def extrair_com_posicoes(task, texto, contexto):
        resultado = extrair_sintetico(task, texto, contexto)
        for campo in resultado["campos"]:
            campo["posicao"] = localizar(campo["evidencia"], resultado["texto"])
        return resultado

    main.extrair = extrair_com_posicoes
    uvicorn.run(main.app, host="127.0.0.1", port=porta, log_level="error")
