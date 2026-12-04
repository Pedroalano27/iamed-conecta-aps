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
PA_RX = re.compile(r"(\d{2,3})\s*(x|/|por|×)\s*(\d{1,3})(\s*/\s*\d{2,4})?", re.IGNORECASE)
_DATA_ANTES = re.compile(r"(?:dia|em|até|ate|desde|data|consulta|marcad[oa]|retorno|no)\s*$", re.IGNORECASE)


def carregar_regras(caminho: Path) -> dict:
    return yaml.safe_load(caminho.read_text(encoding="utf-8"))


def _leituras_pa(texto: str) -> list[tuple[int, int]]:
    out = []
    for m in PA_RX.finditer(texto):
        s, sep, d, ano = int(m.group(1)), m.group(2), int(m.group(3)), m.group(4)
        if sep == "/" and (ano or _DATA_ANTES.search(texto[max(0, m.start() - 15):m.start()])):
            continue  # "18/11/2026", "consulta em 18/11": é data, não PA
        if s < 30 and d < 30:  # "18 por 11"
            s, d = s * 10, d * 10
        if 60 <= s <= 300 and 30 <= d <= 200 and s > d:
            out.append((s, d))
    return out


def ler_pa(*textos: str | None) -> tuple[int, int] | None:
    """Todas as PAs de todas as fontes; devolve a MAIS GRAVE (cada fonte só sobe a prioridade)."""
    todas = [pa for t in textos if t for pa in _leituras_pa(str(t))]
    return max(todas, key=lambda pa: max(pa[0] / 180, pa[1] / 120)) if todas else None


def destino(regras: dict, prioridade: str, dias_presencial: int | None, gestante: bool) -> tuple[str, bool, str | None]:
    """Local coerente com a prioridade (usado na triagem, na reclassificação e no check-in).

    Res. CFM nº 2.314/2022: a teleconsulta é permitida mesmo sem data ou com ≥180 dias desde a
    última consulta presencial, acompanhada de orientação de seguimento presencial posterior.
    """
    lim = regras["limiares"]["dias_max_sem_presencial"]
    if prioridade == "imediato":
        return "samu_upa", False, None
    local = "presencial_ubs" if prioridade in ("prioritario", "no_dia") else "agendamento"
    motivo = None
    if dias_presencial is None or dias_presencial >= lim:
        motivo = ("última consulta presencial não informada — orientar acompanhamento presencial posterior"
                  if dias_presencial is None
                  else f"{dias_presencial} dias sem consulta presencial (≥ {lim}) — orientar acompanhamento presencial posterior")
    elegivel_tele = (local == "agendamento" and not gestante)
    return local, elegivel_tele, motivo


def _acima(pa, lim) -> bool:
    return bool(pa) and (pa[0] >= lim["sistolica"] or pa[1] >= lim["diastolica"])


def decidir(regras: dict, alarmes_form: dict | None, campos: list[dict] | None,
            pa_referida: str | None = None, dias_presencial: int | None = None,
            gestante_cadastro: bool | None = None, pa_extra: list[str] | None = None,
            cobrar_alarmes: bool = False, relato_nao_lido: bool = False) -> dict:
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

    contraditos = []  # "sim" no formulário que o relato NEGA: segue 192, mas a fila sinaliza para o profissional (Godoy 03/12)
    for aid, pergunta in regras["alarmes"].items():
        resp = (alarmes_form.get(aid) or "").lower()
        est = estado(aid)
        if resp == "sim":
            sobe("imediato", f"alarme_{aid}", f'Respondeu SIM: "{pergunta}"', "formulário · sinal de alarme [cab37 p.76; cab28 p.35]")
            if est == "negado":
                contraditos.append(aid)
        if est == "presente":
            ev = (por_id.get(aid) or {}).get("evidencia")
            sobe("imediato", f"alarme_{aid}", f'Relato descreve o sinal: "{ev}"', "relato, evidência literal · sinal de alarme [cab37 p.76; cab28 p.35]")
        if resp in ("nao_sei", "não sei"):
            sobe("prioritario", f"duvida_{aid}", f'Respondeu NÃO SEI: "{pergunta}"', "formulário · na dúvida, sobe [convenção de segurança - validar]")
        if est in ("contraditorio", "duvida_sem_evidencia"):
            sobe("prioritario", f"duvida_{aid}", "Relato ambíguo/contraditório sobre um sinal de alarme", "relato · na dúvida, sobe [convenção de segurança - validar]")

    pa = ler_pa(pa_referida, (por_id.get("pa_no_texto") or {}).get("valor"), *(pa_extra or []))
    # PA BAIXA (revisão cruzada final 03/12): "ontem 140x90, hoje 80x50" não pode sumir atrás da mais alta.
    baixa_lim = lim.get("pa_baixa") or {"sistolica": 90, "diastolica": 60}
    baixas = [p_ for t in (pa_referida, (por_id.get("pa_no_texto") or {}).get("valor"), *(pa_extra or [])) if t
              for p_ in _leituras_pa(str(t)) if p_[0] < baixa_lim["sistolica"] or p_[1] < baixa_lim["diastolica"]]
    if baixas:
        pb = min(baixas)
        sobe("prioritario", "pa_baixa", f"PA referida {pb[0]}x{pb[1]} baixa: avaliar hoje (pode ser efeito do remédio)",
             "PAS <90 ou PAD <60 [convenção de segurança - validar com Medicina]")
    risco_alto = (alarmes_form.get("risco_alto") or "").lower() == "sim"

    # Perguntas de prioridade (Godoy 03/12): "sim"/"não sei"/relato → prioritário; nunca 192 sozinhas.
    for pid, pergunta in (regras.get("perguntas_prioridade") or {}).items():
        resp = (alarmes_form.get(pid) or "").lower()
        est = estado(pid)
        if resp in ("sim", "nao_sei", "não sei") or est in ("presente", "contraditorio", "duvida_sem_evidencia"):
            origem = f'Respondeu {"SIM" if resp == "sim" else "NÃO SEI"}: "{pergunta}"' if resp in ("sim", "nao_sei", "não sei")                 else f'Relato: "{(por_id.get(pid) or {}).get("evidencia") or "ambíguo"}"'
            if pid == "dor_cabeca_subita_forte" and (resp == "sim" or est == "presente") and (_acima(pa, lim["pa_alta"]) or risco_alto):
                sobe("imediato", "cefaleia_subita_com_risco", origem + (f" + PA {pa[0]}x{pa[1]}" if _acima(pa, lim["pa_alta"]) else " + risco cardiovascular alto"),
                     "cefaleia súbita com PA elevada ou risco alto [Godoy 03/12; limiar = convenção - validar]")
            elif pid != "gestacao" or not (resp == "sim" or est == "presente"):  # gestação confirmada: bloco próprio abaixo
                sobe("prioritario", pid, origem, "revisão clínica [Godoy 03/12; cab37 p.76]")
    sintoma_leve = (por_id.get("sintoma_leve") or {}).get("valor")
    if _acima(pa, lim["pa_muito_alta"]):
        sobe("prioritario", "pa_muito_alta", f"PA referida {pa[0]}x{pa[1]} sem sinal de alarme: avaliação presencial garantida hoje",
             "SBC ≥180/120, urgência hipertensiva [Godoy 03/12]; cab37 p.35 e p.77")
    elif _acima(pa, lim["pa_alta"]):
        sobe("no_dia", "pa_alta", f"PA referida {pa[0]}x{pa[1]}", "Figura 2, >160/100 [cab37 p.37] (a validar)")
    elif _acima(pa, lim["pa_elevada"]) and sintoma_leve:
        sobe("no_dia", "pa_elevada_com_sintoma", f"PA {pa[0]}x{pa[1]} + sintoma leve: {sintoma_leve}", "estágio 1 [cab37 p.35] + sintoma [convenção - validar]")

    if estado("sem_remedio") == "presente":
        sobe("no_dia", "sem_remedio", "Está sem o anti-hipertensivo agora", "relato · adesão [cab37 p.63]")
    gestante = bool(gestante_cadastro) or estado("gestacao") == "presente" or (alarmes_form.get("gestacao") or "").lower() == "sim"
    if gestante:
        sobe("prioritario", "gestacao", "Gestante com hipertensão: fora do fluxo padrão, avaliar pré-natal", "regra de escopo [cab37 p.72–73, p.76]")

    if cobrar_alarmes:
        # Alarme sem resposta (ex.: "Prefiro atendimento humano" no meio das perguntas) e relato que não nega:
        # é dúvida, igual a "não sei" → prioritário [convenção de segurança - validar].
        sem_resp = [aid for aid in regras["alarmes"]
                    if (alarmes_form.get(aid) or "").lower() not in ("sim", "nao", "não", "nao_sei", "não sei")
                    and estado(aid) not in ("negado", "presente")]
        if sem_resp:
            sobe("prioritario", "alarme_nao_respondido", f"{len(sem_resp)} sinal(is) de alarme sem resposta",
                 "formulário incompleto · na dúvida, sobe [convenção de segurança - validar]")
    if relato_nao_lido:
        sobe("prioritario", "relato_nao_lido", "A IA não conseguiu ler o relato: um profissional precisa lê-lo hoje",
             "falha da IA · na dúvida, sobe [convenção de segurança - validar]")

    prioridade = min(candidatos, key=ORDEM.index)

    local, elegivel_tele, motivo_local = destino(regras, prioridade, dias_presencial, gestante)
    orientar_presencial = bool(
        prioridade != "imediato" and (dias_presencial is None or dias_presencial >= lim["dias_max_sem_presencial"])
    )
    if motivo_local:
        motivos.append({"nivel": prioridade, "regra": "presencial_180d", "detalhe": motivo_local,
                        "fonte": "Res. CFM 2.314/2022 art. 6º"})

    tarefas, avisos = [], []
    if elegivel_tele and orientar_presencial:
        avisos.append({
            "tipo": "acompanhamento_presencial_cfm",
            "mensagem": "Teleconsulta permitida, mas sem consulta presencial registrada nos últimos 180 dias: "
                        "orientar acompanhamento presencial posterior na UBS (Resolução CFM nº 2.314/2022).",
        })
    if (por_id.get("barreira") or {}).get("valor") or estado("sem_remedio") == "presente":
        tarefas.append({"para": "ACS", "tarefa": "Contato sobre barreira de acesso/remédio",
                        "detalhe": (por_id.get("barreira") or {}).get("valor") or "sem remédio"})
    if _acima(pa, lim["pa_muito_alta"]) and prioridade != "imediato":
        tarefas.append({"para": "Enfermagem", "tarefa": "Avaliação PRESENCIAL garantida hoje (PA ≥ 180/120)",
                        "detalhe": "Urgência hipertensiva: não substituir por teleconsulta [Godoy 03/12]."})
    if contraditos:
        sem = decidir(regras, {**alarmes_form, **{a: "nao" for a in contraditos}}, campos, pa_referida, dias_presencial,
                      gestante_cadastro, pa_extra, cobrar_alarmes, relato_nao_lido)
        avisos.append({"tipo": "alarme_contradito",
                       "mensagem": "Formulário marcou SIM, mas o relato nega: " + ", ".join(regras["alarmes"][a] for a in contraditos)
                                   + " O 192 foi mostrado por segurança; um profissional confirma e pode rebaixar com justificativa.",
                       "campos": contraditos, "prioridade_sugerida": sem["prioridade"]})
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
        "orientar_presencial_pos_tele": orientar_presencial,
        "pa_lida": f"{pa[0]}x{pa[1]}" if pa else None,
        "motivos": motivos,
        "mensagem_paciente": regras["mensagens"][prioridade],
        "ligar_192": prioridade == "imediato",
        "tarefas": tarefas,
        "avisos": avisos,
        "risco_alto": risco_alto,
        "gestante": gestante,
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
    # Perguntas de prioridade (Godoy 03/12): "não sei" ou relato ambíguo sobe para prioritário E vira pergunta da consulta.
    for pid, pergunta in (regras.get("perguntas_prioridade") or {}).items():
        resp = (alarmes_form.get(pid) or "").lower()
        c = por_id.get(pid) or {}
        if resp == "sim" or c.get("valor") == "presente":
            continue
        if resp in ("nao_sei", "não sei") or c.get("valor") == "contraditorio":
            out.append({"campo": pid, "situacao": "nao_conclusivo" if resp else "contraditorio",
                        "texto": f"{pergunta} resposta {'não conclusiva' if resp else 'ambígua no relato'}",
                        "pergunta_sugerida": f"Perguntar durante a consulta: {pergunta.lower()}", "evidencia": c.get("evidencia")})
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
    """Paciente diz que não consegue ir à UBS. A prioridade NUNCA baixa; muda só COMO o cuidado chega.

    Revisão clínica (Godoy, 03/12):
    - imediato: nada muda (SAMU vai até a pessoa);
    - prioritário: a enfermagem liga hoje e decide presencial ou teleconsulta conforme o quadro
      (visita domiciliar no mesmo dia não é realista); PA ≥180/120 = presencial garantida;
    - no dia ou programado: não sobe; teleconsulta se última presencial ≤180 dias e não gestante
      (CFM 2.314/2022 art. 6º); senão o ACS combina visita ou horário alternativo.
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
    if prio == "prioritario":
        pa_garantida = any(m.get("regra") == "pa_muito_alta" for m in decisao.get("motivos", []))
        nova["local"] = "presencial_ubs"
        nova["tarefas"].append({"para": "Enfermagem", "tarefa": "Ligar hoje: não consegue ir à UBS",
                                "detalhe": f"{rotulo}. " + ("PA ≥ 180/120: avaliação presencial garantida hoje, não substituir por teleconsulta."
                                                            if pa_garantida or gestante else
                                                            "Avaliar o quadro e decidir: presencial ou teleconsulta.")})
        nova.update(caso="prioritario", mensagem=b["mensagens"]["prioritario"])
        return nova
    elegivel = not gestante
    if elegivel:
        nova["local"] = "teleconsulta"
        detalhe_barreira = rotulo
        if dias_presencial is None or dias_presencial >= lim:
            detalhe_barreira += f". Orientar acompanhamento presencial posterior na UBS (Res. CFM 2.314/2022 — ≥{lim} dias ou sem data)."
            nova["motivos"].append({"nivel": prio, "regra": "presencial_180d",
                                    "detalhe": "Teleconsulta permitida com orientação de acompanhamento presencial posterior",
                                    "fonte": "Res. CFM 2.314/2022 art. 6º"})
        nova["tarefas"].append({"para": "Recepção", "tarefa": "Agendar teleconsulta (não consegue ir à UBS)", "detalhe": detalhe_barreira})
        nova.update(caso="teleconsulta", mensagem=b["mensagens"]["teleconsulta"])
    else:
        nova["local"] = "presencial_ubs"
        nova["tarefas"].append({"para": "ACS", "tarefa": "Combinar visita domiciliar ou horário alternativo",
                                "detalhe": f"{rotulo}. Presencial obrigatória: gestante não entra em teleconsulta."})
        nova["motivos"].append({"nivel": prio, "regra": "barreira_presencial_180d",
                                "detalhe": "Não consegue ir à UBS, mas a consulta presencial é obrigatória",
                                "fonte": "Res. CFM 2.314/2022 art. 6º"})
        nova.update(caso="presencial_necessario", mensagem=b["mensagens"]["presencial_necessario"])
    return nova
