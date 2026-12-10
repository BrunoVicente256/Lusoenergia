"""Perfis diários e redução de dimensão (ponto 2.2 do enunciado)."""

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler


def matriz_perfis(horario: pd.DataFrame):
    """Uma linha por dia, uma coluna por hora (média horária em kW).

    Devolve ``(matriz_todos_dias, auditoria)``. A auditoria indica que dias têm as
    24 horas completas; só esses entram na redução de dimensão.
    """
    base = horario[["media_kW", "n_imputados"]].copy()
    base["data"] = base.index.normalize()
    base["hora"] = base.index.hour

    matriz = (
        base.pivot(index="data", columns="hora", values="media_kW")
        .reindex(columns=range(24))
        .sort_index()
    )

    auditoria = pd.DataFrame(index=matriz.index)
    auditoria["n_horas_disponiveis"] = matriz.notna().sum(axis=1)
    auditoria["n_minutos_imputados"] = base.groupby("data")["n_imputados"].sum()
    auditoria["perfil_completo"] = auditoria["n_horas_disponiveis"].eq(24)
    return matriz, auditoria


@dataclass
class ResultadoPCA:
    perfis: pd.DataFrame        # matriz de entrada (dias completos x 24 h)
    scores: pd.DataFrame        # coordenadas de cada dia (PC1..PCn)
    variancia: pd.DataFrame     # variância explicada e acumulada (%)
    loadings: pd.DataFrame      # pesos de cada hora em cada componente


def pca_perfis(perfis: pd.DataFrame, n_componentes: int = 24) -> ResultadoPCA:
    """Padroniza cada hora e aplica PCA (decomposição determinística, sem seed)."""
    assert perfis.std(ddof=0).gt(0).all(), "Existe uma hora sem variabilidade."

    x = StandardScaler().fit_transform(perfis)
    pca = PCA(n_components=n_componentes, svd_solver="full")
    coordenadas = pca.fit_transform(x)

    nomes = [f"PC{i}" for i in range(1, n_componentes + 1)]
    scores = pd.DataFrame(coordenadas, index=perfis.index, columns=nomes)
    variancia = pd.DataFrame({
        "componente": nomes,
        "variancia_explicada_pct": 100 * pca.explained_variance_ratio_,
        "variancia_acumulada_pct": 100 * np.cumsum(pca.explained_variance_ratio_),
    })
    loadings = pd.DataFrame(pca.components_.T, index=perfis.columns, columns=nomes)
    return ResultadoPCA(perfis, scores, variancia, loadings)


def tabela_horaria(dados_analise: pd.DataFrame, mascara_imputados: pd.DataFrame) -> pd.DataFrame:
    """Média horária de potência ativa; só as horas com 60 minutos disponíveis têm ``media_kW``."""
    potencia = dados_analise["Global_active_power"]
    h = potencia.resample("h").agg(media_disponivel_kW="mean", n_disponiveis="count",
                                   n_esperados="size")
    h["n_imputados"] = mascara_imputados["Global_active_power"].resample("h").sum().astype(int)
    h["n_observados"] = h["n_disponiveis"] - h["n_imputados"]
    h["n_ausentes"] = h["n_esperados"] - h["n_disponiveis"]
    h["cobertura_pct"] = 100 * h["n_disponiveis"] / h["n_esperados"]
    h["hora_completa"] = h["n_disponiveis"].eq(60)
    h["media_kW"] = h["media_disponivel_kW"].where(h["hora_completa"])
    return h
