"""Regra fictícia para testar a integração com o backend."""


def destino(_regras, prioridade, _dias_presencial, _gestante):
    return ("samu_upa" if prioridade == "imediato" else "agendamento"), False, None


def barreira_acesso(_regras, _decisao, _motivo, _dias_presencial, _gestante):
    raise ValueError("A linha fictícia não tem motivos de barreira.")


def decidir(regras, alarmes_form, campos, *_args, **_kwargs):
    luz_roxa = alarmes_form.get("sinal_teste") == "sim" or any(
        c["id"] == "sinal_teste" and c["valor"] == "presente" and c["status"] == "encontrado"
        for c in campos or []
    )
    prioridade = "imediato" if luz_roxa else "programado"
    local, elegivel, _ = destino(regras, prioridade, None, False)
    return {
        "prioridade": prioridade,
        "local": local,
        "elegivel_teleconsulta": elegivel,
        "ligar_192": luz_roxa,
        "mensagem_paciente": regras["mensagens"][prioridade],
        "pa_lida": None,
        "motivos": [],
        "tarefas": [],
        "avisos": [],
        "lacunas": [],
        "revisao_humana_obrigatoria": True,
    }
