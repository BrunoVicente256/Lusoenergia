import numpy as np
import pandas as pd
import pytest

from lusoenergia.config import COLUNAS


@pytest.fixture
def ficheiro_bruto(tmp_path):
    """Ficheiro no formato da UCI (';', '?', dd/mm/aaaa), 2 dias, com lacunas."""
    idx = pd.date_range("2007-09-01", periods=2 * 1440, freq="min")
    rng = np.random.default_rng(0)
    df = pd.DataFrame(rng.uniform(0.1, 3.0, (len(idx), 7)).round(3), columns=COLUNAS)
    df.insert(0, "Time", idx.strftime("%H:%M:%S"))
    df.insert(0, "Date", idx.strftime("%d/%m/%Y"))
    df = df.astype(str)
    for ini, dur in [(100, 1), (300, 2), (600, 6), (900, 24)]:
        df.iloc[ini:ini + dur, 2:] = "?"
    caminho = tmp_path / "household_power_consumption.txt"
    df.to_csv(caminho, sep=";", index=False)
    return caminho
