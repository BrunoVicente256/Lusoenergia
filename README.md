# LusoEnergia — análise integral de consumo elétrico

Projeto Final de **Análise de Dados** · Licenciatura em Inteligência Artificial e Ciência de Dados · Universidade da Beira Interior · 3.º ano, 1.º semestre

Pipeline completo sobre o dataset *Individual Household Electric Power Consumption* (UCI): qualidade e tipagem dos dados, compreensão dos padrões de consumo, previsão do consumo do dia seguinte e monitorização do fluxo em tempo real. Inclui relatório executivo, pergunta livre e dashboard interativo.

## Equipa

| Nome | N.º de aluno |
|------|--------------|
| Bruno Vicente | 55300 |
| Rafael Antunes | 55336 |
| Lucas Galveias | 55053 |

- **Janela de análise:** 01/09/2007 (incluído) a 01/03/2009 (excluído): 18 meses, 547 dias, 787 680 minutos.
- **Seed do grupo:** `110636`, soma dos números de aluno de Bruno Vicente e Rafael Antunes. O Lucas Galveias entrou no grupo depois de a análise estar iniciada; por acordo com a docente, a seed e a janela não foram alteradas.

## Entregáveis

| O quê | Onde |
|---|---|
| Notebook principal (Partes I a V e pergunta livre) | [`projeto_lusoenergia.ipynb`](projeto_lusoenergia.ipynb) |
| Relatório executivo (PDF, 3 páginas) | [`reports/relatorio_executivo.pdf`](reports/relatorio_executivo.pdf) |
| Figura-síntese | [`reports/figures/figura_sintese.png`](reports/figures/figura_sintese.png) |
| Dashboard interativo (Streamlit) | [`app/dashboard.py`](app/dashboard.py) |
| Declaração de utilização de IA generativa | [`reports/declaracao_ia.md`](reports/declaracao_ia.md) |
| Registo de decisões de análise | [`docs/decisoes.md`](docs/decisoes.md) |

## Conteúdo do projeto

| Parte | Tema |
|---|---|
| I — Fundação | Tipagem, auditoria de qualidade, tratamento de valores em falta, sumário e outliers. |
| II — Compreensão | Visualização e diagnóstico, PCA e perfis diários, comparação com t-SNE. |
| III — Predição | Variáveis sem fuga temporal, seleção comparada (filter, wrapper, embedded) com validação temporal. |
| IV — Fluxo | Replay do fluxo, estatísticas incrementais (Welford, janela deslizante, EWMA), drift com ADWIN e alarmes por z-score. |
| V — Comunicar | Relatório executivo e figura-síntese. |
| Pergunta livre | Existem diferenças persistentes no perfil de potência entre os semestres homólogos de 2007/08 e 2008/09, após controlar o calendário? |

## Estrutura do repositório

```
.
├── projeto_lusoenergia.ipynb   # notebook principal (análise e narrativa)
├── README.md
├── requirements.txt            # versões fixas
├── requirements.in             # dependências diretas, sem versões
├── pyproject.toml              # torna `lusoenergia` importável (pip install -e .)
├── app/                        # dashboard Streamlit
├── src/lusoenergia/            # funções reutilizadas no notebook, no dashboard e nos testes
├── tests/                      # testes automáticos (pytest)
├── data/
│   ├── raw/                    # dados brutos, intocados e não versionados (ver data/raw/README.md)
│   ├── interim/                # intermédios regeneráveis
│   └── processed/              # tabelas finais regeneráveis
├── docs/                       # enunciado e registo de decisões
└── reports/                    # relatório executivo, figura-síntese e declaração de IA
```

## Como reproduzir (Windows / PowerShell)

Requer **Python 3.11 ou superior** e ligação à internet na primeira execução. A partir da raiz do repositório:

```powershell
python -m venv .venv ; .\.venv\Scripts\Activate.ps1 ; python -m pip install --upgrade pip ; pip install -r requirements.txt ; pip install -e .
```

1. **Dados.** São descarregados automaticamente na primeira execução (`lusoenergia.carga.descarregar_dados`, cerca de 133 MB) para `data/raw/`. Não são versionados; a cópia usada é identificada por SHA-256 em `data/raw/README.md`.
2. **Notebook.** Abrir `projeto_lusoenergia.ipynb` com o kernel do `.venv` e executar de cima para baixo (Restart & Run All). A execução completa demora vários minutos.
3. **Testes.**

```powershell
python -m pytest
```

4. **Dashboard.** Com o `.venv` ativo:

```powershell
python -m streamlit run app/dashboard.py
```

Na primeira abertura o dashboard valida os modelos de previsão (cerca de um minuto) e guarda o resultado em `data/processed/validacao_previsao.pkl`; nas aberturas seguintes arranca de imediato. Tem quatro separadores: visão geral e qualidade, padrões de consumo, previsão e monitorização.

Para verificar o Restart & Run All sem alterar o notebook, executar uma cópia:

```powershell
Copy-Item .\projeto_lusoenergia.ipynb .\teste.ipynb ; jupyter nbconvert --to notebook --execute --ExecutePreprocessor.timeout=1800 .\teste.ipynb --output teste_executado.ipynb
```

## Reprodutibilidade

- **Seed fixa:** `SEED` (`src/lusoenergia/config.py`) é usada em todo o código aleatório (t-SNE, ordem de desenho, amostragens e modelos).
- **Dados brutos intocados:** a limpeza produz novos objetos e identifica o que foi imputado (máscara).
- **Sem fuga temporal:** as variáveis de previsão usam apenas informação anterior ao dia previsto, e a validação respeita a ordem temporal (`TimeSeriesSplit`).
- **Código reutilizável e testado:** a lógica comum vive em `src/lusoenergia/` e é usada no notebook, no dashboard e nos testes.
- **Versões fixas:** `requirements.txt` regista as versões usadas pelo grupo. Para o atualizar, com o ambiente ativo:

```powershell
pip freeze | Select-String -Pattern '^(numpy|pandas|scipy|statsmodels|matplotlib|seaborn|scikit-learn|plotly|nbformat|ipywidgets|streamlit|river|holidays|python-dateutil|umap-learn|ipykernel|nbconvert|nbclient|pytest|pyarrow)==' | ForEach-Object { $_.Line } | Set-Content -Path requirements.txt -Encoding ascii
```

## Declaração de utilização de IA generativa

O trabalho foi repartido pelos três elementos e foi usada IA generativa como apoio. Onde e para quê está descrito em [`reports/declaracao_ia.md`](reports/declaracao_ia.md).
