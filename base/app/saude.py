"""Diagnóstico da instância, sem conteúdo clínico ou mensagens dos provedores."""
from datetime import datetime, timezone
import json
from time import monotonic
from urllib.error import HTTPError
from urllib.parse import urljoin
from urllib.request import ProxyHandler, Request, build_opener

from . import audit
from .config import env
from .llm import MARITACA_MODELO_PADRAO

_INICIO = monotonic()
_TIMEOUT_S = 0.5
_MODELOS_PADRAO = {
    "gemini": "gemini-3.5-flash-lite",
    "anthropic": "claude-opus-5-5",
    "ollama": "qwen2.5:7b",
}
_ultimo_erro_ia: dict | None = None


def registrar_falha_ia(erro: Exception | None = None) -> None:
    global _ultimo_erro_ia
    codigo = "teto_mensal" if str(erro) == "Teto mensal de IA atingido" else "ia_indisponivel"
    _ultimo_erro_ia = {"codigo": codigo, "quando": datetime.now(timezone.utc).isoformat()}


def _ia() -> dict:
    provedor = env("LLM_PROVIDER", "gemini")
    modelo = None
    if provedor == "maritaca":
        modelo = env("MARITACA_MODEL") or MARITACA_MODELO_PADRAO
    elif provedor in _MODELOS_PADRAO:
        modelo = env("LLM_MODEL", _MODELOS_PADRAO[provedor])
    elif provedor not in {"mock", "replay"}:
        provedor = "desconhecido"
    return {"provedor": provedor, "modelo": modelo or None, "ultimo_erro": _ultimo_erro_ia}


def _sondar(req: Request) -> dict:
    # Os serviços locais não precisam do proxy corporativo nem de cabeçalhos do usuário.
    with build_opener(ProxyHandler({})).open(req, timeout=_TIMEOUT_S) as resposta:
        dados = json.loads(resposta.read(4096))
    return dados if isinstance(dados, dict) else {}


def _servico(url: str, *, ner: bool = False) -> dict:
    if not url:
        return {"estado": "nao_configurado"}
    try:
        caminho = urljoin(url.rstrip("/"), "saude") if ner else url.rstrip("/") + "/saude"
        try:
            ok = _sondar(Request(caminho)).get("ok") is True
        except HTTPError as erro:
            erro.close()
            if not ner or erro.code not in {404, 501}:
                raise
            # Versões antigas do NER só expõem /entidades. A sonda leva texto vazio.
            req = Request(url, data=b'{"texto":""}', headers={"Content-Type": "application/json"})
            ok = isinstance(_sondar(req).get("entidades"), list)
    except (OSError, ValueError):
        ok = False
    return {"estado": "ok" if ok else "indisponivel"}


def _auditoria() -> dict:
    try:
        integra = audit.verificar_integridade()
    except (AttributeError, KeyError, TypeError, ValueError):
        integra = False
    except OSError:
        integra = None
    return {"integra": integra}


def detalhe(banco_ok: bool, asr_url: str) -> dict:
    return {
        "banco": {"ok": banco_ok},
        "auditoria": _auditoria(),
        "ner": _servico(env("PII_NER_URL"), ner=True),
        "asr": _servico(asr_url),
        "ia": _ia(),
        "versao": env("ACOLHE_VERSAO").strip() or None,
        "uptime_segundos": int(monotonic() - _INICIO),
    }
