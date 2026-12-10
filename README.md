# LusoEnergia â€” anÃ¡lise integral de consumo elÃ©trico

Projeto Final de **AnÃ¡lise de Dados** Â· Licenciatura em InteligÃªncia Artificial e CiÃªncia de Dados Â· Universidade da Beira Interior Â· 3.Âº ano, 1.Âº semestre

Pipeline completo sobre o dataset *Individual Household Electric Power Consumption* (UCI): qualidade e tipagem dos dados, compreensÃ£o dos padrÃµes de consumo, previsÃ£o do consumo do dia seguinte e monitorizaÃ§Ã£o do fluxo em tempo real. Inclui relatÃ³rio executivo, pergunta livre e dashboard interativo.

## Equipa

| Nome | N.Âº de aluno |
|------|--------------|
| Bruno Vicente | 55300 |
| Rafael Antunes | 55336 |
| Lucas Galveias | 55053 |

- **Janela de anÃ¡lise:** 01/09/2007 (incluÃ­do) a 01/03/2009 (excluÃ­do): 18 meses, 547 dias, 787 680 minutos.
- **Seed do grupo:** `110636`, soma dos nÃºmeros de aluno de Bruno Vicente e Rafael Antunes. O Lucas Galveias entrou no grupo depois de a anÃ¡lise estar iniciada; por acordo com a docente, a seed e a janela nÃ£o foram alteradas.

## EntregÃ¡veis

| O quÃª | Onde |
|---|---|
| Notebook principal (Partes I a V e pergunta livre) | [`projeto_lusoenergia.ipynb`](projeto_lusoenergia.ipynb) |
| RelatÃ³rio executivo (PDF, 3 pÃ¡ginas) | [`reports/relatorio_executivo.pdf`](reports/relatorio_executivo.pdf) |
| Figura-sÃ­ntese | [`reports/figures/figura_sintese.png`](reports/figures/figura_sintese.png) |
| Dashboard interativo (Streamlit) | [`app/dashboard.py`](app/dashboard.py) |
| DeclaraÃ§Ã£o de utilizaÃ§Ã£o de IA generativa | [`reports/declaracao_ia.md`](reports/declaracao_ia.md) |
| Registo de decisÃµes de anÃ¡lise | [`docs/decisoes.md`](docs/decisoes.md) |

## ConteÃºdo do projeto

| Parte | Tema |
|---|---|
| I â€” FundaÃ§Ã£o | Tipagem, auditoria de qualidade, tratamento de valores em falta, sumÃ¡rio e outliers. |
| II â€” CompreensÃ£o | VisualizaÃ§Ã£o e diagnÃ³stico, PCA e perfis diÃ¡rios, comparaÃ§Ã£o com t-SNE. |
| III â€” PrediÃ§Ã£o | VariÃ¡veis sem fuga temporal, seleÃ§Ã£o comparada (filter, wrapper, embedded) com validaÃ§Ã£o temporal. |
| IV â€” Fluxo | Replay do fluxo, estatÃ­sticas incrementais (Welford, janela deslizante, EWMA), drift com ADWIN e alarmes por z-score. |
| V â€” Comunicar | RelatÃ³rio executivo e figura-sÃ­ntese. |
| Pergunta livre | Existem diferenÃ§as persistentes no perfil de potÃªncia entre os semestres homÃ³logos de 2007/08 e 2008/09, apÃ³s controlar o calendÃ¡rio? |

## Estrutura do repositÃ³rio

```
.
â”œâ”€â”€ projeto_lusoenergia.ipynb   # notebook principal (anÃ¡lise e narrativa)
â”œâ”€â”€ README.md
â”œâ”€â”€ requirements.txt            # versÃµes fixas
â”œâ”€â”€ pyproject.toml              # torna `lusoenergia` importÃ¡vel (pip install -e .)
â”œâ”€â”€ app/                        # dashboard Streamlit
â”œâ”€â”€ src/lusoenergia/            # funÃ§Ãµes reutilizadas no notebook, no dashboard e nos testes
â”œâ”€â”€ tests/                      # testes automÃ¡ticos (pytest)
â”œâ”€â”€ data/
â”‚   â”œâ”€â”€ raw/                    # dados brutos, intocados e nÃ£o versionados (ver data/raw/README.md)
â”‚   â”œâ”€â”€ interim/                # intermÃ©dios regenerÃ¡veis
â”‚   â””â”€â”€ processed/              # tabelas finais regenerÃ¡veis
â”œâ”€â”€ docs/                       # enunciado e registo de decisÃµes
â””â”€â”€ reports/                    # relatÃ³rio executivo, figura-sÃ­ntese e declaraÃ§Ã£o de IA
```

## Como reproduzir (Windows / PowerShell)

Requer **Python 3.11 ou superior** e ligaÃ§Ã£o Ã  internet na primeira execuÃ§Ã£o. A partir da raiz do repositÃ³rio:

```powershell
python -m venv .venv ; .\.venv\Scripts\Activate.ps1 ; python -m pip install --upgrade pip ; pip install -r requirements.txt ; pip install -e .
```

1. **Dados.** SÃ£o descarregados automaticamente na primeira execuÃ§Ã£o (`lusoenergia.carga.descarregar_dados`, cerca de 133 MB) para `data/raw/`. NÃ£o sÃ£o versionados; a cÃ³pia usada Ã© identificada por SHA-256 em `data/raw/README.md`.
2. **Notebook.** Abrir `projeto_lusoenergia.ipynb` com o kernel do `.venv` e executar de cima para baixo (Restart & Run All). A execuÃ§Ã£o completa demora vÃ¡rios minutos.
3. **Testes.**

```powershell
python -m pytest
```

4. **Dashboard.** Com o `.venv` ativo:

```powershell
python -m streamlit run app/dashboard.py
```

Na primeira abertura o dashboard valida os modelos de previsÃ£o (cerca de um minuto) e guarda o resultado em `data/processed/validacao_previsao.pkl`; nas aberturas seguintes arranca de imediato. Tem quatro separadores: visÃ£o geral e qualidade, padrÃµes de consumo, previsÃ£o e monitorizaÃ§Ã£o.

Para verificar o Restart & Run All sem alterar o notebook, executar uma cÃ³pia:

```powershell
Copy-Item .\projeto_lusoenergia.ipynb .\teste.ipynb ; jupyter nbconvert --to notebook --execute --ExecutePreprocessor.timeout=1800 .\teste.ipynb --output teste_executado.ipynb
```

## Reprodutibilidade

- **Seed fixa:** `SEED` (`src/lusoenergia/config.py`) Ã© usada em todo o cÃ³digo aleatÃ³rio (t-SNE, ordem de desenho, amostragens e modelos).
- **Dados brutos intocados:** a limpeza produz novos objetos e identifica o que foi imputado (mÃ¡scara).
- **Sem fuga temporal:** as variÃ¡veis de previsÃ£o usam apenas informaÃ§Ã£o anterior ao dia previsto, e a validaÃ§Ã£o respeita a ordem temporal (`TimeSeriesSplit`).
- **CÃ³digo reutilizÃ¡vel e testado:** a lÃ³gica comum vive em `src/lusoenergia/` e Ã© usada no notebook, no dashboard e nos testes.
- **VersÃµes fixas:** `requirements.txt` regista as versÃµes usadas pelo grupo. Para o atualizar, com o ambiente ativo:

```powershell
pip freeze | Select-String -Pattern '^(numpy|pandas|scipy|statsmodels|matplotlib|seaborn|scikit-learn|plotly|nbformat|ipywidgets|streamlit|river|holidays|python-dateutil|umap-learn|ipykernel|nbconvert|nbclient|pytest|pyarrow)==' | ForEach-Object { $_.Line } | Set-Content -Path requirements.txt -Encoding ascii
```

## DeclaraÃ§Ã£o de utilizaÃ§Ã£o de IA generativa

O trabalho foi repartido pelos trÃªs elementos e foi usada IA generativa como apoio. Onde e para quÃª estÃ¡ descrito em [`reports/declaracao_ia.md`](reports/declaracao_ia.md).
