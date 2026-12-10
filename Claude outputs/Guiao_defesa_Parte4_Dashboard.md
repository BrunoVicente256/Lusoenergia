# Guião de defesa: Parte IV e dashboard

Os números abaixo vêm do notebook (células 120 a 148) e do código em `src/lusoenergia/fluxo.py` e `app/dashboard.py`.

## 1. A Parte IV numa frase

Simulámos a chegada das leituras ao minuto, uma de cada vez, e calculámos estatísticas e alarmes **só com o passado**, como faria um sistema em tempo real.

## 2. 4.1 Replay e estatísticas incrementais

- **O que fazemos:** percorremos os 787 680 minutos da janela por ordem. Em cada instante usamos só a leitura atual e o histórico já recebido.
- **Três estatísticas:**
  - **Welford** (global): guarda apenas `n`, a média e `M2` (soma dos quadrados dos desvios). Variância amostral = `M2/(n−1)`. Usa memória constante e é numericamente estável.
  - **Janela deslizante de 60 min:** média e variância dos últimos 60 minutos.
  - **EWMA:** `EWMA(t) = α·x(t) + (1−α)·EWMA(anterior)`, com `α = 2/61`. É uma escolha inicial de suavização, não um valor otimizado.
- **Valores em falta:** não viram zero. Não atualizam Welford nem a EWMA, e a janela continua a avançar no tempo. Foram 207 minutos em falta e 787 473 leituras válidas.
- **Porque não usámos a interpolação da Parte I:** ela usa valores posteriores à lacuna, que num sistema real ainda não existem.
- **Verificação:** comparámos com cálculos batch sobre a série completa. A diferença é da ordem de 10⁻¹⁴ (média e variância de Welford), 10⁻¹² (variância móvel), e a EWMA coincide em todos os instantes. Média global 1,140023 kW, variância 1,249372 kW².
- **O que isto prova e não prova:** valida a implementação. Não prova capacidade de deteção de anomalias.

## 3. 4.2 Drift e anomalias

### ADWIN direto
- **Como funciona:** mantém uma janela adaptativa e sinaliza quando as médias de dois segmentos dessa janela diferem. Recebe a média de cada bloco completo de 15 minutos.
- **Números:** 52 512 blocos, 52 476 completos (36 excluídos, sem imputação). `delta = 0,002`. Sinalizou 281 mudanças (0,535 por 100 blocos).
- **Leitura:** as deteções concentram-se às 05h e às 21h, por isso o detetor reage sobretudo ao ciclo diário e não a mudanças de comportamento. O mês com menos deteções é agosto de 2008, compatível com o período de baixa utilização estável, mas isso não prova que o ADWIN tenha apanhado bem o início e o fim do episódio.
- **Atenção:** 0,535 por 100 blocos **não** é taxa de falsos positivos, porque não há rótulos de mudanças reais.

### ADWIN sobre o desvio ao perfil habitual (recorrente vs estrutural)
- **Ideia:** retirar primeiro o que é habitual. Para cada bloco, desvio = média do bloco menos a média dos blocos anteriores com o mesmo dia da semana e hora (só depois de 2 ocorrências). O perfil é atualizado depois de cada bloco, sem olhar para o futuro.
- **Critério:** uma mudança recorrente desaparece do desvio. Uma estrutural mantém o desvio deslocado. Uma temporária desloca-o e depois volta.
- **Resultado:** 215 deteções e agosto passa a ser o mês com mais (21), contra 4 no direto. O desvio médio foi −0,45 kW nas 4 semanas antes, −0,93 kW durante o episódio (6 a 30 de agosto) e −0,16 kW nas 2 semanas depois. É **temporário**, não estrutural.
- **Limite que devem admitir:** com um só ciclo anual não separamos a descida sazonal de uma descida estrutural. Seriam precisos pelo menos dois anos.

### Alarmes com z-score
- **Definição:** `z(t) = (x(t) − média da janela) / desvio-padrão da janela`, com as W leituras **anteriores** (a atual não entra). Só se calcula com pelo menos 80% de leituras válidas. Só interessa o consumo alto (z positivo). Dispara se o z fica acima do limiar durante N minutos seguidos, e alarmes a menos de 15 minutos fundem-se num só.
- **Configuração proposta:** janela de 24 h, z > 5, 5 minutos seguidos. Dá 146 alarmes em 547 dias (0,27 por dia, cerca de um a cada 4 dias).
- **Porquê 24 h:** cobre um ciclo diário. Com janela de 60 min há muito mais alarmes (7,25 contra 0,82 por dia com z > 5 e 1 minuto).
- **Porquê 5 minutos:** retira picos instantâneos (0,82 para 0,27 por dia). Com 15 minutos ficam só 0,03 por dia e provavelmente perdem-se eventos curtos.
- **Avaliação qualitativa (5 alarmes):** os 3 de maior z-score e 2 sorteados. Os 5 são eventos reais e nenhum é falha de dados. 3 são invulgares/informativos (incluindo o de 31/08/2008, o fim do episódio) e 2 são rotina doméstica, ou seja, falsos alarmes operacionais.
- **Custos:** não temos custos reais. Assumimos que perder uma anomalia custa mais do que um falso alarme, por isso preferimos z > 5 a z > 6. O limiar deve ser recalibrado com o orçamento de alarmes da equipa, porque 0,27 por dia multiplica-se pelo número de casas.
- **Como se complementam:** o z-score apanha picos, o ADWIN sobre o desvio apanha mudanças de nível.

## 4. Perguntas prováveis na Parte IV

| Pergunta | Resposta curta |
|---|---|
| Porquê Welford e não `mean()` a cada passo? | Atualiza em memória constante, sem guardar a série, e é numericamente estável. Confirmámos contra o cálculo batch. |
| Como trataram os valores em falta? | Não são zero e não atualizam Welford nem EWMA. O tempo avança e as leituras velhas saem da janela. Blocos incompletos não vão ao ADWIN. |
| Como garantem que só usam o passado? | O z-score exclui a leitura atual. O bloco só é enviado ao ADWIN quando termina. O perfil esperado só usa blocos anteriores. |
| Como escolheram `delta` e `α`? | São escolhas exploratórias, não otimizadas. O `delta` não é a taxa de falsos alarmes nesta série. |
| Os 281 alarmes são falsos positivos? | Não sabemos. Não há rótulos, só a frequência de sinalização. |
| Como distinguem sazonal de estrutural? | Pelo desvio ao perfil habitual: recorrente desaparece, estrutural persiste. Com 18 meses não confirmamos a recorrência anual. |
| Porque só z positivo? | A potência é assimétrica e limitada a zero. As quedas ficam para o ADWIN. |
| Que recomendação dão? | Janela 24 h, z > 5, 5 min, com fusão em 15 min. z > 4 fica como aviso registado, sem notificar. |

## 5. O dashboard

**O que é:** uma aplicação Streamlit (`app/dashboard.py`, 460 linhas) com gráficos Plotly interativos. Corre com `python -m streamlit run app/dashboard.py`. Usa as **mesmas funções de `src/lusoenergia/`** do notebook, por isso os números coincidem.

**Estrutura:** barra lateral (janela, seed 110636, minutos analisados, decisões de método) e 4 separadores:

1. **Visão geral e qualidade:** dados da janela e lacunas identificadas.
2. **Padrões de consumo:** agregação temporal com seleção de variável e PCA dos perfis diários, que se pode colorir por tipo de dia, estação ou mês.
3. **Previsão:** escolha do modelo, erro absoluto médio por fold, mês ou dia da semana, resumo da validação e variáveis selecionadas.
4. **Monitorização:** replay (Welford, janela de 60 min, EWMA) com escolha do dia, alarmes por z-score com parâmetros ajustáveis e inspeção de um alarme, e ADWIN direto contra ADWIN no desvio, com deteções por mês e desvio diário.

**Como funciona por dentro:**
- `@st.cache_data` guarda os cálculos pesados (carregar dados, validar modelos, replay, ADWIN) para não os repetir a cada clique.
- A validação dos modelos demora cerca de um minuto na primeira vez. O resultado fica em `data/processed/validacao_previsao.pkl` e é recalculado se o código de `previsao.py` mudar.
- A paleta é a de Okabe-Ito, distinguível por daltónicos, e o episódio de agosto aparece sombreado.

**Perguntas prováveis:**
- *Para que serve o dashboard?* Para quem decide explorar os resultados sem ler código: ajustar parâmetros do alarme e ver o efeito.
- *Porque Streamlit e Plotly?* O enunciado pede um dashboard interativo (plotly ou streamlit). Plotly dá zoom e tooltips, e o Streamlit liga os widgets ao código em Python.
- *Está duplicado o código do notebook?* Não, partilham `src/`.
- *Porque demora na primeira abertura?* Valida os modelos com `TimeSeriesSplit`. Depois fica em cache e em disco.
- *Os resultados batem com o notebook?* Sim, porque usam as mesmas funções e a mesma seed.

## 6. Três frases para guardar

1. «A Parte IV valida que o processamento incremental dá o mesmo que o cálculo batch, e depois usa-o para detetar mudanças e picos só com o passado.»
2. «O ADWIN direto reage ao ciclo diário; depois de retirar o perfil habitual, o episódio de agosto destaca-se e comporta-se como uma mudança temporária.»
3. «Não temos rótulos, por isso falamos de frequência de alarmes e de avaliação qualitativa, não de falsos positivos nem de precisão.»
