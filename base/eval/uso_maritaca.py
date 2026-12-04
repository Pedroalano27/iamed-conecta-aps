"""Mede as chamadas HTTP da avaliação com a família S5, inclusive novas tentativas."""
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from decimal import Decimal
from statistics import median
from time import monotonic, sleep

import httpx

PRECO_ENTRADA = Decimal("0.00000065")
PRECO_SAIDA = Decimal("0.00000325")
LIMITE_REAIS = Decimal("150")
TETO_F5 = Decimal("30")
# Teto conservador por chamada, com o contexto e a saída máximos documentados para S5.
RESERVA_REAIS = Decimal("0.90")
_GRUPO = ContextVar("grupo_medicao", default=None)


class MedicaoInterrompida(RuntimeError):
    pass


@contextmanager
def grupo_medicao(nome: str):
    token = _GRUPO.set(nome)
    try:
        yield
    finally:
        _GRUPO.reset(token)


@dataclass(frozen=True)
class _Tentativa:
    latencia: float
    status: int | None
    entrada: int
    saida: int
    custo: Decimal
    reserva: Decimal
    grupo: str | None


def _resumo(tentativas: list[_Tentativa]) -> dict:
    return {
        "chamadas_http": len(tentativas),
        "respostas_429": sum(t.status == 429 for t in tentativas),
        "tokens_entrada": sum(t.entrada for t in tentativas),
        "tokens_saida": sum(t.saida for t in tentativas),
        "latencia_http_mediana_s": round(median(t.latencia for t in tentativas), 2) if tentativas else None,
        "custo_estimado_reais": str(sum((t.custo for t in tentativas), Decimal(0))),
        "reserva_sem_usage_reais": str(sum((t.reserva for t in tentativas), Decimal(0))),
    }


class UsoMaritaca:
    def __init__(self, post, gasto_anterior: Decimal, intervalo: float, *,
                 limite: Decimal = LIMITE_REAIS, precos: tuple = (PRECO_ENTRADA, PRECO_SAIDA),
                 grupo_padrao: str | None = None):
        self._post = post
        self._limite = limite
        self._preco_entrada, self._preco_saida = precos
        self._intervalo = max(0.5, intervalo)
        self._proxima = 0.0
        self._grupo_padrao = grupo_padrao
        self.gasto_anterior = gasto_anterior
        self._custo = Decimal(0)
        self._reservado = Decimal(0)
        self._tentativas: list[_Tentativa] = []

    def post(self, url, **kwargs):
        for _ in range(2):
            resposta = self._medir(url, kwargs)
            if resposta.status_code != 429:
                return resposta
            espera = resposta.headers.get("Retry-After", "")
            self._proxima = max(self._proxima, monotonic() + (int(espera) if espera.isdecimal() else 30))
        return resposta

    def _medir(self, url, kwargs):
        if self.gasto_anterior + self._custo + self._reservado + RESERVA_REAIS > self._limite:
            raise MedicaoInterrompida("Saldo insuficiente para a próxima chamada da avaliação.")
        sleep(max(0, self._proxima - monotonic()))
        grupo = _GRUPO.get() or self._grupo_padrao
        status = None
        entrada = saida = 0
        custo = reserva = Decimal(0)
        inicio = monotonic()
        try:
            try:
                resposta = self._post(url, **kwargs)
            except (httpx.HTTPError, KeyboardInterrupt):
                # Uma chamada interrompida pode ter sido processada sem retornar usage.
                reserva = RESERVA_REAIS
                raise
            finally:
                latencia = monotonic() - inicio
                self._proxima = inicio + self._intervalo

            status = resposta.status_code
            try:
                uso = resposta.json()["usage"]
                tokens = uso["prompt_tokens"], uso["completion_tokens"]
                if any(type(n) is not int or n < 0 for n in tokens):
                    raise ValueError
            except (KeyError, TypeError, ValueError):
                if resposta.is_success or status >= 500:
                    reserva = RESERVA_REAIS
                if resposta.is_success:
                    raise MedicaoInterrompida("A resposta da Maritaca veio sem contagem de tokens utilizável.") from None
            else:
                entrada, saida = tokens
                custo = entrada * self._preco_entrada + saida * self._preco_saida

            if status in (401, 402, 403):
                raise MedicaoInterrompida("A Maritaca recusou a credencial ou o crédito da avaliação.")
            return resposta
        finally:
            self._custo += custo
            self._reservado += reserva
            self._tentativas.append(_Tentativa(latencia, status, entrada, saida, custo, reserva, grupo))

    def resumo(self):
        resultado = _resumo(self._tentativas)
        resultado["gasto_acumulado_com_reserva_reais"] = str(self.gasto_anterior + self._custo + self._reservado)
        if self._grupo_padrao is not None:
            grupos = {self._grupo_padrao: []}
            for tentativa in self._tentativas:
                grupos.setdefault(tentativa.grupo, []).append(tentativa)
            resultado["por_grupo"] = {grupo: _resumo(tentativas) for grupo, tentativas in grupos.items()}
        return resultado
