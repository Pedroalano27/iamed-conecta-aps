"""Servidor de teste: backend real em memória e IA determinística, sem dados reais.

Não modifica arquivos do backend, não chama provedores e não grava auditoria em disco.
Executar pelo teste fluxos.cjs, usando Python -B para não criar caches fora desta pasta.
"""
import os
import sys
from pathlib import Path
from datetime import datetime, timezone

os.environ.update(ACOLHE_DB=":memory:", PYTHON_DOTENV_DISABLED="1", LLM_PROVIDER="mock",
                  PII_NER_URL="", PII_EXIGIR_NER="0", ACOLHE_LEMBRETES_AUTO="0")
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from app import main, orientacoes, audit
from app.llm import LLMIndisponivel
import uvicorn

events = []


def register(event, user, data):
    record = {"evento": event, "usuario": user, "dados": data,
              "quando": datetime.now(timezone.utc).isoformat(), "hash": str(len(events))}
    events.append(record)
    return record


audit.registrar = register
audit.listar = lambda n: events[-n:]
audit.verificar_integridade = lambda: True


def extract(_task, text, _context):
    fields = []
    for cid, label, value, evidence in [
        ("sem_remedio", "O remédio acabou", "presente", "acabou faz 4 dias"),
        ("pedido_dose", "Pedido sobre dobrar o remédio", "presente", "dobrar o comprimido"),
        ("dor_peito", "Dor ou aperto no peito", "presente", "Aperto no peito"),
        ("falta_ar", "Falta de ar", "negado", "não tenho falta de ar"),
    ]:
        if evidence.lower() in text.lower():
            fields.append({"id": cid, "rotulo": label, "valor": value, "evidencia": evidence,
                           "status": "encontrado", "posicao": None})
    return {"campos": fields, "texto": text, "origem_llm": "simulação de teste", "bloqueados": 0}


main.extrair = extract


def completion(_system, text, _schema, **_):
    if "FALHA_IA" in text:
        raise LLMIndisponivel("falha sintética de teste")
    props = (_schema or {}).get("properties", {})
    if "possivel_alarme" in props:  # acolhimento guiado: próxima pergunta determinística
        if "DOBRA_DOSE" in text:
            return {"resposta": "Pode dobrar o comprimido hoje.", "sugestoes": [], "possivel_alarme": [], "pronto": False}, "teste"
        return {"resposta": "Desde quando está assim?", "sugestoes": ["Desde ontem", "Não sei"],
                "possivel_alarme": [], "pronto": "Desde ontem" in text}, "teste"
    if "explicacao" in props:
        return {"explicacao": "É uma dor ou aperto no meio do peito, que começou agora."}, "teste"
    if "trecho_usado" in props:
        return {"resposta": "Volte à unidade em sete dias.", "trecho_usado": "Passe na unidade em sete dias",
                "fora_do_texto": False}, "teste"
    if "COM_PENDENCIA" in text:
        # Item sustentado por fala do paciente deve ser bloqueado pelo verificador real.
        return {"itens": [{"tipo": "orientacao", "texto_paciente": "Tomar dois de uma vez.",
                           "segmento": "s7", "evidencia": "tomar dois de uma vez"}],
                "pendencias": [{"descricao": "Conferir exame inaudível", "segmento": "s10"}]}, "teste"
    return {"itens": [{"tipo": "retorno", "texto_paciente": "Passe na unidade em sete dias.",
                       "segmento": "s9", "evidencia": "passe na unidade em sete dias"},
                      {"tipo": "sinal_alerta", "texto_paciente": "Dor no peito, falta de ar, boca torta ou fraqueza: ligue 192.",
                       "segmento": "s11", "evidencia": "dor no peito, falta de ar, boca torta ou fraqueza, liga 192"}],
            "pendencias": []}, "teste"


orientacoes.complete_json = completion
from app import conversa  # noqa: E402
conversa.complete_json = completion
conversa.mascarar_com_status = lambda texto, uso_local=False: (texto, [], "desligado")
if __name__ == "__main__":
    uvicorn.run(main.app, host="127.0.0.1", port=int(sys.argv[1]), log_level="error")
