# Quem entra na conta do emprego?

**Um único ano com outra definição pode inverter a conclusão sobre o ritmo de crescimento.** No mesmo caderno do Polo Industrial de Manaus, encontrei duas contagens de pessoal ocupado. Com qualquer uma delas, usada do início ao fim, a média dos 23 subsetores cresce mais depressa no segundo biênio. Incluindo temporários e terceirizados só em 2023, a média desacelera.

[Abrir a simulação de 2023](https://v1nometrics.github.io/tcc-pim-resultados/revisoes.html?ocupacao=RRARR#emprego) · [Começar pela série restrita](https://v1nometrics.github.io/tcc-pim-resultados/revisoes.html?ocupacao=RRRRR#emprego) · [Influência de cada subsetor](../ritmo.md) · [Método e fontes](../README.md)

| Regra de 2021 a 2025 | 2021–23 | 2023–25 | Aceleraram |
| --- | ---: | ---: | ---: |
| Sempre ampla | +3,26% | +10,45% | 11 de 23 |
| Sempre restrita | +4,44% | +10,75% | 8 de 23 |
| Ampla só em 2023 | +9,10% | +6,02% | 7 de 23 |

Ganho médio de produtividade por transição anual, média geométrica de 46 pares por biênio. Edição de outubro de 2026, cinco anos completos, mesma fronteira global em cada linha. A terceira linha é uma junção que fiz para testar a sensibilidade da medida. Não há evidência de que a SUFRAMA, o TCC ou o artigo tenham feito essa troca.

## Duas tabelas, duas populações

Na [página 98](https://www.gov.br/suframa/pt-br/centrais-de-conteudo/indicadores/2026/caderno_indicadores_janeiro_outubro_2026___10-12-2026.pdf#page=98), a média mensal ampla L inclui pessoal efetivo, temporário e terceirizado. Nas [páginas 81 a 85](https://www.gov.br/suframa/pt-br/centrais-de-conteudo/indicadores/2026/caderno_indicadores_janeiro_outubro_2026___10-12-2026.pdf#page=81), a coluna B da tabela de salários em reais exclui temporários e terceirizados. Chamo essa média mensal de E. A coluna A dá a massa salarial média mensal em milhares de reais. Multipliquei por mil antes de comparar com a razão A/B da fonte.

| Subsetor | Ano | L | E | L − E | Massa salarial nominal por mês |
| --- | ---: | ---: | ---: | ---: | ---: |
| Brinquedos | [2023](https://www.gov.br/suframa/pt-br/centrais-de-conteudo/indicadores/2026/caderno_indicadores_janeiro_outubro_2026___10-12-2026.pdf#page=83) | 554 | 466 | 88 | R$ 1.302.200 |
| Brinquedos | [2024](https://www.gov.br/suframa/pt-br/centrais-de-conteudo/indicadores/2026/caderno_indicadores_janeiro_outubro_2026___10-12-2026.pdf#page=84) | 49 | 48 | 1 | R$ 90.200 |
| Couros e Similares | 2023 | 73 | 73 | 0 | R$ 117.900 |
| Couros e Similares | 2024 | 102 | 102 | 0 | R$ 204.800 |

Em Brinquedos, a queda de 505 na média ampla se decompõe em 418 na restrita e 87 na diferença entre as séries. A variação da parcela excluída explica aritmeticamente só uma parte da queda. São médias publicadas em números inteiros. A subtração não conta demissões, pessoas distintas ou empresas que mudaram de cadastro.

Conferi [1.035 registros](ocupacao.csv) em 45 tabelas anuais de nove PDFs distintos. A razão salarial de cada linha confere até meio centavo e E nunca excede L. As somas de E e da massa salarial coincidem com os [90 totais publicados](conferencia.csv) após somar Material de limpeza e velas, fora da estimação. Na edição de dezembro de 2025 as tabelas estão nas páginas 82 a 86.

## A comparação entre biênios

Em cada especificação reestimei uma única fronteira de 2021 a 2025 com retornos constantes de escala e orientação a produtos. Conservei a restituição do ICMS e o investimento como insumos e o faturamento como primeiro produto. Os zeros observados permanecem zero. O segundo produto é L, E ou, numa pergunta distinta, a massa salarial mensal da tabela restrita, corrigida pelo IPCA a preços de 2023. A massa combina remuneração e quantidade, por isso uma melhora nessa medida não implica mais ocupação.

| Outubro de 2026 | 23 na média e na referência | 21 só na média | 21 também na referência |
| --- | ---: | ---: | ---: |
| L | 3,26% → 10,45% | 5,73% → 2,94% | 6,05% → 1,38% |
| E | 4,44% → 10,75% | 6,52% → 2,85% | 5,67% → 1,46% |
| Massa salarial | 7,67% → 10,96% | 10,18% → 4,30% | 7,04% → 2,93% |

As duas últimas colunas retiram Brinquedos e Couros e Similares da média, que passa a usar 42 pares por biênio. A última coluna também retira suas dez observações da fronteira. Nos [81 cálculos](cenarios.csv), os 23 aceleram **em média** nas nove edições sob as três medidas. Ao retirar a dupla só da média, o ritmo cai em todos os 27 casos. Ao retirá-la também da fronteira, cai em quatro das nove edições com L, quatro com E e nove com a massa. As edições são revisões das mesmas observações.

### O que acontece ao mudar de tabela

A letra A denota a ampla e R, a restrita, em ordem de 2021 a 2025. Cada uma das [32 sequências](trocas.csv) vale para todos os subsetores no respectivo ano. Reestimei as três colunas da tabela anterior para cada sequência.

| Regra da média e da fronteira | Ritmo maior | Ritmo menor | Ritmo maior entre as 8 séries com uma só mudança de regra |
| --- | ---: | ---: | ---: |
| 23 e 23 | 28 | 4 | 8 |
| 21 e 23 | 12 | 20 | 4 |
| 21 e 21 | 0 | 32 | 0 |

Com os 23, a média desacelera exatamente nas quatro sequências `R?A?R`. Tanto 2022 como 2024 podem usar qualquer das duas tabelas. `RRARR` muda um único ano inteiro da série restrita, o que requer duas mudanças de regra, na entrada e na saída de 2023. A enumeração é exaustiva para essas definições binárias. As contagens não medem probabilidades.

## O que se pode provar entre os extremos

Para cada linha da base, considere a medida `E + t(L − E)`, com t entre zero e um. A fração atua sobre a diferença das médias publicadas. Refiz a fronteira a cada variação. Os resultados abaixo valem para a edição de outubro de 2026. A é agora o índice médio de 2021–23 e B o de 2023–25, ambos como fatores de crescimento.

| Quem entra | Variação permitida | Limite para 100 × (B/A − 1) |
| --- | --- | ---: |
| Todos | Cada subsetor escolhe uma fração própria, estável em 2021, 2023 e 2025 | acima de +0,23% |
| Sem a dupla na média | Mesma liberdade para cada um dos 21 avaliados | abaixo de −0,11% |
| Sem a dupla também na fronteira | 105 frações independentes, uma por linha | abaixo de −0,57% |

São **limites conservadores da razão** entre os índices, arredondados para fora. Não são diferenças em pontos percentuais, previsões ou intervalos de confiança. Nas duas primeiras linhas as frações de 2022 e 2024 ficam livres. Na segunda, as dez linhas da dupla na referência também ficam livres. Quando varia a cobertura entre subsetores e ela se mantém nos três anos decisivos dentro de cada trajetória, a ordem dos ritmos fica preservada. O contraexemplo `RRARR` quebra essa condição. Na terceira linha, até a consistência temporal pode ser dispensada.

### Por que o ano central importa

Seja θ o inverso da expansão radial máxima φ. Com a mesma referência nos cinco anos, os índices de cada passagem são razões consecutivas de θ. Os termos intermediários se cancelam no produto. Para n trajetórias de mesmo peso,

```text
A^(2n) = ∏ᵢ θᵢ,₂₀₂₃ / θᵢ,₂₀₂₁
B^(2n) = ∏ᵢ θᵢ,₂₀₂₅ / θᵢ,₂₀₂₃
(B/A)^(2n) = ∏ᵢ (θᵢ,₂₀₂₁ × θᵢ,₂₀₂₅ / θᵢ,₂₀₂₃²).
```

O escore de 2023 entra duas vezes, no sentido oposto aos de 2021 e 2025. As linhas de 2022 e 2024 continuam a compor a fronteira. Em princípio, uma mudança nessas linhas poderia afetar os escores dos outros anos.

Neste painel, a troca de 2022 leva os ganhos de 2021–22 e 2022–23 de +10,19% e +8,02% (`RRARR`) para +20,79% e −1,47% (`RAARR`). Em ambos os casos a média geométrica vale +9,10% por transição. Uma das taxas até muda de sinal.

Para as oito combinações binárias de 2021, 2023 e 2025, comparei cada escore desses três anos nos extremos em que 2022 e 2024 usam juntos a definição ampla ou juntos a restrita. Houve [1.056 igualdades exatas](intermediarios.csv), 8 × (69 + 63), nas fronteiras com e sem a dupla. O argumento abaixo garante que todos os valores intermediários de 2022 e 2024, até com escolhas diferentes por linha, estão entre esses dois extremos. Assim, **as taxas anuais podem mudar sem que mude a média de cada biênio**. A conclusão se limita a essas combinações e a esta edição.

### Como limitar a razão sem presumir linearidade

1. **Cada escore.** Para um alvo i, o próprio alvo está na referência, logo φ ótimo é pelo menos 1. Como o investimento é positivo e os insumos são não negativos, o peso λᵢ da própria linha é no máximo 1. Escreva a restrição de pessoal como `∑ⱼ≠ᵢ λⱼ Lⱼ ≥ (φ − λᵢ)Lᵢ`, onde L representa a medida escolhida. O coeficiente à direita é não negativo. Diminuir a medida do alvo e aumentar a dos demais preserva a viabilidade da solução anterior. Assim, φ ótimo só pode subir ou ficar igual, e θ só pode cair ou ficar igual. O extremo oposto dá o limite superior de θ. Vale também quando a restituição é zero.
2. **Produto.** Para um limite inferior, use o menor θ possível em 2021 e 2025 e o maior em 2023. Inverta para o superior. Esses extremos de diferentes problemas podem ser incompatíveis entre si. Com liberdade total, o primeiro par de [limites](intervalos.csv) inclui o empate nos três casos. Isso, sozinho, não decide o sinal. Os [195 pares de extremos](extremos.csv) permitem refazer o cálculo.
3. **Uma fração comum.** Dividi o intervalo de t e reapliquei o argumento em cada parte, com a mesma faixa para todos os registros. Bastaram duas metades, quatro quartos e duas metades nos três casos, respectivamente. As [oito partes](particao.csv) cobrem todos os valores reais de zero a um. Os limites exatos separam o produto de 1 em cada parte.
4. **Uma fração por trajetória.** Para cada subsetor avaliado, restrinja apenas a sua própria medida na otimização de cada θ. Use a mesma faixa para as três datas da trajetória e deixe todas as referências restantes no intervalo inteiro. Forme o fator dessa trajetória, guarde seu pior limite entre faixas e só então multiplique os limites das trajetórias. Cada uma pode ter seu pior caso em uma faixa diferente. Duas metades por subsetor bastaram para limitar o produto por baixo com os 23. Oito faixas por subsetor bastaram para limitá-lo por cima com os 21 na média.
5. **Liberdade completa para os 21 remanescentes.** O primeiro limite superior ainda admitia +0,405%. O Naval de 2025 aparece em projeções com exigências opostas. Dividi só sua média admissível, de 1.178 a 1.467, no ponto 1.322,5. Em cada metade, o mesmo intervalo vale para essa célula como alvo e referência. As outras 104 células continuam livres. Os dois limites superiores caem para −0,57109% e −0,88189%, aproximadamente. As duas caixas cobrem todas as combinações.

Os [216 fatores](fatores.csv) guardam 23 × 2 limites inferiores por trajetória, 21 × 8 superiores por trajetória e dois superiores conjuntos. O [resumo](estabilidade.csv) contém o produto exato. A comparação com 1 é feita em frações antes das raízes. Um segundo programa recompõe os limites a partir de preços duais e soma logaritmos. As provas dizem respeito a este modelo e a estas entradas. Nada aqui identifica o efeito dos incentivos, uma mudança no quadro das empresas ou um volume de emprego que deveria ser adotado.

## Sequência da investigação e reprodução

O [plano inicial](protocolo.md) foi escrito após ver os saltos de Brinquedos e Couros e suas tabelas salariais. A [verificação das junções](continuidade.md) veio depois dos primeiros limites. O [refinamento](refinamento.md) veio depois das 32 sequências. São registros locais de uma análise exploratória, sem pré-registro externo.

Da raiz do repositório ou do [pacote descompactado](https://v1nometrics.github.io/tcc-pim-resultados/reproducao-pim.zip), execute os comandos com Python 3.11 ou superior. A biblioteca padrão é suficiente.

```sh
python -m pos_artigo.ocupacao --check
python -m unittest discover -s tests -p 'test_ocupacao*.py' -v
```

O primeiro comando confere a base, reestima os cenários e reproduz as oito tabelas de resultados. Em `trocas.csv`, `m2022` a `m2025` são os índices de cada passagem em relação ao ano anterior. Para confrontar as transcrições com os PDFs, siga a [coleta das fontes](../README.md#reproduzir) e use a mesma pasta. Para os controles opcionais, instale também as dependências numéricas de [requirements.txt](../../requirements.txt).

```sh
python -m pos_artigo.ocupacao.emprego --pdfs .repro/fontes
python -m pip install pdfplumber==0.11.11
python -m pos_artigo.ocupacao.conferir_tabelas .repro/fontes
python -m pos_artigo.ocupacao.controle
```

O [extrator](emprego.py) lê os PDFs com PDFium e confere o hash do [manifesto](../dados/fontes.csv). A [segunda leitura](conferir_tabelas.py) usa a posição das colunas e confronta os 4.140 valores de L, E, massa e salário médio. A [conferência numérica](controle.py) usa HiGHS com simplex dual e resolve os cinco anos de cada série. Na execução local, 21.365 programas deram desvios absolutos abaixo de 5 × 10⁻¹³ nas 738 médias e de 5 × 10⁻¹² nos 631 limites e fatores nas escalas de conferência. Os dois cálculos usam as mesmas fontes e as mesmas transformações monetárias.
