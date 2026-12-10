# LusoEnergia — análise integral de consumo elétrico

Projeto Final de **Análise de Dados** · Licenciatura em Inteligência Artificial e Ciência de Dados · UBI · 3.º ano, 1.º semestre

## Grupo

| Nome | N.º de aluno |
|------|--------------|
| Bruno Vicente | 55300 |
| Rafael Antunes | 55336 |
| Lucas Galveias    | 55053 |

**Seed do grupo:** `110636` — soma dos números de aluno de Bruno Vicente (55300) e Rafael Antunes (55336). O Lucas Galveias (55053) entrou no grupo na semana seguinte, quando a análise já estava iniciada; por acordo com o docente, a seed e a janela **não foram alteradas**. *(Guardar a prova desse acordo, por exemplo o email, para a defesa.)*
**Janela de análise:** 01/09/2007 (incluído) a 01/03/2009 (excluído) — 18 meses, 547 dias, 787 680 minutos.

## Resumo

Pipeline completo sobre o dataset *Individual Household Electric Power Consumption* (UCI): tipagem e qualidade dos dados, compreensão dos padrões de consumo (visualização e PCA/t-SNE), previsão do consumo do dia seguinte com seleção de variáveis sem fuga temporal, e monitorização do fluxo em tempo real (Welford, EWMA, ADWIN). Inclui relatório executivo, pergunta livre e dashboard interativo.

> **Estado atual:** Partes I–IV concluídas no notebook · dashboard criado (`app/dashboard.py`) · relatório executivo, figura-síntese e pergunta livre feitos.
> *(Atualizar a cada checkpoint.)*

## Estrutura

```
.
├── projeto_lusoenergia.ipynb   # notebook principal (toda a análise e narrativa)
├── README.md
├── requirements.txt            # versões fixas (ver "Fixar versões")
├── requirements.in             # dependências diretas, sem versões
├── pyproject.toml              # torna `lusoenergia` importável no notebook
├── .gitignore
├── data/
│   ├── raw/                    # bruto INTOCADO, não versionado (ver data/raw/README.md)
│   ├── interim/                # intermédios regeneráveis
│   └── processed/              # tabelas finais regeneráveis
├── src/lusoenergia/            # funções reutilizadas ≥ 3 vezes (notebook e dashboard)
├── tests/                      # testes das funções de src/
├── docs/                       # enunciado e registo de decisões (decisoes.md)
├── reports/                    # relatório executivo, figura-síntese, figuras
├── prompts/                    # prompts de IA generativa usados
└── app/                        # dashboard Streamlit (app/dashboard.py)
```

## Como reproduzir (Windows / PowerShell)

Requer **Python ≥ 3.11**. A partir da raiz do repositório:

```powershell
python -m venv .venv ; .\.venv\Scripts\Activate.ps1 ; python -m pip install --upgrade pip ; pip install -r requirements.txt ; pip install -e .
```

Os dados brutos são descarregados automaticamente na primeira execução (`lusoenergia.carga.descarregar_dados`) para `data/raw/`. Não são versionados; a cópia usada é identificada por SHA-256 (ver `data/raw/README.md`).

Abrir `projeto_lusoenergia.ipynb` com o kernel do `.venv` e executar de cima para baixo.

Testes das funções de `src/`:

```powershell
python -m pytest
```

Verificar "Restart & Run All" sem alterar o notebook (executa uma cópia):

```powershell
Copy-Item .\projeto_lusoenergia.ipynb .\teste.ipynb ; jupyter nbconvert --to notebook --execute --ExecutePreprocessor.timeout=1800 .\teste.ipynb --output teste_executado.ipynb
```

Dashboard (4 separadores: visão geral e qualidade, padrões de consumo, previsão, monitorização). Com o `.venv` ativo:

```powershell
python -m streamlit run app/dashboard.py
```

Na primeira abertura valida os modelos de previsão (cerca de um minuto) e guarda o resultado em `data/processed/validacao_previsao.pkl`; nas seguintes abre logo.

### Fixar versões

O `requirements.txt` deve refletir o ambiente que realmente correu o projeto. Com o ambiente ativo:

```powershell
pip freeze | Select-String -Pattern '^(numpy|pandas|scipy|statsmodels|matplotlib|seaborn|scikit-learn|plotly|nbformat|ipywidgets|streamlit|river|holidays|python-dateutil|umap-learn|ipykernel|nbconvert|nbclient|pytest|pyarrow)==' | ForEach-Object { $_.Line } | Set-Content -Path requirements.txt -Encoding ascii
```

## Reprodutibilidade

- **Seed única** em `src/lusoenergia/config.py` (`SEED`); todo o código aleatório (t-SNE, UMAP, ordem de desenho, modelos) usa-a. Nunca escrever o número à mão no notebook.
- Dados brutos nunca são alterados; a limpeza produz novos objetos e identifica o que foi imputado (máscara).
- Teste final antes de cada entrega: **Restart & Run All limpo** (comando acima).
- Decisões de análise e alternativas rejeitadas: `docs/decisoes.md`.

## Declaração de utilização de IA generativa

Ver `reports/declaracao_ia.md` (onde e para quê foi usada, conforme o enunciado).
