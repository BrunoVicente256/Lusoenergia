"""Parte IV - processamento incremental do fluxo de leituras ao minuto.

Todas as funções com ``_fluxo`` processam uma leitura de cada vez, usando só o passado.
As versões ``_vetorizado`` servem de verificação e para varrer parâmetros rapidamente.
"""

import math
from collections import deque

import numpy as np
import pandas as pd


def replay_fluxo(serie: pd.Series, janela_min: int = 60, alpha: float = 2 / 61) -> pd.DataFrame:
    """Welford global, janela deslizante de ``janela_min`` minutos e EWMA, elemento a elemento.

    A janela é (t - janela_min, t]. Os valores em falta não atualizam Welford nem a EWMA,
    mas o tempo avança e as leituras antigas saem da janela. Pressupõe grelha de 1 minuto.
    """
    assert 0 < alpha <= 1
    valores = serie.to_numpy(dtype=float)
    n_total = len(valores)

    n_acum = np.zeros(n_total, dtype=np.int64)
    media_g = np.full(n_total, np.nan)
    var_g = np.full(n_total, np.nan)
    n_jan = np.zeros(n_total, dtype=np.int64)
    media_j = np.full(n_total, np.nan)
    var_j = np.full(n_total, np.nan)
    ewma_s = np.full(n_total, np.nan)

    n = 0
    media = 0.0
    m2 = 0.0
    ewma = None
    janela = deque()
    soma = soma2 = 0.0

    for k in range(n_total):
        x = valores[k]
        while janela and janela[0][0] <= k - janela_min:
            _, v = janela.popleft()
            soma -= v
            soma2 -= v * v

        if x == x:  # leitura válida (não NaN)
            if x < 0 or math.isinf(x):
                raise ValueError(f"Leitura inválida na posição {k}: {x}")
            n += 1
            delta = x - media
            media += delta / n
            m2 += delta * (x - media)
            janela.append((k, x))
            soma += x
            soma2 += x * x
            ewma = x if ewma is None else alpha * x + (1 - alpha) * ewma

        nj = len(janela)
        n_acum[k] = n
        n_jan[k] = nj
        if n > 0:
            media_g[k] = media
        if n > 1:
            var_g[k] = m2 / (n - 1)
        if nj > 0:
            mj = soma / nj
            media_j[k] = mj
            if nj > 1:
                var_j[k] = max((soma2 - nj * mj * mj) / (nj - 1), 0.0)
        if ewma is not None:
            ewma_s[k] = ewma

    return pd.DataFrame({
        "leitura_kW": valores, "n_acumulado": n_acum, "media_welford_kW": media_g,
        "variancia_welford_kW2": var_g, "n_janela": n_jan, "media_janela_kW": media_j,
        "variancia_janela_kW2": var_j, "ewma_kW": ewma_s,
    }, index=serie.index)


def zscore_fluxo(serie: pd.Series, janela_min: int, min_frac: float = 0.8) -> pd.Series:
    """z-score de cada leitura face às ``janela_min`` leituras anteriores (a atual não entra)."""
    valores = serie.to_numpy(dtype=float)
    z = np.full(len(valores), np.nan)
    janela = deque()
    soma = soma2 = 0.0
    minimo = math.ceil(min_frac * janela_min)

    for k, x in enumerate(valores):
        while janela and janela[0][0] < k - janela_min:
            _, v = janela.popleft()
            soma -= v
            soma2 -= v * v
        if x == x:
            n = len(janela)
            if n >= minimo:
                media = soma / n
                variancia = (soma2 - n * media * media) / (n - 1)
                if variancia > 1e-9:
                    z[k] = (x - media) / math.sqrt(variancia)
            janela.append((k, x))   # só entra depois de avaliada
            soma += x
            soma2 += x * x
    return pd.Series(z, index=serie.index, name=f"z_{janela_min}min")


def zscore_vetorizado(serie: pd.Series, janela_min: int, min_frac: float = 0.8) -> pd.Series:
    """Referência batch (e cálculo rápido para varrer janelas) do z-score em fluxo."""
    r = serie.shift(1).rolling(janela_min, min_periods=math.ceil(min_frac * janela_min))
    dp = r.std()
    return ((serie - r.mean()) / dp.where(dp > 1e-9)).rename(f"z_{janela_min}min")


def instantes_de_alarme(z: pd.Series, limiar: float, persistencia: int = 1,
                        fusao_min: int = 15) -> pd.DatetimeIndex:
    """Instante em que cada alarme dispara: z acima do limiar durante ``persistencia`` minutos
    seguidos. Alarmes a menos de ``fusao_min`` minutos do anterior contam como o mesmo."""
    acima = (z > limiar).fillna(False)
    sustentado = acima if persistencia == 1 else acima.rolling(persistencia).min().eq(1)
    comeco = (sustentado & ~sustentado.shift(1, fill_value=False)).to_numpy()
    inicios = sustentado.index[comeco]

    mantidos, ultimo = [], None
    limite = pd.Timedelta(minutes=fusao_min)
    for t in inicios:
        if ultimo is None or t - ultimo > limite:
            mantidos.append(t)
        ultimo = t
    return pd.DatetimeIndex(mantidos)


# --------------------------------------------------------------------------- ADWIN (4.2)
def medias_blocos(serie: pd.Series, bloco_min: int = 15) -> pd.DataFrame:
    """Média de cada bloco de ``bloco_min`` minutos, disponível quando o bloco termina.

    Só os blocos completos (todos os minutos com leitura) têm média; os outros ficam NaN.
    Equivale à agregação sequencial do notebook (validada contra esta referência).
    """
    b = serie.resample(f"{bloco_min}min", closed="left", label="right").agg(
        n_recebidos="size", n_validos="count", media_kW="mean")
    b["bloco_completo"] = b["n_recebidos"].eq(bloco_min) & b["n_validos"].eq(bloco_min)
    b["media_kW"] = b["media_kW"].where(b["bloco_completo"])
    b.index.name = "disponivel_em"
    b.insert(0, "inicio_bloco", b.index - pd.Timedelta(minutes=bloco_min))
    return b


def _novo_adwin(delta):
    from river import drift
    return drift.ADWIN(delta=delta, clock=1, min_window_length=5, grace_period=10)


def adwin_blocos(blocos: pd.DataFrame, delta: float = 0.002) -> pd.DataFrame:
    """ADWIN sobre as médias de blocos completos, pela ordem de chegada."""
    det = _novo_adwin(delta)
    mudanca = np.zeros(len(blocos), dtype=bool)
    estimativa = np.full(len(blocos), np.nan)
    for i, (x, ok) in enumerate(zip(blocos["media_kW"].to_numpy(),
                                    blocos["bloco_completo"].to_numpy())):
        if ok:
            det.update(float(x))
            mudanca[i] = bool(det.drift_detected)
            estimativa[i] = float(det.estimation)
    out = blocos.copy()
    out["mudanca"] = mudanca
    out["estimativa_adwin_kW"] = estimativa
    return out


def adwin_residuo(blocos: pd.DataFrame, delta: float = 0.002, min_ocorrencias: int = 2):
    """ADWIN sobre o desvio face ao perfil esperado (mesmo dia da semana e bloco do dia).

    O perfil esperado é a média das ocorrências anteriores; o bloco só entra no perfil
    depois de avaliado, por isso só se usa o passado.
    """
    det = _novo_adwin(delta)
    perfil, registos = {}, []
    for disponivel_em, linha in blocos.loc[blocos["bloco_completo"]].iterrows():
        ini = linha["inicio_bloco"]
        chave = (ini.weekday(), ini.hour * 4 + ini.minute // 15)
        n, soma = perfil.get(chave, (0, 0.0))
        if n >= min_ocorrencias:
            esperado = soma / n
            residuo = linha["media_kW"] - esperado
            det.update(residuo)
            registos.append({"disponivel_em": disponivel_em, "inicio_bloco": ini,
                             "media_kW": linha["media_kW"], "esperado_kW": esperado,
                             "residuo_kW": residuo, "mudanca": bool(det.drift_detected)})
        perfil[chave] = (n + 1, soma + linha["media_kW"])
    return pd.DataFrame(registos).set_index("disponivel_em")
