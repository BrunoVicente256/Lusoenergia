"""Parte III - variáveis candidatas, validação temporal e seleção de variáveis.

Regra central do enunciado: cada variável só pode usar informação disponível ANTES
do dia a prever. O notebook e o dashboard usam estas funções.
"""

import warnings
from dataclasses import dataclass

import holidays
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.exceptions import FitFailedWarning
from sklearn.feature_selection import RFE, SelectFromModel, SelectKBest, r_regression
from sklearn.linear_model import Lasso, LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GridSearchCV, TimeSeriesSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

FAMILIAS = {
    "nível recente (lags, médias, mín/máx)": [
        "lag_1", "lag_2", "lag_3", "lag_7", "media_movel_3d", "media_movel_7d",
        "media_movel_14d", "min_movel_7d", "max_movel_7d",
    ],
    "dinâmica e estrutura intradiária": [
        "std_movel_7d", "diff_lag1_lag7", "pico_horario_lag1", "razao_madrugada_lag1",
    ],
    "calendário semanal": ["dia_semana", "eh_fim_de_semana", "eh_feriado"],
    "sazonalidade anual": ["mes_sin", "mes_cos"],
}

BASELINES = {
    "Baseline lag_1 (ontem)": "lag_1",
    "Baseline lag_7 (mesmo dia, semana anterior)": "lag_7",
    "Baseline média móvel 7d": "media_movel_7d",
}
NOME_BASELINE_FORTE = "Baseline média móvel 7d"
METODOS_SELECAO = ["Filter (correlação)", "Wrapper (RFE)", "Embedded (Lasso)"]
K_GRELHA = [1, 2, 3, 4, 6, 8, 10]
ALPHA_GRELHA = np.logspace(-3, 1, 25)


@dataclass
class DadosPrevisao:
    tabela: pd.DataFrame          # calendário contínuo: alvo + variáveis (com NaN)
    dados_modelo: pd.DataFrame    # só linhas completas
    features: list
    X: pd.DataFrame
    y: pd.Series
    energia_diaria: pd.Series     # kWh por dia (NaN se o dia não tem 24 h completas)
    pico_horario: pd.Series
    razao_madrugada: pd.Series


def construir_variaveis(matriz_todos_dias: pd.DataFrame, perfil_completo: pd.Series,
                        pais_feriados: str = "FR") -> DadosPrevisao:
    """Alvo = consumo total do dia d (kWh); variáveis só com informação até d - 1."""
    idx = pd.date_range(matriz_todos_dias.index.min(), matriz_todos_dias.index.max(), freq="D")
    matriz = matriz_todos_dias.reindex(idx)
    completo = perfil_completo.reindex(idx, fill_value=False)

    # Soma das 24 potências médias horárias (kW x 1 h = kWh); dias incompletos ficam NaN.
    energia = matriz.sum(axis=1).where(completo)
    pico = matriz.max(axis=1).where(completo)
    madrugada = matriz[range(0, 6)].sum(axis=1).where(completo)
    razao = madrugada / energia

    hist = energia.shift(1)   # na linha d só existem dados até às 23:59 de d - 1
    t = pd.DataFrame(index=idx)
    t.index.name = "data"
    t["consumo_kWh"] = energia

    t["lag_1"] = energia.shift(1)
    t["lag_2"] = energia.shift(2)
    t["lag_3"] = energia.shift(3)
    t["lag_7"] = energia.shift(7)

    t["media_movel_3d"] = hist.rolling(3, min_periods=3).mean()
    t["media_movel_7d"] = hist.rolling(7, min_periods=7).mean()
    t["media_movel_14d"] = hist.rolling(14, min_periods=14).mean()
    t["std_movel_7d"] = hist.rolling(7, min_periods=7).std(ddof=0)
    t["min_movel_7d"] = hist.rolling(7, min_periods=7).min()
    t["max_movel_7d"] = hist.rolling(7, min_periods=7).max()

    t["diff_lag1_lag7"] = t["lag_1"] - t["lag_7"]
    t["pico_horario_lag1"] = pico.shift(1)
    t["razao_madrugada_lag1"] = razao.shift(1)

    feriados = holidays.country_holidays(pais_feriados)
    t["dia_semana"] = idx.day_of_week
    t["eh_fim_de_semana"] = (idx.day_of_week >= 5).astype(int)
    t["eh_feriado"] = idx.map(lambda d: int(d in feriados))
    t["mes_sin"] = np.sin(2 * np.pi * idx.month / 12.0)
    t["mes_cos"] = np.cos(2 * np.pi * idx.month / 12.0)

    dados = t.dropna().copy()
    features = [c for c in dados.columns if c != "consumo_kWh"]
    assert sorted(sum(FAMILIAS.values(), [])) == sorted(features)
    assert len(features) >= 12
    return DadosPrevisao(t, dados, features, dados[features], dados["consumo_kWh"],
                         energia, pico, razao)


def correlacao_abs(X, y):
    """Filter: |r de Pearson| de cada variável com o alvo (só no treino)."""
    return np.nan_to_num(np.abs(r_regression(X, y)))


def _pipeline(seletor=None):
    passos = [("scaler", StandardScaler())]
    if seletor is not None:
        passos.append(("sel", seletor))
    passos.append(("reg", LinearRegression()))
    return Pipeline(passos)


def criar_modelos(features, k_grelha=K_GRELHA, alpha_grelha=ALPHA_GRELHA, n_splits_interno=3):
    """nome -> (modelo, colunas que recebe). k e alpha escolhidos por validação temporal interna."""
    interno = TimeSeriesSplit(n_splits=n_splits_interno)

    def tuning(pipeline, grelha):
        return GridSearchCV(pipeline, grelha, cv=interno, scoring="neg_mean_absolute_error",
                            refit=True, error_score=np.nan)

    sem_mes = [c for c in features if not c.startswith("mes_")]
    return {
        "Todas (18 vars)": (_pipeline(), features),
        "Todas sem mes_* (16 vars)": (_pipeline(), sem_mes),
        "Filter (correlação)": (
            tuning(_pipeline(SelectKBest(correlacao_abs, k=6)), {"sel__k": k_grelha}), features),
        "Wrapper (RFE)": (
            tuning(_pipeline(RFE(LinearRegression(), n_features_to_select=6)),
                   {"sel__n_features_to_select": k_grelha}), features),
        "Embedded (Lasso)": (
            tuning(_pipeline(SelectFromModel(Lasso(max_iter=200000, tol=1e-3), threshold=1e-6)),
                   {"sel__estimator__alpha": alpha_grelha}), features),
    }


@dataclass
class ResultadoValidacao:
    metricas_folds: pd.DataFrame      # fold, metodo, n_vars, mae, rmse, r2
    predicoes: pd.DataFrame           # data, fold, metodo, y_real, y_prev (fora da amostra)
    selecoes: dict                    # metodo -> matriz (folds x variáveis) de 0/1
    hiperparametros: pd.DataFrame
    folds: pd.DataFrame
    resumo: pd.DataFrame
    consumo_medio: float


def _metricas(y, p):
    return (mean_absolute_error(y, p), float(np.sqrt(mean_squared_error(y, p))), r2_score(y, p))


def validar_temporalmente(X: pd.DataFrame, y: pd.Series, n_splits: int = 5, modelos=None):
    """TimeSeriesSplit expansivo: treino sempre anterior ao teste.

    A padronização, a seleção e a regressão são ajustadas só com o treino de cada fold.
    """
    features = list(X.columns)
    if modelos is None:
        modelos = criar_modelos(features)
    tscv = TimeSeriesSplit(n_splits=n_splits)

    registos, predicoes, hiper, folds = [], [], [], []
    selecoes = {nome: np.zeros((n_splits, len(features)), dtype=int) for nome in modelos}

    with warnings.catch_warnings():
        # Valores de k/alpha que não deixam nenhuma variável são descartados pela validação
        # interna (error_score=nan): é esperado, não um erro.
        warnings.filterwarnings("ignore", category=FitFailedWarning)
        warnings.filterwarnings("ignore", message="No features were selected")
        warnings.filterwarnings("ignore", message="One or more of the test scores are non-finite")

        for fold, (i_tr, i_te) in enumerate(tscv.split(X), start=1):
            X_tr, y_tr, X_te, y_te = X.iloc[i_tr], y.iloc[i_tr], X.iloc[i_te], y.iloc[i_te]
            folds.append({"fold": fold, "dias_treino": len(i_tr), "teste_de": X_te.index[0].date(),
                          "teste_ate": X_te.index[-1].date(),
                          "consumo_medio_teste_kWh": y_te.mean()})

            def registar(nome, prev, n_vars):
                mae, rmse, r2 = _metricas(y_te, prev)
                registos.append({"fold": fold, "metodo": nome, "n_vars": n_vars,
                                 "mae": mae, "rmse": rmse, "r2": r2})
                predicoes.append(pd.DataFrame({"data": y_te.index, "fold": fold, "metodo": nome,
                                               "y_real": y_te.to_numpy(), "y_prev": np.asarray(prev)}))

            for nome, coluna in BASELINES.items():
                registar(nome, X_te[coluna].to_numpy(), 1)

            for nome, (base, colunas) in modelos.items():
                modelo = clone(base).fit(X_tr[colunas], y_tr)
                ajustado = modelo.best_estimator_ if isinstance(modelo, GridSearchCV) else modelo
                if isinstance(modelo, GridSearchCV):
                    hiper.append({"fold": fold, "metodo": nome,
                                  "valor_escolhido": list(modelo.best_params_.values())[0]})
                if "sel" in ajustado.named_steps:
                    mascara = ajustado.named_steps["sel"].get_support()
                else:
                    mascara = np.ones(len(colunas), dtype=bool)
                selecoes[nome][fold - 1] = np.isin(features, np.array(colunas)[mascara]).astype(int)
                registar(nome, modelo.predict(X_te[colunas]), int(mascara.sum()))

    metricas_folds = pd.DataFrame(registos)
    consumo_medio = float(y.mean())
    resumo = (metricas_folds.groupby("metodo", sort=False)
              .agg(n_vars_medio=("n_vars", "mean"), mae_medio=("mae", "mean"), mae_std=("mae", "std"),
                   rmse_medio=("rmse", "mean"), r2_medio=("r2", "mean")))
    resumo["erro_relativo_pct"] = 100 * resumo["mae_medio"] / consumo_medio
    return ResultadoValidacao(metricas_folds, pd.concat(predicoes, ignore_index=True), selecoes,
                              pd.DataFrame(hiper), pd.DataFrame(folds), resumo, consumo_medio)


def estabilidade_selecao(resultado: ResultadoValidacao, features) -> pd.DataFrame:
    """% de folds em que cada variável foi escolhida, por método de seleção."""
    est = pd.DataFrame({m: 100 * resultado.selecoes[m].mean(axis=0) for m in METODOS_SELECAO},
                       index=list(features))
    est["media_geral_pct"] = est.mean(axis=1)
    return est.sort_values("media_geral_pct", ascending=False)
