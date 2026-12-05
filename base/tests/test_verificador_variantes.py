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


# Casos reais (sintéticos) dos resumos bloqueados na VM em 05/12: erro de transcrição no nome do remédio.
from app.orientacoes import _ancora_vizinhas, _remedios_falados  # noqa: E402


def test_nome_com_erro_de_transcricao_sustenta_o_remedio():
    assert "losartana" in _remedios_falados("a lausartana é de 50,")
    assert "losartana" in _remedios_falados("e alosartana de 50 miligramas.")
    assert "anlodipino" in _remedios_falados("Hoje eu tomo alodipino e")
    assert "hidroclorotiazida" in _remedios_falados("usa mais algum, hidrochlorote azida.")


def test_parecido_com_dois_remedios_ou_longe_de_todos_nao_sustenta():
    assert _remedios_falados("valsartana de 80") == {"valsartana"}  # não vira losartana
    assert "anlodipino" not in _remedios_falados("e o alo de pina apenas uma vez de manhã")
    assert _remedios_falados("tome depois do café, uma semana, pressão boa") == set()


def test_frase_cortada_entre_duas_falas_do_medico_ancora():
    segs = [{"id": "s1", "falante": "medico", "texto": "se a dor persistir pode"},
            {"id": "s2", "falante": "medico", "texto": "procurar a upa mais próxima, tudo certo?"},
            {"id": "s3", "falante": "paciente", "texto": "tudo certo, doutor"}]
    evid = "se a dor persistir pode procurar a upa mais próxima"
    assert _ancora_vizinhas(evid, segs, 1, segs[1]["texto"]) >= 88
    # fala de outro falante não completa a frase do médico
    segs[0]["falante"] = "paciente"
    assert _ancora_vizinhas(evid, segs, 1, segs[1]["texto"]) < 88


def test_remedio_na_fala_colada_do_mesmo_falante():
    from app.orientacoes import _fala_seguinte
    segs = [{"id": "s1", "falante": "paciente", "texto": "Hoje eu tomo alodipino e"},
            {"id": "s2", "falante": "paciente", "texto": "losartana."},
            {"id": "s3", "falante": "medico", "texto": "e o atenolol?"}]
    assert _fala_seguinte(segs, 0) == ["losartana."]
    assert _fala_seguinte(segs, 1) == []  # outro falante não conta
    assert _fala_seguinte(segs, 2) == []


def test_juncao_com_artigo_nao_cria_outro_remedio():
    assert _remedios_falados("a lausartana de 50 e alodipino") == {"losartana", "anlodipino"}
    assert _remedios_falados("o losartano e a losartana") == {"losartana"}
    assert "valsartana" not in _remedios_falados("e a lausartana, e o alosartana")
