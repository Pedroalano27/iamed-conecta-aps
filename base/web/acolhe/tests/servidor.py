"""Servidor de teste: backend real em memória e IA determinística, sem dados reais.

Não modifica arquivos do backend, não chama provedores e não grava auditoria em disco.
Executar pelo teste fluxos.cjs, usando Python -B para não criar caches fora desta pasta.
"""
import os
import re
import sys
from pathlib import Path
from datetime import datetime, timezone

os.environ.update(ACOLHE_DB=":memory:", PYTHON_DOTENV_DISABLED="1", LLM_PROVIDER="mock",
                  PII_NER_URL="", PII_EXIGIR_NER="0", ACOLHE_LEMBRETES_AUTO="0", ACOLHE_USO_IA="0")
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from app import audit, conversa, main, orientacoes, resumo_consulta, videochamada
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
audit.verificar_integridade = lambda registros=None: True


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


RETORNO_ASR = "Passe na unidade em sete dias"
ALERTA_ASR = "Dor no peito, falta de ar, boca torta ou fraqueza, liga 192"


def transcrever_audio_teste(audio, _tipo):
    if audio == b"trilha-paciente":
        segmentos = [{"inicio": 0.0, "fim": 1.0, "texto": "Quero renovar a receita"}]
    else:
        segmentos = [{"inicio": 0.0, "fim": 2.0, "texto": RETORNO_ASR},
                     {"inicio": 2.0, "fim": 5.0, "texto": ALERTA_ASR}]
    return {"segmentos": segmentos, "duracao": segmentos[-1]["fim"], "segundos": 0.0}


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
    falas_medicas = {fala: seg for seg, fala in re.findall(r"^\[(s\d+)\] \(medico\) ([^\n]+)$", text, re.MULTILINE)}
    if "decisoes" in props:
        segmento = falas_medicas.get(RETORNO_ASR)
        decisoes = [{"texto": RETORNO_ASR, "segmento": segmento, "evidencia": RETORNO_ASR}] if segmento else []
        return {"motivo": [], "pontos": [], "decisoes": decisoes, "pendencias": []}, "teste"
    if "COM_PENDENCIA" in text:
        # Item sustentado por fala do paciente deve ser bloqueado pelo verificador real.
        return {"itens": [{"tipo": "orientacao", "texto_paciente": "Tomar dois de uma vez.",
                           "segmento": "s7", "evidencia": "tomar dois de uma vez"}],
                "pendencias": [{"descricao": "Conferir exame inaudível", "segmento": "s10"}]}, "teste"
    return {"itens": [{"tipo": "retorno", "texto_paciente": RETORNO_ASR + ".",
                       "segmento": falas_medicas.get(RETORNO_ASR, "s9"), "evidencia": RETORNO_ASR.lower()},
                      {"tipo": "sinal_alerta", "texto_paciente": "Dor no peito, falta de ar, boca torta ou fraqueza: ligue 192.",
                       "segmento": falas_medicas.get(ALERTA_ASR, "s11"), "evidencia": ALERTA_ASR.lower()}],
            "pendencias": []}, "teste"


orientacoes.complete_json = completion
resumo_consulta.complete_json = completion
videochamada.transcrever_audio = transcrever_audio_teste
conversa.complete_json = completion
conversa.mascarar_com_status = lambda texto, uso_local=False: (texto, [], "desligado")
if __name__ == "__main__":
    uvicorn.run(main.app, host="127.0.0.1", port=int(sys.argv[1]), log_level="error")
