"""Validação do corpo e cotas por IP nas rotas públicas de entrada e conversa."""
import json
from math import ceil
from threading import Lock
from time import monotonic

from fastapi import APIRouter, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.routing import APIRoute


MAX_CORPO = 256 * 1024
MAX_RELATO = 12_000


class _CotaPorIP:
    def __init__(self, limite: int = 60, max_ips: int = 4096):
        self._limite = limite
        self._max_ips = max_ips
        self._fim = 0.0
        self._contagem: dict[str, int] = {}
        self._trava = Lock()

    def espera(self, ip: str) -> int | None:
        """Conta a requisição ou devolve os segundos até a próxima janela."""
        with self._trava:
            agora = monotonic()
            if agora >= self._fim:
                self._fim = agora + 60
                self._contagem.clear()
            n = self._contagem.get(ip, 0)
            if n >= self._limite or (n == 0 and len(self._contagem) >= self._max_ips):
                return ceil(self._fim - agora)
            self._contagem[ip] = n + 1
            return None


_COTA_ENTRADA = _CotaPorIP()
_COTA_CONVERSA = _CotaPorIP()


def verificar_cota_conversa(espera: int | None) -> None:
    if espera is not None:
        raise HTTPException(429, "O assistente recebeu muitos pedidos pela mesma conexão. Aguarde um pouco e tente novamente.",
                            headers={"Retry-After": str(espera)})


class _RequisicaoPublica(Request):
    async def json(self):
        try:
            dados = await super().json()
            # O decodificador JSON pode aceitar substitutos Unicode isolados escritos como escapes.
            json.dumps(dados, ensure_ascii=False).encode("utf-8")
        except UnicodeError as erro:
            raise HTTPException(400, "Há um caractere inválido no texto. Revise o que digitou e tente novamente.") from erro
        except RecursionError as erro:
            raise HTTPException(400, "Confira os dados e tente enviar novamente.") from erro
        return dados


class _RotaPublica(APIRoute):
    def get_route_handler(self):
        executar = super().get_route_handler()

        async def atender(request: Request):
            cota = _COTA_ENTRADA if self.path == "/api/acolhe/entrada" else _COTA_CONVERSA
            # O endereço vem do servidor ASGI, que controla quais proxies são confiáveis.
            request.state.espera_publica = cota.espera(request.client.host if request.client else "")
            tamanho = 0

            async def receber():
                nonlocal tamanho
                mensagem = await request.receive()
                tamanho += len(mensagem.get("body", b""))
                if tamanho > MAX_CORPO:
                    raise HTTPException(413, "O texto enviado é muito longo. Encurte o texto e tente novamente.")
                return mensagem

            try:
                return await executar(_RequisicaoPublica(request.scope, receber))
            except RequestValidationError as erro:
                erros = erro.errors()
                mensagem = "Confira os dados e tente enviar novamente."
                if any(e["type"] == "string_too_long" and e["loc"] == ("body", "relato") for e in erros):
                    limite = f"{MAX_RELATO:,}".replace(",", ".")
                    mensagem = f"Encurte o relato para até {limite} caracteres e tente enviar novamente."
                # Chaves de dicionários, valores e o contexto do erro podem conter dados digitados.
                detalhe = [{"type": e["type"], "loc": e["loc"][:2], "msg": mensagem} for e in erros]
                return JSONResponse({"detail": detalhe, "mensagem": mensagem}, status_code=422)

        return atender


rotas_publicas = APIRouter(route_class=_RotaPublica)
