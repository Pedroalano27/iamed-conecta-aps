"""Identificação do paciente no episódio de atendimento (sem conta, sem senha, sem cadastro permanente).

Coleta mínima: nome, data de nascimento, sexo, celular e/ou e-mail, canal preferido e quem está preenchendo.
Não coletamos CPF, CNS, endereço nem senha.

Separação entre o que o PROFISSIONAL vê e o que a IA recebe:
- A equipe vê a identificação completa (nome, idade, sexo, contato) para conduzir o atendimento.
- A IA NÃO recebe nenhum desses dados: nem nome, nem contato, nem idade. A extração de fatos do relato não
  precisa deles. Além do NER e da regex, o nome, o celular e o e-mail DECLARADOS são apagados do texto antes
  de qualquer envio ao LLM (`ocultar`), então nem um nome que o NER deixasse passar chega ao provedor.

Produção: em vez deste cadastro, recuperar a identidade do e-SUS APS / sistema do município e só confirmar.
"""
from __future__ import annotations

import re
import unicodedata
from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

SEXOS = {"feminino": "Feminino", "masculino": "Masculino", "outro": "Outro", "nao_informado": "Prefiro não informar"}
CANAIS = {"whatsapp": "WhatsApp", "email": "E-mail"}
QUEM = {"paciente": "O próprio paciente", "familiar": "Familiar/acompanhante", "acs": "ACS"}
EMAIL = re.compile(r"^[^@\s]{1,64}@[^@\s]+\.[A-Za-z]{2,}$")
PARTICULAS = {"da", "de", "do", "das", "dos", "e"}


def idade(nascimento: date, hoje: date | None = None) -> int:
    hoje = hoje or date.today()
    return hoje.year - nascimento.year - ((hoje.month, hoje.day) < (nascimento.month, nascimento.day))


def _digitos(texto: str) -> str:
    return re.sub(r"\D", "", texto or "")


class Identificacao(BaseModel):
    nome: str = Field(min_length=2, max_length=120)
    nascimento: date
    sexo: Literal["feminino", "masculino", "outro", "nao_informado"]
    celular: str | None = Field(None, max_length=30)
    email: str | None = Field(None, max_length=200)
    canal: Literal["whatsapp", "email"]
    quem_preenche: Literal["paciente", "familiar", "acs"] = "paciente"

    @field_validator("nome")
    @classmethod
    def _nome(cls, v: str) -> str:
        v = re.sub(r"\s+", " ", v).strip()
        if len(v) < 2 or not re.search(r"[A-Za-zÀ-ÿ]", v):
            raise ValueError("Escreva o nome da pessoa atendida.")
        return v

    @field_validator("nascimento")
    @classmethod
    def _nascimento(cls, v: date) -> date:
        if v > date.today():
            raise ValueError("A data de nascimento não pode ser no futuro.")
        if idade(v) > 120:
            raise ValueError("Confira o ano de nascimento.")
        return v

    @field_validator("celular")
    @classmethod
    def _celular(cls, v: str | None) -> str | None:
        if not (v or "").strip():
            return None
        d = _digitos(v)
        if len(d) in (12, 13) and d.startswith("55"):
            d = d[2:]
        if len(d) not in (10, 11):
            raise ValueError("Confira o celular: DDD e número, por exemplo (62) 99999-9999.")
        return d

    @field_validator("email")
    @classmethod
    def _email(cls, v: str | None) -> str | None:
        if not (v or "").strip():
            return None
        v = v.strip()
        if not EMAIL.match(v):
            raise ValueError("Confira o e-mail, por exemplo maria@email.com.")
        return v.lower()

    @model_validator(mode="after")
    def _contato(self):
        if not (self.celular or self.email):
            raise ValueError("Informe um celular ou um e-mail para a equipe falar com você.")
        if self.canal == "whatsapp" and not self.celular:
            raise ValueError("Para receber pelo WhatsApp, informe o celular.")
        if self.canal == "email" and not self.email:
            raise ValueError("Para receber por e-mail, informe o e-mail.")
        return self


def celular_formatado(d: str | None) -> str | None:
    if not d:
        return None
    return f"({d[:2]}) {d[2:-4]}-{d[-4:]}"


def para_equipe(ident: Identificacao | dict | None) -> dict | None:
    """O que a equipe vê (fica só no servidor da UBS; nunca vai para a IA nem para a auditoria)."""
    if not ident:
        return None
    i = ident if isinstance(ident, Identificacao) else Identificacao.model_validate(ident)
    anos = idade(i.nascimento)
    return {"nome": i.nome, "nascimento": i.nascimento.isoformat(), "idade": anos, "sexo": i.sexo,
            "sexo_rotulo": SEXOS[i.sexo], "celular": i.celular, "celular_formatado": celular_formatado(i.celular),
            "email": i.email, "canal": i.canal, "canal_rotulo": CANAIS[i.canal], "quem_preenche": i.quem_preenche,
            "quem_rotulo": QUEM[i.quem_preenche], "menor_de_idade": anos < 18}


def _sem_acento(t: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")


# Palavras que podem ser parte de um nome ("Maria das Dores", "Luz", "Glória") mas também descrevem sintomas:
# uma parte solta do nome nunca apaga um sintoma do relato.
CLINICAS = {"dor", "dores", "pressao", "peito", "cabeca", "sangue", "febre", "tontura", "falta", "luz", "ar",
            "fraqueza", "visao", "boca", "braco", "perna", "inchaco", "remedio", "consulta", "socorro", "cruz"}


def _formatos_nascimento(nasc: date | str | None) -> list[str]:
    if not nasc:
        return []
    if isinstance(nasc, str):
        try:
            nasc = date.fromisoformat(nasc.strip())
        except ValueError:
            return []
    d, m, y = nasc.day, nasc.month, nasc.year
    return sorted({
        f"{d:02d}/{m:02d}/{y:04d}", f"{d}/{m}/{y:04d}",
        f"{d:02d}-{m:02d}-{y:04d}", f"{d:02d}.{m:02d}.{y:04d}",
        f"{y:04d}-{m:02d}-{d:02d}", f"{d:02d}/{m:02d}/{y % 100:02d}",
    }, key=len, reverse=True)


def termos(ident: Identificacao | dict | None = None, *, nome: str | None = None, celular: str | None = None,
           email: str | None = None, nascimento: date | str | None = None) -> dict:
    """O que não pode chegar à IA: nome completo, partes do nome, celular (só dígitos), e-mail e nascimento."""
    if ident:
        i = ident if isinstance(ident, Identificacao) else Identificacao.model_validate(ident)
        nome, celular, email, nascimento = i.nome, i.celular, i.email, i.nascimento
    nome = re.sub(r"\s+", " ", nome or "").strip()
    partes = [p for p in re.split(r"[\s\-']+", nome) if len(p) >= 3 and p.lower() not in PARTICULAS
              and _sem_acento(p).lower() not in CLINICAS]
    dig = re.sub(r"\D", "", celular or "")
    if len(dig) in (12, 13) and dig.startswith("55"):
        dig = dig[2:]
    return {"nome": nome if len(nome.split()) >= 2 else "", "partes": partes,
            "celular": dig if len(dig) >= 8 else "", "email": (email or "").strip().lower(),
            "nascimento": _formatos_nascimento(nascimento)}


def ocultar(texto: str, t: dict | None) -> str:
    """Troca nome, celular, e-mail e nascimento DECLARADOS por marcadores antes do texto ir para a IA.
    - nome completo: sempre (sem diferenciar maiúsculas nem acentos);
    - parte solta do nome: só escrita com inicial maiúscula (nome próprio) e que não seja palavra clínica;
    - celular: os dígitos com quaisquer separadores, com ou sem DDD; e-mail e data de nascimento: sempre."""
    if not texto or not t or not any(t.values()):
        return texto
    texto = unicodedata.normalize("NFC", texto)
    normalizados: list[str] = []
    origens: list[int] = []
    for i, caractere in enumerate(texto):
        normalizado = _sem_acento(caractere).casefold()
        normalizados.append(normalizado)
        origens.extend([i] * len(normalizado))
    base = "".join(normalizados)
    trechos: list[tuple[int, int, str]] = []

    def achar(alvo: str, marca: str, maiuscula: bool = False):
        palavras = _sem_acento(alvo).casefold().split()
        if not palavras:
            return
        rx = re.compile(r"(?<![\w@])" + r"\s+".join(map(re.escape, palavras)) + r"(?![\w])")
        for m in rx.finditer(base):
            inicio = origens[m.start()]
            if not maiuscula or texto[inicio].isupper():
                fim = origens[m.end() - 1] + 1
                while fim < len(texto) and unicodedata.category(texto[fim]) == "Mn":
                    fim += 1
                trechos.append((inicio, fim, marca))

    if t.get("nome"):
        achar(t["nome"], "[NOME]")
    for parte in t.get("partes", []):
        achar(parte, "[NOME]", maiuscula=True)
    if t.get("email"):
        achar(t["email"], "[EMAIL]")
    for data_str in t.get("nascimento", []):
        rx = re.compile(r"(?<!\d)" + re.escape(data_str) + r"(?!\d)")
        trechos += [(m.start(), m.end(), "[DATA_NASCIMENTO]") for m in rx.finditer(texto)]
    if t.get("celular"):
        d = t["celular"]
        for alvo in {d, d[2:]} if len(d) >= 10 else {d}:
            rx = re.compile(r"(?<!\d)" + r"\D{0,3}".join(map(re.escape, alvo)) + r"(?!\d)")
            trechos += [(m.start(), m.end(), "[TELEFONE]") for m in rx.finditer(texto)]
    escolhidos: list[tuple[int, int, str]] = []
    for ini, f, marca in sorted(trechos, key=lambda x: x[1] - x[0], reverse=True):  # o trecho mais longo vence
        if all(f <= a or ini >= b for a, b, _ in escolhidos):
            escolhidos.append((ini, f, marca))
    out = texto
    for ini, f, marca in sorted(escolhidos, reverse=True):  # do fim para o começo: não desloca os índices
        out = out[:ini] + marca + out[f:]
    return out
