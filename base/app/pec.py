"""Formata um acolhimento para revisão e registro manual no e-SUS PEC."""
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


def exportar(item: dict, regras: dict, rascunhos: dict) -> dict:
    relato = item.get("relato_mascarado") or ""
    campos = {c["id"]: c for c in (item.get("extracao") or {}).get("campos", [])}
    queixa = _trecho(campos.get("motivo", {}), relato)
    dec = item["decisao"]
    respostas = item["entrada"].get("alarmes", {})
    sinais = []
    for chave, pergunta in {**regras["alarmes"], **regras.get("perguntas_prioridade", {})}.items():
        resposta = {"não": "nao", "não sei": "nao_sei"}.get(respostas.get(chave), respostas.get(chave))
        sinais.append({"id": chave, "pergunta": pergunta,
                       "resposta": resposta if resposta in RESPOSTAS else "nao_informado",
                       "trecho_relato": _trecho(campos.get(chave, {}), relato)})

    revisao = next((h for h in reversed(item.get("historico", [])) if "de" in h and "para" in h), None)
    orientacao = _orientacao_aprovada(item, rascunhos)
    dados = {
        "subjetivo": {"queixa": queixa, "relato_mascarado": relato},
        "objetivo": {"pa_referida": dec.get("pa_lida"), "sinais": sinais},
        "avaliacao": {"prioridade": dec["prioridade"], "motivos": dec["motivos"],
                      "ultima_reclassificacao": revisao, "ciap2": CIAP2},
        "plano": {"orientacao_aprovada": orientacao},
    }
    linhas = ["S — Subjetivo", f"Queixa referida — {queixa or 'não registrada separadamente'}",
              f"Relato mascarado — {relato or 'sem relato livre'}", "", "O — Objetivo",
              f"PA referida — {dec.get('pa_lida') or 'não informada'}", "Sinais relatados no acolhimento"]
    for sinal in sinais:
        linha = f"- {sinal['pergunta']} {RESPOSTAS[sinal['resposta']]} no formulário."
        if sinal["trecho_relato"]:
            linha += f" Trecho do relato: “{sinal['trecho_relato']}”."
        linhas.append(linha)

    linhas += ["", "A — Avaliação", f"Prioridade atual — {PRIORIDADES[dec['prioridade']]}"]
    if dec["motivos"]:
        linhas += ["Motivos registrados na triagem", *(f"- {m['detalhe']}" for m in dec["motivos"])]
    if revisao:
        linhas.append(f"Última reclassificação pela equipe — {PRIORIDADES[revisao['de']]} para {PRIORIDADES[revisao['para']]}."
                      + (f" Justificativa: {revisao['justificativa']}" if revisao.get("justificativa") else ""))
    linhas += [f"Sugestão CIAP-2 — {CIAP2['codigo']}, se a equipe confirmar hipertensão sem complicações.",
               "", "P — Plano"]
    if orientacao:
        linhas += [f"Orientação {orientacao['origem']} (versão {orientacao['versao']})", orientacao["texto"]]
    else:
        linhas.append("Sem orientação aprovada registrada.")
    resumo = (item.get("consulta") or {}).get("resumo_medico")
    if resumo and str(resumo.get("texto_final") or "").strip():
        revisado = bool(resumo.get("editado"))
        dados["teleconsulta"] = {"resumo_medico": resumo["texto_final"], "versao": resumo.get("versao"),
                                 "editado_pelo_medico": revisado}
        linhas += ["", f"Teleconsulta — resumo do médico (versão {resumo.get('versao') or 1}, "
                   + ("editado pelo médico)" if revisado else "texto gerado pela IA: conferir antes de registrar)"),
                   resumo["texto_final"]]
    if ident := item.get("identificacao"):
        sexo = SEXOS[ident["sexo"]]
        nascimento = date.fromisoformat(ident["nascimento"]).strftime("%d/%m/%Y")
        dados["identificacao"] = {"nome": ident["nome"], "nascimento": ident["nascimento"],
                                  "sexo": ident["sexo"], "sexo_rotulo": sexo}
        linhas[:0] = [f"Paciente — {ident['nome']}", f"Nascimento — {nascimento}", f"Sexo — {sexo}", ""]
    return {"soap": "\n".join(linhas), "dados": dados}
