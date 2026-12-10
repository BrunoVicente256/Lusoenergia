"""Dashboard LusoEnergia - executar com:  streamlit run app/dashboard.py"""

import pickle
import sys
from pathlib import Path

import holidays
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from lusoenergia.config import DIAS_PT, DIR_PROCESSED, SEED  # noqa: E402
from lusoenergia.estatistica import agregar_temporal  # noqa: E402
from lusoenergia.fluxo import (adwin_blocos, adwin_residuo, instantes_de_alarme,  # noqa: E402
                               medias_blocos, replay_fluxo, zscore_vetorizado)
from lusoenergia.perfis import matriz_perfis, pca_perfis, tabela_horaria  # noqa: E402
from lusoenergia.pipeline import preparar_dados  # noqa: E402
from lusoenergia.previsao import (METODOS_SELECAO, NOME_BASELINE_FORTE,  # noqa: E402
                                  construir_variaveis, estabilidade_selecao, validar_temporalmente)

st.set_page_config(page_title="LusoEnergia", page_icon="⚡", layout="wide")

# Paleta de Okabe-Ito (distinguível por daltónicos e legível em fundo escuro)
COR = {"azul": "#56B4E9", "laranja": "#E69F00", "verde": "#009E73", "vermelho": "#D55E00",
       "rosa": "#CC79A7", "amarelo": "#F0E442", "claro": "#EDEDED", "cinza": "#9AA0A6"}
EPISODIO = (pd.Timestamp("2008-08-06"), pd.Timestamp("2008-08-31"))  # fim exclusivo

VARIAVEIS = {
    "Global_active_power": "Potência ativa global (kW)",
    "Global_reactive_power": "Potência reativa global (kVAr)",
    "Voltage": "Tensão (V)",
    "Global_intensity": "Intensidade (A)",
    "Sub_metering_1": "Submedição 1 - cozinha (Wh)",
    "Sub_metering_2": "Submedição 2 - lavandaria (Wh)",
    "Sub_metering_3": "Submedição 3 - aquecimento de água e ar condicionado (Wh)",
}
ESTACOES = {12: "Inverno", 1: "Inverno", 2: "Inverno", 3: "Primavera", 4: "Primavera",
            5: "Primavera", 6: "Verão", 7: "Verão", 8: "Verão", 9: "Outono", 10: "Outono",
            11: "Outono"}
MESES = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]


def estilo(fig, altura=420, **kw):
    fig.update_layout(template="plotly_dark", height=altura, margin=dict(l=10, r=10, t=60, b=10),
                      legend_title_text="", **kw)
    return fig


def marcar_episodio(fig, ini, fim):
    """Sombreia o episódio de baixa utilização de agosto de 2008 se estiver no intervalo."""
    if EPISODIO[0] < fim and EPISODIO[1] > ini:
        fig.add_vrect(x0=EPISODIO[0], x1=EPISODIO[1], fillcolor=COR["laranja"], opacity=0.12,
                      line_width=0, annotation_text="baixa utilização (Parte II)",
                      annotation_position="top left")


# ------------------------------------------------------------------ dados (em cache)
@st.cache_data(show_spinner="A carregar e tratar os dados...")
def carregar():
    d = preparar_dados()
    horario = tabela_horaria(d.dados_analise, d.mascara_imputados)
    matriz, auditoria = matriz_perfis(horario)
    perfis = matriz.loc[auditoria["perfil_completo"]]
    pca = pca_perfis(perfis)
    dados_prev = construir_variaveis(matriz, auditoria["perfil_completo"])
    return d, horario, matriz, auditoria, pca, dados_prev


@st.cache_data(show_spinner="A validar os modelos (TimeSeriesSplit, só na primeira vez)...")
def validar(_dados_prev):
    """Guarda o resultado em disco; recalcula se o código de previsão mudar."""
    ficheiro = DIR_PROCESSED / "validacao_previsao.pkl"
    codigo = RAIZ / "src" / "lusoenergia" / "previsao.py"
    if ficheiro.exists() and ficheiro.stat().st_mtime > codigo.stat().st_mtime:
        try:
            with open(ficheiro, "rb") as f:
                return pickle.load(f)
        except Exception:
            pass
    res = validar_temporalmente(_dados_prev.X, _dados_prev.y)
    try:
        DIR_PROCESSED.mkdir(parents=True, exist_ok=True)
        with open(ficheiro, "wb") as f:
            pickle.dump(res, f)
    except OSError:
        pass
    return res


@st.cache_data(show_spinner="A executar o replay do fluxo (Welford, janela, EWMA)...")
def replay(_serie):
    return replay_fluxo(_serie, 60, 2 / 61)


@st.cache_data(show_spinner=False)
def z_por_janela(_serie, janela):
    return zscore_vetorizado(_serie, janela)


@st.cache_data(show_spinner="A executar o ADWIN...")
def adwin(_serie):
    blocos = adwin_blocos(medias_blocos(_serie))
    return blocos, adwin_residuo(blocos)


d, horario, matriz, auditoria, pca, dados_prev = carregar()
serie_raw = d.grelha["Global_active_power"]
n_dias_janela = (serie_raw.index[-1] - serie_raw.index[0]).days + 1

# ------------------------------------------------------------------ barra lateral
with st.sidebar:
    st.header("LusoEnergia")
    st.write("Consumo elétrico de uma habitação (UCI Individual Household Electric Power "
             "Consumption), amostrado ao minuto.")
    st.markdown(f"**Janela do grupo:** {d.inicio:%d/%m/%Y} a {d.fim:%d/%m/%Y}  \n"
                f"**Seed:** {SEED}  \n**Minutos analisados:** {len(serie_raw):,}".replace(",", " "))
    st.divider()
    st.markdown("**Decisões de método**")
    st.markdown("- Lacunas até 6 min interpoladas; as maiores ficam em falta.\n"
                "- Médias horárias só com horas completas.\n"
                "- Previsão: validação temporal, sem informação do futuro.\n"
                "- Monitorização: cada leitura só usa o passado.")
    st.divider()
    st.caption("Declaração de uso de IA: consultar o relatório do projeto.")

st.title("LusoEnergia - consumo elétrico doméstico")
st.caption("Análise exploratória, previsão do consumo diário e monitorização em fluxo.")

tab1, tab2, tab3, tab4 = st.tabs(
    ["Visão geral e qualidade", "Padrões de consumo", "Previsão", "Monitorização"])

# ================================================================== 1 Visão geral
with tab1:
    st.markdown("**Pergunta:** os dados são fiáveis o suficiente para as análises seguintes?")
    energia = dados_prev.energia_diaria.dropna()
    n_leituras = serie_raw.groupby(serie_raw.index.normalize()).count()
    dias_sem = int((n_leituras == 0).sum())
    pct_miss = 100 * serie_raw.isna().mean()
    em_falta = serie_raw.isna().groupby(serie_raw.index.normalize()).sum()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Consumo médio diário", f"{energia.mean():.1f} kWh",
              help=f"Média de {len(energia)} dias com as 24 horas completas.")
    c2.metric("Valores em falta", f"{pct_miss:.2f} %",
              help="Minutos sem leitura de potência ativa, antes de qualquer tratamento.")
    c3.metric("Dias sem leituras", f"{dias_sem}",
              help="Dias do calendário sem nenhuma leitura válida.")
    c4.metric("Dias com perfil completo", f"{int(auditoria['perfil_completo'].sum())} de "
                                         f"{len(auditoria)}",
              help="Dias com as 24 médias horárias; só estes entram no PCA e na previsão.")

    so_lacunas = em_falta[em_falta > 0]
    fig = px.bar(so_lacunas.rename("minutos").reset_index(), x="index", y="minutos",
                 labels={"index": "Data", "minutos": "Minutos em falta"},
                 color_discrete_sequence=[COR["vermelho"]],
                 title=f"Minutos em falta por dia (só os {len(so_lacunas)} dias com lacunas)")
    st.plotly_chart(estilo(fig, 320), width="stretch")
    st.caption("Os dias sem barra têm cobertura de 100 %. Os dias com lacunas não "
               "entram nas médias horárias incompletas nem nos perfis diários.")

    st.subheader("Lacunas identificadas")
    lac = d.lacunas.copy().rename(columns={"inicio": "Início", "ultimo_minuto": "Último minuto",
                                           "n_minutos": "Minutos"})
    lac["Tratamento"] = np.where(lac["Minutos"] <= 6, "Interpolada", "Mantida em falta")
    st.dataframe(lac.sort_values("Minutos", ascending=False), width="stretch", height=260,
                 hide_index=True)

# ================================================================== 2 Padrões
with tab2:
    st.markdown("**Pergunta:** como varia o consumo ao longo do tempo e que tipos de dia existem?")
    cc1, cc2, cc3 = st.columns(3)
    gran = cc1.radio("Granularidade", ["Horária", "Diária", "Mensal"], index=1, horizontal=True)
    var = cc2.selectbox("Variável", list(VARIAVEIS), format_func=VARIAVEIS.get)
    dmin, dmax = d.inicio.date(), d.fim.date() - pd.Timedelta(days=1)
    padrao = (dmin, dmax)
    if gran == "Horária":
        padrao = (dmin, min(dmax, (pd.Timestamp(dmin) + pd.Timedelta(days=13)).date()))
    intervalo = cc3.date_input("Intervalo de datas", padrao, min_value=dmin, max_value=dmax,
                               key=f"intervalo_{gran}")

    if len(intervalo) != 2:
        st.info("Escolha a data final do intervalo.")
    else:
        ini = pd.Timestamp(intervalo[0])
        fim = pd.Timestamp(intervalo[1]) + pd.Timedelta(days=1)
        serie = d.dados_analise[var].loc[ini:fim - pd.Timedelta(minutes=1)]
        agg = agregar_temporal(serie, gran)
        if gran != "Mensal":
            agg["media"] = agg["media"].where(agg["n_disponiveis"] == agg["n_esperados"])
        agg["cobertura_pct"] = 100 * agg["n_disponiveis"] / agg["n_esperados"]
        tabela = agg.rename_axis("Data").reset_index()
        fig = px.line(tabela, x="Data", y="media", hover_data={"cobertura_pct": ":.0f"},
                      labels={"media": VARIAVEIS[var], "cobertura_pct": "Cobertura (%)"},
                      color_discrete_sequence=[COR["azul"]],
                      title=f"{VARIAVEIS[var]} - média {gran.lower()}")
        marcar_episodio(fig, ini, fim)
        st.plotly_chart(estilo(fig, 400), width="stretch")
        if gran == "Horária" and (fim - ini).days > 60:
            st.warning("Intervalo longo em granularidade horária: o gráfico tem muitos pontos; "
                       "use o zoom ou reduza o intervalo.")
        st.caption("Períodos incompletos aparecem como lacuna (exceto a média mensal, que usa os "
                   "minutos disponíveis). O patamar baixo de agosto de 2008 corresponde a um "
                   "período de muito baixa utilização da habitação (identificado na Parte II).")

    st.subheader("Perfis diários: PCA das 24 médias horárias (3D)")
    sc = pca.scores[["PC1", "PC2", "PC3"]].copy()
    feriados = holidays.country_holidays("FR")
    sc["Data"] = sc.index
    sc["Tipo de dia"] = ["Feriado" if x in feriados else ("Fim de semana" if x.day_of_week >= 5
                                                          else "Dia útil") for x in sc.index]
    sc["Dia da semana"] = [DIAS_PT[x.day_of_week] for x in sc.index]
    sc["Estação"] = [ESTACOES[x.month] for x in sc.index]
    sc["Mês"] = [MESES[x.month - 1] for x in sc.index]
    cores_por = st.radio("Colorir por", ["Tipo de dia", "Estação", "Mês"], horizontal=True)
    v = pca.variancia
    mapa = {"Tipo de dia": {"Dia útil": COR["azul"], "Fim de semana": COR["laranja"],
                            "Feriado": COR["rosa"]},
            "Estação": {"Inverno": COR["azul"], "Primavera": COR["verde"], "Verão": COR["laranja"],
                        "Outono": COR["vermelho"]}}
    fig = px.scatter_3d(
        sc,
        x="PC1",
        y="PC2",
        z="PC3",
        color=cores_por,
        color_discrete_map=mapa.get(cores_por),
        category_orders={"Mês": MESES},
        hover_data={"Data": "|%d/%m/%Y", "Dia da semana": True, "Tipo de dia": True,
                    "PC1": ":.2f", "PC2": ":.2f", "PC3": ":.2f"},
        labels={
            "PC1": f"PC1 ({v.loc[0, 'variancia_explicada_pct']:.1f}%)",
            "PC2": f"PC2 ({v.loc[1, 'variancia_explicada_pct']:.1f}%)",
            "PC3": f"PC3 ({v.loc[2, 'variancia_explicada_pct']:.1f}%)",
        },
        title=f"{len(sc)} dias completos · PC1, PC2 e PC3 explicam "
              f"{v.loc[2, 'variancia_acumulada_pct']:.1f}% da variância",
    )
    fig.update_traces(marker=dict(size=4.5, opacity=0.85))
    fig.update_layout(
        scene=dict(
            xaxis_title=f"PC1 ({v.loc[0, 'variancia_explicada_pct']:.1f}%)",
            yaxis_title=f"PC2 ({v.loc[1, 'variancia_explicada_pct']:.1f}%)",
            zaxis_title=f"PC3 ({v.loc[2, 'variancia_explicada_pct']:.1f}%)",
        )
    )
    st.plotly_chart(estilo(fig, 600), width="stretch")

    st.markdown("**O que significam PC1, PC2 e PC3?** Peso de cada hora do dia em cada componente:")
    ld = pca.loadings[["PC1", "PC2", "PC3"]].reset_index().rename(columns={"index": "Hora", "hora": "Hora"})
    ld = ld.melt(id_vars=ld.columns[0], var_name="Componente", value_name="Peso")
    ld.columns = ["Hora", "Componente", "Peso"]
    fig = px.line(ld, x="Hora", y="Peso", color="Componente", markers=True,
                  color_discrete_sequence=[COR["azul"], COR["laranja"], COR["verde"]])
    fig.update_xaxes(dtick=2, title="Hora do dia")
    st.plotly_chart(estilo(fig, 320), width="stretch")
    st.caption("Um peso positivo grande numa hora significa que os dias com PC alto consomem "
               "mais nessa hora que a média; um peso negativo, menos.")

# ================================================================== 3 Previsão
with tab3:
    st.markdown("**Pergunta:** conseguimos prever o consumo total (kWh) do dia seguinte melhor do "
                "que uma regra simples?")
    st.markdown("Variáveis só com informação até ao dia anterior. Validação temporal expansiva "
                "(5 folds, treino sempre anterior ao teste); a padronização, a seleção de "
                "variáveis e os hiperparâmetros usam só o treino de cada fold.")
    res = validar(dados_prev)
    resumo = res.resumo
    modelos_ml = [m for m in resumo.index if not m.startswith("Baseline")]
    melhor = resumo.loc[modelos_ml, "mae_medio"].idxmin()
    mae_m, mae_b = resumo.loc[melhor, "mae_medio"], resumo.loc[NOME_BASELINE_FORTE, "mae_medio"]
    std_b = resumo.loc[NOME_BASELINE_FORTE, "mae_std"]

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Melhor modelo (MAE médio)", melhor)
    k2.metric("MAE do melhor modelo", f"{mae_m:.2f} kWh",
              delta=f"{mae_m - mae_b:+.2f} vs baseline", delta_color="inverse")
    k3.metric("MAE baseline (média móvel 7d)", f"{mae_b:.2f} kWh")
    k4.metric("Erro relativo do melhor", f"{resumo.loc[melhor, 'erro_relativo_pct']:.1f} %",
              help="MAE médio a dividir pelo consumo médio diário.")
    if abs(mae_m - mae_b) < std_b:
        st.warning(f"Nenhum modelo supera claramente o baseline: a diferença ({mae_m - mae_b:+.2f} "
                   f"kWh) é inferior à variação do baseline entre folds (desvio-padrão "
                   f"{std_b:.2f} kWh). Conclusão prudente: com estes dados, a média dos "
                   "últimos 7 dias é difícil de bater.")
    elif mae_m < mae_b:
        st.success("O melhor modelo supera o baseline por mais do que a variação entre folds.")
    else:
        st.warning("O baseline é melhor do que todos os modelos testados.")

    modelo = st.selectbox("Modelo a mostrar", [melhor] + [m for m in modelos_ml if m != melhor])
    p = res.predicoes
    todos_dias = pd.date_range(p["data"].min(), p["data"].max(), freq="D")

    def serie_modelo(nome, col):
        s = p[p.metodo == nome].set_index("data")[col]
        return s.reindex(todos_dias)   # dias sem dados ficam como buraco, não como linha reta

    fig = go.Figure()
    fig.add_scatter(x=todos_dias, y=serie_modelo(modelo, "y_real"), name="Real",
                    line=dict(color=COR["claro"], width=1.4), connectgaps=False)
    fig.add_scatter(x=todos_dias, y=serie_modelo(modelo, "y_prev"), name=modelo,
                    line=dict(color=COR["laranja"], width=1.6), connectgaps=False)
    fig.add_scatter(x=todos_dias, y=serie_modelo(NOME_BASELINE_FORTE, "y_prev"),
                    name=NOME_BASELINE_FORTE, line=dict(color=COR["azul"], dash="dot", width=1.4),
                    connectgaps=False)
    marcar_episodio(fig, todos_dias[0], todos_dias[-1])
    fig.update_layout(title="Consumo do dia seguinte: previsto vs real (dias de teste)",
                      yaxis_title="kWh por dia", xaxis_title="Data")
    st.plotly_chart(estilo(fig, 420), width="stretch")
    f1 = res.folds.iloc[0]
    st.caption(f"O gráfico começa em {f1['teste_de']:%d/%m/%Y}: os primeiros dias são usados só para "
               "treinar o primeiro fold, por isso não têm previsão fora da amostra.")

    periodo = st.radio("Erro absoluto médio por", ["Fold", "Mês", "Dia da semana"], horizontal=True)
    real = p[p.metodo == modelo]
    base = p[p.metodo == NOME_BASELINE_FORTE]
    e = pd.concat([real.assign(Modelo=modelo), base.assign(Modelo=NOME_BASELINE_FORTE)])
    e["erro_abs"] = (e["y_real"] - e["y_prev"]).abs()
    if periodo == "Fold":
        e["Período"] = "Fold " + e["fold"].astype(str)
    elif periodo == "Mês":
        e["Período"] = e["data"].dt.strftime("%Y-%m")
    else:
        e["Período"] = e["data"].dt.day_of_week.map(lambda i: DIAS_PT[i])
    t = e.groupby(["Período", "Modelo"])["erro_abs"].mean().reset_index()
    ordem = DIAS_PT if periodo == "Dia da semana" else sorted(t["Período"].unique())
    fig = px.bar(t, x="Período", y="erro_abs", color="Modelo", barmode="group",
                 category_orders={"Período": ordem}, labels={"erro_abs": "MAE (kWh)"},
                 color_discrete_sequence=[COR["laranja"], COR["azul"]])
    st.plotly_chart(estilo(fig, 340), width="stretch")

    st.subheader("Resumo da validação")
    tab_res = resumo.rename(columns={
        "n_vars_medio": "Variáveis (média)", "mae_medio": "MAE (kWh)", "mae_std": "Desvio MAE (kWh)",
        "rmse_medio": "RMSE (kWh)", "r2_medio": "R²", "erro_relativo_pct": "Erro relativo (%)"})
    tab_res.index.name = "Método"
    st.dataframe(tab_res.round(2), width="stretch")
    st.caption("R² negativo significa pior do que prever sempre a média do treino.")

    st.subheader("Variáveis selecionadas")
    est = estabilidade_selecao(res, dados_prev.features)
    est = est.rename(columns={"media_geral_pct": "Média dos métodos"})
    est.index.name = "Variável"
    st.dataframe(est.style.format("{:.0f}%"), width="stretch", height=420)
    st.caption("Percentagem dos 5 folds em que cada variável foi escolhida. Variáveis escolhidas "
               "em poucos folds são instáveis e não devem ser interpretadas como importantes.")

# ================================================================== 4 Monitorização
with tab4:
    st.markdown("**Pergunta:** que acontece quando as leituras chegam em fluxo, uma de cada vez, "
                "e como detetar comportamentos anómalos só com o passado?")
    rp = replay(serie_raw)
    c1, c2, c3 = st.columns(3)
    c1.metric("Leituras válidas", f"{int(rp['n_acumulado'].iloc[-1]):,}".replace(",", " "))
    c2.metric("Média global (Welford)", f"{rp['media_welford_kW'].iloc[-1]:.6f} kW")
    c3.metric("Variância global (Welford)", f"{rp['variancia_welford_kW2'].iloc[-1]:.4f} kW²")

    r = rp.resample("h").last()
    fig = go.Figure()
    fig.add_scatter(x=r.index, y=r["media_welford_kW"], name="Média global (Welford)",
                    line=dict(color=COR["claro"], width=2))
    fig.update_layout(title="Média global ao longo do fluxo (amostrada à hora)",
                      yaxis_title="kW", yaxis_rangemode="tozero")
    marcar_episodio(fig, r.index[0], r.index[-1])
    st.plotly_chart(estilo(fig, 300), width="stretch")

    st.markdown("**Detalhe minuto a minuto:** leitura, média da janela de 60 min e EWMA.")
    dia = st.date_input("Dia", d.inicio.date() + pd.Timedelta(days=30), min_value=d.inicio.date(),
                        max_value=d.fim.date() - pd.Timedelta(days=1), key="dia_replay")
    dd = rp.loc[str(dia)]
    fig = go.Figure()
    fig.add_scatter(x=dd.index, y=dd["leitura_kW"], name="Leitura",
                    line=dict(color=COR["cinza"], width=1), opacity=0.7)
    fig.add_scatter(x=dd.index, y=dd["media_janela_kW"], name="Média janela 60 min",
                    line=dict(color=COR["azul"], width=1.8))
    fig.add_scatter(x=dd.index, y=dd["ewma_kW"], name="EWMA (α=2/61)",
                    line=dict(color=COR["laranja"], width=1.8))
    fig.update_layout(yaxis_title="kW")
    st.plotly_chart(estilo(fig, 340), width="stretch")

    st.subheader("Alarmes por z-score")
    st.markdown("Cada leitura é comparada com as leituras dos W minutos anteriores (a atual não "
                "entra). Há alarme quando o z-score fica acima do limiar durante N minutos "
                "seguidos; alarmes a menos de 15 min uns dos outros contam como um só.")
    s1, s2, s3 = st.columns(3)
    janela_z = s1.slider("Janela W (min)", 60, 2880, 1440, step=60)
    limiar = s2.slider("Limiar do z-score", 2.0, 8.0, 5.0, step=0.5)
    pers = s3.slider("Persistência N (min)", 1, 15, 5)

    z = z_por_janela(serie_raw, janela_z)
    alarmes = instantes_de_alarme(z, limiar, pers)
    a1, a2, a3 = st.columns(3)
    a1.metric("Alarmes", len(alarmes))
    a2.metric("Alarmes por dia", f"{len(alarmes) / n_dias_janela:.2f}")
    a3.metric("Dias com pelo menos um alarme", int(pd.Series(alarmes.normalize()).nunique()))

    with st.expander("Como o número de alarmes depende da janela e do limiar (com N escolhido)"):
        janelas = [60, 360, 720, 1440, 2880]
        limiares = [3.0, 4.0, 5.0, 6.0, 7.0]
        grelha = pd.DataFrame(
            {f"z > {lim:g}": [len(instantes_de_alarme(z_por_janela(serie_raw, w), lim, pers))
                              for w in janelas] for lim in limiares},
            index=[f"W = {w} min" for w in janelas])
        st.dataframe(grelha, width="stretch")
        st.caption("Limiares baixos ou janelas curtas geram muitos alarmes; é um compromisso "
                   "entre deteção e alarmes falsos.")

    if len(alarmes):
        por_mes = pd.Series(1, index=alarmes).resample("MS").sum()
        fig = px.bar(por_mes.rename("alarmes").reset_index(), x="index", y="alarmes",
                     labels={"index": "Mês", "alarmes": "Alarmes"},
                     color_discrete_sequence=[COR["azul"]], title="Alarmes por mês")
        fig.update_xaxes(dtick="M1", tickformat="%b %Y")
        st.plotly_chart(estilo(fig, 320), width="stretch")

        escolhido = st.selectbox("Inspecionar um alarme", alarmes,
                                 format_func=lambda t: f"{t:%d/%m/%Y %H:%M} ({DIAS_PT[t.day_of_week]})")
        a, b = escolhido - pd.Timedelta(hours=3), escolhido + pd.Timedelta(hours=3)
        fig = go.Figure()
        fig.add_scatter(x=serie_raw.loc[a:b].index, y=serie_raw.loc[a:b], name="Potência (kW)",
                        line=dict(color=COR["azul"]))
        fig.add_scatter(x=z.loc[a:b].index, y=z.loc[a:b], name="z-score", yaxis="y2",
                        line=dict(color=COR["laranja"], width=1.2))
        fig.add_hline(y=limiar, line_dash="dot", line_color=COR["vermelho"], yref="y2")
        fig.add_vline(x=escolhido, line_dash="dash", line_color=COR["vermelho"])
        fig.update_layout(yaxis=dict(title="kW"),
                          yaxis2=dict(overlaying="y", side="right", title="z-score"),
                          title="±3 h em torno do alarme (linha tracejada = instante do alarme)")
        st.plotly_chart(estilo(fig, 360), width="stretch")
        z_alarme = z.loc[escolhido]
        st.caption(f"No instante do alarme: potência {serie_raw.loc[escolhido]:.2f} kW, "
                   f"z-score {z_alarme:.1f}.")
    else:
        st.info("Sem alarmes com estes parâmetros.")

    st.subheader("Mudanças de regime com ADWIN")
    st.markdown("O ADWIN recebe a média de cada bloco completo de 15 min e sinaliza quando a "
                "média recente difere da anterior. Em baixo, também sobre o desvio face ao "
                "perfil habitual (mesmo dia da semana e hora), que retira a rotina diária.")
    blocos, residuo = adwin(serie_raw)
    det_dir = blocos[blocos["mudanca"]]
    det_res = residuo[residuo["mudanca"]]
    m1, m2, m3 = st.columns(3)
    m1.metric("Mudanças (ADWIN direto)", len(det_dir))
    m2.metric("Mudanças (ADWIN no desvio)", len(det_res))
    m3.metric("Blocos de 15 min completos", f"{int(blocos['bloco_completo'].sum()):,}".replace(",", " "))

    mes = pd.DataFrame({
        "ADWIN direto": det_dir["inicio_bloco"].dt.to_period("M").value_counts(),
        "ADWIN no desvio": det_res["inicio_bloco"].dt.to_period("M").value_counts(),
    }).fillna(0).astype(int).sort_index()
    mes.index = mes.index.to_timestamp()
    fig = px.bar(mes.reset_index().melt(id_vars="inicio_bloco", var_name="Método", value_name="n"),
                 x="inicio_bloco", y="n", color="Método", barmode="group",
                 labels={"inicio_bloco": "Mês", "n": "Deteções"},
                 color_discrete_sequence=[COR["cinza"], COR["azul"]],
                 title="Deteções por mês")
    fig.update_xaxes(dtick="M1", tickformat="%b %Y")
    st.plotly_chart(estilo(fig, 340), width="stretch")

    diario = residuo["residuo_kW"].resample("D").mean()
    fig = go.Figure()
    fig.add_scatter(x=diario.index, y=diario, name="Desvio médio diário",
                    line=dict(color=COR["azul"], width=1.3))
    fig.add_hline(y=0, line_color=COR["cinza"], line_width=1)
    marcar_episodio(fig, diario.index[0], diario.index[-1])
    fig.update_layout(title="Desvio médio diário face ao perfil esperado", yaxis_title="kW")
    st.plotly_chart(estilo(fig, 320), width="stretch")
    st.caption("O desvio negativo em agosto de 2008 mostra que a casa consumiu muito menos do que "
               "o perfil habitual para esses dias da semana e horas. A frequência de deteções não "
               "equivale a falsos positivos: o ADWIN deteta mudanças de média, não anomalias.")
