# Por que o índice de produtividade muda de sinal?

O TCC registra **M = 0,834** em 91 transições (Tabela 8, p. 47, e Figura 15, p. 50). O artigo registra **M = 1,016** em 114 transições (Tabela 4). Há três diferenças a considerar na comparação. A fórmula executada na etapa 10 inverte uma razão da mudança tecnológica, o artigo usa uma fronteira global e a cobertura cresce de 20 para 23 subsetores.

**A inversão já altera o sinal da variação média nos mesmos 91 pares.** Ao aplicar a orientação a produtos às expansões arquivadas, M passa de 0,834065 a 1,007131. O primeiro valor documenta o cálculo histórico. O segundo é um diagnóstico desta auditoria. Para citar a pesquisa, identifique o documento e mencione a divergência.

## Quanto muda em cada passo?

Uma transição acompanha o mesmo subsetor por dois anos consecutivos. Calculamos a média geométrica das transições válidas de cada subsetor e depois a média geométrica entre subsetores, com peso igual para cada um. A variação média por transição é 100 × (M − 1). O índice não mede crescimento acumulado de 2018 a 2023 nem o efeito causal do incentivo fiscal.

| Cálculo | Pares | Subsetores | M | Diferença para a linha anterior |
| --- | ---: | ---: | ---: | ---: |
| [Arquivo do TCC](../data/processed/malmquist_results.csv) | 91 | 20 | 0,834065 | — |
| Mesmos fatores de expansão, razão corrigida | 91 | 20 | 1,007131 | +17,307 p.p. |
| Fronteira global reestimada, mesmos pares | 91 | 20 | 0,977532 | −2,960 p.p. |
| Fronteira global reestimada, todos os pares | 114 | 23 | 1,016209 | +3,868 p.p. |

A [etapa 12](../scripts/12_malmquist_global.py) estima uma única fronteira com retornos constantes de escala (CRS) usando as 137 observações. Filtramos os pares **depois** da estimação. Assim, os dois últimos cálculos usam exatamente os mesmos escores. A etapa 12 repete em milhares de reais uma solução anual que falha em reais. Essa tentativa diz respeito à decomposição anual. O M global é a razão entre os escores globais dos dois anos.

Essa sequência depende da ordem das mudanças. A passagem dos fatores arquivados à fronteira global também pode refletir diferenças numéricas. O teste abaixo compara as duas referências na mesma unidade monetária.

## A comparação com a mesma escala

Estimamos os dois modelos em milhões de reais de 2023, sem alterar o emprego. Para as fronteiras de anos adjacentes, aplicamos a orientação a produtos e permitimos expansões cruzadas abaixo de 1. Para a global, usamos a etapa 12. Todos os números desta seção são **testes de sensibilidade**.

| Referência | Mesmos 91 pares | Todos os 114 pares | Variação ao ampliar a cobertura |
| --- | ---: | ---: | ---: |
| Fronteiras adjacentes | 1,004887 | 1,122383 | +11,750 p.p. |
| Fronteira global | 0,977560 | 1,016234 | +3,867 p.p. |
| Diferença ao passar de adjacentes para global | −2,733 p.p. | −10,615 p.p. | |

Com as duas referências, incluir mais pares eleva a média. A magnitude depende da referência escolhida. Além de recuperar três subsetores inteiros, a inclusão de anos ausentes redistribui os pesos dentro dos demais subsetores afetados.

**O caso Madeireiro exige cautela.** Em 2023 o [painel](../data/processed/painel_com_cluster.csv) registra ICMS restituído nominal zero. A [etapa 06](../scripts/06_build_panel.py#L409-L418) substitui esse zero por R$ 1 na variável usada pela DEA. Na comparação com a fronteira de 2022, o fator cruzado fica próximo de 0,000030. O M adjacente de 2022–2023 chega a 166,855. Ao retirar só essa transição da média, mantendo as referências intactas, M cai de 1,122383 para 1,076541 no modelo adjacente e de 1,016234 para 1,015707 no global. O valor extremo depende da forma de tratar o zero. Este teste não propõe substituir a imputação original.

## De onde vêm as 23 ausências?

A [etapa 10](../scripts/10_malmquist.py#L155-L194) exige seis programas lineares resolvidos por par. Quatro usam CRS, dois no próprio ano e dois cruzados. Os outros dois usam retornos variáveis de escala (VRS) no próprio ano para decompor a eficiência. Repetimos as seis soluções variando somente a unidade monetária e o limite inferior de φ nos dois programas cruzados.

| Cenário | Valores monetários | Limite cruzado | Pares válidos | Recuperados | Perdidos entre os 91 |
| --- | --- | --- | ---: | ---: | ---: |
| `rs_1` | Reais | φ ≥ 1 | 91 | 0 | 0 |
| `rs_0` | Reais | φ ≥ 0 | 112 | 21 | 0 |
| `mi_1` | Milhões de reais | φ ≥ 1 | 93 | 2 | 0 |
| `mi_0` | Milhões de reais | φ ≥ 0 | 114 | 23 | 0 |

O teste cruza as chaves de subsetor e anos inicial e final. Os dois conjuntos recuperados são disjuntos e juntos cobrem as 23 ausências.

- **21 pares dependem do limite cruzado.** No próprio ano, a observação pertence à referência e pode reproduzir seus produtos com φ = 1. Na fronteira de outro ano, pode ser preciso reduzir os produtos para obter uma combinação viável de insumos. Nos 21 pares recuperados ao relaxar o limite, pelo menos um φ cruzado ficou abaixo de 1. São cinco pares de Diversos, cinco de Madeireiro, cinco de Têxtil, três de Naval, dois de Beneficiamento de Borracha e um de Vestuário e Calçados.
- **Dois pares são sensíveis à unidade monetária.** Em Eletroeletrônico, 2019–2020 e 2020–2021 compartilham a solução CRS de 2020. Em reais, o solucionador retorna problema ilimitado (código 3 do SciPy). Em milhões de reais, encontra uma solução. Como mudar a unidade deveria preservar o ótimo, o comportamento indica sensibilidade numérica. A causa exata da falha permanece em aberto.

## Conferência da fórmula

Na orientação a produtos, a distância é o inverso da expansão máxima, d = 1/φ. As letras abaixo designam **expansões**, conforme as colunas do CSV.

| Símbolo | Coluna | Ano da referência | Ano observado |
| --- | --- | --- | --- |
| A | `phi_tt` | t | t |
| B | `phi_t1t1` | t + 1 | t + 1 |
| C | `phi_t_t1` | t | t + 1 |
| D | `phi_t1_t` | t + 1 | t |

Em ambas as leituras, a mudança de eficiência é EC = A/B. A diferença aparece no segundo fator da mudança tecnológica (TC).

- A [implementação da etapa 10](../scripts/10_malmquist.py#L195-L212) calcula TC = √[(B/C) × **(A/D)**].
- A definição em distâncias do [cabeçalho desse script](../scripts/10_malmquist.py#L13-L19) e de [Färe et al. (1994, p. 71, equação 7)](https://file.lianxh.cn/Refs/TE/Zhang/Fare_1994_AER.pdf#page=7) implica TC = √[(B/C) × **(D/A)**]. Logo, M = EC × TC = √[(A/C) × (D/B)].

Um teste simples mantém os insumos e produtos idênticos nos dois anos. Se A = C = 1 e B = D = 2, cada referência atribui a mesma distância às duas observações. A fórmula em distâncias dá M = 1. A implementação histórica dá M = 0,5.

## Reprodução

Na raiz do repositório, com as [dependências da pesquisa](../requirements.txt) instaladas, execute uma das opções.

```bash
# Verificar sem gravar arquivos de resultados
python scripts/auditar_transicoes.py --check

# Verificar e exportar sete CSVs em uma pasta nova
python scripts/auditar_transicoes.py .repro/auditoria --check
```

O [script de auditoria](../scripts/auditar_transicoes.py) lê os dois CSVs originais, usa o solucionador da etapa 12 e preserva o acervo. A opção `--dados` aceita outra pasta contendo `painel_com_cluster.csv` e `malmquist_results.csv`. A saída inclui a cobertura, os agregados, os índices por par e quatro arquivos de expansões com os códigos de falha. A coluna `M_etapa10` repete a expressão histórica em cada cenário. Somente a coluna `TCC` de `indices.csv` vem diretamente do arquivo histórico.

O teste `--check` confere a cobertura por chave, os seis fatores originais nos pares válidos, a identidade em distâncias e os agregados com tolerância absoluta de 0,000001. Ambiente conferido em macOS arm64, Python 3.13.16, NumPy 2.3.5, pandas 2.3.3 e SciPy 1.16.3 com HiGHS. Em outro ambiente, uma divergência pede inspeção das soluções e de suas escalas antes de interpretar os índices.
