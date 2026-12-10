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


def test_figura_sintese_com_dados_sinteticos():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from lusoenergia.graficos import figura_sintese

    dias = pd.date_range("2008-07-01", "2008-09-30", freq="D")
    energia = pd.Series(20.0, index=dias)
    energia["2008-08-06":"2008-08-30"] = 5.0
    prev = pd.DataFrame({"data": dias, "metodo": "M", "y_real": energia.to_numpy(),
                         "y_prev": energia.shift(1).bfill().to_numpy()})
    blocos = pd.DataFrame({"inicio_bloco": pd.date_range("2008-07-15", "2008-09-16", freq="15min")})
    blocos["media_kW"] = 1.0
    blocos["mudanca"] = blocos["inicio_bloco"].isin(pd.to_datetime(
        ["2008-08-05 22:00", "2008-08-19 12:00", "2008-08-31 15:30"]))
    fig = figura_sintese(energia, prev, blocos, modelo="M")
    assert len(fig.axes) >= 3
    plt.close(fig)
