"""Servidor local de ensaio com falha no provedor ou teto mensal zerado."""

import os
from pathlib import Path
from runpy import run_path


def main():
    profile = os.environ.get("E2E_RESILIENCIA")
    if profile not in ("queda", "teto"):
        raise SystemExit("Defina E2E_RESILIENCIA=queda ou teto.")

    directory = Path(__file__).resolve().parent
    # Reaproveita o banco em memória, a auditoria de ensaio e o bloqueio do .env.
    run_path(str(directory.parent / "servidor.py"))
    import uvicorn
    from app import conversa, extract, llm, main as app_main

    name = "falha-e2e"

    def unavailable():
        raise llm.LLMIndisponivel("Provedor sintético fora do ar")

    def complete(_system, _user, _schema):
        # O teto usa a implementação do produto e precisa barrar a chamada abaixo.
        return llm._chamar_medido("mock", name, lambda _: (None, None), unavailable)

    llm.PROVEDORES[name] = complete
    os.environ.update(
        LLM_PROVIDER=name,
        LLM_RECORD="0",
        ACOLHE_USO_IA=str(directory / "estado" / "uso-ia-resiliencia.jsonl"),
        ACOLHE_TETO_IA_MES="0" if profile == "teto" else "",
    )
    conversa.complete_json = llm.complete_json
    app_main.extrair = extract.extrair
    uvicorn.run(app_main.app, host="127.0.0.1", port=8830, log_level="error")


if __name__ == "__main__":
    main()
