"""Entrega do link do atendimento por SMTP, sem texto clínico na mensagem."""
from email.headerregistry import Address
from email.message import EmailMessage
import smtplib
import ssl
from urllib.parse import urlsplit

from .config import env


class EmailIndisponivel(RuntimeError):
    pass


def origem_publica() -> str:
    origem = env("ACOLHE_PUBLIC_URL").strip().rstrip("/")
    try:
        url = urlsplit(origem)
        local = url.scheme == "http" and url.hostname in {"localhost", "127.0.0.1", "::1"}
        if ((url.scheme == "https" or local) and url.hostname
                and not (url.username or url.password or url.path or url.query or url.fragment)
                and not any(c.isspace() for c in origem)):
            return origem
    except ValueError:
        pass
    raise EmailIndisponivel("Configure ACOLHE_PUBLIC_URL com o endereço HTTPS do AcolheAPS.")


def _enviar_smtp(destino: str, assunto: str, corpo: str) -> None:
    host = env("ACOLHE_SMTP_HOST").strip()
    remetente = env("ACOLHE_SMTP_FROM").strip()
    usuario = env("ACOLHE_SMTP_USER")
    senha = env("ACOLHE_SMTP_PASSWORD")
    modo = env("ACOLHE_SMTP_SECURITY", "starttls").strip().lower()
    if (not host or not remetente or bool(usuario) != bool(senha)
            or modo not in {"starttls", "ssl", "local"}
            or modo == "local" and (host not in {"localhost", "127.0.0.1", "::1"} or usuario)):
        raise EmailIndisponivel("O envio de e-mails ainda precisa de configuração SMTP.")

    try:
        porta = int(env("ACOLHE_SMTP_PORT", {"ssl": "465", "starttls": "587", "local": "1025"}[modo]))
        mensagem = EmailMessage()
        mensagem["From"] = Address("AcolheAPS", addr_spec=remetente)
        mensagem["To"] = Address(addr_spec=destino)
        mensagem["Subject"] = assunto
        mensagem.set_content(corpo)
        contexto = ssl.create_default_context() if modo != "local" else None
        servidor = (smtplib.SMTP_SSL(host, porta, timeout=10, context=contexto) if modo == "ssl"
                    else smtplib.SMTP(host, porta, timeout=10))
        try:
            if modo == "starttls":
                servidor.starttls(context=contexto)
            if usuario:
                servidor.login(usuario, senha)
            servidor.send_message(mensagem, from_addr=remetente, to_addrs=[destino])
        finally:
            servidor.close()
    except (OSError, ValueError, smtplib.SMTPException) as erro:
        raise EmailIndisponivel("O servidor de e-mail não confirmou o envio. Tente novamente.") from erro


def enviar_orientacoes(destino: str, link: str) -> None:
    _enviar_smtp(
        destino,
        "Suas orientações estão disponíveis no AcolheAPS",
        "A equipe da UBS disponibilizou orientações no AcolheAPS.\n\n"
        f"Abra o link do seu atendimento para consultar:\n{link}\n\n"
        "Este link é pessoal e fica disponível por 7 dias.",
    )


def enviar_aviso_atendimento(destino: str, link: str, *, teleconsulta: bool = False) -> None:
    """Envia aviso neutro de atendimento ou teleconsulta com o link pessoal (sem texto clínico)."""
    if teleconsulta:
        assunto = "Sua teleconsulta está disponível no AcolheAPS"
        corpo = (
            "A equipe da UBS liberou a sua teleconsulta no AcolheAPS.\n\n"
            f"Abra o link do seu atendimento para entrar na sala de espera:\n{link}\n\n"
            "Este link é pessoal e fica disponível por 7 dias."
        )
    else:
        assunto = "Sua UBS enviou um aviso sobre seu atendimento no AcolheAPS"
        corpo = (
            "A equipe da UBS recebeu o seu acolhimento no AcolheAPS e quer falar com você sobre o atendimento.\n\n"
            f"Abra o link do seu atendimento para acompanhar as atualizações:\n{link}\n\n"
            "Este link é pessoal e fica disponível por 7 dias."
        )
    _enviar_smtp(destino, assunto, corpo)
