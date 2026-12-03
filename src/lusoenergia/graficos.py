"""Auxiliares de visualização partilhados pelos notebooks."""

import numpy as np
import pandas as pd

from .config import SEED

ESTACAO_POR_MES = {
    12: "Inverno", 1: "Inverno", 2: "Inverno",
    3: "Primavera", 4: "Primavera", 5: "Primavera",
    6: "Verão", 7: "Verão", 8: "Verão",
    9: "Outono", 10: "Outono", 11: "Outono",
}
# Paleta Okabe-Ito (distinguível por daltónicos).
CORES_ESTACOES = {
    "Inverno": "#0072B2", "Primavera": "#009E73",
    "Verão": "#D55E00", "Outono": "#CC79A7",
}
CORES_TIPO_DIA = {"Segunda–sexta": "#0072B2", "Sábado–domingo": "#D55E00"}


def estacao_do_ano(indice: pd.DatetimeIndex) -> list[str]:
    """Estação meteorológica do hemisfério norte para cada data."""
    return [ESTACAO_POR_MES[m] for m in indice.month]


def tipo_de_dia(indice: pd.DatetimeIndex) -> np.ndarray:
    """'Segunda–sexta' ou 'Sábado–domingo' (não distingue feriados)."""
    return np.where(indice.dayofweek < 5, "Segunda–sexta", "Sábado–domingo")


def rodape_figura(fig, texto: str, tamanho: int = 9) -> None:
    """Fonte/nota no canto inferior esquerdo (integridade gráfica)."""
    fig.text(0.01, 0.01, texto, fontsize=tamanho)


def ordem_desenho(n: int, seed: int = SEED) -> np.ndarray:
    """Permutação fixa para não desenhar sempre a mesma categoria por cima."""
    return np.random.default_rng(seed).permutation(n)
