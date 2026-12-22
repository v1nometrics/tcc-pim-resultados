# Quem mudou a fronteira de Couros?

**Nota de pesquisa · Polo Industrial de Manaus · 22 de dezembro de 2026**

Em 2023, Couros e Similares empregou em média 73 pessoas. Os cadernos de outubro e novembro de 2024 registram exatamente o mesmo faturamento, o mesmo investimento e o mesmo ICMS para esse subsetor. Ainda assim, ao reestimar a eficiência técnica com os 23 subsetores de cada edição, obtemos 22,95% e 100%. Mudou quem podia servir de referência.

[Experimento interativo](https://v1nometrics.github.io/tcc-pim-resultados/revisoes.html) · [Nota em PDF](https://v1nometrics.github.io/tcc-pim-resultados/revisoes.pdf) · [Estudo](https://v1torres.dev/pt-BR/lab/tcc-pim) · [Base por edição](../docs/revisoes-2023.csv) · [Reprodução offline](https://v1nometrics.github.io/tcc-pim-resultados/reproducao-pim.zip)

## Reproduzir

Da raiz do repositório ou da pasta descompactada, com Python 3.11 ou superior. A verificação usa só a biblioteca padrão. A primeira opção é mais rápida.

```sh
python -m pos_artigo --provas
python -m pos_artigo --check
python -m pos_artigo.ocupacao --check
python -m unittest discover -s tests -v
```

`--provas` confere 8.482 soluções e mais 5.244 verificações nos extremos de 114 cenários, sem otimizar novamente. `--check` resolve os problemas, valida as identidades e compara cada arquivo gerado. Os testes do restante do repositório, ausentes do ZIP, podem usar bibliotecas adicionais. Para atualizar deliberadamente os resultados, use `python -m pos_artigo --gravar`. Depois, `python -m pos_artigo.pacote --gravar` regenera o pacote e `python -m pos_artigo.pacote --check` compara seu conteúdo com o disco.

O [suplemento sobre emprego](ocupacao/README.md) tem verificação própria. O terceiro comando confere a base, as 32 junções e as provas de estabilidade. A coleta é separada e opcional. Para comparar os arquivos locais com a fonte, use um ambiente virtual e uma pasta de cache vazia.

```sh
python -m pip install pypdfium2==5.16.0
python -m pos_artigo.extrair .repro/fontes --baixar
```

O extrator confere o SHA-256 dos 35 endereços de PDF contra [o manifesto](dados/fontes.csv). Se uma URL passar a servir outro arquivo, a verificação para. Preserve o original e trate a mudança como outra versão. Com o cache preenchido, omita `--baixar` para repetir a conferência offline.

## Qual é a observação?

Distinguimos o **ano de referência** da produção e a **edição** impressa no caderno da SUFRAMA. Um campo anual pode ser revisado em edições posteriores. As datas nos nomes dos arquivos indicam o mês de cobertura, não o primeiro dia em que cada valor ficou disponível. O acervo é um retrato das URLs consultadas em 22/12/2026. Não reconstitui arquivos anteriores que possam ter sido substituídos nesses endereços.

- De dezembro de 2023 a outubro de 2026, 35 endereços devolveram 33 PDFs distintos. O de abril de 2026 devolveu o arquivo de maio, e o de setembro, o de outubro. Cada par idêntico entra uma única vez.
- O ano de 2023 aparece nas 33 edições. Reconstituímos todos os anos completos de cada caderno. São 168 cortes anuais e 3.863 registros de subsetor, de 2018 a 2025. Os dados de 2026 são parciais e ficam de fora. Mesmo doze meses podem sofrer revisão.
- [Cadernos harmonizados](dados/cadernos.csv) e [conferência de totais](dados/conferencia.csv) registram o que entrou e o que ficou fora. A soma de todas as linhas de origem coincide com os 672 totais. Em junho de 2025, o PDF é imagem. A [transcrição](dados/junho-2025.csv) foi feita visualmente. As demais tabelas são extraídas pelo programa.
- O universo da estimação mantém os 23 subsetores do trabalho. Naval entra. Bens de Informática é somado a Eletroeletrônico no faturamento para manter a cobertura das demais colunas. Ficam fora «Sem subsetor» e Material de limpeza e velas, que não tem faturamento separado na tabela usada. Couros não tem ICMS identificado em 2018 e não recebe uma observação artificial.

| Símbolo | Coluna | Unidade da fonte | Página do PDF |
|---|---|---|---|
| I | ICMS restituído, segunda coluna fiscal | R$ nominais por ano | 102 a 107 conforme o ano |
| K | Investimentos produtivos, média mensal | US$ | 13 |
| F | Faturamento anual | R$ nominais | 27 |
| L | Pessoal efetivo, temporário e terceirizado, média mensal | pessoas | 98 |

K é o indicador mensal médio publicado. Interpretá-lo como investimento novo acumulado no ano ou como estoque de capital medido diretamente mudaria seu significado. I abrange a restituição estadual. O total federal citado no estudo não entra na DEA.

A comparação dentro de cada ano é invariante a mudanças positivas de unidade comuns a uma coluna. Na comparação entre anos usamos o [IPCA, tabela 1737, variável 2266](https://sidra.ibge.gov.br/tabela/1737) e a [PTAX do Banco Central](https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/documentacao). Em reais de 2023, o fator de preços é o nível médio dos doze meses de 2023 dividido pela média do ano. Para K multiplicamos também pela média anual do ponto médio entre compra e venda, arredondada a quatro casas. Em 23/04/2025 a API repetiu o mesmo par com diferença de 27 ms. Contamos o dia uma vez. Dar peso duplo a ele muda a PTAX de 5,5852 para 5,5856.

A reprodução do trabalho usa literalmente os decimais do [painel congelado](../data/processed/painel_com_cluster.csv), inclusive R$ 1 em Madeireiro em 2023, cujo ICMS observado foi zero. Os 548 valores nominais conferem com a edição de dezembro de 2023. Nos demais exercícios conservamos zero. A regra está explícita em [janelas.csv](resultados/janelas.csv), com testes de sensibilidade.

## Como verificar um escore sem confiar no programa que o estimou

Para uma unidade com insumos `x = (I, K)` e produtos `y = (F, L)`, procuramos a maior expansão radial φ que uma combinação de referências consegue entregar.

```text
max φ      Xλ ≤ x     Yλ ≥ φy     λ ≥ 0     θ = 1/φ
VRS        soma(λ) = 1
CRS        sem restrição de soma
```

A eficiência de escala é θ_CRS / θ_VRS. Para os grupos históricos fixos, TGR = θ_VRS de todos / θ_VRS do grupo. O escore 1 exclui expansão proporcional dos dois produtos mantendo os insumos. Pode haver folgas. O escore sozinho não identifica boa gestão, causalidade, retorno social nem a direção de um ajuste de escala.

O [simplex racional](certificado.py) resolve cada programa em frações. Para verificar o resultado, basta uma combinação viável e preços não negativos `a,b,c,d` com intercepto `u` livre em VRS e nulo em CRS. Verifique `cF+dL=1` para o alvo e `aIⱼ+bKⱼ+u ≥ cFⱼ+dLⱼ` para cada referência. Ao multiplicar por λ e somar, segue que qualquer expansão viável é limitada por `aI+bK+u`. Se este número coincide com a expansão realizada, o ótimo está provado. A verificação não usa tolerância numérica. Médias geométricas e a apresentação decimal são aproximadas.

[Certificados](resultados/certificados.jsonl) reúne 7.726 ótimos anuais nominais, 411 ótimos do painel histórico em valores reais e 345 da extensão. A [prova da janela comum](resultados/provas_janela.json) armazena soluções reaproveitáveis. Cada uso testa as desigualdades novamente contra todos os pares disponíveis no cenário.

## O que muda quando só o cálculo muda

| Painel de 2018–2023 | Registro da etapa 09 | Reestimação |
|---|---:|---:|
| Observações com θ VRS = 1 | 68 de 137 | 67 de 137 |
| Subsetores na fronteira nos seis anos | 6 | 5 |
| Média das 23 médias de VRS | 81,8% | 81,7% |
| Média das 137 observações VRS | 82,1% | 82,0% |
| Brinquedos, VRS de 2023 | 100% | 86,28% |
| Eletroeletrônico, CRS de 2020 | ausente | 17,64% |
| Duas Rodas, CRS de 2022 | 14,60% | 9,79% |

A contraprova para Brinquedos cabe numa calculadora. Tome 60% de Têxtil e 40% de Naval em 2023, na edição de dezembro de 2023. Essa mistura usa R$ 3.654.408,80 de ICMS e US$ 7.924.482,20 de investimento, abaixo de R$ 64.344.759 e US$ 8.057.621. Entrega R$ 382.162.367 e 638 ocupações, acima de R$ 336.461.276 e 554. Logo θ VRS não pode ser 1. Esta mistura basta para refutar o valor antigo. O ótimo também usa Diversos.

A eficiência média de escala do Eletroeletrônico passa de 13,8% em cinco anos a 14,5% nos seis. Em 2023 o VRS chegou a 1 pelo maior faturamento. Já o CRS de 4,15% pode ser reproduzido multiplicando a linha de Diversos por 3.066.184.857 / 331.864, cerca de 9.239 vezes. É uma extrapolação permitida pelos retornos constantes. Não implica que uma firma possa ser replicada nessa escala. Retirar Diversos muda o CRS de 20 dos outros 22 subsetores na edição original e de nenhum na edição de outubro de 2026 para o mesmo ano.

[Abertura anual](resultados/auditoria.csv) · [Médias dos subsetores](resultados/subsetores.csv) · [Grupos](resultados/grupos.csv) · [Comparação com a etapa 12](resultados/tabela4.csv) · [Influência anual](resultados/influencia_anual.csv)

## E se fossem outros seis?

A diferença de TGR médio entre o grupo de 16 e o de seis é 0,2704. [Testei todas as 54.264 divisões](grupos.md) que preservam os tamanhos, o lugar de Couros e o grupo unitário de Brinquedos. Em 786, incluindo a real, a diferença é igual ou maior. A posição é descritiva. Se as duas fronteiras reúnem os seis anos, o TGR médio do grupo intensivo em capital passa de 0,7194 para 0,7437. A versão de 0,784 citada no artigo requer cautela.

[Escolher outros seis](https://v1nometrics.github.io/tcc-pim-resultados/revisoes.html#grupos) · [Critérios antes da enumeração](protocolo_grupos.md) · [Divisões em CSV](../docs/grupos.csv) · [Segundo percurso de verificação](validacao.py)

## O que muda quando a fonte muda

Entre os cadernos de [outubro](https://www.gov.br/suframa/pt-br/centrais-de-conteudo/indicadores/2024/IndicaOUT24#page=106) e [novembro de 2024](https://www.gov.br/suframa/pt-br/centrais-de-conteudo/indicadores/2024/IndicaNOV24#page=106), 22 das 92 células harmonizadas de 2023 mudaram. Os quatro campos de Couros permanecem idênticos nas 33 edições. Nas 11 primeiras o escore fica abaixo de 23%. Nas 22 seguintes atinge 100%. Sem a restrição de ICMS, o VRS de Couros é 19,19% em ambos os lados da mudança de outubro para novembro. O total oficial de ICMS também permaneceu em R$ 13.264.688.821. Em Diversos o valor subiu de R$ 503.932 para R$ 13.080.142. Em Mecânico caiu pelos mesmos R$ 12.576.210. A [SUFRAMA prevê retificações](https://www.gov.br/suframa/pt-br/acesso-a-informacao/faq/indicadores-industriais/como-retificar-informacoes-referentes-a). Os PDFs não identificam o motivo específico nem permitem afirmar que houve transferência de recursos.

**Uma prova para as 2²² combinações possíveis.** Considere trocar livremente cada célula alterada entre seus dois valores. Nem toda combinação preserva totais. São possibilidades matemáticas, não 4.194.304 observações.

1. Com o ICMS antigo de Diversos, mesmo seu maior K (US$ 2.303.193) fica abaixo de K de Couros (US$ 3.149.842). Seu menor faturamento (R$ 576.840.604) e seu menor emprego (100) excedem os de Couros (R$ 28.249.407 e 73). Diversos sozinho permite expandir ambos os produtos.
2. Com o ICMS novo de Diversos, Couros é o único mínimo de `5I + K`. Seu valor é 14.961.517 e o menor limite dos concorrentes, escolhendo cada insumo no cenário mais favorável, é 15.285.824. Usamos os números nas unidades originais. Os coeficientes são um separador geométrico, sem interpretação cambial. Qualquer média convexa que inclua outro subsetor ultrapassa ao menos um dos limites de insumo. Só Couros é viável e θ VRS = 1 quaisquer que sejam seus produtos positivos.

**Onde ocorre o salto?** No cenário de outubro, some δ ao ICMS de Diversos e subtraia o mesmo de Mecânico. Mantenha todo o resto. Em δ* = 1.778.172.039.117 / 842.470 ≈ R$ 2.110.665,11, a reta `I + (103307/842470)K` toca Couros, Diversos e Vestuário e Calçados. A mistura de 1.684.940 / 3.742.141 de Diversos e o restante de Vestuário usa os mesmos insumos e entrega mais dos dois produtos. Até esse ponto a mistura é viável. Logo acima, elevar ligeiramente o coeficiente de K separa Couros dos demais. O programa [verifica os limites de todos os pares](analise.py). De δ = R$ 2.110.665 para R$ 2.110.666 o VRS vai de 26,56% para 100%. O salto de um real é uma simulação. A revisão publicada mudou 22 campos.

**E se o universo fosse maior?** Suponha, apenas como teste, que Material de limpeza e velas pudesse entrar como linha independente, sem subtrair nada das outras e com faturamento não negativo. Dois terços dessa linha e um terço de Têxtil dariam pelo menos R$ 107.630.320 e 116⅔ empregos com menos dos dois insumos. Nesse universo, θ VRS de Couros seria no máximo 219/350, ou 62,57%, nas duas edições. Como a receita separada não foi identificada, essa hipótese não altera a amostra principal.

Nos 32 intervalos entre edições distintas, 591 das 736 comparações de 2023 mantêm os quatro campos do próprio subsetor. Entre essas 591, há 103 mudanças do VRS, seis acima de um ponto percentual em valor absoluto e duas acima de dez. Os intervalos compartilham observações e não são sorteios independentes. Para separar linha própria e referências, trocamos primeiro uma e depois as outras, repetimos na ordem inversa e tomamos a média das contribuições de cada bloco. A soma recupera a mudança total.

[Todas as revisões](resultados/revisoes.csv) · [Trocas individuais](resultados/celulas.csv) · [Trajetória simulada](resultados/simulacao.csv) · [Primeira e última edição](resultados/primeira_ultima.csv)

## Uma segunda ocorrência e dois casos discretos

Depois de observar Couros, buscamos nas 32 passagens entre edições todos os grupos mínimos de duas ou mais linhas que tiveram revisão do ICMS e que, somadas, conservam ICMS e emprego e variam até US$ 1 em investimento. Mínimo significa que nenhum subconjunto próprio satisfaz a regra. Não há filtro por faturamento ou escore. A tolerância de um dólar admite arredondamento nas parcelas publicadas. Encontramos quatro passagens. Com igualdade estrita em K, restam as duas primeiras.

Em cada caso somamos as quatro variáveis do bloco, substituímos seus integrantes por essa soma nas duas edições e reestimamos a DEA. Observamos apenas os demais subsetores que não tiveram mudança em suas quatro variáveis. A tabela mostra a **maior mudança absoluta do VRS**, em pontos percentuais, no mesmo grupo de avaliados antes e depois do reagrupamento.

| Edições | Bloco | Linhas iguais | Original | Reagrupado |
|---|---|---:|---:|---:|
| Out. → nov. 2024 | Mecânico e Diversos | 16 | 77,0491 | 0,0093 |
| Jul. → ago. 2025 | Eletroeletrônico e Relojoeiro | 21 | 0,8209 | 0 |
| Nov. → dez. 2025 | Duas Rodas e Termoplástico | 21 | 0,1618 | < 0,0001 |
| Mai. → jun. 2026 | Eletroeletrônico, Termoplástico e Beneficiamento de Borracha | 19 | 11,7853 | 0,0371 |

Em maio e junho de 2026, foi a vez de Diversos mudar de posição sem mudar de dados. Seu VRS passou de 68,69% para 80,47%. No conjunto das quatro passagens, 77 das 591 comparações de linhas iguais concentraram cinco das seis mudanças maiores que um ponto. A sexta, de Ótico entre dezembro de 2024 e janeiro de 2025, ficou fora da regra.

**Controle.** Para evitar atribuir à escolha do bloco um efeito mecânico de reduzir o número de referências, repetimos o exercício com todas as escolhas de mesmo tamanho entre as linhas revistas. Em outubro–novembro, seis dos 21 pares reduzem a maior mudança para menos de um ponto. O par detectado tem a menor mudança. Em maio–junho, o trio detectado é o único entre quatro abaixo de um ponto. Nos outros dois episódios havia só duas linhas revistas.

O critério foi formulado olhando os dados. As coincidências contábeis não identificam quais empresas mudaram de classificação. Agregar altera a escala e a geometria do conjunto de referência. A estabilidade da nova comparação não prova que seu nível de eficiência seja mais correto. Um teste prospectivo dependeria de outra edição. Um histórico oficial de retificações permitiria confrontar os blocos com as causas registradas.

[32 intervalos](resultados/blocos.csv) · [77 comparações](resultados/agregacao.csv) · [27 escolhas de grupo](resultados/alternativas.csv)

## A regra de compensação sobrevive à troca de ano?

Depois de observar os quatro episódios de 2023, [fixei o critério e os denominadores](protocolo.md) antes de estender a busca a todos os anos dos mesmos PDFs. É uma verificação retrospectiva. 2018 só aparece em um caderno. De 2019 a 2025, são 160 comparações de uma tabela anual com sua sucessora, cinco por passagem entre edições. Uma linha estável conserva as quatro variáveis. A tabela conta as mudanças absolutas de VRS acima de um ponto entre linhas estáveis.

| Recorte | Com compensação | Sem compensação | Cortes afetados com / sem sinal |
|---|---:|---:|---:|
| 2023, origem da regra | 5 / 77 | 1 / 514 | 2 de 4 / 1 de 28 |
| Demais anos | 15 / 298 | 13 / 2.304 | 5 de 15 / 6 de 113 |
| Demais anos, excluídas também as quatro passagens iniciais | 0 / 104 | 7 / 2.189 | 0 de 5 / 4 de 107 |

O resultado muda quando a unidade da verificação passa do ano para a data da revisão. Uma mesma atualização pode alterar várias colunas anuais. Só de maio para junho de 2026 houve 20 das 34 mudanças maiores que um ponto. Ao retirar as quatro passagens observadas em 2023, a regra perde os sete casos restantes. Nem todo bloco é relevante. Em 2020, entre outubro e novembro de 2024, o agrupamento detectado não altera o salto de 48,80 pontos de Couros. Em 2024 não há um único bloco detectado e há seis mudanças grandes.

Com igualdade estrita em investimento, fora de 2023 a regra encontra 13/223 contra 15/2.379. Com qualquer revisão de ICMS são 22/937 contra 6/1.665. Retiradas também as datas de origem, essa última regra encontra só um dos sete casos. Nenhuma dessas frequências estima o risco de uma revisão futura. As chaves de calendário são as edições dos cadernos consultados.

[160 cortes](resultados/cortes.csv) · [Blocos e reagregações](resultados/compensacoes.csv) · [34 mudanças](resultados/mudancas.csv) · [Todas as contagens](resultados/confronto.csv)

## Uma triagem com garantia matemática

A falha da regra motivou um segundo exercício, fora do protocolo. Conhecida a tabela nova, é possível usar a solução da edição anterior para limitar a revisão sem resolver um novo programa? Fixamos o ano, as unidades, o universo, a linha avaliada e o modelo VRS radial a produtos.

1. **Expansão viável.** Aplique os antigos pesos λ às novas linhas. Se a mistura satisfizer os limites de I e K, tome `B = max(1, min(F_mistura/F, L_mistura/L))`. Caso contrário, `B = 1`. A unidade avaliada garante a própria produção.
2. **Teto.** Mantenha os preços duais `a,b,c,d` do certificado antigo. Recalcule só o intercepto livre `u′ = maxⱼ(cF′ⱼ + dL′ⱼ − aI′ⱼ − bK′ⱼ)`. A linha avaliada continua a normalizar os preços dos produtos. Por dualidade fraca, `H = aI + bK + u′` limita a nova expansão.
3. **Intervalo.** Como `1 ≤ B ≤ φ′ ≤ H`, o escore novo pertence a `[1/H, 1/B]`. Se o intervalo inteiro couber na margem em torno do escore anterior, uma mudança maior está descartada. Um intervalo largo pode conter um escore inalterado. A escolha entre ótimos múltiplos pode mudar a largura. Não há probabilidade associada ao intervalo.

| Comparações entre linhas estáveis | N | Variação acima de 1 p.p. descartada | Em aberto | Acima de 1 p.p. na reestimação |
|---|---:|---:|---:|---:|
| Todos os anos | 3.193 | 2.979 | 214 | 34 |
| Apenas tabelas com alguma revisão | 2.112 | 1.898 | 214 | 34 |
| Apenas 2023 | 591 | 539 | 52 | 6 |

Em 2.720 comparações o intervalo se reduz ao próprio escore anterior. Outras 259 ficam inteiramente dentro da margem de um ponto. A primeira linha inclui 47 pares de tabelas idênticas, com 1.081 comparações triviais. A segunda linha as exclui. As três linhas se sobrepõem. Em Couros, outubro para novembro de 2024, o intervalo de 22,95% a 100% deixa o caso em aberto. Foram reestimadas **todas** as observações para conferir a inclusão do novo ótimo. As contagens foram feitas em frações antes do arredondamento dos CSVs. A economia potencial é de reestimações, não uma medição de tempo de processamento.

O [código da triagem](triagem.py) recebe o certificado antigo e as duas tabelas. A classificação é calculada antes de consultar o novo ótimo. [Todos os intervalos](resultados/triagem.csv) permitem comparar limites e resultados. O [experimento](https://v1nometrics.github.io/tcc-pim-resultados/revisoes.html#triagem) admite margens de zero a dez pontos. Este é um uso da dualidade linear para auditar a DEA, sem alegação de ineditismo do método.

## Dois anos de Diversos e o sinal da produtividade

Para cada transição usamos `M = θ_global(t+1) / θ_global(t)`. A referência global CRS envolve todos os subsetores e anos da janela, com preços comparáveis. Denote por PEC a razão dos VRS anuais, SC a razão das eficiências de escala, EC a razão dos CRS anuais e BPC a razão de `θ_global / θ_CRS`. Em cada par, `PEC × SC = EC` e `EC × BPC = M` são identidades verificadas em frações. Usamos a média geométrica das transições dentro de cada subsetor e a média geométrica desses resultados com peso igual por subsetor.

**Painel do artigo.** Em 2018–2023 o recálculo resulta em M = 1,016234 ante 1,016209 da etapa 12. O valor arredondado de +1,6% por transição resiste. Algumas decomposições mudam. Por exemplo, a mudança de escala em 2021–2022 vai de 0,667 para 0,656. Ao retirar um subsetor por vez e reconstruir a fronteira, M varia de 0,99748 (sem Naval) a 1,03879 (sem Diversos). No primeiro caso, a retirada altera a composição da média e bastaria para trocar o sinal mesmo mantendo a referência original.

**Mesma janela, edições diferentes.** Comparamos só 2019–2023, todos os 23 subsetores, com os mesmos 92 pares, as mesmas taxas de câmbio e deflatores e zero preservado. Cada cálculo refaz a referência de toda a janela. O fato de excluir 2018 também muda a tecnologia estimada. É por isso que a primeira linha abaixo não é a reprodução da etapa 12.

| Edição dos dados | Referência própria | Referência conjunta | Sem I, própria |
|---|---:|---:|---:|
| [Dezembro de 2023](https://www.gov.br/suframa/pt-br/centrais-de-conteudo/indicadores/2023/CADERNO_INDICADORES_JANEIRO_DEZEMBRO_2023__Gerado_em_20.02.2024_.pdf) | 0,990654 | 0,990654 | 1,095089 |
| [Dezembro de 2024](https://www.gov.br/suframa/pt-br/centrais-de-conteudo/indicadores/2024/IndicaDEZ24) | 1,019448 | 0,978452 | 1,118220 |

Na coluna conjunta as 230 linhas das duas versões formam uma única fronteira. Seja M₀, M₁ o par com referência própria e U₀, U₁ o par com referência conjunta. A diferença `100 ln(M₁/M₀)`, de +2,8651 pontos logarítmicos, é a soma de −1,2394 para a mudança nos dados sob uma referência comum, `100 ln(U₁/U₀)`, e +4,1045 para a troca das referências, `100 ln[(M₁/U₁)/(M₀/U₀)]`. É uma decomposição descritiva que depende da escolha da referência comum. A última coluna, sem a restrição de ICMS, muda o que está sendo medido. O sinal passa a ser positivo nas duas edições.

**Teste de troca.** Ao substituir os cinco anos de um único subsetor, só Diversos inverte o sinal nas duas direções entre os 23 ensaios. Condicionada a esse achado exploratório, uma segunda grade escolhe a edição de cada ano de Diversos separadamente e troca os demais subsetores como um bloco. Das 64 combinações, duas são edições observadas. As demais são simulações que podem quebrar totais administrativos. Usar só os dados novos de Diversos em 2022 e 2023 eleva M de 0,990654 para 1,020132. Na direção inversa, conservar apenas essas duas linhas antigas reduz 1,019448 a 0,990235.

| Versão de Diversos em 2022 / 2023 | Menor M | Maior M | M > 1 |
|---|---:|---:|---:|
| Antiga / antiga | 0,989075 | 0,991817 | 0 de 16 |
| Antiga / nova | 0,996199 | 1,000230 | 4 de 16 |
| Nova / antiga | 0,988718 | 0,991458 | 0 de 16 |
| Nova / nova | 1,018724 | 1,021216 | 16 de 16 |

A fronteira global é fixa dentro de cada cenário. Por cancelamento dos termos intermediários, `M^92 = ∏ (θ_global,2023 / θ_global,2019)` sobre os 23 subsetores. A linha de 2022 pode mudar o sinal mesmo sem aparecer na razão final, pois ajuda a definir a fronteira que avalia as pontas. O sinal é comparado com a unidade antes de extrair a raiz. Em [cenarios.csv](resultados/cenarios.csv) leia o código como texto de seis dígitos. O primeiro escolhe a edição dos demais subsetores e os próximos cinco escolhem, em ordem cronológica, as linhas de Diversos. Zero indica dezembro de 2023 e um, dezembro de 2024.

**Extensão.** No caderno de outubro de 2026, 2021–2025 forma um painel de 115 linhas e 92 transições completas. M = 1,067964. Com R$ 1 no lugar dos zeros o valor seria 1,078024 e, contando a PTAX duplicada, 1,067951. Nas 23 retiradas com reconstrução da fronteira, varia de 1,04673 a 1,08201. Esses exercícios não geram intervalos de confiança. A diferença para os +1,6% históricos mistura anos, referência e versões. Não permite afirmar que houve aceleração. O índice atribui peso igual a cada subsetor, sem representar o crescimento do valor adicionado do polo.

[Transições](resultados/pares.csv) · [Períodos](resultados/periodos.csv) · [Edições e janelas](resultados/janelas.csv) · [Retiradas](resultados/influencia_global.csv) · [Trocas](resultados/troca_setor.csv) · [Referenciais](resultados/referenciais.csv) · [Contribuições](resultados/ponte.csv) · [Extensão](resultados/extensao.csv)

## Quem puxou a média depois de 2023?

O recorte de 2021 a 2025 permite comparar dois biênios com a mesma edição e a mesma fronteira. O ganho por transição subiu de 3,26% para 10,45%. O número de subsetores com crescimento passou de 13 para 17, mas só 11 dos 23 superaram o ritmo do primeiro biênio.

A [análise das 253 duplas](ritmo.md) mostra que, na edição de outubro de 2026, só retirar Brinquedos e Couros da média inverte a comparação com a referência fixa. O ganho passa de 5,73% para 2,94%. Escolhi a dupla depois de ver os saltos. A inversão se repete nas nove edições quando retiro a dupla da média e em quatro ao reestimar também a fronteira. [Experimente outra combinação](https://v1nometrics.github.io/tcc-pim-resultados/revisoes.html#extensao).

**A definição do emprego também importa.** A aceleração da média dos 23 resiste a incluir ou excluir temporários e terceirizados em toda a série. Incluí-los só em 2023 faz o ganho cair de 9,10% para 6,02% entre biênios. A troca é simulada. [Veja as 32 combinações](https://v1nometrics.github.io/tcc-pim-resultados/revisoes.html#emprego) e [a prova para coberturas intermediárias](ocupacao/README.md).

## As perguntas do TCC com 2024 e 2025

Com o mesmo desenho do TCC, a eficiência técnica média ficou em 0,838 nos dois anos novos, contra 0,840 em 2021–2023 na mesma edição. Treze dos 23 subsetores chegam à fronteira em cada ano, dois deles sem restituição de ICMS. Eletroeletrônico, Têxtil e Duas Rodas continuam na fronteira. Diversos saiu. A escala responde por 86,3% da distância média ao CRS, contra 81,0% no TCC. Em 2024 e 2025, Brinquedos passou a servir de referência de escala para a maioria dos subsetores. Sem ele e sem Couros, a parcela da escala fica em 78,8% e a escala média dos demais deixa de cair. [Leia as respostas e os limites](perguntas.md) · [Protocolo](protocolo_perguntas.md)

Os grupos continuam diferentes. O diversificado fica cerca de 0,2 acima do intensivo em capital em eficiência técnica média, com a fronteira do polo quase igual à do grupo. No intensivo em capital, o TGR passou de 0,744 em 2021–2023 para 0,789 em 2024–2025. Duas das três razões do k-means podem ser refeitas com o caderno novo: o investimento por trabalhador ainda separa esse grupo, e o perfil fiscal que isolava Brinquedos desapareceu. A [seção sobre os grupos](perguntas.md#os-grupos-com-2024-e-2025) traz os níveis e os limites.

## A divisão do insumo também pode determinar a resposta

O [teste de rateio](https://v1nometrics.github.io/tcc-pim-resultados/revisoes.html#rateio) mantém o painel de 2018–2023 e distribui um valor hipotético adicional. Se o total adicional igualar o ICMS usado no modelo em cada ano, a média dos 137 escores passa a 75,79% com a divisão pelo investimento e a 91,31% pelo faturamento. A divisão igual ou pelo próprio ICMS preserva os 81,98%. Os dois valores extremos delimitam as misturas convexas das quatro regras com os mesmos coeficientes em cada ano.

A [demonstração](rateio.md) também explica por que uma queda da média é incompatível com o rateio proporcional ao faturamento sob as condições descritas no artigo. O cálculo original do teste de sensibilidade segue sem identificação suficiente para reproduzi-lo. A auditoria dos [pesos do acervo](resultados/pesos_rateio.csv) é separada da simulação. Para verificar os 4.932 resultados das nove cotas use `python -m pos_artigo --check`.

## O que sustenta o exercício

- [Charnes, Cooper e Rhodes (1978)](https://doi.org/10.1016/0377-2217(78)90138-8) e [Banker, Charnes e Cooper (1984)](https://doi.org/10.1287/mnsc.30.9.1078) fundamentam as duas hipóteses de escala. A restrição de convexidade é decisiva em Couros.
- [Seiford e Zhu (1998)](https://deafrontier.net/papers/EJORStability.pdf) estudam a estabilidade da classificação. [Pastor, Ruiz e Sirvent (1999)](https://www.sciencedirect.com/science/article/abs/pii/S0377221798001532) estudam observações influentes. Aqui isolamos trocas de entradas e fazemos retiradas determinísticas, sem aplicar um teste estatístico desses autores.
- [Croushore e Stark (2001)](https://www.sciencedirect.com/science/article/abs/pii/S0304407601000720) distinguem edições de uma mesma série. Aplicamos essa distinção a tabelas administrativas que também definem os pares disponíveis para a DEA.
- [Pastor e Lovell (2005)](https://doi.org/10.1016/j.econlet.2005.02.013) dão a referência global e a circularidade. Reunir as duas edições para decompor a revisão é uma escolha desta nota.
- [O’Donnell, Rao e Battese (2008)](https://doi.org/10.1007/s00181-007-0119-4) distinguem a fronteira do grupo da metafronteira. As classes ficam congeladas no painel original. Os exercícios de sensibilidade variam os pares e a composição da referência sem lhes atribuir efeito causal.

**Como citar.** Gomes, Vinícius Torres Nóbrega. *Quem mudou a fronteira de Couros? Revisões e eficiência no Polo Industrial de Manaus*. Nota de pesquisa, 22 dez. 2026. [Página e dados](https://v1nometrics.github.io/tcc-pim-resultados/revisoes.html). Informe a edição do caderno, o ano de referência, a janela e a especificação ao reutilizar qualquer número.
