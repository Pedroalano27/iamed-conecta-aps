"""NER em textos longos: o serviço (BERTimbau, 512 tokens) recebe trechos curtos e as posições voltam certas."""
from app import pii


def test_trechos_cobrem_o_texto_sem_cortar_palavra():
    texto = ("Doutor, a pressão ficou alta esta semana e eu tomo o remédio cedo. " * 60).strip()
    partes = pii._trechos(texto, 300)
    assert "".join(t for _, t in partes) == texto
    assert all(len(t) <= 300 for _, t in partes)
    for inicio, t in partes:
        assert texto[inicio:inicio + len(t)] == t
        if inicio:
            assert not (texto[inicio - 1].isalnum() and texto[inicio].isalnum())  # não corta palavra


def test_ner_texto_longo_chama_por_trecho_e_soma_posicoes(monkeypatch):
    monkeypatch.setenv("PII_NER_URL", "http://ner.local")
    chamadas = []

    def falso(url, trecho):
        chamadas.append(len(trecho))
        assert len(trecho) <= pii.NER_MAX_CARACTERES
        k = trecho.find("Maria Silva")
        return [{"tipo": "NOME", "inicio": k, "fim": k + len("Maria Silva")}] if k >= 0 else []

    monkeypatch.setattr(pii, "_ner_trecho", falso)
    enchimento = "A pressão ficou em quatorze por nove e eu tomo o remédio de manhã. " * 40
    texto = enchimento + "Quem me acompanha é Maria Silva. " + enchimento
    ents, estado = pii._ner(texto)
    assert estado == "ativo" and len(chamadas) > 1
    assert [texto[e["inicio"]:e["fim"]] for e in ents] == ["Maria Silva"]
    mascarado, _, _ = pii.mascarar_com_status(texto)
    assert "Maria Silva" not in mascarado and "[NOME]" in mascarado


def test_falha_em_um_trecho_continua_falha_fechada(monkeypatch):
    monkeypatch.setenv("PII_NER_URL", "http://ner.local")
    monkeypatch.setenv("PII_EXIGIR_NER", "1")
    estado = {"n": 0}

    def falso(url, trecho):
        estado["n"] += 1
        if estado["n"] == 2:
            raise OSError("caiu")
        return []

    monkeypatch.setattr(pii, "_ner_trecho", falso)
    texto = "A pressão ficou alta. " * 200
    assert pii._ner(texto) == ([], "falhou")
    estado["n"] = 0
    try:
        pii.mascarar_com_status(texto)
    except pii.NerIndisponivel:
        pass
    else:
        raise AssertionError("deveria falhar fechado")
