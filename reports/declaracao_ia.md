# Declaração de IA generativa

Grupo: Bruno Vicente (55300), Rafael Antunes (55336), Lucas Galveias (55053).

## Como trabalhámos

O trabalho foi repartido entre os três elementos do grupo. Todos participámos e mexemos em todas as partes do projeto. O código, os textos, as interpretações e as conclusões foram elaborados, adaptados e revistos por nós, e discutimos em conjunto as decisões. Em todas as partes usámos o Claude (Anthropic) como ajuda, tanto no código como na ponderação de escolhas.

## Utilização geral

Foram usados chatbots para gerar código com funções já existentes das respetivas bibliotecas, de acordo com os nossos objetivos, para facilitar o trabalho e não ter de procurar nas documentações. Depois de gerado, o código foi lido, adaptado e testado por nós para ficar da forma que queríamos.

## Onde e para quê

Em todas as partes abaixo o trabalho foi nosso e o Claude foi usado como ajuda, nos pontos indicados.

| Parte | Trabalho do grupo | Ajuda do Claude |
|---|---|---|
| Notebook, Partes I a IV | Código, gráficos, textos, interpretações e conclusões. | Sugestões e geração de código com funções das bibliotecas, alternativas de modelação, deteção de erros e de inconsistências nos textos. |
| Estrutura do repositório (`src/lusoenergia/`, `tests/`) | Decisão do que passa para módulos reutilizáveis e revisão dos testes. | Ajuda a organizar o código em módulos e a escrever testes automáticos (`pytest`). |
| Dashboard (`app/dashboard.py`) | Escolha do que mostrar e revisão do resultado. | Ajuda no código da aplicação Streamlit. |
| Parte V: figura-síntese e relatório executivo (`reports/`) | Mensagem da figura, texto do relatório e conclusões. | Ajuda no código da figura (`figura_sintese`) e na paginação do relatório em PDF. |
| Pergunta livre (`src/lusoenergia/homologo.py` e secção do notebook) | Escolha e formulação da pergunta, análise, leitura dos resultados e conclusões. | Ajuda na revisão, na escolha de erros robustos (HAC) e da correção de Bonferroni, e nos testes. |
| `requirements.txt` e documentação | Decisões do projeto e revisão final. | Ajuda a fixar versões e a atualizar o README e `docs/decisoes.md`. |

## Verificação

Os números do relatório e do notebook foram conferidos contra os dados, e o notebook foi corrido de ponta a ponta no nosso ambiente (`Restart & Run All`), com os 27 testes a passar. A janela de dados e a semente (110636) foram acordadas com a docente.

Todos os membros se responsabilizam por poder explicar na defesa qualquer célula e qualquer função do projeto.
