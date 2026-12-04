"""Mede as chamadas HTTP da avaliação com S5-br-sp, inclusive novas tentativas."""
from decimal import Decimal
from statistics import median
from time import monotonic, sleep

import httpx

PRECO_ENTRADA = Decimal("0.00000065")
PRECO_SAIDA = Decimal("0.00000325")
LIMITE_REAIS = Decimal("150")
# Teto conservador por chamada, com o contexto e a saída máximos documentados para S5.
RESERVA_REAIS = Decimal("0.90")


class MedicaoInterrompida(RuntimeError):
    pass


class UsoMaritaca:
    def __init__(self, post, gasto_anterior: Decimal, intervalo: float):
        self._post = post
        self._intervalo = max(0.5, intervalo)
        self._proxima = 0.0
        self.gasto_anterior = gasto_anterior
        self.custo = Decimal(0)
        self.reservado = Decimal(0)
        self.entrada = self.saida = self.limitadas = 0
        self.latencias = []

    def post(self, url, **kwargs):
        for _ in range(2):
            resposta = self._medir(url, kwargs)
            if resposta.status_code != 429:
                return resposta
            self.limitadas += 1
            espera = resposta.headers.get("Retry-After", "")
            self._proxima = max(self._proxima, monotonic() + (int(espera) if espera.isdecimal() else 30))
        return resposta

    def _medir(self, url, kwargs):
        if self.gasto_anterior + self.custo + self.reservado + RESERVA_REAIS > LIMITE_REAIS:
            raise MedicaoInterrompida("Saldo insuficiente para a próxima chamada da avaliação.")
        sleep(max(0, self._proxima - monotonic()))
        inicio = monotonic()
        try:
            resposta = self._post(url, **kwargs)
        except (httpx.HTTPError, KeyboardInterrupt):
            # Uma chamada interrompida pode ter sido processada sem retornar usage.
            self.reservado += RESERVA_REAIS
            raise
        finally:
            self.latencias.append(monotonic() - inicio)
            self._proxima = inicio + self._intervalo

        if resposta.status_code in (401, 402, 403):
            raise MedicaoInterrompida("A Maritaca recusou a credencial ou o crédito da avaliação.")
        if resposta.is_success:
            try:
                uso = resposta.json()["usage"]
                entrada, saida = uso["prompt_tokens"], uso["completion_tokens"]
                if any(type(n) is not int or n < 0 for n in (entrada, saida)):
                    raise ValueError
            except (KeyError, TypeError, ValueError):
                self.reservado += RESERVA_REAIS
                raise MedicaoInterrompida("A resposta da Maritaca veio sem contagem de tokens utilizável.") from None
            self.entrada += entrada
            self.saida += saida
            self.custo += entrada * PRECO_ENTRADA + saida * PRECO_SAIDA
        elif resposta.status_code >= 500:
            self.reservado += RESERVA_REAIS
        return resposta

    def resumo(self):
        return {
            "chamadas_http": len(self.latencias),
            "respostas_429": self.limitadas,
            "tokens_entrada": self.entrada,
            "tokens_saida": self.saida,
            "latencia_http_mediana_s": round(median(self.latencias), 2) if self.latencias else None,
            "custo_estimado_reais": str(self.custo),
            "reserva_sem_usage_reais": str(self.reservado),
            "gasto_acumulado_com_reserva_reais": str(self.gasto_anterior + self.custo + self.reservado),
        }
