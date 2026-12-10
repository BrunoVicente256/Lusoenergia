"""Sumários, outliers e agregações horárias (pontos 1.3 e 2.1 do enunciado)."""

import pandas as pd

FATOR_MAD = 0.67448975  # converte desvios à mediana em escala de z-score


def sumario_estatistico(df: pd.DataFrame) -> pd.DataFrame:
    q1 = df.quantile(0.25)
    q3 = df.quantile(0.75)
    return pd.DataFrame(
        {
            "n": df.count(),
            "ausentes": df.isna().sum(),
            "media": df.mean(),
            "mediana": df.median(),
            "desvio_padrao": df.std(ddof=1),
            "minimo": df.min(),
            "Q1": q1,
            "Q3": q3,
            "IQR": q3 - q1,
            "maximo": df.max(),
            "skew": df.skew(),
        }
    )


def detetar_outliers(df: pd.DataFrame, limiar_z: float = 3.5):
    """Assinala candidatos (regra 1,5xIQR e z-score robusto) sem alterar valores.

    <NA> significa "não avaliado" (ex.: MAD = 0), distinto de False.
    """
    q1 = df.quantile(0.25)
    q3 = df.quantile(0.75)
    iqr = q3 - q1
    inferior = q1 - 1.5 * iqr
    superior = q3 + 1.5 * iqr

    mediana = df.median()
    mad = df.sub(mediana).abs().median()

    # MAD zero fica como NaN: não inventamos um denominador.
    z = FATOR_MAD * df.sub(mediana).div(mad.where(mad.gt(0)))

    flag_iqr = (df.lt(inferior) | df.gt(superior)).astype("boolean").mask(df.isna())
    flag_z = z.abs().gt(limiar_z).astype("boolean").mask(z.isna())

    resumo = pd.DataFrame(
        {
            "n": df.count(),
            "IQR": iqr,
            "MAD": mad,
            "limite_inferior_IQR": inferior,
            "limite_superior_IQR": superior,
            "n_IQR": flag_iqr.sum(min_count=1),
            "n_z_robusto": flag_z.sum(min_count=1),
        }
    )
    denominador = resumo["n"].where(resumo["n"].gt(0))
    resumo["percentagem_IQR"] = 100 * resumo["n_IQR"] / denominador
    resumo["percentagem_z"] = 100 * resumo["n_z_robusto"] / denominador
    return resumo, flag_iqr, flag_z


def agregar_horario(potencia: pd.Series, imputados: pd.Series) -> pd.DataFrame:
    """Média horária (kW) com cobertura; só horas com 60 minutos entram em ``media_kW``."""
    horario = potencia.resample("h").agg(
        media_disponivel_kW="mean", n_disponiveis="count", n_esperados="size"
    )
    horario["n_imputados"] = imputados.resample("h").sum().astype(int)
    horario["n_observados"] = horario["n_disponiveis"] - horario["n_imputados"]
    horario["n_ausentes"] = horario["n_esperados"] - horario["n_disponiveis"]
    horario["cobertura_pct"] = 100 * horario["n_disponiveis"] / horario["n_esperados"]
    horario["hora_completa"] = horario["n_disponiveis"].eq(60)
    horario["media_kW"] = horario["media_disponivel_kW"].where(horario["hora_completa"])

    assert horario["n_esperados"].eq(60).all()
    assert horario["n_disponiveis"].sum() == potencia.notna().sum()
    assert horario["n_imputados"].sum() == imputados.sum()
    return horario


GRANULARIDADES = {"Horária": "h", "Diária": "D", "Mensal": "MS"}


def agregar_temporal(serie: pd.Series, granularidade: str = "Diária") -> pd.DataFrame:
    """Média por hora, dia ou mês, com o número de minutos disponíveis em cada período."""
    regra = GRANULARIDADES[granularidade]
    return serie.resample(regra).agg(media="mean", n_disponiveis="count", n_esperados="size")
