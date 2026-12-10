import numpy as np
import pandas as pd

from lusoenergia.homologo import (ANTIGO, NOVO, dias_excluidos, efeito_calendario, efeito_faixa_horaria,
                                  efeito_por_hora, preparar_homologo)


def _dados_sinteticos(acrescimo_noite_kw=0.0, seed=0):
    """Minutos de 2007-09-01 a 2009-02-28; consumo base com ciclo diário e ruído por dia."""
    idx = pd.date_range("2007-09-01", "2009-02-28 23:59", freq="min")
    rng = np.random.default_rng(seed)
    hora = idx.hour.to_numpy()
    base = 1.0 + 0.5 * np.sin(2 * np.pi * hora / 24)
    ruido_dia = pd.Series(rng.normal(0, 0.05, len(pd.date_range("2007-09-01", "2009-02-28")))).repeat(1440).to_numpy()
    p = base + ruido_dia
    p = p + np.where((idx >= "2008-09-01") & (hora < 6), acrescimo_noite_kw, 0.0)
    return pd.DataFrame({"Global_active_power": p, "Sub_metering_1": 0.0, "Sub_metering_2": 10.0,
                         "Sub_metering_3": 5.0}, index=idx)


def test_preparar_homologo_so_dias_completos_e_unidades():
    dados = _dados_sinteticos()
    dados.loc["2008-10-25 10:00":"2008-10-25 10:05", "Global_active_power"] = np.nan
    dias, horas = preparar_homologo(dados)
    assert pd.Timestamp("2008-10-25") not in dias.index
    assert pd.Timestamp("2008-10-25") in dias_excluidos(dias)
    assert set(dias["periodo"]) == {ANTIGO, NOVO}
    # 10 Wh/min = 0,6 kW = 14,4 kWh por dia
    assert abs(dias["p_sub2_lavandaria_kW"].iloc[0] - 14.4) < 1e-9
    assert len(horas) == 24 * len(dias)


def test_efeito_calendario_recupera_diferenca_conhecida():
    dados = _dados_sinteticos(acrescimo_noite_kw=0.5)   # +0,5 kW durante 6 h = +3 kWh/dia
    dias, horas = preparar_homologo(dados)
    r = efeito_calendario(dias, erros="HAC")
    assert abs(r["efeito"] - 3.0) < 0.1
    assert r["ic_inf"] < 3.0 < r["ic_sup"] and r["p"] < 0.001


def test_efeito_por_hora_e_faixa_localizam_a_madrugada():
    dados = _dados_sinteticos(acrescimo_noite_kw=0.5)
    dias, horas = preparar_homologo(dados)
    t = efeito_por_hora(dias, horas)
    assert (t.loc[0:5, "efeito"] > 0.4).all()
    assert (t.loc[6:23, "efeito"].abs() < 0.1).all()
    assert (t["p_bonferroni"] >= t["p"]).all()
    faixa = efeito_faixa_horaria(dias, horas, range(0, 6))
    assert abs(faixa["efeito"] - 0.5) < 0.05
