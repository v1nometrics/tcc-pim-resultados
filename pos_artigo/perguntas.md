# As perguntas do TCC com 2024 e 2025

O TCC fez três perguntas sobre os anos de 2018 a 2023. A terceira, sobre a produtividade, já tem resposta até 2025 na [extensão](ritmo.md). Aqui respondo as duas primeiras com o mesmo desenho: uma fronteira por ano, os mesmos grupos e a mesma decomposição. O [protocolo](protocolo_perguntas.md) foi registrado antes das contas.

Comparo três recortes. **A** é a resposta do TCC recalculada, com a edição de dezembro de 2023. **B** são os anos de 2021 a 2023 no caderno de outubro de 2026. **C** são 2024 e 2025 no mesmo caderno. B e C usam a mesma edição. Entre A e B mudam a edição e os anos. Para isolar a revisão, compare 2021, 2022 e 2023 ano a ano nos dois recortes, em [perguntas_resumo.csv](resultados/perguntas_resumo.csv).

## 1. Os subsetores continuam diferentes?

**Sim, e na mesma medida.** A eficiência técnica média (VRS, peso igual por subsetor) ficou em 0,838 em 2024 e em 2025. Nos anos de 2021 a 2023 da mesma edição foi 0,840. No TCC, 0,817.

| Recorte | Anos | VRS médio | Na fronteira | Sem restituição | CRS médio |
| --- | --- | ---: | ---: | ---: | ---: |
| A · TCC, dez/2023 | 2018–2023 | 0,817 | 67 de 137 | 1 | 0,362 |
| B · out/2026 | 2021–2023 | 0,840 | 36 de 69 | 1 | 0,408 |
| C · out/2026 | 2024 | 0,838 | 13 de 23 | 2 | 0,372 |
| C · out/2026 | 2025 | 0,838 | 13 de 23 | 2 | 0,311 |

Treze subsetores alcançam a fronteira em cada um dos anos novos. Dois deles, Madeireiro e Couros e Similares, não tiveram restituição de ICMS. Sem esse insumo, só podem ser comparados um com o outro, e o escore igual a 1 é praticamente automático. [O teste confere essa restrição nos dois anos.](../tests/test_perguntas.py)

Dos cinco subsetores que estiveram na fronteira nos seis anos do TCC, três continuam lá sem ressalva: Eletroeletrônico, Têxtil e Duas Rodas. Madeireiro continua, mas pela razão acima. **Diversos saiu.** Na edição de outubro de 2026, seu escore já era 0,555 em 2021 e 0,789 em 2023. Em 2024 e 2025, marcou 0,836 e 0,685. É o mesmo subsetor cuja revisão mudou o diagnóstico de Couros na [nota sobre os cadernos](README.md).

Vestuário e Calçados e Produtos Alimentícios chegaram à fronteira nos dois anos novos sem ter alcançado esse ponto em nenhum dos seis anos do TCC. No outro extremo, os mesmos três subsetores intensivos em capital continuam atrás: Ótico (0,335 e 0,341), Químico (0,487 e 0,614) e Mineral Não Metálico (0,504 e 0,486). Editorial e Gráfico, Mobiliário e Beneficiamento de Borracha ficaram entre 0,53 e 0,61.

## 2. De onde vem a distância?

**Da escala, como no TCC.** Em cada observação, o escore CRS é o produto de três fatores. O primeiro é a eficiência dentro do próprio grupo (interno). O segundo é o hiato entre a fronteira do grupo e a do polo (TGR). O terceiro é a eficiência de escala. Em logaritmos, a distância −ln CRS se divide sem resíduo entre os três. A tabela mostra a parcela média de cada um.

| Recorte | Dentro do grupo | Entre grupos | Escala |
| --- | ---: | ---: | ---: |
| A · TCC, 2018–2023 | 10,4% | 8,6% | 81,0% |
| B · out/2026, 2021–2023 | 9,6% | 9,7% | 80,7% |
| C · out/2026, 2024–2025 | 7,8% | 5,8% | 86,3% |
| C sem Brinquedos e Couros | 12,6% | 8,6% | 78,8% |

A escala é a maior parcela em todos os recortes, nos dois tratamentos do zero e nas nove edições que trazem 2024 e 2025 completos, entre 86,3% e 87,3%. Os grupos continuam se comportando como no TCC. O diversificado segue alinhado à melhor prática do polo, com TGR de 0,985. No intensivo em capital, o TGR médio foi 0,719 no TCC, 0,744 em 2021–2023 e 0,789 nos anos novos. Ótico (0,338) e Mineral Não Metálico (0,495) continuam na fronteira do próprio grupo, e toda a sua distância aparece ao comparar com o polo.

### A escala piorou?

A eficiência de escala média caiu de 0,475 em 2021–2023 para 0,417 em 2024 e 0,347 em 2025. Antes de ler isso como piora, procurei quem passou a servir de referência. Na solução certificada de 2024, **Brinquedos** entra na projeção CRS de 18 dos outros 22 subsetores. Em 2025, de 19. De 2021 a 2023, não entra em nenhuma. As referências eram Têxtil, Naval, Madeireiro e Vestuário e Calçados.

Os dados de origem mostram por quê. Em Brinquedos, o emprego médio caiu de 554 em 2023 para 49 em 2024. A restituição passou de R$ 64,3 milhões para R$ 184,7 mil. O investimento médio mensal passou de US$ 8,1 milhões para US$ 0,5 milhão. O faturamento subiu de R$ 342 milhões para R$ 373 milhões. O perfil que isolou Brinquedos no TCC desapareceu: a restituição equivalia a 18,8% do faturamento em 2023, a 0,05% em 2024 e a 0,01% em 2025.

Retirei Brinquedos e Couros da avaliação e de todas as fronteiras. Essa verificação não estava no protocolo. Escolhi a dupla porque já movia o ritmo da extensão. Sem ela, a escala média dos outros 21 foi 0,485 em 2021–2023 e 0,504 em 2024–2025 (0,570 em 2024 e 0,437 em 2025). A queda deixa de ser clara. A escala continua sendo a maior parcela, com 78,8%. No Eletroeletrônico, a escala média dos anos novos passa de 0,079 para 0,199. No TCC era 0,145.

**As mesmas duas trajetórias que puxaram a aceleração da produtividade passaram a definir a fronteira de escala.** A tabela agregada não diz se Brinquedos mudou a forma de produzir ou a composição de quem informa. Antes de atribuir mérito ou culpa a qualquer subsetor, essa é a primeira coisa a investigar.

## O que muda na resposta do TCC

As duas respostas se mantêm com os anos novos. Os subsetores continuam muito diferentes, e a escala explica a maior parte da distância, mais do que o afastamento da melhor prática do próprio grupo ou o hiato até a fronteira do polo. Nenhuma dessas parcelas mede a gestão das empresas. O que muda é o retrato de quem está na fronteira. Diversos saiu já na revisão dos anos antigos. Madeireiro e Couros só ficam na fronteira por não terem restituição. Brinquedos deixou de ter o perfil que o separava dos demais.

## Limites

- **Grupos fixos.** Mantive os grupos formados com as médias de 2018 a 2023. Não refiz o k-means porque a massa salarial do painel do TCC não coincide com a tabela de salários dos cadernos. Em 2021, no Eletroeletrônico, são R$ 203,3 milhões contra R$ 91,4 milhões. Brinquedos mostra que um perfil pode mudar.
- **Poucas unidades.** Com 23 subsetores, dois insumos e dois produtos, a fronteira discrimina pouco. Mais da metade dos escores VRS de 2024 e 2025 é igual a 1.
- **Descrição, não causa.** As parcelas são identidades contábeis. Os escores medem distâncias até combinações observadas de outros subsetores. Nada aqui estima o efeito dos incentivos.

## Reproduzir

```sh
python -m pos_artigo --check
python -m unittest tests.test_perguntas -v
python -m pos_artigo.validar_perguntas
```

O primeiro comando reestima tudo em aritmética exata e compara com os arquivos. O terceiro usa as [bibliotecas de controle](../requirements.txt) e refaz as fronteiras com o HiGHS em ponto flutuante, sem o solucionador racional. Localmente, conferiu 1.675 escores de 335 observações, com desvio máximo de 1,4 × 10⁻¹² em relação aos arquivos com 12 casas.

| Arquivo | Conteúdo |
| --- | --- |
| [perguntas.csv](resultados/perguntas.csv) | Uma linha por subsetor e ano de 2021 a 2025 na edição de outubro de 2026. `zero` indica o tratamento (0 observado, 1 para R$ 1), `referencia` indica se a dupla ficou nas fronteiras e `icms_zero` marca restituição zero na fonte. |
| [perguntas_resumo.csv](resultados/perguntas_resumo.csv) | Médias por recorte, período e grupo. `parcela_*` são as participações de cada fator na distância −ln CRS. |
| [perguntas_edicoes.csv](resultados/perguntas_edicoes.csv) | O recorte C em cada uma das nove edições com 2024 e 2025 completos. |
| [perguntas_subsetores.csv](resultados/perguntas_subsetores.csv) | Anos na fronteira no TCC, escores de 2021 a 2025 e a maior parcela de cada subsetor nos anos novos. |

O recorte A vem de [auditoria.csv](resultados/auditoria.csv), o recálculo do TCC com os valores congelados.
