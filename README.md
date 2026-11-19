# LusoEnergia — análise integral de consumo elétrico

Projeto Final de **Análise de Dados** · Licenciatura em Inteligência Artificial e Ciência de Dados · UBI · 3.º ano, 1.º semestre

**Grupo:** Bruno Vicente (55300) , Rafael Antunes (55336) e Lucas Galveias (55053)  
**Seed do grupo:** `110636` (soma dos números de aluno)
**Janela de análise:** 01/09/2007 (incluído) a 01/03/2009 (excluído) — 18 meses, 547 dias, 787 680 minutos

## Resumo

Pipeline completo sobre o dataset *Individual Household Electric Power Consumption* (UCI): tipagem e qualidade dos dados, compreensão dos padrões de consumo (visualização e PCA/t-SNE), previsão do consumo do dia seguinte com seleção de variáveis sem fuga temporal, e monitorização do fluxo em tempo real (Welford, EWMA, ADWIN). Inclui relatório executivo e dashboard interativo.

> **Estado atual:** Partes I e II concluídas · Partes III–V, pergunta livre e dashboard em curso.
> *(Atualizar esta linha a cada checkpoint.)*

## Estrutura

```
.
├── README.md
├── requirements.txt        # versões fixas (gerado - ver "Fixar versões")
├── requirements.in         # dependências diretas, sem versões
├── pyproject.toml          # torna `lusoenergia` importável nos notebooks
├── data/
│   ├── raw/                # bruto INTOCADO (não versionado; ver data/raw/README.md)
│   ├── interim/            # intermédios regeneráveis
│   └── processed/          # tabelas finais regeneráveis
├── notebooks/              # 01_… a 05_…, executar por ordem
├── src/lusoenergia/        # funções reutilizadas (≥ 3 vezes) pelos notebooks e pelo dashboard
├── app/                    # dashboard (Streamlit/Plotly)
├── tests/                  # testes das funções de src/
├── reports/                # relatório executivo, figura-síntese, figuras
├── docs/decisoes.md        # decisões tomadas E alternativas rejeitadas
├── scripts/                # verificação de "Restart & Run All"
└── prompts/                # prompts de IA generativa usados (ver declaração)
```

## Como reproduzir (Windows / PowerShell)

Requer **Python ≥ 3.11** (usa `hashlib.file_digest`). A partir da raiz do repositório:

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1; python -m pip install --upgrade pip; pip install -r requirements.txt; pip install -e .
```

Os dados brutos são descarregados automaticamente na primeira execução (`lusoenergia.carga.descarregar_dados`) para `data/raw/`. Não são versionados; a cópia usada é identificada por SHA-256 (ver `data/raw/README.md`).

Executar por ordem os notebooks em `notebooks/`, ou verificar tudo de uma vez ("Restart & Run All"):

```powershell
.\scripts\executar_notebooks.ps1
```

Testes das funções de `src/`:

```powershell
python -m pytest
```

Dashboard:

```powershell
streamlit run app/dashboard.py
```

### Fixar versões

O `requirements.txt` deve refletir o ambiente que realmente correu o projeto. Depois de instalar o que usam, a partir do ambiente ativo:

```powershell
pip freeze | Select-String -Pattern '^(numpy|pandas|scipy|matplotlib|seaborn|scikit-learn|plotly|streamlit|river|holidays|umap-learn|ipykernel|nbconvert|nbclient|pytest|pyarrow)==' | ForEach-Object { $_.Line } | Set-Content -Path requirements.txt -Encoding ascii
```

## Reprodutibilidade

- **Seed única** em `src/lusoenergia/config.py` (`SEED = 110636`); todo o código aleatório (t-SNE, UMAP, ordem de desenho, modelos) usa-a. Nunca escrever o número à mão num notebook.
- Dados brutos nunca são alterados; qualquer limpeza produz novos objetos e identifica o que foi imputado (máscara).
- Cada notebook obtém os dados com `lusoenergia.pipeline.preparar_dados()` e corre de forma independente.
- Teste final antes de cada entrega: **Restart & Run All limpo** (`scripts/executar_notebooks.ps1`).

## Declaração de utilização de IA generativa

Ver `reports/declaracao_ia.md` (onde e para quê foi usada, conforme o enunciado).
