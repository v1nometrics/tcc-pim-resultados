# A mesma verba, três resultados

*Nota metodológica complementar · Polo Industrial de Manaus · 22 de dezembro de 2026*

Se o governo divulgasse apenas o valor agregado de um benefício, quanta confiança mereceria a eficiência calculada depois de repartir esse valor? Há uma dificuldade anterior à escolha da melhor aproximação. **O sentido da mudança pode estar decidido pela própria fórmula de divisão.**

[Simular no painel](https://v1nometrics.github.io/tcc-pim-resultados/revisoes.html#rateio) · [Dados por linha](resultados/rateio.csv) · [Médias e contagens](resultados/rateio_resumo.csv) · [Pesos antigos e recalculados](resultados/pesos_rateio.csv) · [Código](rateio.py) · [Testes](../tests/test_rateio.py)

## Uma conta de três linhas

Considere três subsetores fictícios. Compare A com combinações dos três. O objetivo é ampliar na mesma proporção o faturamento e o emprego de A, sem ultrapassar seu investimento e seu insumo fiscal. Se a maior expansão possível é φ, a eficiência técnica radial vale θ = 1/φ.

| Subsetor | ICMS I | Investimento K | Faturamento F | Emprego L | I após dividir 12 por F | I após dividir 12 por K |
|---|---:|---:|---:|---:|---:|---:|
| A | 1 | 3 | 10 | 5 | 3 | 7 |
| B | 1 | 2 | 20 | 15 | 5 | 5 |
| C | 4 | 1 | 30 | 20 | 10 | 6 |
| Soma | 6 | 6 | 60 | 40 | 18 | 18 |

- **Só ICMS.** A pode tomar B como referência e dobrar os dois resultados. A restrição de ICMS exclui qualquer participação de C. O escore é 1/2.
- **Pelo faturamento.** Cada subsetor recebe 12/60 do próprio faturamento. A torna-se o único com o menor insumo fiscal. Qualquer participação de B ou C ultrapassa o limite de 3. O escore é 1.
- **Pelo investimento.** Cada subsetor recebe 12/6 do próprio investimento. Agora C cabe nos limites de A. O faturamento pode triplicar e o emprego, quadruplicar. A expansão simultânea máxima é 3. O escore é 1/3.
- **Em partes iguais ou na proporção do ICMS.** Somar 4 a todos ou multiplicar todos os valores de I por 3 mantém o escore em 1/2.

Os quatro rateios acrescentam o mesmo total de 12. Nem o emprego nem o faturamento mudam. A cobertura, a tecnologia suposta e a unidade avaliada permanecem as mesmas.

## O que vale para qualquer orçamento

Fixe um ano, uma amostra e o modelo [BCC a produtos](https://doi.org/10.1287/mnsc.30.9.1078). O conjunto de pares inclui a unidade avaliada. Admita insumos não negativos, produtos positivos e somas positivas nas colunas que servem de denominador. A soma de I também deve ser positiva para a regra proporcional a I. Denote os totais por T e o número de unidades por n.

Seja B ≥ 0 o valor adicional em unidades de I. Para todo subsetor j, considere

```text
I′j = Ij + B ( α Ij/TI + β/n + γ Kj/TK + δ Fj/TF )
α, β, γ, δ ≥ 0,    α + β + γ + δ = 1.
```

Os quatro pesos são comuns aos subsetores do ano. O montante B pode variar de ano para ano. Resolvemos **uma fronteira por ano**, sempre com as mesmas linhas avaliadas e de referência, com a mesma transformação nos dois lados das restrições.

**Proposição.** Para cada unidade, o menor e o maior escores possíveis nessa classe são atingidos pelos rateios puros por K e por F, respectivamente. Isso vale, por consequência, para qualquer média com pesos fixos não negativos. Os dois casos extremos são atingíveis simultaneamente para todas as unidades, cada um por sua respectiva regra.

```text
θK(B) ≤ θmistura(B) ≤ θF(B)
θK(B) ≤ θoriginal = θigual(B) = θI(B) ≤ θF(B)
```

**Prova.** Para uma combinação de referências com pesos λ não negativos de soma um, escreva ΔX = Σ λj Xj − Xo, em que o é a unidade avaliada. Como a própria unidade sempre é viável, podemos restringir a busca a φ ≥ 1. As outras restrições impõem ΔK ≤ 0 e ΔF ≥ (φ−1)Fo ≥ 0. Em partes iguais, o adicional cancela porque Σ λj = 1. A nova restrição fiscal fica

```text
(1 + α B/TI) ΔI + γ (B/TK) ΔK + δ (B/TF) ΔF ≤ 0.
```

1. Toda combinação viável pelo faturamento satisfaz ΔI + (B/TF)ΔF ≤ 0. Logo ΔI ≤ 0. Aumentar o coeficiente de ΔI, acrescentar o termo de ΔK e reduzir o de ΔF preserva a desigualdade. Essa combinação é viável em qualquer mistura.
2. Agora suponha a combinação viável na mistura. Retire o termo não negativo em ΔF e divida por 1 + α B/TI. O coeficiente de (B/TK)ΔK é no máximo um. Substituí-lo por um só pode reduzir o lado esquerdo. A combinação é viável pelo investimento.
3. Portanto, as expansões máximas obedecem φF ≤ φmistura ≤ φK. Tomar os inversos dá o resultado. Para I, só há uma mudança de unidade, que não altera a restrição. Para a divisão igual, a condição é a original. ∎

**Aumentar o montante.** Para B crescente, a condição pelo faturamento só pode ficar mais exigente e θF só pode subir ou ficar constante. Pela mesma lógica, θK só pode cair ou ficar constante. Se a = B/TF e B > 0, a não negatividade do ICMS das referências dá

```text
a φ Fo ≤ Σ λj (Ij + a Fj) ≤ Io + a Fo
θF(B) ≥ a Fo / (Io + a Fo).
```

Assim, quando B cresce sem limite, θF tende a 1 para todas as unidades com receita positiva, independentemente do que produzam. Essa é uma consequência da construção do insumo.

**Alcance.** Os limites são para o escore técnico VRS radial a produtos. Eles não garantem que todo valor intermediário seja realizável. Não delimitam todas as distribuições possíveis do benefício, não são intervalos de confiança e não se transferem automaticamente ao TGR, à eficiência de escala ou à produtividade. A parcela igual deixa de se cancelar sem a restrição de convexidade. Num modelo intertemporal, um coeficiente de rateio diferente por ano também invalida a passagem que põe o coeficiente em evidência.

## Experimento no painel de 2018 a 2023

Repeti os quatro rateios em nove tamanhos de orçamento. B equivale à porcentagem indicada da soma do ICMS usado no modelo em cada ano. Mantive os decimais da [base de estimação](../data/processed/painel_com_cluster.csv), inclusive R$ 1 em Madeireiro em 2023. Cada linha conta uma vez. As médias de 137 escores diferem das médias com peso igual para os 23 subsetores. A linha de 100% significa duplicar o insumo fiscal total por construção, sem inferir a despesa efetiva de nenhuma esfera de governo.

| Adicional | Pelo investimento | Em partes iguais ou por ICMS | Pelo faturamento | Casos na fronteira, K / neutro / F |
|---|---:|---:|---:|---:|
| 0% | 81,98% | 81,98% | 81,98% | 67 / 67 / 67 |
| 10% | 80,54% | 81,98% | 85,43% | 62 / 67 / 74 |
| 50% | 77,54% | 81,98% | 89,27% | 58 / 67 / 79 |
| 100% | 75,79% | 81,98% | 91,31% | 54 / 67 / 82 |
| 200% | 73,17% | 81,98% | 93,61% | 48 / 67 / 82 |

A 100%, 58 escores caem pelo investimento e 67 sobem pelo faturamento. Em [Couros e Similares](https://v1nometrics.github.io/tcc-pim-resultados/revisoes.html?rateio=Couros+e+Similares#rateio), as médias de cinco anos são 38,72%, 45,41% e 100%. A igualdade das quantias totais não protege o diagnóstico individual.

## O que foi possível conferir no artigo

O teste de sensibilidade descreve rateio proporcional ao faturamento adicionado ao ICMS e uma queda de 0,821 para 0,820. Mantidas as condições acima, uma queda da média é incompatível com a regra. O arredondamento monotônico das duas médias tampouco pode inverter a ordem. A diferença precisa de outra explicação.

1. Ao refazer **só a base**, sem inserir qualquer benefício adicional, a média do arquivo passa de 0,820802 a 0,819800. A revisão do VRS de Brinquedos em 2023 explica a diferença a seis casas. A coincidência com os números arredondados do teste não identifica o procedimento empregado.
2. O [arquivo descritivo da etapa 04](../data/interim/rateio_federal_descritivo.csv) contém 138 chaves, incluindo Couros em 2018 com peso zero. Nas 137 observações da estimação, 115 participações diferem da fração do faturamento da base final por mais de 10⁻¹⁰. Todas são de 2019 a 2023. Dezessete pesos arquivados são zero apesar do faturamento positivo no painel. Por exemplo, Diversos em 2021 aparece com zero no arquivo, ante 0,2188% na base final.
3. A reexecução de [04](../scripts/04_rateio_federal.py) em cópia isolada, com os arquivos de entrada do acervo atual, reproduz os 137 pesos calculados pela receita nominal do painel. A etapa também reúne rubricas de perímetro diferente do piso fiscal do artigo. Nem o arquivo descritivo nem seus totais entram no experimento acima.
4. Para confirmar o ensaio original seriam necessários o vetor fiscal efetivamente usado por ano, a versão dos pesos, as unidades monetárias e as duas saídas anuais do mesmo cálculo. Até lá, a queda e as correlações do manuscrito ficam como registro da versão, sem sustentar uma conclusão de robustez.

## Como conferir

Na raiz do repositório, ou no [pacote offline](https://v1nometrics.github.io/tcc-pim-resultados/reproducao-pim.zip), execute os dois comandos abaixo.

```sh
python -m unittest discover -s tests -p test_rateio.py -v
python -m pos_artigo --check
```

Cada novo problema é resolvido em frações e verificado por igualdade primal e dual antes do arredondamento. Há 137 × 9 × 4 = 4.932 resultados. Em B = 0, os quatro casos compartilham a mesma solução. A conferência de certificados arquivados (`--provas`) é separada. Para reproduzir os rateios use `--check`. Os CSVs arredondam os escores a doze casas. Os números na fronteira são contados antes desse passo.

Para repetir a comparação com a etapa 04, use o repositório completo com as dependências da pesquisa. O script histórico escreve em caminhos relativos à própria pasta. Trabalhe em cópia para conservar a evidência.

```sh
destino="$(mktemp -d)"
mkdir -p "$destino/scripts" "$destino/data/raw"
cp scripts/04_rateio_federal.py "$destino/scripts/"
cp data/raw/rfb_zfm_all_rows.csv data/raw/suframa_faturamento_subsetor.csv data/raw/suframa_icms_subsetor.csv "$destino/data/raw/"
python "$destino/scripts/04_rateio_federal.py"
python -m pos_artigo.rateio "$destino/data/interim/rateio_federal_descritivo.csv"
```

## Referências e escopo

[Banker, Charnes e Cooper (1984)](https://doi.org/10.1287/mnsc.30.9.1078) fundamentam a formulação com retornos variáveis. [Cook e Kress (1999)](https://doi.org/10.1016/S0377-2217(98)00337-3) estudam a alocação de custos comuns com critérios que incluem invariância. Aqui o adicional é somado a uma coluna existente, o ICMS, e é a regra de divisão que está sob exame. A demonstração acima foi construída para esta especificação. Não há reivindicação de prioridade teórica.
