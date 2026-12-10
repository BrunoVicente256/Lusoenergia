"""Comparação entre semestres homólogos (setembro a fevereiro) para a pergunta livre."""

from __future__ import annotations

import holidays
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

PERIODOS = {
    "2007/08 (Set–Fev)": ("2007-09-01", "2008-02-29"),
    "2008/09 (Set–Fev)": ("2008-09-01", "2009-02-28"),
}
ANTIGO, NOVO = list(PERIODOS)
COLUNAS_POTENCIA = [
    "p_global_kW", "p_sub1_cozinha_kW", "p_sub2_lavandaria_kW", "p_sub3_climatizacao_kW", "p_outros_kW",
]
FORMULA_CALENDARIO = "{y} ~ is_2008_09 + C(mes) + C(dia_semana) + eh_feriado"
LAGS_HAC = 7  # correlação entre dias seguidos: uma semana


def potencias_em_kw(dados: pd.DataFrame) -> pd.DataFrame:
    """Potência global, submedições (Wh por minuto -> kW) e consumo residual, ao minuto."""
    base = pd.DataFrame(index=dados.index)
    base["p_global_kW"] = dados["Global_active_power"]
    # 1 Wh por minuto = 60 Wh por hora = 0,06 kW
    base["p_sub1_cozinha_kW"] = dados["Sub_metering_1"] * 0.06
    base["p_sub2_lavandaria_kW"] = dados["Sub_metering_2"] * 0.06
    base["p_sub3_climatizacao_kW"] = dados["Sub_metering_3"] * 0.06
    subs = base[["p_sub1_cozinha_kW", "p_sub2_lavandaria_kW", "p_sub3_climatizacao_kW"]].sum(axis=1)
    base["p_outros_kW"] = (base["p_global_kW"] - subs).clip(lower=0)
    base["leituras_validas"] = dados["Global_active_power"].notna()
    return base


def preparar_homologo(dados: pd.DataFrame, pais_feriados: str = "FR"):
    """Devolve (dias, horas) dos dois semestres homólogos, só com dias completos.

    dias  : kWh por dia de cada grupo + periodo e controlos de calendário.
    horas : kW médios por hora, para os mesmos dias.
    """
    base = potencias_em_kw(dados)
    diario = base[COLUNAS_POTENCIA].resample("D").mean() * 24.0
    completos = base["leituras_validas"].resample("D").sum() == 1440
    diario = diario.loc[completos]

    periodo = pd.Series("Outro", index=diario.index)
    for nome, (ini, fim) in PERIODOS.items():
        periodo[(diario.index >= ini) & (diario.index <= fim)] = nome
    dias = diario.assign(periodo=periodo).query("periodo != 'Outro'").copy()

    feriados = holidays.country_holidays(pais_feriados)
    dias["mes"] = dias.index.month
    dias["dia_semana"] = dias.index.day_of_week
    dias["eh_feriado"] = dias.index.map(lambda d: int(d in feriados))
    dias["is_2008_09"] = (dias["periodo"] == NOVO).astype(int)

    horas = base[COLUNAS_POTENCIA].resample("h").mean()
    horas = horas.loc[horas.index.normalize().isin(dias.index)].copy()
    horas["periodo"] = np.where(horas.index <= "2008-02-29 23:00:00", ANTIGO, NOVO)
    horas["hora"] = horas.index.hour
    return dias, horas


def dias_excluidos(dias: pd.DataFrame) -> list[pd.Timestamp]:
    """Dias dos dois semestres que ficam de fora por terem minutos em falta."""
    previstos = pd.DatetimeIndex([])
    for ini, fim in PERIODOS.values():
        previstos = previstos.append(pd.date_range(ini, fim))
    return list(previstos.difference(dias.index))


def efeito_calendario(dias: pd.DataFrame, variavel: str = "p_global_kW", erros: str = "HAC") -> dict:
    """Diferença 2008/09 menos 2007/08 controlando mês, dia da semana e feriado.

    erros = "HC3" (robustos à heterocedasticidade) ou "HAC" (também à correlação entre dias seguidos).
    """
    kw = {"cov_type": "HC3"} if erros == "HC3" else {"cov_type": "HAC", "cov_kwds": {"maxlags": LAGS_HAC}}
    modelo = smf.ols(FORMULA_CALENDARIO.format(y=variavel), data=dias).fit(**kw)
    lo, hi = modelo.conf_int().loc["is_2008_09"]
    return {"efeito": float(modelo.params["is_2008_09"]), "ic_inf": float(lo), "ic_sup": float(hi),
            "p": float(modelo.pvalues["is_2008_09"]), "n": int(modelo.nobs)}


def _efeito_serie(valor_diario: pd.Series, dias: pd.DataFrame) -> dict:
    dados = dias[["mes", "dia_semana", "eh_feriado", "is_2008_09"]].join(valor_diario.rename("y"), how="inner")
    return efeito_calendario(dados.dropna(subset=["y"]), variavel="y", erros="HAC")


def efeito_por_hora(dias: pd.DataFrame, horas: pd.DataFrame, variavel: str = "p_global_kW") -> pd.DataFrame:
    """Efeito 2008/09 menos 2007/08 em cada hora (kW), com controlo de calendário e erros HAC.

    p_bonferroni multiplica o p por 24 (uma comparação por hora do dia).
    """
    linhas = []
    for hora in range(24):
        serie = horas.loc[horas["hora"] == hora, variavel].copy()
        serie.index = serie.index.normalize()
        r = _efeito_serie(serie, dias)
        r["hora"] = hora
        r["media_2007_08"] = serie[dias.loc[serie.index, "is_2008_09"] == 0].mean()
        r["media_2008_09"] = serie[dias.loc[serie.index, "is_2008_09"] == 1].mean()
        linhas.append(r)
    t = pd.DataFrame(linhas).set_index("hora")
    t["p_bonferroni"] = (t["p"] * 24).clip(upper=1.0)
    return t[["media_2007_08", "media_2008_09", "efeito", "ic_inf", "ic_sup", "p", "p_bonferroni", "n"]]


def efeito_faixa_horaria(dias: pd.DataFrame, horas: pd.DataFrame, lista_horas, variavel: str = "p_global_kW") -> dict:
    """Mesmo efeito, para a média diária de um conjunto de horas (por exemplo a madrugada)."""
    sel = horas.loc[horas["hora"].isin(list(lista_horas)), variavel]
    diaria = sel.groupby(sel.index.normalize()).mean()
    r = _efeito_serie(diaria, dias)
    r["media_2007_08"] = float(diaria[dias.loc[diaria.index, "is_2008_09"] == 0].mean())
    return r


def diferenca_mensal_hora(horas: pd.DataFrame, hora: int, variavel: str = "p_global_kW") -> pd.Series:
    """Diferença 2008/09 menos 2007/08 (kW) numa dada hora, mês a mês (set a fev)."""
    x = horas.loc[horas["hora"] == hora, [variavel, "periodo"]].copy()
    x["mes"] = x.index.month
    t = x.pivot_table(index="mes", columns="periodo", values=variavel).reindex([9, 10, 11, 12, 1, 2])
    return (t[NOVO] - t[ANTIGO]).rename(hora)
