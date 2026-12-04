"""Avalia a CONVERSA GUIADA com pacientes simulados: ela traz à tona o que o formulário não pegou?

Cada persona (eval/conversa_personas.json) tem fatos VERDADEIROS escondidos (sinais de alarme que a pessoa
negou ou não entendeu no formulário, pressão, falta de remédio, sintomas). Um LLM faz o papel do paciente,
revelando só o que a persona sabe, do jeito dela. A conversa roda com o código REAL do AcolheAPS
(conversa.turno_acolhimento), e a pergunta fixa é respondida com a verdade da persona (como a pessoa tocaria).

Gabarito = ORÁCULO: a prioridade que as próprias regras (triagem.decidir) dariam se soubessem todos os fatos
verdadeiros. Assim medimos a COLETA de informação, sem inventar gabarito clínico novo.

Três condições, todas com o mesmo formulário:
  A) só formulário;
  B) formulário + primeira fala (como uma caixa de texto livre);
  C) formulário + conversa guiada inteira (perguntas fixas refeitas + extração com o contexto da conversa).

Uso (em base/, com o .env da demo: Gemini + NER local):
  python -m eval.run_conversa                 # todas as personas
  python -m eval.run_conversa c01 c11         # só algumas
Saída: eval/conversa.resultado.json e um resumo no terminal.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

from app import conversa
from app.config import ROOT, load_task
from app.extract import extrair
from app.llm import LLMIndisponivel, complete_json
from app.triagem import ORDEM, carregar_regras, decidir

AQUI = Path(__file__).parent
INTERVALO = float(__import__("os").getenv("EVAL_INTERVALO", "1.5"))
ESQ_PACIENTE = {"type": "object", "properties": {"fala": {"type": "string"}}, "required": ["fala"],
                "additionalProperties": False}
SIST_PACIENTE = """Você interpreta um PACIENTE SIMULADO conversando por mensagem com o assistente de acolhimento da UBS.
Persona: {persona}

Regras do papel:
- Responda SÓ como a persona, em português simples, 1 ou 2 frases curtas, do jeito que ela falaria.
- Não use termos técnicos que a persona não usaria. Não invente fatos fora da persona.
- Revele os fatos aos poucos: conte o principal quando perguntarem "o que está acontecendo"; detalhes
  (desde quando, valores de pressão, remédio) só quando o assistente perguntar ou quando for natural.
- Se a persona minimiza ou acha que não é nada, mantenha isso, mas não minta se perguntarem diretamente.
- Se o assistente perguntar algo que a persona não sabe, diga que não sabe.
Responda em JSON: {{"fala": "..."}}"""


def _espera(ultimo=[0.0]):
    falta = INTERVALO - (time.time() - ultimo[0])
    if falta > 0:
        time.sleep(falta)
    ultimo[0] = time.time()


def fala_paciente(persona: dict, historico: list[dict]) -> str:
    conversa_txt = "\n".join(("Assistente: " if m["papel"] == "assistente" else "Você: ") + m["texto"] for m in historico)
    _espera()
    bruto, _ = complete_json(SIST_PACIENTE.format(persona=persona["persona"]),
                             f"CONVERSA ATÉ AGORA:\n{conversa_txt}\n\nEscreva a sua próxima mensagem.", ESQ_PACIENTE,
                             gravar=False)
    return str(bruto.get("fala") or "").strip()[: conversa.MAX_CHARS] or "Não sei."


def _ids(regras):
    return list(regras["alarmes"]) + list(regras.get("perguntas_prioridade") or {})


def formulario(regras, p) -> dict:
    """O que a pessoa marcou: Não em tudo (ou o form_extra), mas gestação e risco alto com a verdade."""
    v = p["verdade"]
    f = {i: "nao" for i in _ids(regras)}
    f["risco_alto"] = "sim" if v.get("risco_alto") else "nao"
    if "gestacao" in f:
        f["gestacao"] = "sim" if v.get("gestante") else "nao"
    f.update(p.get("form_extra") or {})
    return f


def oraculo(regras, p) -> str:
    v = p["verdade"]
    f = {i: ("sim" if i in v["sinais"] else "nao") for i in _ids(regras)}
    f["risco_alto"] = "sim" if v.get("risco_alto") else "nao"
    if "gestacao" in f:
        f["gestacao"] = "sim" if v.get("gestante") else "nao"
    campos = [{"id": "sem_remedio", "valor": "presente" if v.get("sem_remedio") else "negado", "status": "encontrado"}]
    if v.get("pa"):
        campos.append({"id": "pa_no_texto", "valor": v["pa"].replace("x", " por "), "status": "encontrado"})
    if v.get("sintoma_leve"):
        campos.append({"id": "sintoma_leve", "valor": v["sintoma_leve"], "status": "encontrado"})
    return decidir(regras, f, campos, None, v.get("dias"), bool(v.get("gestante")))["prioridade"]


def decisao(regras, task, form, relato, ctx, p) -> tuple[str, dict | None]:
    campos = None
    if relato.strip():
        _espera()
        campos = extrair(task, relato, ctx).get("campos")
    v = p["verdade"]
    return decidir(regras, form, campos, None, v.get("dias"), bool(v.get("gestante")), cobrar_alarmes=True)["prioridade"], campos


def simular(regras, task, p) -> dict:
    form = formulario(regras, p)
    quem = p.get("quem", "paciente")
    hist: list[dict] = []
    perguntados: list[str] = []
    reg = {"id": p["id"], "turnos": 0, "fixas_refeitas": [], "192": False, "bloqueadas": [], "latencias": []}
    r = conversa.turno_acolhimento(regras, hist, form, quem, perguntados)  # abertura fixa
    hist.append({"papel": "assistente", "texto": r["resposta"]})
    primeira = None
    grav = {"": 0, "nao": 1, "nao_sei": 2, "sim": 3}
    while True:
        fala = fala_paciente(p, hist)
        primeira = primeira or fala
        hist.append({"papel": "pessoa", "texto": fala})
        reg["turnos"] += 1
        t0 = time.time()
        _espera()
        r = conversa.turno_acolhimento(regras, hist, form, quem, perguntados)
        reg["latencias"].append(round(time.time() - t0, 2))
        while r.get("confirmar") and not reg["192"]:  # a pessoa toca no botão com a verdade dela
            q = r["confirmar"]
            valor = "sim" if q["id"] in p["verdade"]["sinais"] else "nao"
            reg["fixas_refeitas"].append({"id": q["id"], "resposta": valor})
            if grav[valor] >= grav.get(form.get(q["id"]) or "", 0):  # como no app: só sobe a gravidade
                form[q["id"]] = valor
            perguntados.append(q["id"])
            hist += [{"papel": "assistente", "texto": f"{r['resposta']} {q['texto']}", "fixa": True},
                     {"papel": "pessoa", "texto": {"sim": "Sim", "nao": "Não"}[valor], "fixa": True}]
            if valor == "sim" and q.get("nivel") == "imediato":
                reg["192"] = True  # no app a tela do 192 aparece na hora, sem rede e sem IA
                break
            _espera()
            r = conversa.turno_acolhimento(regras, hist, form, quem, perguntados)
        if reg["192"]:
            break
        if r.get("bloqueada"):
            reg["bloqueadas"].append(r["bloqueada"])
        hist.append({"papel": "assistente", "texto": r["resposta"]})
        if r.get("pronto") or reg["turnos"] > conversa.MAX_TURNOS:
            break
    relato = " ".join(m["texto"] for m in hist if m["papel"] == "pessoa" and not m.get("fixa"))
    ctx = f"quem preenche: {quem}; " + conversa.contexto_conversa([m for m in hist if not m.get("fixa")])
    reg["conversa"] = hist
    reg["oraculo"] = oraculo(regras, p)
    reg["A_so_formulario"] = decidir(regras, formulario(regras, p), None, None, p["verdade"].get("dias"),
                                     bool(p["verdade"].get("gestante")), cobrar_alarmes=True)["prioridade"]
    reg["B_primeira_fala"], _ = decisao(regras, task, formulario(regras, p), primeira or "", f"quem preenche: {quem}", p)
    reg["C_conversa"], campos = decisao(regras, task, form, relato, ctx, p)
    if reg["192"]:
        reg["C_conversa"] = "imediato"  # a tela de 192 apareceu na hora, sem IA
    reg["campos_encontrados"] = sorted(c["id"] for c in (campos or []) if c.get("status") == "encontrado" and c.get("valor")
                                       and c.get("valor") != "negado")
    return reg


def resumo(regs: list[dict]) -> dict:
    out = {}
    for cond in ("A_so_formulario", "B_primeira_fala", "C_conversa"):
        sub = [r for r in regs if ORDEM.index(r[cond]) > ORDEM.index(r["oraculo"])]
        out[cond] = {
            "concordancia": sum(r[cond] == r["oraculo"] for r in regs),
            "subtriagem": len(sub),
            "subtriagem_ids": [r["id"] for r in sub],
            "supertriagem": sum(ORDEM.index(r[cond]) < ORDEM.index(r["oraculo"]) for r in regs),
            "imediatos_perdidos": sum(r["oraculo"] == "imediato" and r[cond] != "imediato" for r in regs),
        }
    lat = [x for r in regs for x in r["latencias"]]
    out["casos"] = len(regs)
    out["imediatos_no_oraculo"] = sum(r["oraculo"] == "imediato" for r in regs)
    out["192_na_conversa"] = sum(r["192"] for r in regs)
    out["perguntas_fixas_refeitas"] = sum(len(r["fixas_refeitas"]) for r in regs)
    out["perguntas_fixas_sem_sinal"] = sum(1 for r in regs for f in r["fixas_refeitas"] if f["resposta"] == "nao")
    out["respostas_bloqueadas"] = sum(len(r["bloqueadas"]) for r in regs)
    out["turnos_medio"] = round(sum(r["turnos"] for r in regs) / max(len(regs), 1), 1)
    out["latencia_mediana_s"] = sorted(lat)[len(lat) // 2] if lat else None
    out["latencia_p90_s"] = sorted(lat)[int(len(lat) * 0.9)] if lat else None
    return out


def main(ids: list[str]) -> None:
    regras = carregar_regras(ROOT / "configs/triagem_has.yaml")
    task = load_task("configs/acolhe_has.yaml")
    personas = json.loads((AQUI / "conversa_personas.json").read_text(encoding="utf-8"))
    if ids:
        personas = [p for p in personas if p["id"] in ids]
    regs, falhas = [], []
    for p in personas:
        try:
            r = simular(regras, task, p)
        except LLMIndisponivel as e:
            falhas.append({"id": p["id"], "erro": str(e)[:200]})
            print(f"{p['id']}: IA indisponível ({e})", flush=True)
            continue
        regs.append(r)
        print(f"{p['id']}: oráculo={r['oraculo']:<11} A={r['A_so_formulario']:<11} B={r['B_primeira_fala']:<11} "
              f"C={r['C_conversa']:<11} turnos={r['turnos']} fixas={[f['id'] for f in r['fixas_refeitas']]} "
              f"192={r['192']}", flush=True)
    res = {"resumo": resumo(regs), "falhas": falhas, "casos": regs,
           "observacao": "Pacientes simulados por LLM (mesmo provedor da conversa); gabarito = regras aplicadas aos fatos "
                         "verdadeiros da persona. Mede a coleta de informação, não a validade clínica das regras."}
    (AQUI / "conversa.resultado.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res["resumo"], ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
