# A compensação entre linhas sinaliza uma revisão relevante para terceiros?

**Decisão de análise, 22 dez. 2026.** A regra surgiu da leitura de 2023. Esta versão registra as escolhas antes de estender a busca aos demais anos das mesmas edições. É uma verificação retrospectiva. Os anos de um caderno podem ser corrigidos em conjunto. Parte dos cortes anuais já serviu para calcular índices. Não constitui pré-registro público, teste cego nem validação independente.

## Amostra e unidade

Usar os 33 PDFs distintos do [manifesto](dados/fontes.csv). Extrair todos os anos completos, de 2018 a 2025, que cada um exibe. A cada par de edições consecutivas, selecionar todos os anos completos em comum. Não interpolar a edição ausente nem usar ano parcial. Conservar os zeros, as colunas, a cobertura e o algoritmo de `blocos.grupos` da versão `529031d`.

Separar as passagens referentes a 2023 (origem da regra) de todas as outras (verificação), mostrando também cada ano. Repetir a verificação excluindo as quatro passagens de calendário que acionaram a regra em 2023, em todos os anos. Se só há uma edição de um ano, esse ano não fornece comparações.

## Regra, desfecho e denominadores

Para cada ano comum, ignorar os escores ao identificar o sinal. Exigir pelo menos um subconjunto mínimo de duas ou mais linhas com revisão individual de ICMS em que as somas de ICMS e emprego não mudam e o investimento conjunto varia em até um dólar. Não exigir estabilidade de faturamento. Se houver mais de um subconjunto, registrar todos e contar o par de edições e ano apenas uma vez.

1. Comparar apenas os subsetores cujos quatro números não mudam. Desfecho principal por linha: mudança absoluta do escore VRS **estritamente maior que um ponto percentual** em frações exatas. Separar os totais com e sem sinal e informar numeradores, denominadores e casos que a regra deixa passar.
2. Como as linhas de um mesmo corte compartilham a referência, contar também em quantos pares de edições e ano com ao menos uma linha estável há pelo menos um caso acima desse limiar. Exibir as datas e o máximo observado. Não fazer inferência baseada em independência.
3. Repetir a contagem com a regra mais estrita de investimento idêntico. Como comparação, registrar também a regra mais simples de qualquer revisão de ICMS.
4. Recalcular a comparação após agregar as linhas de cada bloco separadamente, mantendo os mesmos avaliados de fora do bloco. Informar casos em que a mudança persiste ou aumenta. Este exercício altera a tecnologia admissível e não identifica o motivo da revisão.

A hipótese descritiva é que mudanças maiores que um ponto sejam mais frequentes em linhas estáveis sob sinal do que na ausência dele, inclusive fora das quatro datas de origem. Ausência de casos, reversão, alarmes sem mudança relevante e mudanças sem alarme são resultados a publicar. A aplicação a uma edição futura dependerá do arquivo efetivamente publicado, com nova data de coleta e novo hash.
