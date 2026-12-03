"""Cola as etapas da Parte I: cada notebook obtém os dados tratados com uma só chamada."""

from dataclasses import dataclass

import pandas as pd

from .carga import carregar_dados, descarregar_dados, selecionar_janela
from .config import COLUNAS, DIR_RAW, janela_do_grupo
from .qualidade import grelha_temporal, identificar_lacunas, tratar_lacunas_curtas

MAX_LACUNA_MIN = 6  # decisão do grupo - ver docs/decisoes.md


@dataclass
class DadosTratados:
    inicio: pd.Timestamp
    fim: pd.Timestamp
    grelha: pd.DataFrame            # janela na grelha completa, valores originais
    lacunas: pd.DataFrame           # uma linha por lacuna
    indisponivel: pd.Series
    dados_analise: pd.DataFrame     # após interpolação das lacunas curtas
    mascara_imputados: pd.DataFrame


def preparar_dados(caminho=None, inicio=None, fim=None,
                   max_lacuna_min: int = MAX_LACUNA_MIN) -> DadosTratados:
    """Bruto -> janela do grupo -> grelha -> lacunas -> tratamento."""
    if inicio is None or fim is None:
        inicio, fim = janela_do_grupo()
    if caminho is None:
        caminho = descarregar_dados(DIR_RAW)

    janela = selecionar_janela(carregar_dados(caminho), inicio, fim)
    grelha = grelha_temporal(janela, inicio, fim)
    indisponivel, grupos, lacunas = identificar_lacunas(grelha)
    tratado, mascara = tratar_lacunas_curtas(grelha, indisponivel, grupos, max_lacuna_min)

    return DadosTratados(inicio, fim, grelha, lacunas, indisponivel,
                         tratado[COLUNAS].copy(), mascara[COLUNAS].copy())
