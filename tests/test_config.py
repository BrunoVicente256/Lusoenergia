import pandas as pd

from lusoenergia.config import SEED, janela_do_grupo


def test_seed_e_soma_dos_numeros_de_aluno():
    assert SEED == 55300 + 55336 == 110636


def test_janela_do_grupo_bate_com_o_relatorio():
    inicio, fim = janela_do_grupo()
    assert inicio == pd.Timestamp("2007-09-01")
    assert fim == pd.Timestamp("2009-03-01")


def test_janela_tem_18_meses_e_e_deterministica():
    a, b = janela_do_grupo(123), janela_do_grupo(123)
    assert a == b
    assert a[1] == a[0] + pd.DateOffset(months=18)
