"""Constantes e caminhos do projeto. Única fonte de verdade para a seed e a janela."""

from pathlib import Path

import numpy as np
import pandas as pd

# Soma dos números de aluno de Bruno Vicente e Rafael Antunes. O Lucas Galveias (55053)
# entrou depois de a análise estar iniciada; por acordo com o docente a seed NÃO foi alterada.
NUMEROS_ALUNO = (55300, 55336)
SEED = sum(NUMEROS_ALUNO)  # 110636

# Raiz do repositório: src/lusoenergia/config.py -> parents[2].
# Não depende da pasta de trabalho do notebook.
RAIZ = Path(__file__).resolve().parents[2]
DIR_RAW = RAIZ / "data" / "raw"
DIR_INTERIM = RAIZ / "data" / "interim"
DIR_PROCESSED = RAIZ / "data" / "processed"
DIR_FIGURAS = RAIZ / "reports" / "figures"

URL_UCI = (
    "https://archive.ics.uci.edu/static/public/235/"
    "individual%2Bhousehold%2Belectric%2Bpower%2Bconsumption.zip"
)
NOME_FICHEIRO_BRUTO = "household_power_consumption.txt"

COLUNAS = [
    "Global_active_power",
    "Global_reactive_power",
    "Voltage",
    "Global_intensity",
    "Sub_metering_1",
    "Sub_metering_2",
    "Sub_metering_3",
]
SUBMEDICOES = COLUNAS[4:]
DIAS_PT = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]


def janela_do_grupo(seed: int = SEED) -> tuple[pd.Timestamp, pd.Timestamp]:
    """Janela de 18 meses sorteada exatamente como indica o enunciado.

    O início é incluído e o fim é excluído.
    """
    rng = np.random.default_rng(seed)
    inicio = pd.Timestamp(
        rng.choice(pd.date_range("2007-01-01", "2009-05-01", freq="MS"))
    )
    return inicio, inicio + pd.DateOffset(months=18)
