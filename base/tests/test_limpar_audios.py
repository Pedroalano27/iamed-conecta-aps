import numpy as np
import pytest

from tools.limpar_audios import limpar_pcm


@pytest.mark.parametrize("com_ruido", [True, False])
def test_limpa_rajada_final_e_preserva_tom(com_ruido):
    taxa = 24000
    tom = 0.4 * np.cos(2 * np.pi * 200 * np.arange(taxa) / taxa)
    fim = np.random.default_rng(7).uniform(-0.9, 0.9, taxa // 5) if com_ruido else tom[:taxa // 5]
    original = np.concatenate((tom, np.zeros(taxa // 4), fim))

    limpo, ruido = limpar_pcm(original, taxa)

    assert limpo[0] == limpo[-1] == 0
    np.testing.assert_array_equal(limpo[taxa // 100:taxa], original[taxa // 100:taxa])
    if com_ruido:
        assert len(limpo) == taxa * 115 // 100
        assert abs(ruido - taxa // 5) <= taxa // 50
        assert not limpo[taxa:].any()
    else:
        assert ruido == 0
        assert len(limpo) == len(original)
        fade_out = round(taxa * 0.060)
        np.testing.assert_array_equal(limpo[-len(fim):-fade_out], fim[:-fade_out])
