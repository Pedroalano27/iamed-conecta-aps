"""Camada de LLM: saída JSON validada por schema, com gravação/replay para demo offline.

Provedores (env LLM_PROVIDER):
- gemini:    Google Gemini (padrão da equipe) com saída JSON por schema.
- maritaca:  Sabiá da Maritaca AI, com validação local do JSON.
- ollama:    modelo aberto local (Qwen/Llama) — dados não saem da máquina.
- anthropic: chama o Claude (Anthropic SDK) com structured outputs.
- replay:    só usa respostas gravadas em data/cache (palco sem internet).
- mock:      não chama LLM; devolve tudo "ausente" (testes de pipeline).
"""
from __future__ import annotations

import hashlib
import json
import logging
import math
import time
from decimal import DecimalException
from pathlib import Path

from . import uso_ia
from .config import ROOT, env

CACHE = ROOT / "data" / "cache"
DEMO_CACHE = ROOT / "data" / "demo_cache"  # versionado: SÓ respostas dos casos sintéticos da demo
MARITACA_MODELO_PADRAO = "S5-br-sp"
MARITACA_URL_PADRAO = "https://chat.maritaca.ai/api"

_TIPOS_JSON = {"object": (dict,), "array": (list,), "string": (str,), "boolean": (bool,),
              "integer": (int,), "number": (int, float), "null": (type(None),)}
_PALAVRAS_ESQUEMA = {"type", "enum", "properties", "required", "additionalProperties", "items", "description", "title"}


class LLMIndisponivel(RuntimeError):
    pass


def _registrar_uso(provedor, modelo, entrada, saida, teto_configurado):
    try:
        uso_ia.registrar(uso_ia.etapa_atual(), provedor, modelo, entrada, saida)
    except (OSError, ValueError, DecimalException):
        logging.getLogger(__name__).warning("Não foi possível gravar a medição de uso da IA.")
        if teto_configurado:
            raise LLMIndisponivel("Não foi possível registrar o uso da IA.") from None


def _chamar_medido(provedor, modelo, ler_tokens, chamada, *args, **kwargs):
    medir = env("ACOLHE_USO_IA") != "0"
    # O saldo é conferido antes de cada tentativa. A estimativa chega com a resposta do provedor.
    try:
        teto = uso_ia.teto_mensal()
        if teto is not None:
            if not medir:
                raise ValueError
            if uso_ia.custo_do_mes() >= teto:
                raise LLMIndisponivel("Teto mensal de IA atingido")
    except (OSError, ValueError, KeyError, TypeError, DecimalException):
        raise LLMIndisponivel("Não foi possível verificar o teto mensal de IA.") from None
    try:
        resposta = chamada(*args, **kwargs)
    except Exception:
        if medir:
            _registrar_uso(provedor, modelo, None, None, teto is not None)
        raise
    if medir:
        entrada, saida = ler_tokens(resposta)
        _registrar_uso(provedor, modelo, entrada, saida, teto is not None)
    return resposta


def _tokens_anthropic(resposta):
    uso = getattr(resposta, "usage", None)
    if uso is None:
        return None, None
    entrada = uso.input_tokens + (uso.cache_creation_input_tokens or 0) + (uso.cache_read_input_tokens or 0)
    return entrada, uso.output_tokens


def _tokens_gemini(resposta):
    uso = getattr(resposta, "usage_metadata", None)
    if uso is None:
        return None, None
    saida = (uso.candidates_token_count or 0) + (uso.thoughts_token_count or 0)
    return uso.prompt_token_count, saida


def _tokens_maritaca(resposta):
    try:
        uso = resposta.json()["usage"]
        return uso.get("prompt_tokens"), uso.get("completion_tokens")
    except (ValueError, KeyError, TypeError, AttributeError, RecursionError):
        return None, None


def _key(system: str, user: str, schema: dict) -> str:
    raw = json.dumps([system, user, schema], ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:24]


def _cache_get(k: str) -> dict | None:
    # 1º o cache local (fora do Git); 2º as respostas da DEMO sintética, versionadas (tools/gravar_demo.py),
    # para que o replay funcione em qualquer clone, com ou sem o NER ligado.
    for pasta in (CACHE, DEMO_CACHE):
        p = pasta / f"{k}.json"
        if p.exists():
            return json.loads(p.read_text(encoding="utf-8"))
    return None


def _cache_put(k: str, data: dict) -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    (CACHE / f"{k}.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def _anthropic_json(system: str, user: str, schema: dict) -> dict:
    import anthropic

    client = anthropic.Anthropic()
    model = env("LLM_MODEL", "claude-opus-5-5")
    kwargs = dict(
        model=model,
        max_tokens=16000,
        system=system,
        messages=[{"role": "user", "content": user}],
        output_config={
            "effort": env("LLM_EFFORT", "medium"),
            "format": {"type": "json_schema", "schema": schema},
        },
    )
    try:
        if model in {"claude-opus-5-5", "claude-fable-5-2", "claude-sonnet-5-5"}:
            # Fallback server-side em caso de recusa por classificador de segurança.
            resp = _chamar_medido("anthropic", model, _tokens_anthropic, client.beta.messages.create,
                                  betas=["server-side-fallback-2026-07-01"], fallbacks="default", **kwargs)
        else:
            resp = _chamar_medido("anthropic", model, _tokens_anthropic, client.messages.create, **kwargs)
    except anthropic.RateLimitError as e:
        raise LLMIndisponivel(f"Limite de taxa: {e}") from e
    except anthropic.APIStatusError as e:
        raise LLMIndisponivel(f"Erro da API ({e.status_code}): {e.message}") from e
    except anthropic.APIConnectionError as e:
        raise LLMIndisponivel(f"Sem conexão com a API: {e}") from e

    if resp.stop_reason == "refusal":
        raise LLMIndisponivel("O modelo recusou a solicitação.")
    if resp.stop_reason == "max_tokens":
        raise LLMIndisponivel("Resposta cortada por max_tokens.")
    text = next(b.text for b in resp.content if b.type == "text")
    return json.loads(text)


def _gemini_json(system: str, user: str, schema: dict) -> dict:
    """Gemini (Google AI Studio / Vertex) com saída JSON validada por schema.

    Chave em GEMINI_API_KEY (ou GOOGLE_API_KEY). Modelo em LLM_MODEL.
    ATENÇÃO LGPD: no tier gratuito do AI Studio o Google pode usar prompts para
    melhorar produtos — só enviar dados sintéticos/mascarados.
    """
    from google import genai
    from google.genai import errors, types

    key = env("GEMINI_API_KEY") or env("GOOGLE_API_KEY")
    if not key:
        raise LLMIndisponivel("GEMINI_API_KEY não configurada no .env.")
    client = genai.Client(api_key=key)
    model = env("LLM_MODEL", "gemini-3.5-flash-lite")
    cfg = types.GenerateContentConfig(
        system_instruction=system,
        response_mime_type="application/json",
        response_json_schema=schema,
        temperature=0,
    )
    import time

    for tentativa in range(4):  # 429/503 do tier gratuito são comuns: espera e tenta de novo
        try:
            resp = _chamar_medido("gemini", model, _tokens_gemini, client.models.generate_content,
                                  model=model, contents=user, config=cfg)
            break
        except errors.APIError as e:
            if getattr(e, "code", None) in (429, 500, 503) and tentativa < 3:
                time.sleep(5 * 2 ** tentativa)
                continue
            raise LLMIndisponivel(f"Erro da API Gemini ({getattr(e, 'code', '?')}): {e}") from e
        except LLMIndisponivel:
            raise
        except Exception as e:  # rede, DNS, timeout
            raise LLMIndisponivel(f"Falha ao chamar o Gemini: {e}") from e

    cand = (resp.candidates or [None])[0]
    reason = str(getattr(cand, "finish_reason", "") or "")
    if cand is None or "SAFETY" in reason or "PROHIBITED" in reason:
        raise LLMIndisponivel(f"O modelo bloqueou a resposta ({reason or 'sem candidato'}).")
    if "MAX_TOKENS" in reason:
        raise LLMIndisponivel("Resposta cortada por limite de tokens.")
    try:
        return json.loads(resp.text)
    except (TypeError, json.JSONDecodeError) as e:
        raise LLMIndisponivel(f"Gemini devolveu JSON inválido: {e}") from e


def _ollama_json(system: str, user: str, schema: dict) -> dict:
    """Modelo aberto local via Ollama (dados não saem da máquina). LLM_MODEL ex.: qwen2.5:7b."""
    import urllib.request

    model = env("LLM_MODEL", "qwen2.5:7b")
    options: dict = {"temperature": 0}
    if num_ctx := env("OLLAMA_NUM_CTX").strip():
        options["num_ctx"] = int(num_ctx)
    body: dict = {
        "model": model,
        "stream": False,
        "format": schema,
        "options": options,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
    }
    think = env("OLLAMA_THINK").strip().lower()
    if think in {"0", "false", "nao", "não", "off"}:
        body["think"] = False
    elif think in {"1", "true", "sim", "on"}:
        body["think"] = True
    req = urllib.request.Request(
        env("OLLAMA_URL", "http://127.0.0.1:11434") + "/api/chat",
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    def enviar():
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.loads(r.read().decode("utf-8"))

    def ler_tokens(out):
        if isinstance(out, dict):
            return out.get("prompt_eval_count"), out.get("eval_count")
        return None, None

    try:
        out = _chamar_medido("ollama", model, ler_tokens, enviar)
        return json.loads(out["message"]["content"])
    except LLMIndisponivel:
        raise
    except Exception as e:
        raise LLMIndisponivel(f"Falha no modelo local (Ollama): {e}") from e


def _respeita_esquema(valor, esquema: dict) -> bool:
    """Valida o subconjunto de JSON Schema dos contratos do app."""
    if not _PALAVRAS_ESQUEMA.issuperset(esquema):
        return False
    tipos = esquema.get("type")
    if isinstance(tipos, str):
        tipos = [tipos]
    if tipos is not None and not any(type(valor) in _TIPOS_JSON.get(tipo, ()) for tipo in tipos):
        return False
    if type(valor) is float and not math.isfinite(valor):
        return False
    if "enum" in esquema and valor not in esquema["enum"]:
        return False
    if isinstance(valor, dict):
        if not valor.keys() >= set(esquema.get("required", ())):
            return False
        propriedades = esquema.get("properties", {})
        adicionais = esquema.get("additionalProperties", {})
        for chave, item in valor.items():
            subesquema = propriedades.get(chave, adicionais)
            if subesquema is False or (subesquema is not True and not _respeita_esquema(item, subesquema)):
                return False
    elif isinstance(valor, list) and "items" in esquema:
        return all(_respeita_esquema(item, esquema["items"]) for item in valor)
    return True


def _json_maritaca(resposta, schema: dict) -> dict | None:
    from pydantic_core import from_json

    try:
        escolha = resposta.json()["choices"][0]
        if escolha.get("finish_reason") not in (None, "stop") or escolha["message"].get("refusal"):
            return None
        texto = escolha["message"]["content"].strip()
        if texto.startswith("```") and texto.endswith("```"):
            texto = texto.partition("\n")[2][:-3].strip()
        if texto and texto[0] not in "{[" and "{" in texto:
            texto = texto[texto.index("{"):texto.rindex("}") + 1]
        dados = from_json(texto, allow_inf_nan=False)
        if isinstance(dados, dict) and _respeita_esquema(dados, schema):
            return dados
    except (ValueError, AttributeError, KeyError, IndexError, TypeError, RecursionError):
        # A resposta e os erros do parser podem conter o texto recebido.
        pass
    return None


# Falhas passageiras (rede, 429, 5xx) viram nova tentativa com espera curta, para um soluço de rede
# não aparecer como "IA indisponível". Timeout e erro de autenticação não repetem: o paciente não
# espera em dobro e uma chave errada não vira rajada de chamadas.
_ESPERAS_MARITACA = (1.0, 2.5)
_STATUS_PASSAGEIRO = {429, 500, 502, 503, 504}


def _post_maritaca_com_retentativa(model: str, url: str, key: str, corpo: dict):
    import httpx

    for espera in (*_ESPERAS_MARITACA, None):
        try:
            resposta = _chamar_medido("maritaca", model, _tokens_maritaca, httpx.post, url,
                                      headers={"Authorization": f"Bearer {key}"}, json=corpo, timeout=60)
        except httpx.TimeoutException:
            raise LLMIndisponivel("A Maritaca excedeu o tempo de resposta.") from None
        except (httpx.ConnectError, httpx.RemoteProtocolError, httpx.ReadError):
            if espera is None:
                raise LLMIndisponivel("Falha de conexão com a Maritaca.") from None
            time.sleep(espera)
            continue
        except (httpx.HTTPError, httpx.InvalidURL, ValueError):
            raise LLMIndisponivel("Falha de conexão com a Maritaca.") from None
        if resposta.status_code in _STATUS_PASSAGEIRO and espera is not None:
            try:
                pedida = float(resposta.headers.get("Retry-After", ""))
            except ValueError:
                pedida = 0.0
            time.sleep(min(max(espera, pedida), 5.0))
            continue
        return resposta


def _maritaca_json(system: str, user: str, schema: dict, *, tentativas: int = 2) -> dict:
    import httpx

    key = env("MARITACA_API_KEY").strip()
    if not key:
        raise LLMIndisponivel("MARITACA_API_KEY não configurada.")
    base_url = env("MARITACA_BASE_URL") or MARITACA_URL_PADRAO
    model = env("MARITACA_MODEL") or MARITACA_MODELO_PADRAO
    instrucao = f"{system}\n\nResponda só com um objeto JSON conforme este esquema: {json.dumps(schema, ensure_ascii=False)}"
    corpo = {"model": model, "response_format": {"type": "json_object"}}
    if model.lower() in {"s5", "s5-br-sp", "s5-nano"}:
        corpo["reasoning_effort"] = "low"

    for tentativa in range(tentativas):
        sistema = instrucao if tentativa == 0 else f"{instrucao}\nConfira todos os campos e tipos antes de responder."
        mensagens = [{"role": "system", "content": sistema}, {"role": "user", "content": user}]
        resposta = _post_maritaca_com_retentativa(
            model, f"{base_url.rstrip('/')}/chat/completions", key, {**corpo, "messages": mensagens})
        status = resposta.status_code
        if status in (400, 422) and "response_format" in resposta.text and tentativa + 1 < tentativas:
            corpo.pop("response_format", None)
            continue
        if status == 401:
            raise LLMIndisponivel("Falha de autenticação na Maritaca.")
        if status == 429:
            raise LLMIndisponivel("A Maritaca atingiu o limite de requisições.")
        if not 200 <= status < 300:
            raise LLMIndisponivel(f"Erro da API Maritaca ({status}).")
        dados = _json_maritaca(resposta, schema)
        if dados is not None:
            return dados

    raise LLMIndisponivel("A Maritaca devolveu JSON inválido para a tarefa.")


PROVEDORES = {"anthropic": _anthropic_json, "gemini": _gemini_json, "maritaca": _maritaca_json, "ollama": _ollama_json}


def chave_cache(system: str, user: str, schema: dict) -> str:
    return _key(system, user, schema)


def apagar_cache(k: str | None) -> bool:
    """Descarte: remove a resposta gravada (trechos derivados do conteúdo enviado)."""
    p = CACHE / f"{k}.json" if k else None
    if p and p.exists():
        p.unlink()
        return True
    return False


def complete_json(system: str, user: str, schema: dict, gravar: bool = True) -> tuple[dict, str]:
    """Retorna (json, origem) onde origem ∈ {"ao_vivo", "replay", "mock"}.

    Gravação em disco (para o replay da demo) só com LLM_RECORD=1 EXPLÍCITO e só se quem chama permitir (gravar=True).
    """
    provider = env("LLM_PROVIDER", "gemini")
    k = _key(system, user, schema)

    if provider == "mock":
        return {}, "mock"
    try:
        if provider == "replay":
            cached = _cache_get(k)
            if cached is None:
                raise LLMIndisponivel("Modo replay: esta entrada não foi gravada antes.")
            return cached, "replay"

        if provider not in PROVEDORES:
            raise LLMIndisponivel(f"LLM_PROVIDER desconhecido: {provider}")
        data = PROVEDORES[provider](system, user, schema)
    except LLMIndisponivel as erro:
        from .saude import registrar_falha_ia

        registrar_falha_ia(erro)
        raise

    if gravar and env("LLM_RECORD", "0") == "1":  # padrão: NÃO grava (dados de saúde)
        _cache_put(k, data)
    return data, "ao_vivo"
