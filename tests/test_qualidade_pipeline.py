import numpy as np
import pandas as pd

from lusoenergia.config import COLUNAS
from lusoenergia.pipeline import preparar_dados


def test_pipeline_completo(ficheiro_bruto):
    d = preparar_dados(ficheiro_bruto, "2007-09-01", "2007-09-03")

    # 4 lacunas: 1, 2, 6 e 24 minutos
    assert d.lacunas["n_minutos"].tolist() == [1, 2, 6, 24]
    assert d.indisponivel.sum() == 33

    # só as <= 6 min são interpoladas (9 minutos); a de 24 min fica NaN
    assert int(d.mascara_imputados.any(axis=1).sum()) == 9
    assert int(d.dados_analise.isna().any(axis=1).sum()) == 24

    # valores observados intocados
    obs = d.grelha.notna()
    pd.testing.assert_frame_equal(d.dados_analise.where(obs), d.grelha)


def test_interpolacao_e_linear(ficheiro_bruto):
    d = preparar_dados(ficheiro_bruto, "2007-09-01", "2007-09-03")
    col = COLUNAS[0]
    antes = d.grelha[col].iloc[299]
    depois = d.grelha[col].iloc[302]
    esperado = np.linspace(antes, depois, 4)[1:3]
    np.testing.assert_allclose(d.dados_analise[col].iloc[300:302], esperado)
