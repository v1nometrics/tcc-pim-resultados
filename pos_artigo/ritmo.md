# A média passou a crescer mais depressa depois de 2023?

## O que já apareceu e o que falta testar

Ao ler os pares da edição de outubro de 2026, encontrei um ritmo médio maior no segundo biênio. Vi também os saltos de Brinquedos e Couros e Similares entre 2023 e 2024. Esse olhar prévio motiva a escolha da dupla e do corte. O diagnóstico é exploratório. As comparações a seguir foram definidas antes de calcular as exclusões.

- Tomar uma única fronteira global CRS de 2021 a 2025. Preservar os 23 subsetores, com os quatro anos de transição por trajetória e os valores publicados, inclusive os zeros. Usar a mesma transformação monetária da extensão.
- Dividir os 92 pares em dois blocos, um de 2021 a 2023 e outro de 2023 a 2025. Calcular médias geométricas por transição, contar quantos subsetores superam 1 em cada bloco e quantos melhoram o próprio ritmo. Distinguir empate de queda.
- Na edição de outubro de 2026, retirar cada subsetor e cada dupla possível. Calcular primeiro a média dos remanescentes preservando a fronteira inicial. Em seguida, retirar as mesmas trajetórias também do conjunto de referência e reestimar uma fronteira para os cinco anos. Contar separadamente inversões e empates.
- Repetir a comparação integral e a exclusão da dupla que motivou a pergunta nas demais edições com os cinco anos completos. Repetir sem ICMS como insumo e com a convenção de R$ 1 para os zeros. Mudar um elemento por vez.

A unidade é o subsetor, com peso igual. A estatística depende do ponto de corte e da especificação. As edições são revisões das mesmas observações. As exclusões são diagnósticos de influência, sem interpretação probabilística. Não testar quebra estrutural nem atribuir efeito à política fiscal.

## O que se pode concluir

**Mais subsetores cresceram. Menos da metade melhorou o próprio ritmo.** Entre 2021 e 2023, 13 subsetores tiveram índice médio por transição superior a 1. Entre 2023 e 2025 foram 17. Mas, comparando cada trajetória consigo mesma, 11 melhoraram o ritmo e 12 pioraram. Por exemplo, o Naval cresceu nos dois biênios (1,202 e 1,064), com menor ritmo no segundo. Bebidas encolheu nos dois (0,932 e 0,936), um pouco menos no segundo.

| Outubro de 2026 | Pares por biênio | Índice 2021–23 | Índice 2023–25 | Melhoraram de ritmo |
| --- | ---: | ---: | ---: | ---: |
| Todos os subsetores | 46 | 1,032615 | 1,104524 | 11 de 23 |
| Sem Brinquedos e Couros na média | 42 | 1,057347 | 1,029429 | 9 de 21 |
| Sem ambos também na fronteira | 42 | 1,060485 | 1,013799 | 8 de 21 |

Nos três casos os dois índices superam 1. A inversão diz respeito à **comparação dos ritmos**, com crescimento médio nos dois períodos. Em cada linha uso uma única fronteira para os cinco anos. A segunda linha só muda quem entra na média. Na terceira, os 105 registros dos 21 subsetores remanescentes formam a fronteira. A média original de 2021 a 2025 equivale à raiz do produto dos dois índices da primeira linha. O efeito de mudar a janela inteira desde 2018 não é identificável por essa comparação.

[Abrir o simulador](https://v1nometrics.github.io/tcc-pim-resultados/revisoes.html#extensao) · [23 trajetórias](resultados/ritmo.csv) · [23 exclusões individuais e 253 duplas](resultados/retiradas.csv) · [Nove edições e três tratamentos do ICMS](resultados/ritmo_edicoes.csv)

### Uma verificação que cabe em três somas

Seja θₜ a eficiência de um subsetor contra a fronteira CRS global de 2021 a 2025. O índice anual é a razão entre dois escores consecutivos. As duas passagens do primeiro biênio têm média geométrica A = √(θ₂₀₂₃ / θ₂₀₂₁). Para o segundo, B = √(θ₂₀₂₅ / θ₂₀₂₃). Os anos de 2022 e 2024 continuam na fronteira. Para saber se B > A, basta comparar **θ₂₀₂₅ × θ₂₀₂₁** com **θ₂₀₂₃²**. No programa, os produtos e o sinal são exatos, inclusive ao agregar os subsetores.

Em pontos de log, a contribuição de cada trajetória é `100 × ln(B/A) ÷ 23`. A soma é o logaritmo da razão das médias geométricas multiplicado por 100. Para retirar uma dupla da média, a soma remanescente é multiplicada por 23/21. Esse fator é positivo. Logo, com a fronteira fixa, a comparação se inverte se e somente se as parcelas retiradas superam a soma original.

1. Os 23 subsetores somam +6,7320 pontos de log. A maior parcela individual, de Brinquedos, é +4,9387. Sozinha, não basta.
2. Juntos, Brinquedos e Couros somam +9,1752. Os demais 21 somam −2,4432.
3. A segunda maior soma possível, Brinquedos e Químico, chega a +6,6697. Fica aquém do total. Portanto **uma única dupla** inverte o sentido entre as 253 possíveis com referência fixa. A conta usa as contribuições antes de arredondá-las para exibição.

Com a fronteira refeita, a soma anterior deixa de resolver a questão. Há cinco inversões. Brinquedos aparece com Couros, Mecânico, Metalúrgico e Produtos Alimentícios. A quinta é Couros com Têxtil. Não há empates nem inversões ao retirar apenas uma trajetória, em nenhuma das duas regras. Essas contagens exaustivas valem para outubro de 2026 e para os zeros originais.

### Nove edições dos mesmos anos

Cada edição recebe uma fronteira própria. A tabela conta em quantas das nove o ritmo médio foi maior de 2023 a 2025 do que de 2021 a 2023. Os demais casos tiveram ritmo menor.

| Modelo | Todos | Sem a dupla na média | Sem a dupla na média e na fronteira |
| --- | ---: | ---: | ---: |
| Restituição observada, inclusive zeros | 9 | 0 | 5 |
| R$ 1 a preços de 2023 no lugar de cada zero | 9 | 5 | 5 |
| Sem restituição como insumo | 9 | 0 | 0 |

No modelo principal com fronteira refeita, as cinco primeiras edições mostram ritmo maior sem a dupla. Entre maio e junho de 2026, a conta muda de 1,0443 → 1,0586 para 1,0588 → 1,0149. As quatro edições a partir de junho indicam ritmo menor. No tratamento com R$ 1, a inversão ao retirar a dupla apenas da média deixa de aparecer em cinco edições. Uma diferença aparentemente pequena no registro de zeros pode importar em modelos radiais.

### Por que voltar à fonte antes de atribuir méritos

A [tabela de transições](resultados/pares.csv) concentra a mudança entre 2023 e 2024. Na edição de outubro de 2026, o índice anual chega a 6,701 em Couros e 3,839 em Brinquedos. No ano seguinte, os valores são 0,872 e 1,277. Os índices combinam duas medidas de produção e dois insumos. Não significam um crescimento equivalente em unidades físicas produzidas.

No [caderno de outubro de 2026](https://www.gov.br/suframa/pt-br/centrais-de-conteudo/indicadores/2026/caderno_indicadores_janeiro_outubro_2026___10-12-2026.pdf), consulte as páginas do PDF 13 (investimento), 27 (faturamento), 98 (emprego) e 104 a 106 (ICMS). Abaixo estão os dados da fonte, antes de deflação e câmbio.

| Subsetor e ano | ICMS restituído, R$ | Investimento, US$ | Faturamento, R$ | Emprego médio |
| --- | ---: | ---: | ---: | ---: |
| Brinquedos, 2023 | 64.344.759 | 8.057.621 | 341.996.522 | 554 |
| Brinquedos, 2024 | 184.710 | 509.699 | 373.144.965 | 49 |
| Brinquedos, 2025 | 62.140 | 471.879 | 469.029.188 | 53 |
| Couros, 2023 | 2.362.335 | 3.149.842 | 28.249.407 | 73 |
| Couros, 2024 | 0 | 3.764.403 | 47.329.450 | 102 |
| Couros, 2025 | 0 | 4.376.711 | 39.487.238 | 102 |

Em Couros, a coluna de ICMS recolhido registra R$ 103.879 em 2024 e R$ 1.565.607 em 2025. A coluna de restituição registra zero. Com insumos não negativos, se um alvo tem restituição zero, nenhuma observação com restituição positiva pode receber peso positivo na sua projeção. A passagem a zero altera os pares disponíveis. Mesmo ao retirar o ICMS do modelo, o ritmo dos 21 remanescentes cai nos dois exercícios de exclusão da dupla nas nove edições. A explicação puramente fiscal é insuficiente.

Na [tabela de salários](ocupacao/README.md), o emprego médio em Brinquedos também cai de 466 para 48 quando excluo temporários e terceirizados. A comparação dos biênios resiste a uma cobertura estável por subsetor. Se eu trocar a tabela usada só para 2023, a leitura dos 23 pode se inverter. [Simule a troca de definição](https://v1nometrics.github.io/tcc-pim-resultados/revisoes.html#emprego).

Para distinguir uma mudança produtiva de uma alteração de composição, a próxima evidência a buscar seria a continuidade dos estabelecimentos que informaram cada série e a correspondência entre as classificações anuais. A tabela agregada sozinha não resolve essa questão.

## Reprodução e leitura dos arquivos

- `python -m pos_artigo --check` usa [aritmética racional](ritmo.py) antes das raízes. Em `ritmo.csv`, `razao` é B/A. Em `retiradas.csv`, os prefixos `fixa` e `nova` distinguem manter e reconstruir a fronteira. `n` conta subsetores, `crescem_antes` e `crescem_depois` contam índices acima de 1. `maior`, `igual` e `menor` comparam a trajetória consigo mesma. `sinal` compara os dois índices médios. Em `ritmo_edicoes.csv`, `media` indica exclusão da dupla só na média e `ambas`, exclusão também da referência.
- Com [as bibliotecas de controle](../requirements.txt), `python -m pos_artigo.validar_ritmo` resolve os cinco anos de cada trajetória com HiGHS-IPM, forma as quatro taxas anuais e compara 1.266 médias. No ambiente local foram 34.930 problemas e desvio absoluto máximo de 5 × 10⁻¹³ em relação aos arquivos com 12 casas. A [verificação](validar_ritmo.py) usa os mesmos dados monetários e refaz as referências sem reutilizar as projeções racionais. A conferência valida as operações sob essas entradas. Não certifica o cadastro das empresas.
