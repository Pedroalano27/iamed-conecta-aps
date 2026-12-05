"""Painel de gestão da UBS: indicadores de acesso, segurança, uso da IA, teleconsulta e continuidade do cuidado.

Só leitura e só contagens: nenhum texto do paciente sai daqui, apenas números agregados dos casos da fila e dos
eventos da auditoria. É a visão da coordenação da UBS ou da gestão municipal: mostra se o acolhimento digital
está chegando a quem precisa e se a equipe consegue responder a tempo. Num piloto, os mesmos números alimentariam
os indicadores do Previne Brasil e o acompanhamento das ICSAP (Portaria SAS/MS 221/2008).
"""
from __future__ import annotations

from collections import Counter
from calendar import monthrange
from datetime import date, datetime, timezone
from decimal import Decimal, DecimalException
from statistics import median
from typing import Callable

from fastapi import APIRouter, Depends

from . import audit, sessao, triagem, uso_ia
from .config import env

# Ações que contam como "a equipe respondeu" ao caso (qualquer perfil logado).
ACOES_EQUIPE = {
    "reclassificacao", "sala_video_aberta", "checkin_agendado", "orientacao_publicada",
    "transcricao_local", "atendimento_concluido", "rascunho_gerado", "aviso_email_enviado",
}

_CUSTO_POR_ETAPA = {
    "acolhimento": "acolhimento",
    "conversa": "acolhimento",
    "ajuda_pergunta": "acolhimento",
    "orientacoes": "teleconsulta",
    "resumo_consulta": "teleconsulta",
}


def custos_ia() -> dict:
    """Resume o mês civil da instância, com projeção linear quando há medição completa."""
    escopo = {"escopo": "instancia"}
    if env("ACOLHE_USO_IA") == "0":
        return {**escopo, "estado": "desativado"}
    try:
        hoje = date.today()
        resumo = uso_ia.resumo(desde=hoje.replace(day=1))
        mes = resumo["mes"]
        custo = Decimal(mes["custo_estimado_reais"])
        teto = resumo["teto_reais"]
        teto_atingido = teto is not None and custo >= Decimal(teto)
        categorias = {
            nome: {"chamadas": 0, "sem_medicao": 0, "custo_estimado_reais": Decimal(0)}
            for nome in ("acolhimento", "teleconsulta", "outras_etapas")
        }
        for etapa, totais in mes["por_etapa"].items():
            grupo = categorias[_CUSTO_POR_ETAPA.get(etapa, "outras_etapas")]
            grupo["chamadas"] += totais["chamadas"]
            grupo["sem_medicao"] += totais["sem_medicao"]
            grupo["custo_estimado_reais"] += Decimal(totais["custo_estimado_reais"])
        for grupo in categorias.values():
            grupo["custo_estimado_reais"] = str(grupo["custo_estimado_reais"])

        projecao = None
        if mes["chamadas"] and not mes["sem_medicao"] and mes["referencia"] == hoje.isoformat()[:7]:
            dias_no_mes = monthrange(hoje.year, hoje.month)[1]
            projecao = str(round(custo * dias_no_mes / hoje.day, 2))
    except (OSError, ValueError, KeyError, TypeError, DecimalException):
        return {**escopo, "estado": "indisponivel"}

    return {
        **escopo,
        "estado": "disponivel",
        "mes": {chave: valor for chave, valor in mes.items() if chave != "por_etapa"},
        **categorias,
        "projecao_mes_reais": projecao,
        "teto_reais": teto,
        "teto_atingido": teto_atingido,
    }


def _quando(texto: str | None) -> datetime | None:
    if not texto:
        return None
    try:
        d = datetime.fromisoformat(texto)
    except ValueError:
        return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def _minutos(a: datetime, b: datetime) -> float:
    return round((b - a).total_seconds() / 60, 1)


def _mais_urgente(a: str, b: str) -> bool:
    return triagem.ORDEM.index(a) < triagem.ORDEM.index(b)


def _adesao(itens: list[dict], ids: set[str], registros: list[dict], quem: Counter) -> dict:
    gerados: dict[str, dict] = {}
    aprovados: set[str] = set()
    sem_edicao: list[bool] = []
    tempos: list[float] = []
    for registro in registros:
        evento = registro.get("evento")
        if evento not in ("rascunho_gerado", "aprovacao"):
            continue
        dados = registro.get("dados") or {}
        rid = dados.get("rascunho")
        if not rid:
            continue
        if evento == "rascunho_gerado":
            if dados.get("episodio") in ids:
                gerados.setdefault(rid, registro)
            continue
        if rid not in gerados or rid in aprovados:
            continue
        # A primeira aprovação mede o trabalho até a revisão inicial, mesmo se o texto mudar depois.
        aprovados.add(rid)
        gerado = gerados[rid]
        hash_gerado = gerado["dados"].get("hash")
        hash_aprovado = dados.get("hash")
        tipo = dados.get("tipo")
        if tipo == "reforcada_sem_alteracao":
            sem_edicao.append(True)
        elif hash_gerado and hash_aprovado:
            sem_edicao.append(hash_gerado == hash_aprovado)
        elif tipo == "normal_com_edicao":
            sem_edicao.append(False)
        inicio = _quando(gerado.get("quando"))
        fim = _quando(registro.get("quando"))
        if inicio and fim and fim >= inicio:
            tempos.append((fim - inicio).total_seconds() / 60)

    resumos_editados: list[bool] = []
    facilidade_paciente = {}
    for momento in ("acolhimento", "orientacao"):
        respostas = [item["_avaliacoes_paciente"][momento] for item in itens
                     if momento in item.get("_avaliacoes_paciente", {})]
        facilidade_paciente[momento] = {
            "respostas": len(respostas),
            "pct_facil": round(100 * respostas.count("facil") / len(respostas), 1) if respostas else None,
        }
    for item in itens:
        resumo = (item.get("consulta") or {}).get("resumo_medico") or {}
        if resumo.get("origem_llm") != "manual" and isinstance(resumo.get("editado"), bool):
            resumos_editados.append(resumo["editado"])

    return {
        "pct_rascunhos_aprovados_sem_edicao": round(100 * sum(sem_edicao) / len(sem_edicao), 1) if sem_edicao else None,
        "mediana_min_ate_aprovacao": round(median(tempos), 1) if tempos else None,
        "pct_resumos_editados": round(100 * sum(resumos_editados) / len(resumos_editados), 1) if resumos_editados else None,
        "acolhimentos_por_perfil": {perfil: quem[perfil] for perfil in ("paciente", "familiar", "acs")},
        "facilidade_paciente": facilidade_paciente,
    }


def indicadores(fila: dict, registros: list[dict], agora: datetime | None = None, *,
                auditoria_integra: bool | None = None) -> dict:
    """Calcula os indicadores a partir dos casos e da auditoria."""
    agora = agora or datetime.now(timezone.utc)
    if auditoria_integra is None:
        auditoria_integra = audit.verificar_integridade()
    itens = list(fila.values())
    ids = {x["id"] for x in itens}
    por_caso: dict[str, list[dict]] = {}
    inicio = min((_quando(x["criado"]) for x in itens if _quando(x["criado"])), default=agora)
    globais: Counter = Counter()
    for r in registros:
        cid = (r.get("dados") or {}).get("id")
        if cid in ids:
            por_caso.setdefault(cid, []).append(r)
        elif cid is None and (_quando(r.get("quando")) or agora) >= inicio:
            globais[r.get("evento", "")] += 1

    prioridade = Counter(x["decisao"]["prioridade"] for x in itens)
    quem = Counter(x.get("quem_preenche", "paciente") for x in itens)

    # Prioridade que o SISTEMA deu (com a IA), antes de qualquer mudança humana: o último evento de entrada/leitura.
    ia_subiu = so_formulario_teria_perdido_192 = 0
    humano_subiu = humano_baixou = 0
    primeira_acao: list[float] = []
    for x in itens:
        evs = por_caso.get(x["id"], [])
        sistema = next((e["dados"]["prioridade"] for e in reversed(evs)
                        if e["evento"] in ("acolhimento", "acolhimento_relato_lido") and e["dados"].get("prioridade")),
                       None)
        if sistema is None:  # sem auditoria (ex.: testes): usa a 1ª prioridade antes de reclassificação humana
            sistema = next((h["de"] for h in x.get("historico", []) if "de" in h), x["decisao"]["prioridade"])
        form = x.get("decisao_so_formulario") or sistema
        if _mais_urgente(sistema, form):
            ia_subiu += 1
            if sistema == "imediato":
                so_formulario_teria_perdido_192 += 1
        for h in x.get("historico", []):
            if "de" in h and "para" in h:
                humano_baixou += bool(h.get("baixou"))
                humano_subiu += _mais_urgente(h["para"], h["de"])
        criado = _quando(x["criado"])
        acao = next((_quando(e["quando"]) for e in evs if e["evento"] in ACOES_EQUIPE), None)
        if criado and acao:
            primeira_acao.append(_minutos(criado, acao))

    def _aguardando_efetivo(x: dict) -> bool:
        if x.get("status") != "aguardando_revisao":
            return False
        if x.get("reaberto_em") or x.get("orientacao_enviada"):
            return True
        ultimo = next((h["checkin"] for h in reversed(x.get("historico") or []) if "checkin" in h), None)
        if ultimo == "piorou":
            return True
        consulta = x.get("consulta") or {}
        teve_atendimento = bool(
            x.get("sala_video") or x.get("rascunhos") or consulta.get("resumo_medico")
            or consulta.get("estado") in ("gravando", "transcrevendo", "gerando", "pronto", "erro")
        )
        return not teve_atendimento

    aguardando = [x for x in itens if _aguardando_efetivo(x)]
    espera = {}
    for p in triagem.ORDEM:
        tempos = [_minutos(c, agora) for x in aguardando if x["decisao"]["prioridade"] == p and (c := _quando(x["criado"]))]
        espera[p] = {"casos": len(tempos), "mais_antigo_min": max(tempos) if tempos else None}

    checkins = Counter(h["checkin"] for x in itens for h in x.get("historico", []) if "checkin" in h)
    tarefas = [t for x in itens for t in x["decisao"].get("tarefas", [])]
    busca_ativa_pendente = 0
    for x in itens:
        if x.get("status") == "concluido":
            continue
        agenda = x.get("checkin_agendado") or {}
        if agenda.get("respondido_em"):
            continue
        busca_ativa_pendente += sum(1 for t in x["decisao"].get("tarefas", []) if t.get("tarefa", "").startswith("Busca ativa"))
    eventos_caso = Counter(e["evento"] for evs in por_caso.values() for e in evs)
    casos_com = lambda ev: sum(1 for evs in por_caso.values() if any(e["evento"] == ev for e in evs))  # noqa: E731
    publicadas = sum(1 for x in itens if x.get("orientacao_enviada"))

    return {
        "gerado_em": agora.isoformat(),
        "desde": inicio.isoformat(),
        "acesso": {
            "acolhimentos": len(itens),
            "por_quem_preenche": dict(quem),
            "com_ajuda": quem.get("familiar", 0) + quem.get("acs", 0),
            "pedido_atendimento_humano": sum(1 for x in itens if x["entrada"].get("pedido_humano")),
            "barreira_de_acesso": sum(1 for x in itens if x.get("barreira")),
            "conversa_guiada": sum(1 for x in itens if x.get("conversa")),
        },
        "seguranca": {
            "por_prioridade": {p: prioridade.get(p, 0) for p in triagem.ORDEM},
            "orientados_192": prioridade.get("imediato", 0),
            "pergunta_de_alarme_refeita_na_conversa": globais.get("conversa_pergunta_fixa_refeita", 0),
            "respostas_da_ia_bloqueadas": globais.get("conversa_resposta_bloqueada", 0),
            "auditoria_integra": auditoria_integra,
        },
        "ia": {
            "ia_subiu_prioridade": ia_subiu,
            "imediatos_que_so_o_formulario_nao_veria": so_formulario_teria_perdido_192,
            "ia_indisponivel_revisao_manual": sum(1 for x in itens if x.get("erro_ia")),
            "humano_subiu": humano_subiu,
            "humano_baixou_com_justificativa": humano_baixou,
            "duvidas_respondidas_no_link": eventos_caso.get("duvida_paciente", 0),
        },
        "equipe": {
            "aguardando_revisao": len(aguardando),
            "espera_por_prioridade": espera,
            "casos_com_acao_da_equipe": len(primeira_acao),
            "mediana_min_ate_primeira_acao": median(primeira_acao) if primeira_acao else None,
        },
        "teleconsulta": {
            "elegiveis": sum(1 for x in itens if x["decisao"].get("elegivel_teleconsulta")),
            "salas_abertas": casos_com("sala_video_aberta"),
            "orientacoes_publicadas": publicadas,
            "orientacoes_lidas_pelo_paciente": casos_com("orientacao_vista"),
        },
        "adesao": _adesao(itens, ids, registros, quem),
        "continuidade": {
            "links_abertos_pelo_paciente": casos_com("link_paciente_aberto"),
            "checkins_agendados": sum(1 for x in itens if x.get("checkin_agendado")),
            "checkins": {k: checkins.get(k, 0) for k in ("melhorou", "igual", "piorou", "barreira", "sem_resposta")},
            "piora_voltou_para_fila": checkins.get("piorou", 0),
            "busca_ativa_pendente": busca_ativa_pendente,
            "tarefas_acs": sum(1 for t in tarefas if t.get("para") == "ACS"),
        },
    }


def rotas(fila: Callable[[], dict], antes: Callable[[], None] = lambda: None) -> APIRouter:
    """Rotas do painel. `fila` devolve o dicionário de casos atual (pode ser trocado pela persistência)."""
    r = APIRouter()

    @r.get("/api/painel")
    def painel(s: dict = Depends(sessao.clinico)):
        antes()  # ex.: marca silêncio vencido como busca ativa antes de contar
        return indicadores(fila(), audit.listar(10**9))

    return r
