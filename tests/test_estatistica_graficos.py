import numpy as np
import pandas as pd

from lusoenergia.estatistica import agregar_horario, detetar_outliers
from lusoenergia.graficos import estacao_do_ano, tipo_de_dia


def test_mad_zero_fica_nao_avaliado():
    df = pd.DataFrame({"x": [0.0] * 90 + [5.0] * 10})  # MAD = 0
    resumo, flag_iqr, flag_z = detetar_outliers(df)
    assert flag_z["x"].isna().all()           # <NA>, não False
    assert int(flag_iqr["x"].sum()) == 10     # IQR = 0 assinala todos os positivos
    assert pd.isna(resumo.loc["x", "n_z_robusto"])


def test_agregar_horario_so_aceita_horas_completas():
    idx = pd.date_range("2008-01-01", periods=120, freq="min")
    s = pd.Series(np.ones(120), index=idx)
    s.iloc[10] = np.nan
    imput = pd.Series(False, index=idx)
    h = agregar_horario(s, imput)
    assert h["hora_completa"].tolist() == [False, True]
    assert np.isnan(h["media_kW"].iloc[0]) and h["media_kW"].iloc[1] == 1.0


def test_estacoes_e_tipo_de_dia():
    idx = pd.DatetimeIndex(["2008-08-06", "2008-12-21"])  # quarta, domingo
    assert estacao_do_ano(idx) == ["Verão", "Inverno"]
    assert tipo_de_dia(idx).tolist() == ["Segunda–sexta", "Sábado–domingo"]
