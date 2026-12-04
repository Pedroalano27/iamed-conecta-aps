"""Avalia a CONVERSA GUIADA com pacientes simulados: ela traz à tona o que o formulário não pegou?

Cada persona sintética tem fatos VERDADEIROS escondidos (sinais de alarme que a pessoa
negou ou não entendeu no formulário, pressão, falta de remédio, sintomas). Um LLM faz o papel do paciente,
revelando só o que a persona sabe, do jeito dela. A conversa roda com o código REAL do AcolheAPS
(conversa.turno_acolhimento), e a pergunta fixa é respondida com a verdade da persona (como a pessoa tocaria).

Gabarito = ORÁCULO: a prioridade que as próprias regras (triagem.decidir) dariam se soubessem todos os fatos
verdadeiros. Assim medimos a COLETA de informação, sem inventar gabarito clínico novo.

Três condições, todas com o mesmo formulário:
  A) só formulário;
  B) formulário + primeira fala (como uma caixa de texto livre);
  C) formulário + conversa guiada inteira (perguntas fixas refeitas + extração com o contexto da conversa).

Uso em base/, com MARITACA_API_KEY já disponível no ambiente do processo:
  python -m eval.run_conversa --parte dev --gasto-anterior 0 --saida dev-v1.json
  python -m eval.run_conversa --parte teste --gasto-anterior VALOR --saida teste-v1.json
Use o gasto acumulado com reserva das avaliações anteriores. A saída deve ser um arquivo novo.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from decimal import Decimal, InvalidOperation
from pathlib import Path
from statistics import median
from time import monotonic
from unittest.mock import patch

import httpx

if __name__ == "__main__":
    os.environ["PYTHON_DOTENV_DISABLED"] = "1"

from app import conversa
from app.config import ROOT, load_task
from app.extract import extrair
from app.llm import LLMIndisponivel, MARITACA_MODELO_PADRAO, MARITACA_URL_PADRAO, complete_json
from app.triagem import ORDEM, carregar_regras, decidir, ler_pa
from eval.uso_maritaca import TETO_F5, MedicaoInterrompida, UsoMaritaca, grupo_medicao

AQUI = Path(__file__).parent
CONJUNTOS = {"dev": "conversa_personas_dev.json", "teste": "conversa_personas.json"}
PRESSAO_V1 = "3. A última medida de pressão: valor e quando ou onde mediu."
PRESSAO_V2 = ("3. A última medida de pressão: pergunte só quanto deu. Se ainda ajudar, pergunte quando ou onde "
              "mediu em outro turno, uma informação por vez.")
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


def fala_paciente(persona: dict, historico: list[dict]) -> str:
    conversa_txt = "\n".join(("Assistente: " if m["papel"] == "assistente" else "Você: ") + m["texto"] for m in historico)
    sistema = SIST_PACIENTE.format(persona=conversa._mascarar(persona["persona"]))
    conversa_segura = conversa._mascarar(conversa_txt)
    with grupo_medicao("paciente_simulado"):
        bruto, _ = complete_json(sistema, f"CONVERSA ATÉ AGORA:\n{conversa_segura}\n\nEscreva a sua próxima mensagem.",
                                 ESQ_PACIENTE, gravar=False)
    fala = (bruto.get("fala") or "").strip()
    if not fala:
        raise LLMIndisponivel("O paciente simulado retornou uma fala vazia.")
    return fala[: conversa.MAX_CHARS]


def _ids(regras):
    return list(regras["alarmes"]) + list(regras.get("perguntas_prioridade") or {})


def validar_persona(p: dict, ids: set[str]) -> None:
    cid = p["id"]
    descricao = p.get("persona")
    if not isinstance(descricao, str) or not descricao.strip():
        raise ValueError(f"{cid}: persona deve ter uma descrição preenchida.")
    quem = p.get("quem", "paciente")
    if not isinstance(quem, str) or quem not in conversa.QUEM:
        raise ValueError(f"{cid}: quem deve indicar paciente, familiar ou ACS.")

    verdade = p.get("verdade")
    if not isinstance(verdade, dict):
        raise ValueError(f"{cid}: verdade deve ser um objeto com os fatos do caso.")
    sinais = verdade.get("sinais")
    if not isinstance(sinais, list) or any(not isinstance(sinal, str) or sinal not in ids for sinal in sinais):
        raise ValueError(f"{cid}: verdade.sinais deve ser uma lista de IDs das perguntas de alarme e prioridade.")
    pa = verdade.get("pa")
    if pa is not None and (not isinstance(pa, str) or ler_pa(pa) is None):
        raise ValueError(f"{cid}: verdade.pa deve ser uma medida reconhecida pela triagem ou nula.")
    dias = verdade.get("dias")
    if dias is not None and (type(dias) is not int or dias < 0):
        raise ValueError(f"{cid}: verdade.dias deve ser um inteiro não negativo ou nulo.")
    for campo in ("sem_remedio", "risco_alto", "gestante"):
        if campo in verdade and not isinstance(verdade[campo], bool):
            raise ValueError(f"{cid}: verdade.{campo} deve ser true ou false.")
    sintoma = verdade.get("sintoma_leve")
    if sintoma is not None and (not isinstance(sintoma, str) or not sintoma.strip()):
        raise ValueError(f"{cid}: verdade.sintoma_leve deve ser um texto preenchido ou nulo.")

    form = p.get("form_extra")
    if form is not None and (not isinstance(form, dict) or any(
        (pergunta not in ids and pergunta != "risco_alto") or resposta not in ("sim", "nao", "nao_sei")
        for pergunta, resposta in form.items()
    )):
        raise ValueError(f"{cid}: form_extra deve usar IDs de perguntas e respostas sim, nao ou nao_sei.")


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
        campos = extrair(task, relato, ctx).get("campos")
    v = p["verdade"]
    return decidir(regras, form, campos, None, v.get("dias"), bool(v.get("gestante")), cobrar_alarmes=True)["prioridade"], campos


def simular(regras, task, p) -> dict:
    form_inicial = formulario(regras, p)
    form = form_inicial.copy()
    quem = p.get("quem", "paciente")
    hist: list[dict] = []
    perguntados: list[str] = []
    prioridade_a, _ = decisao(regras, task, form_inicial, "", "", p)
    alarme_inicial = any(form_inicial.get(cid) == "sim" for cid in regras["alarmes"])
    reg = {"id": p["id"], "turnos": 0, "fixas_refeitas": [], "192": False, "192_no_formulario": alarme_inicial,
           "bloqueadas": [], "latencias": [], "conversa": hist, "oraculo": oraculo(regras, p),
           "A_so_formulario": prioridade_a}
    if alarme_inicial:
        return {**reg, "B_primeira_fala": prioridade_a, "C_conversa": prioridade_a, "campos_encontrados": []}

    def pedir_turno():
        inicio = monotonic()
        resposta = conversa.turno_acolhimento(regras, hist, form, quem, perguntados)
        reg["latencias"].append(round(monotonic() - inicio, 2))
        return resposta

    r = conversa.turno_acolhimento(regras, hist, form, quem, perguntados)  # abertura fixa
    hist.append({"papel": "assistente", "texto": r["resposta"]})
    primeira = None
    grav = {"": 0, "nao": 0, "nao_sei": 1, "sim": 2}
    while True:
        fala = fala_paciente(p, hist)
        primeira = primeira or fala
        hist.append({"papel": "pessoa", "texto": fala})
        reg["turnos"] += 1
        r = pedir_turno()
        while r.get("confirmar"):  # a pessoa toca no botão com a verdade dela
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
            r = pedir_turno()
        if reg["192"]:
            break
        if r.get("bloqueada"):
            reg["bloqueadas"].append(r["bloqueada"])
        hist.append({"papel": "assistente", "texto": r["resposta"]})
        if r.get("pronto") or reg["turnos"] > conversa.MAX_TURNOS:
            break
    ctx = f"quem preenche: {quem}"
    with grupo_medicao("comparacao_primeira_fala"):
        reg["B_primeira_fala"], _ = decisao(regras, task, form_inicial, primeira or "", ctx, p)
    if reg["192"]:
        return {**reg, "C_conversa": "imediato", "campos_encontrados": []}

    relato = "\n".join(m["texto"] for m in hist if m["papel"] == "pessoa" and not m.get("fixa"))
    perguntas = conversa.contexto_conversa(hist)
    if perguntas:
        ctx += "; " + conversa._mascarar(perguntas)
    reg["C_conversa"], campos = decisao(regras, task, form, relato, ctx, p)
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
    lat = sorted(x for r in regs for x in r["latencias"])
    out["casos"] = len(regs)
    out["imediatos_no_oraculo"] = sum(r["oraculo"] == "imediato" for r in regs)
    out["192_no_formulario"] = sum(r["192_no_formulario"] for r in regs)
    out["192_na_conversa"] = sum(r["192"] for r in regs)
    out["192_no_envio"] = sum(
        r["C_conversa"] == "imediato" and not (r["192_no_formulario"] or r["192"]) for r in regs
    )
    out["192_total"] = out["192_no_formulario"] + out["192_na_conversa"] + out["192_no_envio"]
    out["perguntas_fixas_refeitas"] = sum(len(r["fixas_refeitas"]) for r in regs)
    out["perguntas_fixas_sem_sinal"] = sum(1 for r in regs for f in r["fixas_refeitas"] if f["resposta"] == "nao")
    out["respostas_bloqueadas"] = sum(len(r["bloqueadas"]) for r in regs)
    out["turnos_medio"] = round(sum(r["turnos"] for r in regs) / max(len(regs), 1), 1)
    out["latencia_mediana_s"] = round(median(lat), 2) if lat else None
    out["latencia_p90_s"] = lat[math.ceil(len(lat) * 0.9) - 1] if lat else None
    return out


def avaliar(regras: dict, personas: list[dict], regs: list[dict], falhas: list[dict]) -> None:
    task = load_task("configs/acolhe_has.yaml")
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


def main() -> int:
    parser = argparse.ArgumentParser(description="Avalia a conversa guiada com personas sintéticas e Maritaca.")
    parser.add_argument("--parte", choices=CONJUNTOS, required=True)
    parser.add_argument("--versao", choices=("v1", "v2"), default="v1", help="Prompt atual (v1) ou candidato (v2).")
    parser.add_argument("--gasto-anterior", required=True, help="Gasto acumulado com reserva, em reais.")
    parser.add_argument("--saida", type=Path, required=True)
    args = parser.parse_args()
    try:
        gasto = Decimal(args.gasto_anterior)
        intervalo = float(os.getenv("EVAL_INTERVALO", "1.5"))
        if not gasto.is_finite() or not 0 <= gasto <= TETO_F5 or not math.isfinite(intervalo):
            raise ValueError
    except (InvalidOperation, ValueError):
        parser.error(f"Informe gasto anterior entre 0 e {TETO_F5} reais e um EVAL_INTERVALO válido.")
    if not os.getenv("MARITACA_API_KEY", "").strip():
        parser.error("MARITACA_API_KEY ausente no ambiente do processo.")

    prompt = conversa.SISTEMA_ACOLHIMENTO
    if args.versao == "v2":
        if prompt.splitlines().count(PRESSAO_V1) != 1:
            parser.error("A instrução sobre a medida de pressão mudou. Revise a candidata v2 antes de avaliar.")
        prompt = prompt.replace(PRESSAO_V1, PRESSAO_V2, 1)

    try:
        fonte = (AQUI / CONJUNTOS[args.parte]).read_bytes()
        personas = json.loads(fonte)
    except (OSError, ValueError):
        parser.error("Não foi possível ler o conjunto de personas como JSON.")
    if not isinstance(personas, list) or not personas:
        parser.error("O conjunto de personas precisa ser uma lista com pelo menos uma persona.")
    if any(not isinstance(p, dict) or not isinstance(p.get("id"), str) or not p["id"].strip() for p in personas):
        parser.error("Cada entrada do conjunto de personas precisa ter um ID de texto preenchido.")
    if len({p["id"].strip() for p in personas}) != len(personas):
        parser.error("O conjunto de personas tem IDs repetidos.")
    regras = carregar_regras(ROOT / "configs/triagem_has.yaml")
    ids = set(_ids(regras))
    try:
        for p in personas:
            validar_persona(p, ids)
    except ValueError as erro:
        parser.error(str(erro))

    ambiente = {"LLM_PROVIDER": "maritaca", "MARITACA_MODEL": MARITACA_MODELO_PADRAO,
                "ACOLHE_USO_IA": "0", "ACOLHE_TETO_IA_MES": "",
                "MARITACA_BASE_URL": MARITACA_URL_PADRAO, "LLM_RECORD": "0",
                "PII_EXIGIR_NER": "1", "PII_NER_URL": "http://127.0.0.1:8766"}
    uso = UsoMaritaca(httpx.post, gasto, intervalo, limite=TETO_F5, grupo_padrao="acolhimento_guiado")
    regs, falhas = [], []
    interrupcao = None
    try:
        arquivo = args.saida.open("x", encoding="utf-8")
    except OSError:
        parser.error("A saída precisa ser um arquivo novo em uma pasta gravável.")

    with arquivo:
        try:
            with (patch.dict(os.environ, ambiente), patch.object(httpx, "post", uso.post),
                  patch.object(conversa, "SISTEMA_ACOLHIMENTO", prompt)):
                avaliar(regras, personas, regs, falhas)
        except MedicaoInterrompida as erro:
            interrupcao = str(erro)
        except KeyboardInterrupt:
            interrupcao = "Avaliação interrompida."
        finally:
            metricas = resumo(regs)
            c = metricas["C_conversa"]
            completa = len(regs) == len(personas) and interrupcao is None
            segura = completa and c["subtriagem"] == c["imediatos_perdidos"] == 0
            resultado = {"parte": args.parte, "versao": args.versao, "modelo": MARITACA_MODELO_PADRAO,
                         "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(),
                         "personas_sha256": hashlib.sha256(fonte).hexdigest(), "previstos": len(personas),
                         "completa": completa, "interrupcao": interrupcao,
                         "travas_de_triagem_ok": segura,
                         "resumo": metricas, "falhas": falhas, "uso": uso.resumo(), "casos": regs}
            json.dump(resultado, arquivo, ensure_ascii=False, indent=2)
    if interrupcao:
        print(interrupcao)
    print(json.dumps({"versao": args.versao, "travas_de_triagem_ok": segura, "resumo": metricas,
                      "uso": resultado["uso"]}, ensure_ascii=False, indent=2))
    return 0 if segura else 1


if __name__ == "__main__":
    raise SystemExit(main())
