# E se fossem outros seis?

*Polo Industrial de Manaus · 2018 a 2023 · Verificação de 22 de dezembro de 2026*

O Ótico alcançou a fronteira de seu grupo em todos os anos. Diante do polo, sua eficiência média caiu para 0,383. Fiquei com uma dúvida. Quanto desse contraste apareceria se eu pudesse escolher outros cinco subsetores para acompanhá-lo?

[Escolher os seis](https://v1nometrics.github.io/tcc-pim-resultados/revisoes.html#grupos) · [Critérios antes da enumeração](protocolo_grupos.md) · [Resultados das 54.264 divisões](../docs/grupos.csv) · [Chave dos subsetores](resultados/colegas.csv) · [Resumo](resultados/divisoes.csv)

## O caso do Ótico

Para cada ano, dividi o escore VRS diante do polo pelo escore VRS diante do grupo. Os dois modelos expandem faturamento e emprego sem ultrapassar os insumos. A razão de hiato tecnológico, ou TGR, chega a 1 quando as duas referências permitem a mesma expansão radial. Uma razão baixa indica distância entre as referências para aquela observação. A formulação segue a distinção entre fronteira de grupo e metafronteira de [O’Donnell, Rao e Battese (2008)](https://doi.org/10.1007/s00181-007-0119-4).

Fixado o Ótico, há 15.504 quintetos possíveis entre os outros 20 subsetores elegíveis. O TGR observado é o menor que o Ótico poderia ter nessa comparação. Há 534 quintetos nesse mínimo, incluindo o real. O Mineral Não Metálico também está em seu mínimo. O Químico, embora distante do polo, tem resultado muito próximo do que obteria em média com outros pares.

| Avaliado | Estudo | Média dos 15.504 | Mínimo | Máximo | Quintetos no mínimo |
|---|---:|---:|---:|---:|---:|
| Duas Rodas | 1,000 | 1,000 | 1,000 | 1,000 | 15.504 |
| Termoplástico | 0,967 | 0,789 | 0,726 | 1,000 | 11.628 |
| Isqueiros, Canetas e Barbeadores | 0,962 | 0,967 | 0,962 | 1,000 | 10.983 |
| Químico | 0,664 | 0,656 | 0,547 | 1,000 | 6.188 |
| Ótico | 0,383 | 0,656 | 0,383 | 0,975 | 534 |
| Mineral Não Metálico | 0,341 | 0,644 | 0,341 | 0,975 | 829 |

A direção pode parecer estranha. O escore do Ótico no polo fica fixo no numerador. Quando só ele e os cinco pares servem de referência e seu escore interno é 1, o denominador já alcançou o máximo possível. A razão atingiu o mínimo. Se outros pares evidenciam espaço para expansão, o escore interno cai e a razão aumenta. A atividade do Ótico permaneceu idêntica.

## O que acontece com o contraste entre os grupos

Mantive Brinquedos isolado e Couros e Similares no grupo maior. Couros é o único subsetor sem observação em 2018. Assim os tamanhos continuam 1, 15 e 6 no primeiro ano e 1, 16 e 6 nos demais. Escolhi seis entre as 21 trajetórias completas restantes de todas as maneiras possíveis. A cada escolha os demais passam para o grupo maior. Cada subsetor leva todos os seus anos consigo.

Calculei a média aritmética dos TGR anuais de cada subsetor e, depois, a média dos subsetores. A diferença D é a média do grupo maior menos a do grupo de seis. A classificação por k-médias do estudo dá **0,989820 − 0,719421 = 0,270399**. Em **786 das 54.264 divisões** a diferença foi pelo menos tão alta, incluindo a observada. Os quantis usam o primeiro valor em que a fração acumulada alcança o percentual.

| Mínimo | 5% | Mediana | Média | 95% | Máximo |
|---:|---:|---:|---:|---:|---:|
| −0,145615 | −0,056395 | 0,065979 | 0,071522 | 0,218657 | 0,434208 |

**Por que não interpretar 1,45% como valor p?** A atribuição original usa razões que compartilham termos com a própria fronteira. Não há mecanismo de sorteio que torne intercambiáveis os rótulos reais. A enumeração descreve uma posição entre alternativas de mesmo tamanho. Também não há garantia de que misturar indústrias diferentes produza comparações economicamente defensáveis.

### Uma decomposição descritiva

| Comparação | Grupo maior | Grupo de seis | D | Variação de D |
|---|---:|---:|---:|---:|
| Média de todas as divisões admissíveis | 0,947661 | 0,876139 | 0,071522 | |
| Avaliados originais, média das suas alternativas de mesmo tamanho | 0,953779 | 0,785285 | 0,168494 | +0,096972 |
| Avaliados e colegas originais | 0,989820 | 0,719421 | 0,270399 | +0,101905 |

A primeira linha inclui os dois lugares fixos. Na segunda, tomo cada avaliado do estudo e calculo seu TGR médio em todas as divisões que o colocam em um grupo do mesmo tamanho. Ao juntar essas médias condicionais posso obter um resultado que nenhuma divisão isolada alcança. A última linha recoloca os pares reais. A soma é uma identidade na ordem escolhida. As parcelas não medem efeitos causais.

## Como comparar seis anos de uma vez

Outra forma de aumentar o número de observações é permitir que um subsetor tenha pares de outros anos. O numerador e o denominador precisam de referências compatíveis. Se o polo inclui o grupo, toda combinação possível no grupo também cabe no polo. Com a orientação a produtos, θ do polo ≤ θ do grupo. O quociente não pode superar 1.

| Referência do polo | Referência do grupo | Média das 36 razões no grupo de seis | Quantas acima de 1 |
|---|---|---:|---:|
| Mesmo ano | Mesmo ano | 0,719421 | 0 |
| Todos os anos, 137 linhas | Todos os anos, 36 linhas | 0,743725 | 0 |
| Mesmo ano | Todos os anos | 0,841273 | 16 |
| Mesmo ano | Todos os anos, limitando cada razão a 1 | 0,784104 | 0 |

A terceira conta mistura referências que perderam essa relação de inclusão. Em Isqueiros, Canetas e Barbeadores, por exemplo, a razão em 2018 chega a 1,372. A última conta reproduz os 0,784 citados na discussão do artigo. A coincidência não comprova qual rotina produziu aquele número. Para avaliar o hiato com os seis anos reunidos, uso **0,743725**.

Há também movimentos em sentidos opostos. No Químico, o TGR médio passa de 0,664 para 0,821. No Ótico, cai de 0,383 para 0,330. Reunir os anos amplia as duas fronteiras. É a expansão relativa de cada uma que determina o sinal da mudança na razão. [Quatro referências e quocientes, linha por linha](resultados/tgr.csv).

## Como reproduzir

Use `python -m pos_artigo --check` na raiz. A entrada é o painel congelado da etapa 08, incluindo a convenção histórica de R$ 1. Em [grupos.csv](../docs/grupos.csv), `seis` contém os identificadores de dois dígitos separados por espaços. A coluna `id` de [colegas.csv](resultados/colegas.csv) dá o nome. `maior` e `menor` identificam o tamanho dos grupos, não a ordem dos escores. `acima` inclui empates e a própria divisão. `observado` marca a classificação do estudo.

O [cálculo](colegas.py) resolve a união de um conjunto de alternativas. Se o suporte de uma solução ótima continua disponível numa delas, a projeção ainda é atingível. A mesma solução dual limita a expansão em qualquer subconjunto. Nos demais casos, o primeiro par ausente separa ramos disjuntos e a conta prossegue com menos referências. Para o escore 1 a própria unidade sempre basta. Os [testes](../tests/test_colegas.py) comparam o procedimento com a reestimação individual em exemplos com empates e zeros.

As soluções são racionais. Para somar 7.108.584 contribuições anuais, arredondo cada TGR a 18 casas antes das médias. O erro máximo em D é 10⁻¹⁸. A execução é interrompida se o arredondamento puder alterar a posição da divisão observada. Os arquivos de consulta exibem 12 casas. Brinquedos fica fora dos dois grupos comparados, mas integra a fronteira comum. Assim cada divisão exige 137 − 6 = 131 avaliações anuais internas.

### Segunda verificação

Com as bibliotecas de [requirements.txt](../requirements.txt), execute `python -m pos_artigo.validacao`. O [programa](validacao.py) começa com uma divisão concreta e estende sua solução às demais quando os pares de peso positivo permanecem e nenhum novo participante viola o limite dual. Refaz todas as médias e compara 7.730 problemas, incluindo os de anos reunidos, com uma formulação normalizada no HiGHS-IPM. O maior desvio no escore foi de 1,78 × 10⁻¹⁵ na execução local. A aritmética racional é a mesma nos dois percursos. As formas de agrupar os problemas e o solucionador de controle são diferentes.

A rotina também refaz os três grupos a partir de 23 médias padronizadas. A silhueta é 0,5012. Sem ICMS/faturamento e ainda com três grupos, o Rand ajustado em relação à partição original é 0,343. Ao limitar as quatro variáveis aos quantis lineares de 1% e 99%, a maior mudança absoluta na eficiência VRS anual é 0,0211 com quantis do painel e 0,0302 com quantis por ano. São sensibilidades do recálculo. A variação de 0,14 citada no artigo não foi reproduzida nessas especificações.
