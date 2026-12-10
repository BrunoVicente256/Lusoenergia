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
    return np.where(indice.day_of_week < 5, "Segunda–sexta", "Sábado–domingo")


def rodape_figura(fig, texto: str, tamanho: int = 9) -> None:
    """Fonte/nota no canto inferior esquerdo (integridade gráfica)."""
    fig.text(0.01, 0.01, texto, fontsize=tamanho)


def ordem_desenho(n: int, seed: int = SEED) -> np.ndarray:
    """Permutação fixa para não desenhar sempre a mesma categoria por cima."""
    return np.random.default_rng(seed).permutation(n)


# ----------------------------------------------------------------------------------------
# Figura-síntese do projeto (Parte V)
# ----------------------------------------------------------------------------------------
def _pt(x: float, casas: int = 1) -> str:
    """Número com vírgula decimal."""
    return f"{x:.{casas}f}".replace(".", ",")


def figura_sintese(
    energia_diaria: pd.Series,
    predicoes: pd.DataFrame,
    blocos_adwin: pd.DataFrame,
    modelo: str = "Todas sem mes_* (16 vars)",
    episodio: tuple[str, str] = ("2008-08-06", "2008-08-30"),
    margem_dias: tuple[int, int] = (22, 17),
    limiar_erro: float = 1.5,
):
    """Figura única com a história do projeto: consumo diário, erro de previsão e ADWIN.

    Pensada para o episódio de baixa utilização de agosto de 2008 (Partes II a IV). Os textos
    dos títulos são calculados a partir dos dados recebidos, mas a mensagem assume que o maior
    erro da janela fica logo a seguir ao fim do episódio.

    energia_diaria : kWh por dia (NaN nos dias incompletos).
    predicoes      : colunas data, metodo, y_real, y_prev (fora da amostra).
    blocos_adwin   : colunas inicio_bloco, media_kW, mudanca (blocos de 15 min).
    margem_dias    : dias mostrados antes do início e depois do fim do episódio.
    limiar_erro    : barras a vermelho quando o erro excede este múltiplo do erro mediano.
    """
    import matplotlib.dates as mdates
    import matplotlib.pyplot as plt

    az, la, vm, cz, esc = "#0072B2", "#E69F00", "#D55E00", "#8C8C8C", "#222222"
    ep0, ep1 = pd.Timestamp(episodio[0]), pd.Timestamp(episodio[1])
    ini = ep0 - pd.Timedelta(days=margem_dias[0])
    fim = ep1 + pd.Timedelta(days=margem_dias[1])
    n_dias = (ep1 - ep0).days + 1

    energia = energia_diaria.dropna()
    p = predicoes[predicoes["metodo"] == modelo]
    err = (p["y_real"] - p["y_prev"]).abs().set_axis(p["data"]).sort_index()
    mediana_err = err.median()
    media_dia = energia.mean()
    ep = energia[ep0:ep1]

    dia_saida = err[ini:fim].idxmax()          # pior dia da janela
    det = blocos_adwin[blocos_adwin["mudanca"]
                       & (blocos_adwin["inicio_bloco"] >= ini) & (blocos_adwin["inicio_bloco"] < fim)]
    d_det = det["inicio_bloco"]
    d_entrada = d_det[(d_det < ep0) & (d_det >= ep0 - pd.Timedelta(days=3))]
    d_saida = d_det[(d_det >= ep1 + pd.Timedelta(days=1)) & (d_det < ep1 + pd.Timedelta(days=4))]
    d_dentro = d_det[(d_det >= ep0) & (d_det < ep1 + pd.Timedelta(days=1))]

    with plt.rc_context({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": "#555", "axes.titleweight": "bold"}):
        fig, ax = plt.subplots(3, 1, figsize=(10, 8.6), sharex=True, layout="constrained",
                               gridspec_kw={"height_ratios": [1.25, 1, 1]})
        for a in ax:
            a.axvspan(ep0, ep1 + pd.Timedelta(days=1), color=la, alpha=0.13, lw=0)
            a.set_xlim(ini, fim)

        # A) consumo diário
        a = ax[0]
        e = energia[ini:fim]
        a.plot(e.index, e.values, color=az, lw=1.6)
        a.set_ylim(0, None)
        a.set_ylabel("Consumo diário (kWh)")
        a.set_title(f"A  Em {n_dias} dias o consumo desce para um nível mínimo e volta de repente", loc="left")
        a.text(ep0 + (ep1 - ep0) / 2, ep.mean() + 9.5,
               f"{ep0.day} a {ep1.day} de agosto: {_pt(ep.min())} a {_pt(ep.max())} kWh por dia\n"
               f"(média de toda a janela do grupo: {_pt(media_dia)} kWh)",
               ha="center", va="bottom", fontsize=9.5, color=esc)
        d_volta = ep1 + pd.Timedelta(days=1)
        a.annotate(f"{d_volta:%d/%m}: volta a {_pt(energia[d_volta])} kWh",
                   xy=(d_volta, energia[d_volta]), xytext=(d_volta + pd.Timedelta(days=2), 10),
                   arrowprops=dict(arrowstyle="-", color=cz), fontsize=9.5, color=esc)

        # B) erro de previsão
        a = ax[1]
        eb = err[ini:fim]
        a.bar(eb.index, eb.values, width=0.85,
              color=[vm if v > limiar_erro * mediana_err else az for v in eb.values])
        a.axhline(mediana_err, color=cz, ls="--", lw=1)
        a.text(ep0 + pd.Timedelta(days=6), 7.2, f"erro mediano: {_pt(mediana_err)} kWh",
               fontsize=9, color="#555", va="bottom", ha="left")
        a.set_ylabel("Erro absoluto da\nprevisão (kWh)")
        a.set_title("B  A previsão do dia seguinte falha na entrada e, sobretudo, na saída do período baixo",
                    loc="left")
        a.annotate(f"{dia_saida:%d/%m}: {_pt(err[dia_saida])} kWh", xy=(dia_saida, err[dia_saida]),
                   xytext=(dia_saida + pd.Timedelta(days=4), err[dia_saida] - 1),
                   arrowprops=dict(arrowstyle="-", color=cz), fontsize=9.5, color=esc)
        a.set_ylim(0, None)

        # C) ADWIN
        a = ax[2]
        b = blocos_adwin[(blocos_adwin["inicio_bloco"] >= ini) & (blocos_adwin["inicio_bloco"] < fim)]
        a.plot(b["inicio_bloco"], b["media_kW"], color=cz, lw=0.5, alpha=0.8)
        a.vlines(det["inicio_bloco"], 0, 1, transform=a.get_xaxis_transform(), color=vm, lw=1.6)
        a.set_ylim(0, None)
        a.set_ylabel("Potência média\nem blocos de 15 min (kW)")
        intervalo = lambda s: (f"{s.min():%d/%m}" if s.dt.normalize().nunique() == 1
                               else f"{s.min():%d/%m} a {s.max():%d/%m}")
        a.set_title(f"C  O ADWIN dispara à entrada ({intervalo(d_entrada)}) e à saída "
                    f"({intervalo(d_saida)}); dentro do período, {'só uma vez' if len(d_dentro) == 1 else str(len(d_dentro)) + ' vezes'}",
                    loc="left")
        if len(d_dentro) == 1:
            a.text(d_dentro.iloc[0] + pd.Timedelta(days=1), a.get_ylim()[1] * 0.62,
                   f"{d_dentro.iloc[0]:%d/%m}: única deteção\nentre {ep0.day} e {ep1:%d/%m}",
                   ha="left", fontsize=9, color=esc)
        a.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MO, interval=1))
        a.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m"))
        a.set_xlabel(f"Data ({ep0:%Y})")

        fig.suptitle(f"Em agosto de {ep0:%Y} o consumo muda de regime durante {n_dias} dias; "
                     "a previsão falha mais na volta ao normal",
                     x=0.01, ha="left", fontsize=13, fontweight="bold")
        fig.text(0.01, -0.012,
                 f"Sombreado: {ep0.day} a {ep1.day} de agosto. Compatível com ausência prolongada, mas os dados "
                 f"não permitem confirmar a causa. Barras vermelhas: erro superior a {_pt(limiar_erro)} vezes o mediano. "
                 "Traços vermelhos em C: mudanças assinaladas pelo ADWIN.\n"
                 "Fonte: UCI Individual Household Electric Power Consumption, janela do grupo. "
                 "Modelo: todas as variáveis sem mês, validação temporal.",
                 fontsize=8, color="#555", ha="left", va="top")
    return fig
