"""Diagnóstico situacional do território da UBS (gestão APS, foco em hipertensão arterial).

Junta apenas dados AGREGADOS (nenhum dado pessoal):
1. Dados públicos municipais já tabulados (Vigitel 2023, SIH/SUS ICSAP 2023–2026 parcial, SIM 2023–2025 preliminar);
2. Indicadores agregados da própria UBS no AcolheAPS, com supressão de células de 1 a 4 casos ("<5");
3. Dados sintéticos e rotulados de território e e-SUS APS por UBS (em produção viriam do e-SUS APS e IBGE).

Princípios de segurança e governança:
- Nenhum campo individual (nome, CPF, relato, identificação, id de caso) entra nos agregados nem vai ao LLM.
- Todo número citado pela IA (resumo, destaques, limitações e ações) precisa existir nos agregados de entrada;
  qualquer número inventado bloqueia a aprovação e a publicação.
- Cada ação sugerida aponta seu indicador de origem (âncora); ações sem âncora válida são marcadas para revisão.
- Proíbe dose, prescrição ou conduta clínica individual: tudo é sugestão coletiva para a equipe planejar.
- Isolamento por UBS (chave da sessão) e mesmo teto mensal de gasto de IA (`uso_ia.py`).
- Nada é publicado sem aprovação explícita do gestor, registrada na auditoria sem conteúdo clínico.
"""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from copy import deepcopy
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from uuid import uuid4

from . import orientacoes, painel, sessao
from .config import ROOT
from .llm import LLMIndisponivel, complete_json
from .uso_ia import etapa

PASTA_TERRITORIO = ROOT / "data" / "territorio"
LIMIAR_PRIVACIDADE = 5

MAPA_TERRITORIO_UBS = {
    "UBS Demo Centro": "ubs_demo_centro.json",
    "UBS Demo Norte": "ubs_demo_norte.json",
    "UBS Demo Periferia": "ubs_demo_periferia.json",
}

EIXOS = ["promocao", "prevencao", "cura", "reabilitacao"]
ROTULOS_EIXO = {
    "promocao": "Promoção da saúde",
    "prevencao": "Prevenção de doença",
    "cura": "Cura e manejo assistencial",
    "reabilitacao": "Reabilitação e acompanhamento",
}

INDICADORES_ROTULOS = {
    "territorio_esus.populacao_adscrita": "População adscrita da UBS (sintético)",
    "territorio_esus.adultos_18_mais": "População adulta 18+ na área (sintético)",
    "territorio_esus.tipo_bairro": "Perfil urbanístico do bairro (sintético)",
    "territorio_esus.faixa_etaria_adulta_pct.18_a_44": "Faixa etária adulta 18–44 anos (%)",
    "territorio_esus.faixa_etaria_adulta_pct.45_a_64": "Faixa etária adulta 45–64 anos (%)",
    "territorio_esus.faixa_etaria_adulta_pct.65_mais": "Faixa etária idosa 65+ anos (%)",
    "territorio_esus.hipertensos_estimados": "Hipertensos estimados no território",
    "territorio_esus.hipertensos_cadastrados": "Hipertensos cadastrados no e-SUS",
    "territorio_esus.hipertensos_sem_cadastro": "Hipertensos estimados sem cadastro ativo",
    "territorio_esus.pct_hipertensos_cadastrados": "Cobertura de cadastro de hipertensos (%)",
    "territorio_esus.pa_aferida_semestre_pct": "PA aferida no semestre — indicador C5 (%)",
    "territorio_esus.consulta_semestral_has_pct": "Consulta semestral de hipertensão (%)",
    "territorio_esus.cobertura_acs_pct": "Cobertura de ACS no território (%)",
    "territorio_esus.equipes_esf": "Equipes de Saúde da Família na UBS",
    "territorio_esus.vulnerabilidade_social": "Vulnerabilidade social do território",
    "vigilancia_municipio.vigitel_2023.has_autorreferida_pct": "Vigitel 2023 Goiânia — HAS autorreferida em adultos (%)",
    "vigilancia_municipio.vigitel_2023.has_18_44_pct": "Vigitel 2023 Goiânia — HAS em 18–44 anos (%)",
    "vigilancia_municipio.vigitel_2023.has_45_64_pct": "Vigitel 2023 Goiânia — HAS em 45–64 anos (%)",
    "vigilancia_municipio.vigitel_2023.has_65_mais_pct": "Vigitel 2023 Goiânia — HAS em 65+ anos (%)",
    "vigilancia_municipio.vigitel_2023.hipertensos_usam_remedio_pct": "Vigitel 2023 Goiânia — hipertensos em uso de medicação (%)",
    "vigilancia_municipio.vigitel_2023.hipertensos_sem_remedio_pct": "Vigitel 2023 Goiânia — hipertensos sem uso de medicação (%)",
    "vigilancia_municipio.icsap_has_por_ano": "SIH/SUS Goiânia — série anual de ICSAP cardiovasculares (2023–2026)",
    "vigilancia_municipio.icsap_has_grupos_2025.angina_i20": "SIH/SUS 2025 Goiânia — ICSAP por Angina (I20)",
    "vigilancia_municipio.icsap_has_grupos_2025.cerebrovascular_i63_i69_g45_g46": "SIH/SUS 2025 Goiânia — ICSAP por AVC / Cerebrovascular",
    "vigilancia_municipio.icsap_has_grupos_2025.insuficiencia_cardiaca_i50_j81": "SIH/SUS 2025 Goiânia — ICSAP por Insuficiência cardíaca",
    "vigilancia_municipio.icsap_has_grupos_2025.hipertensao_i10_i11": "SIH/SUS 2025 Goiânia — ICSAP por Hipertensão (I10–I11)",
    "vigilancia_municipio.obitos_sim.2025.doencas_hipertensivas_i10_i15": "SIM 2025 Goiânia — óbitos por doenças hipertensivas (I10–I15)",
    "vigilancia_municipio.obitos_sim.2025.cerebrovasculares_i60_i69": "SIM 2025 Goiânia — óbitos por doenças cerebrovasculares",
    "vigilancia_municipio.obitos_sim.2025.isquemicas_i20_i25": "SIM 2025 Goiânia — óbitos por doenças isquêmicas do coração",
    "vigilancia_municipio.obitos_sim.2025.aparelho_circulatorio_i00_i99": "SIM 2025 Goiânia — óbitos do aparelho circulatório (I00–I99)",
    "vigilancia_municipio.obitos_sim.variacao_hipertensivas_2023_2025_pct": "SIM Goiânia — variação de óbitos hipertensivos 2023–2025 (%)",
    "acolheaps_ubs.acolhimentos_total": "AcolheAPS UBS — total de acolhimentos digitais",
    "acolheaps_ubs.com_ajuda_familiar_ou_acs": "AcolheAPS UBS — acolhimentos com ajuda de familiar ou ACS",
    "acolheaps_ubs.por_prioridade": "AcolheAPS UBS — distribuição por prioridade",
    "acolheaps_ubs.orientados_192": "AcolheAPS UBS — casos orientados ao 192",
    "acolheaps_ubs.barreiras_acesso": "AcolheAPS UBS — barreiras de acesso registradas",
    "acolheaps_ubs.tarefas_acs": "AcolheAPS UBS — tarefas atribuídas ao ACS",
    "acolheaps_ubs.busca_ativa_pendente": "AcolheAPS UBS — buscas ativas pendentes",
    "acolheaps_ubs.piora_voltou_para_fila": "AcolheAPS UBS — retornos à fila por 'Piorei'",
    "acolheaps_ubs.orientacoes_publicadas": "AcolheAPS UBS — orientações pós-consulta publicadas",
    "acolheaps_ubs.orientacoes_lidas": "AcolheAPS UBS — orientações lidas pelos pacientes",
    "acolheaps_ubs.checkins_agendados": "AcolheAPS UBS — check-ins agendados",
    "acolheaps_ubs.facilidade_acolhimento_pct": "AcolheAPS UBS — avaliação 'Foi fácil?' no acolhimento (%)",
    "acolheaps_ubs.facilidade_orientacao_pct": "AcolheAPS UBS — avaliação 'Foi fácil?' nas orientações (%)",
}

ESQUEMA = {
    "type": "object",
    "properties": {
        "diagnostico_situacional": {"type": "string"},
        "destaques_chave": {"type": "array", "items": {"type": "string"}},
        "acoes_sugeridas": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "eixo": {"type": "string", "enum": EIXOS},
                    "titulo": {"type": "string"},
                    "descricao": {"type": "string"},
                    "indicador_origem": {"type": "string"},
                    "evidencia_indicador": {"type": "string"},
                    "publico_alvo": {"type": "string"},
                },
                "required": ["eixo", "titulo", "descricao", "indicador_origem", "evidencia_indicador", "publico_alvo"],
                "additionalProperties": False,
            },
        },
        "limitacoes": {"type": "string"},
    },
    "required": ["diagnostico_situacional", "destaques_chave", "acoes_sugeridas", "limitacoes"],
    "additionalProperties": False,
}

SISTEMA = """Você apoia a coordenação de uma UBS do SUS na elaboração do DIAGNÓSTICO SITUACIONAL DO TERRITÓRIO,
com foco em hipertensão arterial e complicações cardiovasculares na APS, dentro da integralidade do SUS.
Você recebe APENAS dados agregados em JSON (sem nenhum dado individual) e devolve um rascunho de planejamento
que será revisado, editado e aprovado pelo gestor antes de qualquer publicação.

Regras inegociáveis:
1. NÚMEROS 100% FIÉIS À ENTRADA: todo número que você escrever (em diagnostico_situacional, destaques_chave,
   acoes_sugeridas ou limitacoes) DEVE existir literalmente nos valores do JSON de entrada. NUNCA invente,
   estime, arredonde de forma diferente, some de cabeça ou introduza prazos/metas/quantidades fora da entrada
   (por exemplo: não escreva "30 dias", "6 meses", "10% de redução" ou "3 grupos" se esses números não estiverem
   na entrada). Quando uma célula estiver como "<5", escreva "<5" ou "menos de 5" — nunca chute o valor exato.
2. ÂNCORA OBRIGATÓRIA EM CADA AÇÃO: em cada item de acoes_sugeridas, preencha indicador_origem EXATAMENTE com
   uma das chaves listadas em indicadores_disponiveis no JSON de entrada, e evidencia_indicador com o valor
   correspondente que está na entrada.
3. COBERTURA DOS 4 EIXOS DO SUS: inclua ao menos 1 ação sugerida para CADA um dos 4 eixos:
   - promocao (promoção da saúde no território, hábitos saudáveis, espaços comunitários);
   - prevencao (prevenção de agravos, busca ativa, aferição de PA/C5, rastreamento e cadastro);
   - cura (organização assistencial, teleconsulta, fluxo de prioridades, continuidade do cuidado na UBS);
   - reabilitacao (acompanhamento pós-evento cardiovascular, apoio multiprofissional, redução de barreiras).
   Produza entre 4 e 8 ações no total.
4. SEM AÇÃO CLÍNICA INDIVIDUAL: tudo é sugestão coletiva para a equipe planejar. NUNCA cite dose, posologia,
   nome de medicamento específico (ex.: losartana, enalapril, anlodipino, hidroclorotiazida), diagnóstico de pessoa
   ou conduta individual.
5. TRANSPARÊNCIA DE FONTES: em limitacoes, deixe explícito que os dados do território/e-SUS são sintéticos para
   demonstração (em produção viriam do e-SUS APS e IBGE) e que os dados de Vigitel, SIH/SUS (ICSAP) e SIM são do
   município inteiro de Goiânia (não desagregados por UBS), além da parcialidade de 2026.
6. Escreva em português do Brasil claro, direto e conciso (diagnostico_situacional com 1 a 2 parágrafos curtos).
"""

_CODIGOS_IGNORADOS = re.compile(
    r"\b(?:[IJG]\d{2}(?:\.\d)?|C5|UBS|APS|SUS|HAS|ICSAP|SIH|SIM|IBGE|ACS|ESF|PA|CV)\b",
    re.IGNORECASE,
)
_CHAVE_INDICADOR = re.compile(r"\b(?:territorio_esus|vigilancia_municipio|acolheaps_ubs)\.[a-z0-9_.]+\b")
_NUM_MILHAR_BR = re.compile(r"(?<![A-Za-z0-9])\d{1,3}(?:\.\d{3})+(?:,\d+)?(?![A-Za-z0-9]|[.,]\d)")
_NUM_DECIMAL = re.compile(r"(?<![A-Za-z0-9])\d+[.,]\d+(?![A-Za-z0-9]|[.,]\d)")
_NUM_INTEIRO = re.compile(r"(?<![A-Za-z0-9])\d+(?![A-Za-z0-9]|[.,]\d)")

_DOSE_INDIVIDUAL = re.compile(
    r"\b\d+(?:[.,]\d+)?\s*(?:mg|mcg|ml|ui|comprimidos?|capsulas?|gotas?)\b",
    re.IGNORECASE,
)
_FRASES_PROIBIDAS = (
    "dobrar a dose",
    "aumentar a dose",
    "reduzir a dose",
    "ajustar a dose",
    "prescrever",
    "prescricao individual",
    "suspender o remedio",
    "suspender o medicamento",
    "tomar comprimido",
)

_UNIDADES_QUANTIDADE = (
    "por cento", "pontos percentuais", "casos", "caso", "pacientes", "paciente", "pessoas", "pessoa",
    "adultos", "adulto", "idosos", "idoso", "hipertensos", "internacoes", "internacao", "obitos", "obito",
    "mortes", "morte", "milhoes", "milhao", "mil", "reais", "dias", "dia", "semanas", "semana",
    "meses", "mes", "anos", "ano", "equipes", "equipe", "grupos", "grupo", "visitas", "visita",
    "unidades", "unidade", "mg", "ml", "comprimidos", "comprimido", "vezes", "vez", "horas", "hora",
)


def _sem_acento(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", (texto or "").lower()) if unicodedata.category(c) != "Mn")


def _norm_decimal(texto: str) -> str | None:
    limpo = texto.strip()
    if not limpo:
        return None
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?", limpo):
        limpo = limpo.replace(".", "").replace(",", ".")
    else:
        limpo = limpo.replace(",", ".")
    try:
        valor = Decimal(limpo)
    except InvalidOperation:
        return None
    if not valor.is_finite():
        return None
    normalizado = format(valor.normalize(), "f")
    if "." in normalizado:
        normalizado = normalizado.rstrip("0").rstrip(".")
    return normalizado or "0"


def _suprimir_contagem(valor: int) -> int | str:
    """Oculta pequenas células (1 a 4 casos) como '<5' para reduzir risco de reidentificação."""
    n = int(valor or 0)
    if n <= 0:
        return 0
    if n < LIMIAR_PRIVACIDADE:
        return f"<{LIMIAR_PRIVACIDADE}"
    return n


def _suprimir_pct(denominador: int, pct: float | None) -> float | str | None:
    n = int(denominador or 0)
    if n <= 0 or pct is None:
        return None
    if n < LIMIAR_PRIVACIDADE:
        return f"<{LIMIAR_PRIVACIDADE}"
    return round(float(pct), 1)


def carregar_vigilancia(pasta: Path = PASTA_TERRITORIO) -> dict:
    return json.loads((pasta / "vigilancia_goiania.json").read_text(encoding="utf-8"))


def carregar_territorio(ubs: str, pasta: Path = PASTA_TERRITORIO) -> dict:
    arquivo = MAPA_TERRITORIO_UBS.get(ubs)
    if not arquivo:
        raise ValueError(f"Território sintético não encontrado para a unidade '{ubs}'.")
    dados = json.loads((pasta / arquivo).read_text(encoding="utf-8"))
    estimados = int(dados["hipertensos_estimados"])
    cadastrados = int(dados["hipertensos_cadastrados"])
    dados["hipertensos_sem_cadastro"] = max(0, estimados - cadastrados)
    dados["deficit_pa_meta_pp"] = round(max(0.0, float(dados["meta_pa_aferida_semestre_pct"]) - float(dados["pa_aferida_semestre_pct"])), 1)
    dados["deficit_consulta_meta_pp"] = round(max(0.0, float(dados["meta_consulta_semestral_has_pct"]) - float(dados["consulta_semestral_has_pct"])), 1)
    return dados


def montar_agregados(ubs: str, fila_ubs: dict, registros_ubs: list[dict], *, pasta: Path = PASTA_TERRITORIO) -> dict:
    """Monta o JSON de agregados da UBS (território sintético + vigilância municipal + AcolheAPS UBS).

    Função pura sobre a fila já filtrada pela UBS da sessão: nenhum campo de pessoa entra no retorno.
    """
    ind = painel.indicadores(fila_ubs, registros_ubs)
    territorio = carregar_territorio(ubs, pasta=pasta)
    vigilancia = carregar_vigilancia(pasta=pasta)

    acesso = ind["acesso"]
    seg = ind["seguranca"]
    tele = ind["teleconsulta"]
    cont = ind["continuidade"]
    fac = ind["adesao"]["facilidade_paciente"]

    acolhe_ubs = {
        "acolhimentos_total": _suprimir_contagem(acesso["acolhimentos"]),
        "com_ajuda_familiar_ou_acs": _suprimir_contagem(acesso["com_ajuda"]),
        "por_prioridade": {
            p: _suprimir_contagem(seg["por_prioridade"].get(p, 0))
            for p in ("imediato", "prioritario", "no_dia", "programado")
        },
        "orientados_192": _suprimir_contagem(seg["orientados_192"]),
        "barreiras_acesso": _suprimir_contagem(acesso["barreira_de_acesso"]),
        "tarefas_acs": _suprimir_contagem(cont["tarefas_acs"]),
        "busca_ativa_pendente": _suprimir_contagem(cont["busca_ativa_pendente"]),
        "piora_voltou_para_fila": _suprimir_contagem(cont["piora_voltou_para_fila"]),
        "orientacoes_publicadas": _suprimir_contagem(tele["orientacoes_publicadas"]),
        "orientacoes_lidas": _suprimir_contagem(tele["orientacoes_lidas_pelo_paciente"]),
        "checkins_agendados": _suprimir_contagem(cont["checkins_agendados"]),
        "respostas_facilidade_acolhimento": _suprimir_contagem(fac["acolhimento"]["respostas"]),
        "facilidade_acolhimento_pct": _suprimir_pct(fac["acolhimento"]["respostas"], fac["acolhimento"]["pct_facil"]),
        "respostas_facilidade_orientacao": _suprimir_contagem(fac["orientacao"]["respostas"]),
        "facilidade_orientacao_pct": _suprimir_pct(fac["orientacao"]["respostas"], fac["orientacao"]["pct_facil"]),
    }

    return {
        "escopo": {
            "ubs": ubs,
            "municipio": vigilancia["municipio"],
            "linha_cuidado": "hipertensao_arterial_aps",
            "aviso_dados_territorio": "dados de território sintéticos para demonstração",
            "privacidade": "somente dados agregados; células de 1 a 4 casos exibidas como '<5'; nenhum dado pessoal",
            "gerado_em": ind["gerado_em"],
        },
        "territorio_esus": territorio,
        "vigilancia_municipio": vigilancia,
        "acolheaps_ubs": acolhe_ubs,
        "indicadores_disponiveis": list(INDICADORES_ROTULOS.keys()),
    }


def dados_graficos(agregados: dict) -> dict:
    """Prepara séries prontas para gráficos acessíveis (SVG/HTML simples + tabela ao lado)."""
    ter = agregados["territorio_esus"]
    vig = agregados["vigilancia_municipio"]
    grupos_2025 = vig["icsap_has_grupos_2025"]
    max_grupo = max((g["internacoes"] for g in grupos_2025), default=1)
    anos = vig["icsap_has_por_ano"]
    max_ano = max((a["internacoes"] for a in anos), default=1)

    return {
        "pa_vs_meta": {
            "titulo": "Indicadores de acompanhamento de hipertensão contra a meta (e-SUS sintético)",
            "itens": [
                {
                    "id": "pa_aferida_semestre",
                    "rotulo": "PA aferida no semestre (indicador C5)",
                    "atual_pct": ter["pa_aferida_semestre_pct"],
                    "meta_pct": ter["meta_pa_aferida_semestre_pct"],
                    "deficit_pp": ter["deficit_pa_meta_pp"],
                    "situacao": "Na meta" if ter["pa_aferida_semestre_pct"] >= ter["meta_pa_aferida_semestre_pct"] else "Abaixo da meta",
                },
                {
                    "id": "consulta_semestral_has",
                    "rotulo": "Consulta semestral de hipertensão",
                    "atual_pct": ter["consulta_semestral_has_pct"],
                    "meta_pct": ter["meta_consulta_semestral_has_pct"],
                    "deficit_pp": ter["deficit_consulta_meta_pp"],
                    "situacao": "Na meta" if ter["consulta_semestral_has_pct"] >= ter["meta_consulta_semestral_has_pct"] else "Abaixo da meta",
                },
                {
                    "id": "cadastro_has",
                    "rotulo": "Hipertensos cadastrados sobre estimativa",
                    "atual_pct": ter["pct_hipertensos_cadastrados"],
                    "meta_pct": ter["meta_pa_aferida_semestre_pct"],
                    "deficit_pp": round(max(0.0, float(ter["meta_pa_aferida_semestre_pct"]) - float(ter["pct_hipertensos_cadastrados"])), 1),
                    "situacao": "Na meta" if ter["pct_hipertensos_cadastrados"] >= ter["meta_pa_aferida_semestre_pct"] else "Abaixo da meta",
                },
            ],
        },
        "icsap_por_grupo_2025": {
            "titulo": "Internações evitáveis ligadas à HAS por grupo — Goiânia 2025 (SIH/SUS)",
            "escopo": "Município de Goiânia inteiro",
            "max_internacoes": max_grupo,
            "itens": [
                {
                    "grupo": g["grupo"],
                    "rotulo": g["rotulo"],
                    "cid": g["cid"],
                    "internacoes": g["internacoes"],
                    "pct_barra": round(100 * g["internacoes"] / max_grupo, 1) if max_grupo else 0.0,
                    "valor_sus_milhoes": g["valor_sus_milhoes"],
                    "obitos_hospitalares": g["obitos_hospitalares"],
                }
                for g in grupos_2025
            ],
        },
        "icsap_por_ano": {
            "titulo": "Evolução anual de ICSAP cardiovasculares — Goiânia 2023–2026 (SIH/SUS)",
            "escopo": "Município de Goiânia inteiro (2026 parcial jan–set)",
            "max_internacoes": max_ano,
            "itens": [
                {
                    "ano": a["ano"],
                    "parcial": a["parcial"],
                    "periodo": a["periodo"],
                    "internacoes": a["internacoes"],
                    "pct_barra": round(100 * a["internacoes"] / max_ano, 1) if max_ano else 0.0,
                    "pct_total_internacoes": a["pct_total_internacoes"],
                    "valor_sus_milhoes": a["valor_sus_milhoes"],
                    "obitos_hospitalares": a["obitos_hospitalares"],
                }
                for a in anos
            ],
        },
    }


def _numeros_na_entrada(agregados: dict) -> set[str]:
    """Extrai o conjunto fechado de números autorizados presentes nos valores do JSON de agregados."""
    permitidos: set[str] = set()

    def percorrer(obj):
        if type(obj) in (int, float):
            if n := _norm_decimal(str(obj)):
                permitidos.add(n)
        elif isinstance(obj, dict):
            for k, v in obj.items():
                if k in ("gerado_em", "indicadores_disponiveis"):
                    continue
                if k in ("18_a_44", "45_a_64", "65_mais", "adultos_18_mais"):
                    for d in re.findall(r"\d+", k):
                        if n := _norm_decimal(d):
                            permitidos.add(n)
                percorrer(v)
        elif isinstance(obj, list):
            for item in obj:
                percorrer(item)
        elif isinstance(obj, str):
            permitidos.update(extrair_numeros_texto(obj))

    percorrer(agregados)
    # 192 (SAMU) e 5 (limiar de privacidade <5) fazem parte explícita dos rótulos/regras da entrada.
    permitidos.update({"5", "192"})
    return permitidos


def _numeros_por_extenso_quantificados(texto: str) -> set[str]:
    """Detecta numerais por extenso acompanhados de unidade/quantidade (ex.: 'cinquenta por cento', 'três casos')."""
    normalizado = _sem_acento(texto)
    toks = re.findall(r"[a-z]+", normalizado)
    encontrados: set[str] = set()
    i = 0
    while i < len(toks):
        if toks[i] in orientacoes.PALAVRAS_NUM:
            total, j, palavras = 0, i, []
            while j < len(toks) and (
                toks[j] in orientacoes.PALAVRAS_NUM
                or (toks[j] == "e" and j + 1 < len(toks) and toks[j + 1] in orientacoes.PALAVRAS_NUM and palavras)
            ):
                if toks[j] == "mil":
                    total = max(total, 1) * 1000
                    palavras.append("mil")
                elif toks[j] != "e":
                    total += orientacoes.PALAVRAS_NUM[toks[j]]
                    palavras.append(toks[j])
                j += 1
            seguinte = " ".join(toks[j : j + 2])
            if not (palavras in (["um"], ["uma"])) and any(
                seguinte == u or seguinte.startswith(u + " ") for u in _UNIDADES_QUANTIDADE
            ):
                encontrados.add(str(total))
            i = j
        else:
            i += 1
    return encontrados


def extrair_numeros_texto(texto: str) -> set[str]:
    """Extrai todos os números citados em um texto da IA, preservando códigos técnicos (CID/C5/chaves)."""
    if not texto:
        return set()
    # Remove chaves de indicadores e códigos CID/C5 para não gerar falsos positivos nem vazar dígitos de CID.
    limpo = _CHAVE_INDICADOR.sub(" ", texto)
    limpo = _CODIGOS_IGNORADOS.sub(" ", limpo)

    encontrados: set[str] = set()

    def coletar(padrao: re.Pattern, alvo: str) -> str:
        def substituir(m: re.Match) -> str:
            if n := _norm_decimal(m.group(0)):
                encontrados.add(n)
            return " "
        return padrao.sub(substituir, alvo)

    limpo = coletar(_NUM_MILHAR_BR, limpo)
    limpo = coletar(_NUM_DECIMAL, limpo)
    limpo = coletar(_NUM_INTEIRO, limpo)
    encontrados.update(_numeros_por_extenso_quantificados(limpo))
    return encontrados


def _termos_proibidos_texto(texto: str) -> list[str]:
    achados: set[str] = set()
    if _DOSE_INDIVIDUAL.search(texto or ""):
        achados.add("dose ou posologia individual")
    norm = _sem_acento(texto or "")
    for frase in _FRASES_PROIBIDAS:
        if frase in norm:
            achados.add(frase)
    for rem in sorted(orientacoes._remedios(texto or "")):
        achados.add(f"medicamento individual ({rem})")
    return sorted(achados)


def _normalizar_texto_hash(diagnostico_situacional: str, destaques_chave: list[str], acoes_sugeridas: list[dict], limitacoes: str) -> str:
    estrutura = {
        "diagnostico_situacional": re.sub(r"\s+", " ", unicodedata.normalize("NFC", diagnostico_situacional or "")).strip(),
        "destaques_chave": [re.sub(r"\s+", " ", unicodedata.normalize("NFC", d or "")).strip() for d in destaques_chave],
        "acoes_sugeridas": [
            {
                "eixo": (a.get("eixo") or "").strip(),
                "titulo": re.sub(r"\s+", " ", unicodedata.normalize("NFC", a.get("titulo") or "")).strip(),
                "descricao": re.sub(r"\s+", " ", unicodedata.normalize("NFC", a.get("descricao") or "")).strip(),
                "indicador_origem": (a.get("indicador_origem") or "").strip(),
                "evidencia_indicador": re.sub(r"\s+", " ", unicodedata.normalize("NFC", a.get("evidencia_indicador") or "")).strip(),
                "publico_alvo": re.sub(r"\s+", " ", unicodedata.normalize("NFC", a.get("publico_alvo") or "")).strip(),
            }
            for a in acoes_sugeridas
        ],
        "limitacoes": re.sub(r"\s+", " ", unicodedata.normalize("NFC", limitacoes or "")).strip(),
    }
    return json.dumps(estrutura, ensure_ascii=False, sort_keys=True)


def hash_conteudo(diagnostico_situacional: str, destaques_chave: list[str], acoes_sugeridas: list[dict], limitacoes: str) -> str:
    return hashlib.sha256(_normalizar_texto_hash(diagnostico_situacional, destaques_chave, acoes_sugeridas, limitacoes).encode("utf-8")).hexdigest()


def verificar_diagnostico(
    agregados: dict,
    diagnostico_situacional: str,
    destaques_chave: list[str],
    acoes_sugeridas: list[dict],
    limitacoes: str,
) -> tuple[list[dict], dict]:
    """Verifica números contra a entrada, âncoras das ações, cobertura dos 4 eixos e proibição de dose individual."""
    permitidos = _numeros_na_entrada(agregados)
    indicadores_validos = set(agregados.get("indicadores_disponiveis") or INDICADORES_ROTULOS.keys())

    numeros_inventados: set[str] = set()
    termos_proibidos: set[str] = set()

    textos_gerais = [diagnostico_situacional or "", limitacoes or "", *(destaques_chave or [])]
    for txt in textos_gerais:
        numeros_inventados.update(extrair_numeros_texto(txt) - permitidos)
        termos_proibidos.update(_termos_proibidos_texto(txt))

    acoes_verificadas: list[dict] = []
    acoes_para_revisao: list[str] = []
    acoes_sem_ancora: list[str] = []

    for idx, acao in enumerate(acoes_sugeridas or []):
        aid = str(acao.get("id") or f"a{idx + 1}")
        eixo = str(acao.get("eixo") or "").strip().lower()
        titulo = str(acao.get("titulo") or "").strip()
        descricao = str(acao.get("descricao") or "").strip()
        indicador = str(acao.get("indicador_origem") or "").strip()
        evidencia = str(acao.get("evidencia_indicador") or "").strip()
        publico = str(acao.get("publico_alvo") or "").strip()

        problemas: list[str] = []
        if eixo not in EIXOS:
            problemas.append("eixo inválido (use promocao, prevencao, cura ou reabilitacao)")
        if not indicador or indicador not in indicadores_validos:
            problemas.append("ação sem indicador de origem válido (âncora obrigatória)")
            acoes_sem_ancora.append(aid)
        if not titulo or not descricao:
            problemas.append("título ou descrição em branco")

        texto_acao = " ".join([titulo, descricao, evidencia, publico])
        inv_acao = sorted(extrair_numeros_texto(texto_acao) - permitidos)
        if inv_acao:
            problemas.append(f"número(s) não encontrado(s) na entrada: {', '.join(inv_acao)}")
            numeros_inventados.update(inv_acao)
        proib_acao = _termos_proibidos_texto(texto_acao)
        if proib_acao:
            problemas.append(f"conteúdo clínico individual proibido: {', '.join(proib_acao)}")
            termos_proibidos.update(proib_acao)

        status = "revisar" if problemas else "ok"
        if status == "revisar":
            acoes_para_revisao.append(aid)

        acoes_verificadas.append({
            "id": aid,
            "eixo": eixo,
            "eixo_rotulo": ROTULOS_EIXO.get(eixo, eixo or "Não informado"),
            "titulo": titulo,
            "descricao": descricao,
            "indicador_origem": indicador,
            "indicador_rotulo": INDICADORES_ROTULOS.get(indicador, ""),
            "evidencia_indicador": evidencia,
            "publico_alvo": publico,
            "status": status,
            "problemas": problemas,
            "rotulo_sugestao": "Sugestão para a equipe planejar",
        })

    cobertura = {e: any(a["eixo"] == e for a in acoes_verificadas) for e in EIXOS}
    eixos_faltantes = [e for e, ok in cobertura.items() if not ok]
    motivos: list[str] = []
    if not (diagnostico_situacional or "").strip():
        motivos.append("Texto do diagnóstico situacional está vazio.")
    if numeros_inventados:
        motivos.append(f"Número(s) citado(s) não existem nos agregados de entrada: {', '.join(sorted(numeros_inventados))}.")
    if termos_proibidos:
        motivos.append(f"Termo(s) de prescrição/conduta individual proibido(s): {', '.join(sorted(termos_proibidos))}.")
    if acoes_sem_ancora:
        motivos.append(f"{len(acoes_sem_ancora)} ação(ões) sem indicador de origem válido marcada(s) para revisão.")
    elif acoes_para_revisao:
        motivos.append(f"{len(acoes_para_revisao)} ação(ões) marcada(s) para revisão.")

    verificacao = {
        "bloqueado": bool(motivos),
        "bloqueado_por_numero": bool(numeros_inventados),
        "numeros_inventados": sorted(numeros_inventados),
        "termos_proibidos": sorted(termos_proibidos),
        "acoes_sem_ancora": acoes_sem_ancora,
        "acoes_para_revisao": acoes_para_revisao,
        "cobertura_eixos": cobertura,
        "eixos_cobertos": sum(1 for ok in cobertura.values() if ok),
        "eixos_faltantes": eixos_faltantes,
        "motivos_bloqueio": motivos,
    }
    return acoes_verificadas, verificacao


def _gerar_mock_deterministico(agregados: dict) -> dict:
    """Resposta determinística para LLM_PROVIDER=mock usando exclusivamente números presentes na entrada."""
    ter = agregados["territorio_esus"]
    vig = agregados["vigilancia_municipio"]
    vigitel = vig["vigitel_2023"]
    grupos = {g["grupo"]: g for g in vig["icsap_has_grupos_2025"]}
    ano_2025 = next(a for a in vig["icsap_has_por_ano"] if a["ano"] == 2025)
    sim_2025 = vig["obitos_sim"]["2025"]
    acolhe = agregados["acolheaps_ubs"]

    avc = grupos["cerebrovascular_i63_i69_g45_g46"]
    ic = grupos["insuficiencia_cardiaca_i50_j81"]
    angina = grupos["angina_i20"]

    diag = (
        f"A {ter['ubs']} ({ter['tipo_bairro_rotulo']}) atende {ter['populacao_adscrita']} pessoas adscritas "
        f"({ter['adultos_18_mais']} adultos), com {ter['hipertensos_cadastrados']} hipertensos cadastrados de "
        f"{ter['hipertensos_estimados']} estimados ({ter['pct_hipertensos_cadastrados']}%). "
        f"A aferição semestral de PA (C5) está em {ter['pa_aferida_semestre_pct']}%, abaixo da meta de "
        f"{ter['meta_pa_aferida_semestre_pct']}% (diferença de {ter['deficit_pa_meta_pp']} pontos percentuais), "
        f"e a cobertura de ACS é de {ter['cobertura_acs_pct']}%. "
        f"No município de {vig['municipio']}, o Vigitel 2023 aponta {vigitel['has_autorreferida_pct']}% de adultos com HAS "
        f"({vigitel['has_65_mais_pct']}% entre 65+ anos) e {vigitel['hipertensos_sem_remedio_pct']}% sem uso de medicação; "
        f"em 2025 houve {ano_2025['internacoes']} internações ICSAP cardiovasculares (R$ {ano_2025['valor_sus_milhoes']} milhões "
        f"e {ano_2025['obitos_hospitalares']} óbitos hospitalares), com {sim_2025['doencas_hipertensivas_i10_i15']} óbitos "
        f"por doenças hipertensivas no SIM. No AcolheAPS desta unidade, os acolhimentos registrados somam {acolhe['acolhimentos_total']} "
        f"e as barreiras de acesso somam {acolhe['barreiras_acesso']}."
    )
    destaques = [
        f"PA aferida no semestre (C5) em {ter['pa_aferida_semestre_pct']}% contra meta de {ter['meta_pa_aferida_semestre_pct']}%.",
        f"{ter['hipertensos_sem_cadastro']} hipertensos estimados seguem sem cadastro ativo na unidade.",
        f"Em Goiânia (2025), AVC/cerebrovascular somou {avc['internacoes']} internações e {avc['obitos_hospitalares']} óbitos hospitalares; insuficiência cardíaca somou {ic['internacoes']} internações e {ic['obitos_hospitalares']} óbitos.",
        f"Óbitos por doenças hipertensivas no SIM de Goiânia cresceram {vig['obitos_sim']['variacao_hipertensivas_2023_2025_pct']}% entre 2023 e 2025.",
    ]
    acoes = [
        {
            "eixo": "promocao",
            "titulo": "Grupos territoriais de alimentação saudável e atividade física",
            "descricao": "Organizar grupos coletivos de educação em saúde e caminhada em espaços comunitários do território, priorizando adultos e idosos (65+ anos).",
            "indicador_origem": "territorio_esus.faixa_etaria_adulta_pct.65_mais",
            "evidencia_indicador": f"Faixa etária 65+ representa {ter['faixa_etaria_adulta_pct']['65_mais']}% dos adultos da área; no Vigitel 2023 a HAS atinge {vigitel['has_65_mais_pct']}% nesse grupo.",
            "publico_alvo": "Adultos e idosos (65+ anos) residentes na área adscrita",
        },
        {
            "eixo": "prevencao",
            "titulo": "Mutirão territorial de aferição de PA (C5) e busca ativa cadastral",
            "descricao": "Planejar ações de busca ativa com os ACS e pontos de aferição de PA para ampliar o cadastro de hipertensos e aproximar o indicador C5 da meta de 70%.",
            "indicador_origem": "territorio_esus.pa_aferida_semestre_pct",
            "evidencia_indicador": f"PA aferida no semestre em {ter['pa_aferida_semestre_pct']}% (meta {ter['meta_pa_aferida_semestre_pct']}%) e {ter['hipertensos_sem_cadastro']} hipertensos estimados sem cadastro.",
            "publico_alvo": "Hipertensos cadastrados sem aferição semestral e adultos sem cadastro ativo",
        },
        {
            "eixo": "cura",
            "titulo": "Organização da agenda mista (presencial e teleconsulta) para continuidade do cuidado",
            "descricao": "Integrar o acolhimento digital do AcolheAPS à agenda das equipes ESF para reduzir barreiras de acesso, fortalecer o retorno semestral e orientar sinais de alarme para o 192.",
            "indicador_origem": "territorio_esus.consulta_semestral_has_pct",
            "evidencia_indicador": f"Consulta semestral de hipertensão em {ter['consulta_semestral_has_pct']}% (meta {ter['meta_consulta_semestral_has_pct']}%) e {vigitel['hipertensos_sem_remedio_pct']}% sem uso contínuo de medicação no Vigitel 2023.",
            "publico_alvo": "Pessoas com hipertensão acompanhadas pelas equipes ESF da UBS",
        },
        {
            "eixo": "reabilitacao",
            "titulo": "Fluxo de seguimento multiprofissional pós-internação cardiovascular",
            "descricao": "Estruturar vigilância de altas hospitalares por AVC, insuficiência cardíaca e angina em articulação com a equipe multiprofissional e visitas do ACS para apoiar a reabilitação e evitar reinternações.",
            "indicador_origem": "vigilancia_municipio.icsap_has_grupos_2025.cerebrovascular_i63_i69_g45_g46",
            "evidencia_indicador": f"Em Goiânia (2025): AVC ({avc['internacoes']} internações, {avc['obitos_hospitalares']} óbitos), insuficiência cardíaca ({ic['internacoes']} internações) e angina ({angina['internacoes']} internações).",
            "publico_alvo": "Moradores egressos de internação por complicações cardiovasculares na área da UBS",
        },
    ]
    limitacoes = (
        "Os dados de território e e-SUS APS desta demonstração são sintéticos (em produção viriam do e-SUS APS e do IBGE). "
        "Os dados de Vigitel 2023, SIH/SUS (ICSAP 2023–2026, sendo 2026 parcial jan–set) e SIM (2025 preliminar) referem-se ao "
        "município de Goiânia inteiro, e células com menos de 5 casos na UBS aparecem como '<5'. Todas as ações são sugestões "
        "para a equipe planejar e dependem de aprovação do gestor."
    )
    return {
        "diagnostico_situacional": diag,
        "destaques_chave": destaques,
        "acoes_sugeridas": acoes,
        "limitacoes": limitacoes,
    }


def teto_ia_atingido() -> tuple[bool, dict]:
    custo = painel.custos_ia()
    return bool(custo.get("teto_atingido")), custo


def gerar_diagnostico_ia(agregados: dict) -> dict:
    """Chama o LLM apenas com o JSON de agregados e executa o verificador determinístico."""
    atingido, _ = teto_ia_atingido()
    if atingido:
        raise LLMIndisponivel("Teto mensal de IA atingido")

    payload_json = json.dumps(agregados, ensure_ascii=False, indent=2)
    user = (
        "DADOS AGREGADOS DO TERRITÓRIO E DA UBS (nenhum dado pessoal):\n"
        f"{payload_json}\n\n"
        "Elabore o diagnóstico situacional curto e as ações sugeridas nos 4 eixos do SUS, "
        "usando exclusivamente números presentes neste JSON e ancorando cada ação em indicadores_disponiveis."
    )
    with etapa("diagnostico_territorio"):
        bruto, origem = complete_json(SISTEMA, user, ESQUEMA, gravar=False)

    if origem == "mock" and not bruto:
        bruto = _gerar_mock_deterministico(agregados)

    diag = str(bruto.get("diagnostico_situacional") or "").strip()
    destaques = [str(x).strip() for x in (bruto.get("destaques_chave") or []) if str(x).strip()]
    acoes_brutas = bruto.get("acoes_sugeridas") or []
    limitacoes = str(bruto.get("limitacoes") or "").strip()
    acoes, verificacao = verificar_diagnostico(agregados, diag, destaques, acoes_brutas, limitacoes)
    h = hash_conteudo(diag, destaques, acoes, limitacoes)
    agora = datetime.now(timezone.utc).isoformat()
    return {
        "id": uuid4().hex[:8],
        "versao": 1,
        "estado": "rascunho",
        "origem_llm": origem,
        "gerado_em": agora,
        "atualizado_em": agora,
        "diagnostico_situacional": diag,
        "destaques_chave": destaques,
        "acoes_sugeridas": acoes,
        "limitacoes": limitacoes,
        "verificacao": verificacao,
        "hash_gerado": h,
        "hash_atual": h,
        "aprovacao": None,
    }


class DiagnosticosTerritorio:
    """Gerencia rascunhos, revisões, aprovações e publicações isolados por UBS."""

    def __init__(self, auditar):
        self.db: dict[str, dict] = {}  # chave = nome exato da UBS da sessão
        self.auditar = auditar

    def _registro(self, ubs: str) -> dict:
        return self.db.setdefault(ubs, {"ubs": ubs, "rascunho": None, "publicado": None})

    def obter(self, ubs: str) -> dict:
        reg = self.db.get(ubs)
        if not reg:
            return {"ubs": ubs, "rascunho": None, "publicado": None}
        return deepcopy(reg)

    @staticmethod
    def preparar(agregados: dict) -> dict:
        return gerar_diagnostico_ia(agregados)

    def registrar_rascunho(self, ubs: str, rascunho: dict, usuario: str) -> dict:
        reg = self._registro(ubs)
        anterior = reg.get("rascunho")
        if anterior:
            rascunho["versao"] = int(anterior.get("versao", 0)) + 1
        reg["rascunho"] = rascunho
        self.auditar(
            "diagnostico_territorio_gerado",
            usuario,
            {
                "ubs": ubs,
                "diagnostico_id": rascunho["id"],
                "versao": rascunho["versao"],
                "origem_llm": rascunho["origem_llm"],
                "n_acoes": len(rascunho["acoes_sugeridas"]),
                "bloqueado": rascunho["verificacao"]["bloqueado"],
                "hash": rascunho["hash_atual"][:16],
            },
        )
        return deepcopy(rascunho)

    def salvar(
        self,
        ubs: str,
        agregados: dict,
        diagnostico_situacional: str,
        destaques_chave: list[str],
        acoes_sugeridas: list[dict],
        limitacoes: str,
        usuario: str,
    ) -> dict:
        reg = self._registro(ubs)
        r = reg.get("rascunho")
        if not r:
            agora = datetime.now(timezone.utc).isoformat()
            r = {
                "id": uuid4().hex[:8],
                "versao": 0,
                "estado": "em_revisao",
                "origem_llm": "manual",
                "gerado_em": agora,
                "atualizado_em": agora,
                "hash_gerado": "",
                "hash_atual": "",
                "aprovacao": None,
            }
            reg["rascunho"] = r

        destaques = [str(x).strip() for x in (destaques_chave or []) if str(x).strip()]
        acoes, verificacao = verificar_diagnostico(agregados, diagnostico_situacional, destaques, acoes_sugeridas, limitacoes)
        novo_hash = hash_conteudo(diagnostico_situacional, destaques, acoes, limitacoes)
        mudou = novo_hash != r.get("hash_atual")
        if mudou:
            if r.get("aprovacao"):
                self.auditar(
                    "diagnostico_territorio_aprovacao_invalidada",
                    usuario,
                    {"ubs": ubs, "diagnostico_id": r["id"], "versao": r["versao"]},
                )
                r["aprovacao"] = None
            r["versao"] = int(r.get("versao", 0)) + 1
            r["estado"] = "em_revisao"
        r["diagnostico_situacional"] = diagnostico_situacional
        r["destaques_chave"] = destaques
        r["acoes_sugeridas"] = acoes
        r["limitacoes"] = limitacoes
        r["verificacao"] = verificacao
        r["hash_atual"] = novo_hash
        r["atualizado_em"] = datetime.now(timezone.utc).isoformat()
        if not r.get("hash_gerado"):
            r["hash_gerado"] = novo_hash
        if mudou:
            self.auditar(
                "diagnostico_territorio_editado",
                usuario,
                {
                    "ubs": ubs,
                    "diagnostico_id": r["id"],
                    "versao": r["versao"],
                    "bloqueado": verificacao["bloqueado"],
                    "hash": novo_hash[:16],
                },
            )
        return deepcopy(r)

    def aprovar(
        self,
        ubs: str,
        agregados: dict,
        diagnostico_situacional: str,
        destaques_chave: list[str],
        acoes_sugeridas: list[dict],
        limitacoes: str,
        declaracao: bool,
        usuario: str,
        perfil: str,
    ) -> dict:
        if not declaracao:
            raise ValueError("Confirme a declaração de revisão humana antes de aprovar.")
        self.salvar(ubs, agregados, diagnostico_situacional, destaques_chave, acoes_sugeridas, limitacoes, usuario)
        r = self._registro(ubs)["rascunho"]
        ver = r["verificacao"]
        if ver["bloqueado"]:
            raise ValueError("Aprovação bloqueada: " + " ".join(ver["motivos_bloqueio"]))

        editado = r["hash_atual"] != r["hash_gerado"]
        r["aprovacao"] = {
            "usuario": usuario,
            "perfil": perfil,
            "ubs": ubs,
            "quando": datetime.now(timezone.utc).isoformat(),
            "versao": r["versao"],
            "hash": r["hash_atual"],
            "editado": editado,
        }
        r["estado"] = "aprovado"
        self.auditar(
            "diagnostico_territorio_aprovado",
            usuario,
            {
                "ubs": ubs,
                "diagnostico_id": r["id"],
                "versao": r["versao"],
                "hash": r["hash_atual"][:16],
                "editado": editado,
            },
        )
        return deepcopy(r)

    def publicar(self, ubs: str, agregados: dict, usuario: str, perfil: str) -> dict:
        reg = self._registro(ubs)
        r = reg.get("rascunho")
        if not r:
            raise PermissionError("Gere e aprove um diagnóstico antes de publicar.")
        ap = r.get("aprovacao")
        if not ap or ap.get("hash") != r.get("hash_atual"):
            raise PermissionError("Só uma versão aprovada pelo gestor pode ser publicada.")

        # Re-verifica contra os agregados atuais no momento da publicação (defesa em profundidade).
        _, ver = verificar_diagnostico(
            agregados,
            r["diagnostico_situacional"],
            r["destaques_chave"],
            r["acoes_sugeridas"],
            r["limitacoes"],
        )
        r["verificacao"] = ver
        if ver["bloqueado"]:
            raise ValueError("Publicação bloqueada: " + " ".join(ver["motivos_bloqueio"]))

        agora = datetime.now(timezone.utc).isoformat()
        publicado = {
            "id": r["id"],
            "ubs": ubs,
            "versao": ap["versao"],
            "hash": ap["hash"],
            "publicado_em": agora,
            "publicado_por": usuario,
            "perfil": perfil,
            "aprovacao": deepcopy(ap),
            "diagnostico_situacional": r["diagnostico_situacional"],
            "destaques_chave": deepcopy(r["destaques_chave"]),
            "acoes_sugeridas": deepcopy(r["acoes_sugeridas"]),
            "limitacoes": r["limitacoes"],
        }
        reg["publicado"] = publicado
        r["estado"] = "publicado"
        self.auditar(
            "diagnostico_territorio_publicado",
            usuario,
            {
                "ubs": ubs,
                "diagnostico_id": r["id"],
                "versao": ap["versao"],
                "hash": ap["hash"][:16],
            },
        )
        return deepcopy(publicado)
