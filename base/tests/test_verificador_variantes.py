"""Falsos bloqueios do verificador do resumo/orientações (teleconsulta de 05/12, dados sintéticos)."""
from app.orientacoes import _numeros, _numeros_inventados, _remedios, remedios_citados


def test_forma_falada_do_remedio_sustenta_o_nome_da_lista():
    assert _remedios("vou renovar o losartano de cinquenta") == {"losartana"}
    assert _remedios("a amlodipina continua") == {"anlodipino"}
    texto = "A receita nova sai com losartana de 50 miligramas."
    fala = "a receita nova sai com o losartano de cinquenta miligramas"
    assert _remedios(texto) - _remedios(fala) == set()
    assert _numeros_inventados(texto, fala) == []


def test_nome_deduzido_de_audio_truncado_continua_bloqueado():
    assert _remedios("o anlodipino só de manhã") - _remedios("e o alo de pina só de manhã") == {"anlodipino"}


def test_variante_nao_cria_remedio_diferente_nem_some_com_outro():
    assert _remedios("losartano e enalapril") == {"losartana", "enalapril"}
    assert remedios_citados("Tomo Losartano todo dia") == [{"nome": "losartana", "evidencia": "Losartano"}]


def test_os_dois_e_ambos_nao_e_quantidade():
    assert "2" not in _numeros("o médico falou os dois como losartano")
    assert "2" not in _numeros("tome os dois de manhã")


def test_dois_como_dose_continua_contando():
    assert "2" in _numeros("tome dois comprimidos")
    assert "2" in _numeros("tome os dois comprimidos")
    assert "2" in _numeros("duas vezes ao dia")
    # dose inventada continua bloqueada mesmo quando a fala diz "os dois"
    assert _numeros_inventados("Tome 2 comprimidos.", "pode tomar os dois de manhã") == ["2"]


def test_reescrita_com_numero_nao_dito_continua_bloqueada():
    texto = "O losartana deve ser tomado duas vezes ao dia: uma vez de manhã e uma vez de noite."
    assert _numeros_inventados(texto, "o losartano você toma duas vezes ao dia, de manhã e de noite") == ["1"]
