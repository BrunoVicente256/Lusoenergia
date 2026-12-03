"""Auditoria de qualidade e tratamento de lacunas (ponto 1.2 do enunciado)."""

import pandas as pd


def grelha_temporal(janela: pd.DataFrame, inicio, fim) -> pd.DataFrame:
    """Reindexa para a grelha minuto a minuto esperada, sem descartar instantes."""
    esperado = pd.date_range(start=inicio, end=fim, freq="min", inclusive="left")
    fora_grelha = janela.index.difference(esperado)
    assert len(fora_grelha) == 0, "Investigar instantes fora da grelha."
    return janela.reindex(esperado)


def identificar_lacunas(grelha: pd.DataFrame):
    """Devolve (indisponivel, grupos, lacunas).

    ``indisponivel``: True nos minutos com alguma medida ausente.
    ``grupos``: identificador de cada sequência contínua disponível/indisponível.
    ``lacunas``: uma linha por lacuna (inicio, ultimo_minuto, n_minutos).
    """
    indisponivel = grelha.isna().any(axis=1)
    grupos = indisponivel.ne(indisponivel.shift()).cumsum()

    instantes = grelha.index.to_series()
    lacunas = (
        instantes[indisponivel]
        .groupby(grupos[indisponivel])
        .agg(inicio="min", ultimo_minuto="max", n_minutos="size")
        .reset_index(drop=True)
    )
    return indisponivel, grupos, lacunas


def tratar_lacunas_curtas(
    grelha: pd.DataFrame,
    indisponivel: pd.Series,
    grupos: pd.Series,
    max_lacuna_min: int = 6,
):
    """Interpola linearmente só as lacunas internas com duração <= max_lacuna_min.

    Devolve (dados_tratados, mascara_imputados). Nenhum valor observado é alterado
    e as lacunas mais longas permanecem NaN.
    """
    duracao = indisponivel.groupby(grupos).transform("size").where(indisponivel, 0)
    lacuna_curta = indisponivel & (duracao <= max_lacuna_min)

    # limit_area="inside" impede extrapolar nas pontas da janela.
    interpolado = grelha.interpolate(method="linear", limit_area="inside")

    tratado = grelha.copy()
    tratado.loc[lacuna_curta] = interpolado.loc[lacuna_curta]

    mascara_imputados = grelha.isna() & tratado.notna()

    # Verificações de integridade.
    pd.testing.assert_frame_equal(tratado.where(grelha.notna()), grelha)
    assert not mascara_imputados.any(axis=1)[~lacuna_curta].any(), (
        "Foram alterados valores fora das lacunas curtas."
    )
    n_antes = int(indisponivel.sum())
    n_imputados = int(mascara_imputados.any(axis=1).sum())
    n_restantes = int(tratado.isna().any(axis=1).sum())
    assert n_antes == n_imputados + n_restantes

    return tratado, mascara_imputados
