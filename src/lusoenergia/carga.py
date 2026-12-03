"""Obtenção, leitura e validação do ficheiro bruto (ponto 1.1 do enunciado)."""

import hashlib
import shutil
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import numpy as np
import pandas as pd

from .config import COLUNAS, NOME_FICHEIRO_BRUTO, URL_UCI


def descarregar_dados(pasta, url: str = URL_UCI) -> Path:
    """Obtém o ficheiro bruto sem reescrever uma cópia existente."""
    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)

    bruto = pasta / NOME_FICHEIRO_BRUTO
    arquivo = pasta / "uci_235.zip"

    if not bruto.exists():
        if not arquivo.exists():
            parcial = arquivo.with_suffix(".part")
            with urlopen(url, timeout=60) as resposta:
                with parcial.open("wb") as destino:
                    shutil.copyfileobj(resposta, destino)
            parcial.replace(arquivo)

        with ZipFile(arquivo) as z:
            assert z.testzip() is None, "ZIP corrompido."
            parcial = bruto.with_suffix(".part")
            with z.open(bruto.name) as origem:
                with parcial.open("wb") as destino:
                    shutil.copyfileobj(origem, destino)
            parcial.replace(bruto)

    return bruto


def sha256_ficheiro(caminho) -> str:
    """SHA-256 da cópia usada (identifica-a; não é um checksum oficial da UCI)."""
    with Path(caminho).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def carregar_dados(caminho) -> pd.DataFrame:
    """Lê e valida o bruto, sem imputar nem remover observações."""
    df = pd.read_csv(
        caminho,
        sep=";",
        na_values=["?", ""],
        dtype={
            "Date": "string",
            "Time": "string",
            **dict.fromkeys(COLUNAS, "float64"),
        },
    )

    assert df.columns.tolist() == ["Date", "Time"] + COLUNAS, "Esquema inesperado."

    indice = pd.to_datetime(
        df.pop("Date") + " " + df.pop("Time"),
        format="%d/%m/%Y %H:%M:%S",
        errors="raise",
    )
    df.index = pd.DatetimeIndex(indice, name="timestamp")

    assert not df.empty, "Ficheiro vazio."
    assert not df.index.hasnans, "Datas ausentes."
    assert df.index.is_unique, "Instantes duplicados."
    assert df.index.is_monotonic_increasing, "Instantes desordenados."
    assert all(df.dtypes == "float64"), "Tipos inesperados."
    assert not np.isinf(df.to_numpy()).any(), "Valores infinitos."
    assert (df.ge(0) | df.isna()).all().all(), "Medidas negativas."

    return df


def selecionar_janela(df: pd.DataFrame, inicio, fim) -> pd.DataFrame:
    """Recorta [inicio, fim): o limite superior é exclusivo."""
    inicio, fim = pd.Timestamp(inicio), pd.Timestamp(fim)
    janela = df.loc[(df.index >= inicio) & (df.index < fim)].copy()
    assert not janela.empty, "Janela vazia."
    assert janela.index.min() >= inicio and janela.index.max() < fim
    return janela
