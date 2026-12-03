import pandas as pd
import pytest

from lusoenergia.carga import carregar_dados, selecionar_janela, sha256_ficheiro


def test_carregar_converte_sentinelas_e_indice(ficheiro_bruto):
    df = carregar_dados(ficheiro_bruto)
    assert isinstance(df.index, pd.DatetimeIndex) and df.index.name == "timestamp"
    assert df.index.is_unique and df.index.is_monotonic_increasing
    assert df.isna().any(axis=1).sum() == 1 + 2 + 6 + 24
    assert (df.dtypes == "float64").all()


def test_medida_negativa_e_rejeitada(ficheiro_bruto):
    texto = ficheiro_bruto.read_text().replace("\n01/09/2007;00:00:00;", "\n01/09/2007;00:00:00;-", 1)
    ficheiro_bruto.write_text(texto)
    with pytest.raises(AssertionError):
        carregar_dados(ficheiro_bruto)


def test_instante_duplicado_e_rejeitado(ficheiro_bruto):
    linhas = ficheiro_bruto.read_text().splitlines()
    ficheiro_bruto.write_text("\n".join(linhas + [linhas[1]]) + "\n")
    with pytest.raises(AssertionError):
        carregar_dados(ficheiro_bruto)


def test_janela_tem_limite_superior_exclusivo(ficheiro_bruto):
    df = carregar_dados(ficheiro_bruto)
    j = selecionar_janela(df, "2007-09-01", "2007-09-02")
    assert len(j) == 1440 and j.index.max() == pd.Timestamp("2007-09-01 23:59")


def test_sha256_estavel(ficheiro_bruto):
    assert sha256_ficheiro(ficheiro_bruto) == sha256_ficheiro(ficheiro_bruto)
