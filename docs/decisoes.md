# Registo de decisões de análise

Decisões de método tomadas ao longo do projeto, com a alternativa ponderada e a justificação. A coluna "Onde" indica a secção do notebook (`projeto_lusoenergia.ipynb`) ou o ficheiro onde a decisão se aplica.

| # | Parte | Decisão | Alternativas ponderadas / rejeitadas | Justificação | Onde |
|---|-------|---------|--------------------------------------|--------------|------|
| 0 | Geral | Seed 110636 (55300 + 55336), sem o Lucas (55053) | Recalcular com os 3 números (seed 165689, janela 01/08/2007 a 01/02/2009) | O Lucas entrou na semana 2, com a análise já iniciada; acordado com a docente manter a seed e a janela | README, `config.py` |
| 1 | 1.2 | Interpolar linearmente só lacunas ≤ 6 min | Interpolar também as de 24 a 70 min; não imputar nada | Nas lacunas longas os extremos não reconstroem o interior; qualquer limite entre 7 e 23 min dá o mesmo resultado nesta janela | notebook, 1.2 |
| 2 | 1.2 | Manter NaN nas lacunas longas e reportar a cobertura | Imputar também as lacunas longas (ver decisão 1) | A soma de um dia incompleto não é o consumo total do dia | notebook, 1.2 |
| 3 | 1.3 | Outliers: regra 1,5×IQR e z-score robusto com \|z\| > 3,5 | Usar uma só regra; remover automaticamente os candidatos | Duas regras com bases diferentes; os resultados são candidatos a investigar, não erros | notebook, 1.3 |
| 4 | 1.3 | Manter os extremos investigados | Remover ou corrigir | Sequências coerentes no tempo, compatíveis com eventos reais | notebook, 1.3 |
| 5 | 2.1 | Médias horárias só com horas de 60 minutos | Média sobre os minutos disponíveis | Evita comparar médias sobre frações diferentes de hora | notebook, 2.1 |
| 6 | 2.2 | PCA com colunas horárias padronizadas, sem padronizar cada dia | Padronizar cada dia | Preserva as diferenças de nível entre dias | notebook, 2.2 |
| 7 | 2.2 | PCA e t-SNE só com os 543 dias de 24 horas | Imputar as horas em falta | Não criar perfis artificiais | notebook, 2.2 |
| 8 | 2.2 | t-SNE: verificar a sensibilidade à perplexidade | Escolher o mapa com a separação visual mais apelativa | Evitar uma conclusão que dependa de uma escolha de configuração | notebook, 2.2 |
| 9 | 3.1 | Variáveis só com informação até ao dia anterior (`shift(1)`), com verificação independente em 40 dias sorteados | Confiar apenas no `shift(1)` | A regra do enunciado é não haver fuga temporal; a verificação reconstrói cada variável só com o passado | notebook, 3.1 |
| 10 | 3.2 | `TimeSeriesSplit` com padronização, seleção e regressão dentro do Pipeline; hiperparâmetros por validação temporal interna de 3 folds | `KFold` aleatório; afinar fora do treino | Com `KFold` o treino veria dias posteriores ao dia a prever e o erro ficaria otimista | notebook, 3.2 |
| 11 | 3.2 | Comparar a seleção com referências sem modelo (`lag_1`, `lag_7`, média móvel de 7 dias) | Comparar só entre métodos de seleção | Mostra se a complexidade acrescenta algo à regra mais simples (a média de 7 dias não foi superada de forma consistente) | notebook, 3.2 |
| 12 | 3.2 | Avaliar também a regressão sem `mes_sin` e `mes_cos` | Manter as 18 variáveis | Com 18 meses não há dois ciclos anuais para aprender a sazonalidade; sem elas o MAE desce de 7,07 para 5,43 kWh | notebook, 3.2 |
| 13 | 4.1 | Replay com as leituras originais, sem a interpolação da Parte I; os valores em falta não viram zero nem atualizam Welford e EWMA | Usar a série interpolada; substituir por zero | A interpolação usa valores posteriores à lacuna, indisponíveis em tempo real | notebook, 4.1 |
| 14 | 4.1 | Janela de 60 min e EWMA com α = 2/61 | Otimizar α | Escolha inicial de suavização; não houve rótulos para a otimizar | notebook, 4.1 |
| 15 | 4.2 | ADWIN sobre médias de blocos de 15 min (δ = 0,002); blocos incompletos não são enviados | Enviar leituras ao minuto; imputar os blocos incompletos | Reduz o efeito das oscilações curtas; permitido pelo enunciado | notebook, 4.2 |
| 16 | 4.2 | ADWIN também sobre o desvio face ao perfil habitual (mesmo dia da semana e hora) | Usar só o ADWIN direto | O direto reage ao ciclo diário; retirar o habitual permite distinguir recorrente de estrutural | notebook, 4.2 |
| 17 | 4.2 | Alarmes por z-score: janela de 24 h, z > 5, 5 minutos seguidos, fusão em 15 min, só z positivo | Janela de 60 min; persistência de 1 ou 15 min; limiar 4 ou 6 | Menos alarmes sem perder picos sustentados; as quedas ficam para o ADWIN | notebook, 4.2 |
| 18 | 4.2 | Avaliar 5 alarmes: os 3 de maior z-score e 2 sorteados | Avaliar só os melhores casos | Evitar uma amostra enviesada para os casos que dão boa imagem | notebook, 4.2 |
| 19 | Pergunta livre | Mann–Whitney e regressão com mês, dia da semana e feriados; erros HAC (7 desfasamentos) com HC3 para comparação; Bonferroni nas 24 horas | Só um teste simples; erros HC3; sem correção para comparações múltiplas | Dias seguidos não são independentes; 24 testes inflacionam os falsos positivos | notebook, pergunta livre; `homologo.py` |
| 20 | Pergunta livre | Excluir os 4 dias com minutos em falta; tratar a subida na madrugada como pista exploratória | Incluir os dias incompletos; apresentá-la como achado | A hipótese foi escolhida depois de ver os dados | notebook, pergunta livre |
| 21 | V | Relatório executivo em PDF de 3 páginas; figura-síntese gerada por uma função de `src/` | Célula Markdown no notebook | O PDF é a peça que se lê isoladamente; a função garante que a figura vem dos mesmos dados do notebook | `reports/`, `graficos.py` |

## Verificações antes da entrega

- [x] Classificação MCAR/MAR/MNAR: mecanismo mais provável MAR (hora do dia), com MNAR por excluir (notebook, 1.2).
- [x] Regra explícita para lacunas de pelo menos 1 dia: não se imputa e o dia é excluído (notebook, 1.2).
- [x] Sumário estratificado hora × dia da semana com n, quadro-resumo e outliers contextuais na 1.3; conclusão da 1.3 sem afirmar mais do que os dados provam.
- [x] Seed: o notebook usa `SEED` em vez de escrever o valor à mão.
- [x] Funções reutilizadas em `src/lusoenergia/` (notebook, dashboard e testes).
- [x] `requirements.txt` com versões fixas, confirmado no `.venv` do grupo.
- [x] Testes: 27 a passar no `.venv` do grupo.
- [x] Restart & Run All no `.venv` do grupo.
- [x] Figura-síntese e relatório executivo (`reports/relatorio_executivo.pdf`, 3 páginas).
- [x] Pergunta livre integrada e completada (`src/lusoenergia/homologo.py`).
- [x] Declaração de IA (`reports/declaracao_ia.md`).
- [ ] Confirmar que o enunciado da pergunta livre no notebook é o aprovado pela docente.
