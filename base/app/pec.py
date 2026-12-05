"""Formata um acolhimento/teleconsulta no modelo SOAP para revisão e registro manual no e-SUS PEC.

Estrutura clínica SOAP:
- S (Subjetivo): queixa principal nas palavras do paciente + HDA em texto corrido (relato e sintomas referidos).
- O (Objetivo): apenas dados objetivos aferidos (exame físico, PA, exames laboratoriais); nunca relatos subjetivos.
- A (Avaliação): percepção clínica, análise, hipóteses/problemas e sugestão CIAP-2 sujeita à confirmação médica.
- P (Plano): orientações em tópicos (prescrições, encaminhamentos, solicitação de exames, hábitos de vida e retorno).
"""
from __future__ import annotations

from datetime import date

from .identificacao import SEXOS
from .orientacoes import hash_texto

PRIORIDADES = {"imediato": "Imediato", "prioritario": "Prioritário", "no_dia": "No dia", "programado": "Programado"}
RESPOSTAS = {"sim": "Sim", "nao": "Não", "nao_sei": "Não sabe", "nao_informado": "Sem resposta"}
CIAP2 = {"codigo": "K86", "descricao": "Hipertensão sem complicações", "sugestao": True}


def _orientacao_aprovada(item: dict, rascunhos: dict) -> dict | None:
    opcoes = []
    publicada = item.get("orientacao_enviada")
    if publicada and publicada["hash"] == hash_texto(publicada["texto"]):
        opcoes.append((publicada["quando"], publicada["versao"], publicada["texto"], "publicada"))
    for rid in item.get("rascunhos", []):
        rascunho = rascunhos.get(rid)
        if not rascunho or rascunho["episodio"] != item["id"] or not (aprovacao := rascunho.get("aprovacao")):
            continue
        texto = rascunho["texto_atual"]
        if aprovacao["versao"] == rascunho["versao"] and aprovacao["hash"] == hash_texto(texto):
            opcoes.append((aprovacao["quando"], aprovacao["versao"], texto, "aprovada"))
    if opcoes:
        _, versao, texto, origem = max(opcoes, key=lambda opcao: opcao[0])
        return {"versao": versao, "texto": texto, "origem": origem}
    return None


def _trecho(campo: dict, relato: str) -> str | None:
    evidencia = campo.get("evidencia")
    if campo.get("status") in ("encontrado", "incerto") and evidencia and evidencia in relato:
        return evidencia
    return None


def _montar_hda(relato: str, sinais_subjetivos: list[dict], resumo_motivos: list[str]) -> str:
    """Desenvolvimento da queixa em texto corrido (S — Subjetivo), sem termos técnicos inventados."""
    partes: list[str] = []
    if relato.strip():
        partes.append(relato.strip().rstrip(".") + ".")
    elif resumo_motivos:
        partes.append(" ".join(m.strip().rstrip(".") + "." for m in resumo_motivos if m.strip()))

    presentes = [s["pergunta"].rstrip("?").lower() for s in sinais_subjetivos if s["resposta"] == "sim"]
    incertos = [s["pergunta"].rstrip("?").lower() for s in sinais_subjetivos if s["resposta"] == "nao_sei"]
    negados = [s["pergunta"].rstrip("?").lower() for s in sinais_subjetivos if s["resposta"] == "nao"]

    if presentes:
        partes.append("Refere no acolhimento: " + "; ".join(presentes) + ".")
    if incertos:
        partes.append("Não soube informar sobre: " + "; ".join(incertos) + ".")
    if negados:
        partes.append("Nega no formulário: " + "; ".join(negados) + ".")
    return " ".join(partes) if partes else "Sem relato livre registrado no acolhimento."


def _topicos_plano(orientacao: dict | None, resumo_decisoes: list[str], orientar_presencial: bool) -> list[str]:
    """Formata o Plano (P) em tópicos práticos (prescrições, encaminhamentos, exames, hábitos e retorno)."""
    topicos: list[str] = []
    if orientacao and orientacao.get("texto"):
        for linha in orientacao["texto"].splitlines():
            limpa = linha.strip()
            if not limpa:
                continue
            if limpa.endswith(":"):
                topicos.append(limpa)
            elif limpa.startswith("- "):
                topicos.append(limpa)
            else:
                topicos.append(f"- {limpa}")
    elif resumo_decisoes:
        topicos += [f"- {d}" for d in resumo_decisoes if d.strip()]
    if orientar_presencial and not any("presencial" in t.lower() for t in topicos):
        topicos.append(
            "- Encaminhamento/retorno: orientar acompanhamento presencial na UBS "
            "(Resolução CFM nº 2.314/2022 — acompanhamento presencial recomendado a cada 180 dias)."
        )
    return topicos


def exportar(item: dict, regras: dict, rascunhos: dict) -> dict:
    relato = item.get("relato_mascarado") or ""
    campos = {c["id"]: c for c in (item.get("extracao") or {}).get("campos", [])}
    queixa = _trecho(campos.get("motivo", {}), relato)
    dec = item["decisao"]
    respostas = item["entrada"].get("alarmes", {})

    # Sinais respondidos pelo paciente são SUBJETIVOS (pertencem ao S — Subjetivo, nunca ao O — Objetivo).
    sinais_subjetivos = []
    for chave, pergunta in {**regras["alarmes"], **regras.get("perguntas_prioridade", {})}.items():
        resposta = {"não": "nao", "não sei": "nao_sei"}.get(respostas.get(chave), respostas.get(chave))
        sinais_subjetivos.append({
            "id": chave,
            "pergunta": pergunta,
            "resposta": resposta if resposta in RESPOSTAS else "nao_informado",
            "trecho_relato": _trecho(campos.get(chave, {}), relato),
        })

    resumo = (item.get("consulta") or {}).get("resumo_medico") or {}
    resumo_motivos = [x["texto"] for x in (resumo.get("motivo") or []) if isinstance(x, dict) and x.get("status") == "ok" and x.get("texto")]
    resumo_pontos = [x["texto"] for x in (resumo.get("pontos") or []) if isinstance(x, dict) and x.get("status") == "ok" and x.get("texto")]
    resumo_decisoes = [x["texto"] for x in (resumo.get("decisoes") or []) if isinstance(x, dict) and x.get("status") == "ok" and x.get("texto")]

    hda = _montar_hda(relato, sinais_subjetivos, resumo_motivos)
    revisao = next((h for h in reversed(item.get("historico", [])) if "de" in h and "para" in h), None)
    orientacao = _orientacao_aprovada(item, rascunhos)
    orientar_presencial = bool(dec.get("orientar_presencial_pos_tele"))
    topicos_p = _topicos_plano(orientacao, resumo_decisoes, orientar_presencial)

    pa_lida = dec.get("pa_lida")
    dados = {
        "subjetivo": {
            "queixa_principal": queixa,
            "queixa": queixa,
            "hda": hda,
            "relato_mascarado": relato,
            "sinais_referidos": sinais_subjetivos,
        },
        "objetivo": {
            "pa_referida": pa_lida,
            "exame_fisico": None,
            "exames_laboratoriais": None,
        },
        "avaliacao": {
            "prioridade": dec["prioridade"],
            "motivos": dec["motivos"],
            "pontos_clinicos": resumo_pontos,
            "ultima_reclassificacao": revisao,
            "ciap2": CIAP2,
        },
        "plano": {
            "orientacao_aprovada": orientacao,
            "topicos": topicos_p,
        },
    }

    # Montagem do texto SOAP clínico para colar no e-SUS PEC
    linhas = [
        "S — Subjetivo",
        f"Queixa principal: {queixa or (resumo_motivos[0] if resumo_motivos else 'não registrada separadamente')}",
        f"HDA: {hda}",
        "",
        "O — Objetivo",
    ]
    if pa_lida:
        linhas.append(f"- PA referida pelo paciente (confirmar por aferição): {pa_lida} mmHg.")
    contexto_exame = "nesta teleconsulta" if (item.get("consulta") or item.get("sala_video")) else "neste acolhimento"
    linhas.append(f"- Exame físico / exames laboratoriais: sem novos dados objetivos aferidos {contexto_exame} (preencher se aferidos).")

    linhas += ["", "A — Avaliação"]
    linhas.append(f"- Classificação no acolhimento: {PRIORIDADES[dec['prioridade']]}.")
    if resumo_pontos:
        for ponto in resumo_pontos:
            linhas.append(f"- {ponto}")
    if dec["motivos"]:
        for m in dec["motivos"]:
            linhas.append(f"- Critério de triagem: {m['detalhe']}")
    if revisao:
        linhas.append(
            f"- Reclassificação pela equipe: {PRIORIDADES[revisao['de']]} → {PRIORIDADES[revisao['para']]}."
            + (f" Justificativa: {revisao['justificativa']}" if revisao.get("justificativa") else "")
        )
    linhas.append(f"- Hipótese/problema sugerido (confirmar clinicamente): CIAP-2 {CIAP2['codigo']} — {CIAP2['descricao']}.")

    linhas += ["", "P — Plano"]
    if topicos_p:
        if orientacao:
            linhas.append(f"Orientações ({orientacao['origem']}, versão {orientacao['versao']}):")
        linhas += topicos_p
    else:
        linhas.append("- Sem plano/orientação aprovada registrada até o momento (incluir prescrições, encaminhamentos, exames e hábitos de vida).")

    if resumo and str(resumo.get("texto_final") or "").strip():
        revisado = bool(resumo.get("editado"))
        dados["teleconsulta"] = {
            "resumo_medico": resumo["texto_final"],
            "versao": resumo.get("versao"),
            "editado_pelo_medico": revisado,
        }
        linhas += [
            "",
            f"Notas complementares da teleconsulta (versão {resumo.get('versao') or 1}, "
            + ("editado pelo médico)" if revisado else "texto gerado pela IA: conferir antes de registrar)"),
            resumo["texto_final"],
        ]

    if ident := item.get("identificacao"):
        sexo = SEXOS[ident["sexo"]]
        nascimento = date.fromisoformat(ident["nascimento"]).strftime("%d/%m/%Y")
        dados["identificacao"] = {
            "nome": ident["nome"],
            "nascimento": ident["nascimento"],
            "sexo": ident["sexo"],
            "sexo_rotulo": sexo,
        }
        linhas[:0] = [f"Paciente — {ident['nome']}", f"Nascimento — {nascimento}", f"Sexo — {sexo}", ""]

    return {"soap": "\n".join(linhas), "dados": dados}
