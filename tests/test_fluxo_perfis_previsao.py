import numpy as np
import pandas as pd
import pytest

from lusoenergia.fluxo import (adwin_blocos, instantes_de_alarme, medias_blocos, replay_fluxo,
                               zscore_fluxo, zscore_vetorizado)
from lusoenergia.perfis import matriz_perfis, pca_perfis, tabela_horaria
from lusoenergia.previsao import construir_variaveis, validar_temporalmente


@pytest.fixture
def serie():
    idx = pd.date_range("2008-01-01", periods=3 * 1440, freq="min")
    s = pd.Series(np.random.default_rng(1).gamma(2.0, 0.5, len(idx)), index=idx)
    s.iloc[500:507] = np.nan
    return s


def test_replay_welford_igual_ao_batch(serie):
    r = replay_fluxo(serie)
    validos = serie.dropna()
    assert r["n_acumulado"].iloc[-1] == len(validos)
    assert r["media_welford_kW"].iloc[-1] == pytest.approx(validos.mean())
    assert r["variancia_welford_kW2"].iloc[-1] == pytest.approx(validos.var(ddof=1))


def test_replay_janela_so_tem_os_ultimos_60_min(serie):
    r = replay_fluxo(serie, 60)
    k = 2000
    esperado = serie.iloc[k - 59:k + 1].mean()
    assert r["media_janela_kW"].iloc[k] == pytest.approx(esperado)


def test_zscore_fluxo_igual_ao_vetorizado(serie):
    a, b = zscore_fluxo(serie, 120), zscore_vetorizado(serie, 120)
    pd.testing.assert_series_equal(a, b, check_names=False, rtol=1e-6, atol=1e-6)


def test_zscore_nao_usa_a_leitura_atual(serie):
    alterada = serie.copy()
    alterada.iloc[3000] = 1000.0
    z1, z2 = zscore_fluxo(serie, 120), zscore_fluxo(alterada, 120)
    assert z1.iloc[3000] != z2.iloc[3000] or np.isnan(z1.iloc[3000])
    pd.testing.assert_series_equal(z1.iloc[:3000], z2.iloc[:3000])


def test_alarmes_persistencia_e_fusao():
    idx = pd.date_range("2008-01-01", periods=200, freq="min")
    z = pd.Series(0.0, index=idx)
    z.iloc[10:13] = 9.0      # só 3 min: não passa com persistência 5
    z.iloc[50:60] = 9.0      # alarme
    z.iloc[65:70] = 9.0      # a menos de 15 min do anterior: fundido
    z.iloc[120:130] = 9.0    # alarme
    al = instantes_de_alarme(z, 5.0, persistencia=5)
    assert len(al) == 2


def test_blocos_e_adwin(serie):
    b = medias_blocos(serie)
    assert b["bloco_completo"].sum() < len(b)            # o bloco com NaN fica de fora
    assert b["media_kW"].notna().sum() == b["bloco_completo"].sum()
    out = adwin_blocos(b)
    assert not (out["mudanca"] & ~out["bloco_completo"]).any()


@pytest.fixture
def horario_sintetico():
    idx = pd.date_range("2008-01-01", periods=60 * 24 * 60, freq="min")
    rng = np.random.default_rng(2)
    pot = pd.Series(rng.gamma(2.0, 0.5, len(idx)), index=idx)
    d = pd.DataFrame({"Global_active_power": pot})
    mask = pd.DataFrame({"Global_active_power": False}, index=idx)
    return tabela_horaria(d, mask)


def test_perfis_e_pca(horario_sintetico):
    matriz, aud = matriz_perfis(horario_sintetico)
    assert matriz.shape == (60, 24) and aud["perfil_completo"].all()
    res = pca_perfis(matriz)
    assert res.variancia["variancia_explicada_pct"].sum() == pytest.approx(100)
    assert res.scores.shape == (60, 24)


def test_variaveis_sem_fuga_de_informacao(horario_sintetico):
    matriz, aud = matriz_perfis(horario_sintetico)
    dp = construir_variaveis(matriz, aud["perfil_completo"])
    t = dp.tabela
    d = t.index[30]
    # lag_1 de d é o consumo de d-1; a média móvel de 7 dias não inclui o próprio dia
    assert t.loc[d, "lag_1"] == pytest.approx(t.loc[d - pd.Timedelta(days=1), "consumo_kWh"])
    esperado = t["consumo_kWh"].loc[d - pd.Timedelta(days=7):d - pd.Timedelta(days=1)].mean()
    assert t.loc[d, "media_movel_7d"] == pytest.approx(esperado)


def test_validacao_treino_sempre_antes_do_teste(horario_sintetico):
    matriz, aud = matriz_perfis(horario_sintetico)
    dp = construir_variaveis(matriz, aud["perfil_completo"])
    res = validar_temporalmente(dp.X, dp.y, n_splits=3)
    assert set(res.metricas_folds["fold"]) == {1, 2, 3}
    datas = res.predicoes.groupby("fold")["data"].agg(["min", "max"])
    assert (datas["min"].iloc[1:].to_numpy() > datas["max"].iloc[:-1].to_numpy()).all()
