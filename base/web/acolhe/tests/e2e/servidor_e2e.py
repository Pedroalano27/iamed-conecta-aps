"""Servidor de teste com posições da evidência calculadas para a revisão no navegador."""

import sys
from pathlib import Path
from runpy import run_path


if __name__ == "__main__":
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
    uvicorn.run(main.app, host="127.0.0.1", port=int(sys.argv[1]), log_level="error")
