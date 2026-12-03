# Registo de decisões de análise

> O enunciado pede: *"documentem a alternativa que rejeitaram e porquê — isso É análise de dados."*
> Uma linha por decisão, escrita no momento em que é tomada. Completar a coluna "Alternativas"
> com o que o grupo realmente ponderou.

| # | Parte | Decisão | Alternativas ponderadas / rejeitadas | Justificação | Onde |
|---|-------|---------|--------------------------------------|--------------|------|
| 1 | 1.2 | Interpolar linearmente só lacunas ≤ 6 min | Interpolar também as de 24–70 min; não imputar nada | Nas lacunas longas os extremos não reconstroem o interior; qualquer limite entre 7 e 23 min dá o mesmo resultado nesta janela | nb 01 |
| 2 | 1.2 | Manter NaN nas lacunas longas e reportar cobertura | — *(completar)* | Soma de um dia incompleto não é consumo total do dia | nb 01 |
| 3 | 1.3 | Outliers: 1,5×IQR e z-score robusto com \|z\| > 3,5 | — *(completar)* | Duas regras com bases diferentes; resultados tratados como candidatos, não como erros | nb 01 |
| 4 | 1.3 | Manter os extremos investigados | Remover/corrigir | Sequências coerentes no tempo, compatíveis com eventos reais | nb 01 |
| 5 | 2.1 | Médias horárias só com horas de 60 minutos | Média sobre minutos disponíveis | Evita comparar médias sobre frações diferentes de hora | nb 02 |
| 6 | 2.2 | PCA com colunas horárias padronizadas, sem padronizar cada dia | Padronizar por dia | Preserva diferenças de nível entre dias | nb 02 |
| 7 | 2.2 | PCA/t-SNE só com os 543 dias de 24 horas | Imputar horas em falta | Não criar perfis artificiais | nb 02 |
| 8 | … | *(acrescentar)* | | | |

## Dívidas conhecidas (rever antes da entrega)

- [ ] Classificação MCAR/MAR/MNAR: o notebook conclui "indeterminado" — o enunciado pede classificar o *provável* com argumentação.
- [ ] Regra explícita para lacunas de ≥ 1 dia (a janela não as tem, mas o enunciado exige decisão distinta).
- [ ] Substituir `110636` escrito à mão por `SEED` importado de `lusoenergia.config`.
