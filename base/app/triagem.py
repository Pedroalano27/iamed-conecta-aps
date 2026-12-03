"""Decisão determinística de prioridade e local do AcolheAPS (o LLM NÃO decide).

Entradas:
  - respostas às perguntas fixas de alarme (sim / nao / nao_sei), vindas do formulário;
  - campos extraídos do relato com estado (presente / negado / nao_informado / contraditorio);
  - PA referida, dias desde a última consulta presencial.
Princípio de segurança: cada fonte só pode SUBIR a prioridade. Ou seja, um "não" no texto não
anula um "sim" no formulário, e um "sim" no texto sobe mesmo que o formulário diga "não".
Baixar a prioridade é exclusivo do profissional, com justificativa (ver `reclassificar`).
"""
from __future__ import annotations

import re
from pathlib import Path

import yaml

ORDEM = ["imediato", "prioritario", "no_dia", "programado"]
LOCAIS = ["samu_upa", "presencial_ubs", "teleconsulta", "agendamento"]
PA_RX = re.compile(r"(\d{2,3})\s*(?:x|/|por|×)\s*(\d{1,3})", re.IGNORECASE)


def carregar_regras(caminho: Path) -> dict:
    return yaml.safe_load(caminho.read_text(encoding="utf-8"))


def ler_pa(*textos: str | None) -> tuple[int, int] | None:
    for t in textos:
        if not t:
            continue
        m = PA_RX.search(str(t))
        if m:
            s, d = int(m.group(1)), int(m.group(2))
            if s < 30 and d < 30:  # "18 por 11"
                s, d = s * 10, d * 10
            if 60 <= s <= 300 and 30 <= d <= 200:
                return s, d
    return None


def _acima(pa, lim) -> bool:
    return bool(pa) and (pa[0] >= lim["sistolica"] or pa[1] >= lim["diastolica"])


def decidir(regras: dict, alarmes_form: dict | None, campos: list[dict] | None,
            pa_referida: str | None = None, dias_presencial: int | None = None,
            gestante_cadastro: bool | None = None) -> dict:
    alarmes_form = alarmes_form or {}
    por_id = {c["id"]: c for c in (campos or [])}
    lim = regras["limiares"]
    motivos: list[dict] = []
    candidatos = ["programado"]

    def sobe(nivel: str, regra: str, detalhe: str, fonte: str):
        candidatos.append(nivel)
        motivos.append({"nivel": nivel, "regra": regra, "detalhe": detalhe, "fonte": fonte})

    def estado(cid: str) -> str:
        c = por_id.get(cid) or {}
        if c.get("status") == "sem_evidencia":
            # o modelo afirmou algo sem evidência no texto: não confiamos, mas tratamos como dúvida
            return "duvida_sem_evidencia" if c.get("valor_proposto_pelo_modelo") == "presente" else "nao_informado"
        return c.get("valor") or "nao_informado"

    for aid, pergunta in regras["alarmes"].items():
        resp = (alarmes_form.get(aid) or "").lower()
        est = estado(aid)
        if resp == "sim":
            sobe("imediato", f"alarme_{aid}", f'Respondeu SIM: "{pergunta}"', "formulário · sinal de alarme [cab37 p.76; cab28 p.35]")
        if est == "presente":
            ev = (por_id.get(aid) or {}).get("evidencia")
            sobe("imediato", f"alarme_{aid}", f'Relato descreve o sinal: "{ev}"', "relato, evidência literal · sinal de alarme [cab37 p.76; cab28 p.35]")
        if resp in ("nao_sei", "não sei"):
            sobe("prioritario", f"duvida_{aid}", f'Respondeu NÃO SEI: "{pergunta}"', "formulário · na dúvida, sobe [convenção de segurança - validar]")
        if est in ("contraditorio", "duvida_sem_evidencia"):
            sobe("prioritario", f"duvida_{aid}", "Relato ambíguo/contraditório sobre um sinal de alarme", "relato · na dúvida, sobe [convenção de segurança - validar]")

    pa = ler_pa(pa_referida, (por_id.get("pa_no_texto") or {}).get("valor"))
    sintoma_leve = (por_id.get("sintoma_leve") or {}).get("valor")
    if _acima(pa, lim["pa_muito_alta"]):
        sobe("prioritario", "pa_muito_alta", f"PA referida {pa[0]}x{pa[1]} sem sinal de alarme", "estágio 3 [cab37 p.35]; urgência PAD≥120 [cab37 p.77] (limiar a validar)")
    elif _acima(pa, lim["pa_alta"]):
        sobe("no_dia", "pa_alta", f"PA referida {pa[0]}x{pa[1]}", "Figura 2, >160/100 [cab37 p.37] (a validar)")
    elif _acima(pa, lim["pa_elevada"]) and sintoma_leve:
        sobe("no_dia", "pa_elevada_com_sintoma", f"PA {pa[0]}x{pa[1]} + sintoma leve: {sintoma_leve}", "estágio 1 [cab37 p.35] + sintoma [convenção - validar]")

    if estado("sem_remedio") == "presente":
        sobe("no_dia", "sem_remedio", "Está sem o anti-hipertensivo agora", "relato · adesão [cab37 p.63]")
    gestante = gestante_cadastro or estado("gestacao") == "presente"
    if gestante:
        sobe("prioritario", "gestacao", "Gestante com hipertensão: fora do fluxo padrão, avaliar pré-natal", "regra de escopo [cab37 p.72–73, p.76]")

    prioridade = min(candidatos, key=ORDEM.index)

    # Local de atendimento
    motivo_local = []
    if prioridade == "imediato":
        local = "samu_upa"
    elif prioridade in ("prioritario", "no_dia"):
        local = "presencial_ubs"; motivo_local.append("prioridade prioritária/no dia é presencial por padrão")
    else:
        local = "agendamento"
    if local not in ("samu_upa",) and (dias_presencial is None or dias_presencial > lim["dias_max_sem_presencial"]):
        local = "presencial_ubs"
        motivo_local.append("última consulta presencial desconhecida" if dias_presencial is None
                            else f"{dias_presencial} dias sem consulta presencial (> {lim['dias_max_sem_presencial']})")
        motivos.append({"nivel": prioridade, "regra": "presencial_180d", "detalhe": motivo_local[-1],
                        "fonte": "Res. CFM 2.314/2022 art. 6º"})
    elegivel_tele = local == "agendamento" and not gestante

    tarefas, avisos = [], []
    if (por_id.get("barreira") or {}).get("valor") or estado("sem_remedio") == "presente":
        tarefas.append({"para": "ACS", "tarefa": "Contato sobre barreira de acesso/remédio",
                        "detalhe": (por_id.get("barreira") or {}).get("valor") or "sem remédio"})
    if estado("pedido_dose") == "presente":
        avisos.append({"tipo": "pedido_dose_recusado", "mensagem": regras["mensagens"]["pedido_dose"]})
    fora = (por_id.get("fora_escopo") or {}).get("valor")
    if fora and prioridade == "programado":
        avisos.append({"tipo": "fora_escopo", "mensagem": regras["mensagens"]["fora_escopo"]})

    lac = lacunas(regras, alarmes_form, por_id, pa, dias_presencial)

    return {
        "lacunas": lac,
        "prioridade": prioridade,
        "local": local,
        "elegivel_teleconsulta": elegivel_tele,
        "pa_lida": f"{pa[0]}x{pa[1]}" if pa else None,
        "motivos": motivos,
        "mensagem_paciente": regras["mensagens"][prioridade],
        "ligar_192": prioridade == "imediato",
        "tarefas": tarefas,
        "avisos": avisos,
        "revisao_humana_obrigatoria": True,
    }


def lacunas(regras: dict, alarmes_form: dict, por_id: dict, pa, dias_presencial) -> list[dict]:
    """O que NÃO foi obtido com segurança e precisa ser confirmado na consulta (doc v2, §5.3 e §5.4).

    Ausência nunca vira "nega": se o formulário não respondeu "não" e o relato não negou, é lacuna.
    """
    out = []
    for aid, pergunta in regras["alarmes"].items():
        resp = (alarmes_form.get(aid) or "").lower()
        c = por_id.get(aid) or {}
        est = c.get("valor") or "nao_informado"
        if resp == "sim" or est == "presente":
            continue  # já é alarme: não é lacuna, é ação imediata
        if est == "contraditorio" or c.get("status") == "sem_evidencia":
            out.append({"campo": aid, "situacao": "contraditorio", "texto": f"{pergunta} relato ambíguo/contraditório",
                        "pergunta_sugerida": f"Confirmar com o paciente: {pergunta.lower()}", "evidencia": c.get("evidencia")})
        elif resp in ("", "nao_sei", "não sei") and est != "negado":
            out.append({"campo": aid, "situacao": "nao_conclusivo" if resp else "nao_informado",
                        "texto": f"{pergunta} resposta {'não conclusiva' if resp else 'não informada'}",
                        "pergunta_sugerida": f"Perguntar durante a consulta: {pergunta.lower()}", "evidencia": None})
    if not pa:
        out.append({"campo": "pa", "situacao": "nao_informado", "texto": "PA atual: não informada",
                    "pergunta_sugerida": "Aferir ou perguntar o último valor medido, com data e local.", "evidencia": None})
    if dias_presencial is None:
        out.append({"campo": "ultima_consulta_presencial", "situacao": "incerto", "texto": "Última consulta presencial: data incerta",
                    "pergunta_sugerida": "Conferir no PEC a data da última consulta presencial (regra dos 180 dias).", "evidencia": None})
    for cid, rot in (("sem_remedio", "Está sem o remédio da pressão"), ("gestacao", "Gestação")):
        c = por_id.get(cid) or {}
        if c.get("valor") == "contraditorio":
            out.append({"campo": cid, "situacao": "contraditorio", "texto": f"{rot}: informação contraditória",
                        "pergunta_sugerida": f"Esclarecer: {rot.lower()}?", "evidencia": c.get("evidencia")})
    return out


def reclassificar(atual: str, nova: str, justificativa: str | None, papel: str) -> dict:
    """Profissional muda a prioridade. Subir é livre; baixar exige enfermeiro/médico e justificativa."""
    if nova not in ORDEM:
        raise ValueError("prioridade inválida")
    baixando = ORDEM.index(nova) > ORDEM.index(atual)
    if baixando and papel not in ("enfermeiro", "medico"):
        raise PermissionError("Só enfermeiro(a) ou médico(a) pode baixar a prioridade.")
    if baixando and not (justificativa and len(justificativa.strip()) >= 10):
        raise ValueError("Baixar a prioridade exige justificativa (mín. 10 caracteres).")
    return {"de": atual, "para": nova, "baixou": baixando, "papel": papel, "justificativa": justificativa}


def barreira_acesso(regras: dict, decisao: dict, motivo: str, dias_presencial: int | None,
                    gestante: bool | None = None) -> dict:
    """Paciente diz que não consegue ir à UBS. A prioridade só pode SUBIR; muda só COMO o cuidado chega.

    - imediato: nada muda (SAMU vai até a pessoa);
    - prioritário/no dia: nunca vira teleconsulta; "no dia" sobe para prioritário (contato hoje) e a
      enfermagem combina visita domiciliar ou outra forma [convenção - validar];
    - programado: teleconsulta se última presencial ≤180 dias e não gestante (CFM 2.314/2022 art. 6º);
      senão segue presencial, com visita/horário alternativo combinado pelo ACS.
    """
    b = regras["barreira"]
    if motivo not in b["motivos"]:
        raise ValueError("motivo inválido")
    prio, lim = decisao["prioridade"], regras["limiares"]["dias_max_sem_presencial"]
    rotulo = b["motivos"][motivo]
    nova = {"prioridade": prio, "local": decisao["local"], "tarefas": [], "motivos": []}
    if prio == "imediato":
        nova.update(caso="imediato", mensagem=b["mensagens"]["imediato"])
        return nova
    if prio in ("prioritario", "no_dia"):
        if prio == "no_dia":
            nova["prioridade"] = "prioritario"
            nova["motivos"].append({"nivel": "prioritario", "regra": "barreira_acesso_no_dia",
                                    "detalhe": f"Precisa ser visto hoje e não consegue ir à UBS: {rotulo}",
                                    "fonte": "contato no mesmo dia [convenção - validar]"})
        nova["local"] = "presencial_ubs"
        nova["tarefas"].append({"para": "Enfermagem", "tarefa": "Ligar hoje: barreira de acesso",
                                "detalhe": f"{rotulo}. Avaliar visita domiciliar ou outra forma. Não substituir por teleconsulta."})
        nova.update(caso="prioritario", mensagem=b["mensagens"]["prioritario"])
        return nova
    elegivel = dias_presencial is not None and dias_presencial <= lim and not gestante
    if elegivel:
        nova["local"] = "teleconsulta"
        nova["tarefas"].append({"para": "Recepção", "tarefa": "Agendar teleconsulta (barreira de acesso)", "detalhe": rotulo})
        nova.update(caso="teleconsulta", mensagem=b["mensagens"]["teleconsulta"])
    else:
        nova["local"] = "presencial_ubs"
        nova["tarefas"].append({"para": "ACS", "tarefa": "Combinar visita domiciliar ou horário alternativo",
                                "detalhe": f"{rotulo}. Presencial obrigatória (>{lim} dias ou data desconhecida)."})
        nova["motivos"].append({"nivel": prio, "regra": "barreira_presencial_180d",
                                "detalhe": "Não consegue ir à UBS, mas a consulta presencial é obrigatória",
                                "fonte": "Res. CFM 2.314/2022 art. 6º"})
        nova.update(caso="presencial_necessario", mensagem=b["mensagens"]["presencial_necessario"])
    return nova
