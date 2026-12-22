# Incentivos fiscais no Polo Industrial de Manaus

**O Eletroeletrônico concentrou 47,9% do faturamento do polo e atingiu a fronteira técnica nos seis anos da pesquisa. Por que sua eficiência média de escala foi de apenas 13,8%?**

[Ler o estudo](https://v1torres.dev/pt-BR/lab/tcc-pim) · [Consultar os dados](https://v1nometrics.github.io/tcc-pim-resultados/) · [Apresentar em tela cheia](https://v1nometrics.github.io/tcc-pim-resultados/apresentacao.html) · [Baixar a síntese em PDF](https://v1nometrics.github.io/tcc-pim-resultados/pesquisa-pim.pdf) · [Reproduzir os cálculos](#reprodução)

[![Painel de dados do Polo Industrial de Manaus com a eficiência média dos 23 subsetores](docs/painel-1340.png)](https://v1nometrics.github.io/tcc-pim-resultados/)

TCC de **Vinícius Torres Nóbrega Gomes** em Ciências Econômicas, Universidade Federal da Paraíba, 2026. Orientação do Prof. Dr. Aléssio Tony Cavalcanti de Almeida. A pesquisa compara o faturamento e o emprego gerados com o investimento e o ICMS restituído a cada subsetor entre 2018 e 2023.

## Três caminhos para ler a pesquisa

- [Compare o Eletroeletrônico com o Têxtil](https://v1torres.dev/pt-BR/lab/tcc-pim#eficiencia). Ambos atingem eficiência técnica de 1 com retornos variáveis. A eficiência média de escala do Têxtil chega a 0,959, ante 0,138 do Eletroeletrônico. Para este último, há cinco anos com escore de escala no acervo, pois falta o de 2020.
- [Explore os três perfis produtivos](https://v1torres.dev/pt-BR/lab/tcc-pim#perfis). Ótico e Mineral Não Metálico atingem a fronteira do cluster em todos os anos. Diante do polo, seus escores médios são 0,383 e 0,341.
- [Acompanhe a produtividade](https://v1nometrics.github.io/tcc-pim-resultados/?indicador=malmquist_global&ano=2023#dados). Selecione um dos 23 subsetores, altere o ano, copie o link da seleção ou baixe a série completa.

## Do TCC ao artigo

**O índice global reproduzido é 1,016, um ganho médio de 1,6% por transição.** A [etapa 12](scripts/12_malmquist_global.py) reestima as fronteiras a partir dos insumos e produtos. Os 45 valores da tabela 4 do artigo coincidem a três casas decimais. Os [114 pares anuais](docs/malmquist-global.csv) incluem os componentes da produtividade.

O TCC registrou 0,834 em 91 pares. A [auditoria das transições](verificacao/transicoes.md) encontrou uma razão invertida no cálculo da mudança tecnológica da etapa 10. Corrigindo só essa razão, o índice já passa a 1,007. Com a fronteira global nos mesmos pares, resulta em 0,978. A diferença entre o TCC e o artigo envolve fórmula, fronteira e cobertura. O código e os valores históricos continuam disponíveis para conferência.

O [estudo no portfólio](https://v1torres.dev/pt-BR/lab/tcc-pim), em português, inglês e espanhol, explica os resultados capítulo a capítulo: eficiência e escala, perfis produtivos, produtividade, dados e conclusões. O [painel de dados](https://v1nometrics.github.io/tcc-pim-resultados/) guarda os números: consulta por indicador, subsetor e ano, CSV, apresentação, PDF e reprodução. Cada indicador do painel aponta para o capítulo que o interpreta. O [arquivo complementar](docs/pesquisa.json) preserva as coordenadas da projeção e os índices por período do portfólio (v1dev, revisão `ae1ea6a`, arquivos `pim-obs.json` e `pim-dea.json`). Acrescentamos as médias dos três clusters calculadas pela etapa 12. O [guia de consulta](PESQUISA.md) identifica as versões, divergências e fontes para cada medida.

## O que os dados mostram

Entre 2022 e 2023, o faturamento real do conjunto analisado caiu de R$ 186,10 bilhões para R$ 173,47 bilhões. No mesmo intervalo, o emprego médio mensal passou de 110.936 para 112.555 pessoas. No painel, selecione um subsetor para ver como sua trajetória difere da soma do polo.

| Ano | Faturamento¹ | Emprego² | Investimento¹ | ICMS restituído¹ |
| --- | ---: | ---: | ---: | ---: |
| 2018 | 124,86 | 87.420 | 43,01 | 10,35 |
| 2019 | 133,88 | 89.744 | 43,11 | 10,45 |
| 2020 | 148,94 | 94.723 | 44,38 | 10,31 |
| 2021 | 182,63 | 105.931 | 43,69 | 14,04 |
| 2022 | 186,10 | 110.936 | 45,64 | 12,85 |
| 2023 | 173,47 | 112.555 | 49,45 | 13,24 |

¹ Bilhões de reais de 2023. ² Pessoas ocupadas, média mensal. [Tabela original](outputs/tables/tab_media_ano.csv) · [Base por subsetor e ano](data/processed/painel_com_cluster.csv).

A amostra tem **137 observações de 23 subsetores**. Couros e Similares não operou em 2018. Bens de Informática está agregado a Eletroeletrônico. O ICMS restituído aproxima o incentivo estadual. A análise não permite atribuir mudanças de emprego ou faturamento à política fiscal.

## Como ler os resultados

| Etapa | Interpretação e limites | Evidência |
| --- | --- | --- |
| K-means | Os cinco critérios divergiram. A silhueta selecionou três clusters, com 1, 16 e 6 subsetores. Brinquedos ficou isolado. | [Validação](outputs/tables/tab_kmeans_validation.csv) · [Clusters](data/processed/subsetor_cluster_map.csv) |
| DEA-VRS | A fronteira anual compara faturamento e emprego dados o CAPEX e o ICMS restituído. A média simples dos 137 escores foi 0,821. | [Escores](data/processed/dea_scores.csv) · [Fronteira](outputs/figures/fig_frontier_scatter.png) |
| Metafronteira | Brinquedos forma um cluster unitário. Sem pares para comparação interna, seu escore no cluster é 1 por convenção. | [Razão de hiato tecnológico](outputs/tables/tab_metafrontier_tgr.csv) |
| Malmquist original | O índice da etapa 10 preserva a razão invertida. Para análise, consulte a [reestimativa global](docs/malmquist-global.csv) e a [auditoria](verificacao/transicoes.md). | [Índices e componentes](data/processed/malmquist_results.csv) |
| Segundo estágio | Regressão truncada com 2.000 replicações de bootstrap. Os coeficientes representam associações condicionais. | [Estimativas e intervalos](outputs/tables/tab_simar_wilson.csv) |

A [classificação ambiental](outputs/tables/tabela_anexo_classificacao_ambiental.md) complementa a análise. A classificação por atividade não mede diretamente emissões ou impactos de cada estabelecimento.

## Reprodução

**Ressalva sobre o segundo estágio.** A nova execução manteve os sinais e as classificações de significância da regressão, mas os coeficientes e os intervalos diferiram dos arquivados. Consulte a [comparação das duas versões](verificacao/README.md) antes de citar valores. Os dados do painel e os escores DEA foram reproduzidos.

Use Python 3.13 a partir da raiz. A verificação dos arquivos publicados usa apenas a biblioteca padrão.

```sh
python3 scripts/publicar.py --check
python3 scripts/acervo.py --check
python3 -m unittest discover -s tests -v
python3 -m http.server 8000 --bind 127.0.0.1 --directory docs
```

Abra [localhost](http://127.0.0.1:8000/). O botão **Baixar CSV** exporta os 11 indicadores e o ICMS do modelo para todos os anos do subsetor escolhido. Sem filtro, exporta as 137 linhas. O arquivo usa ponto e vírgula e vírgula decimal. Na exportação, `malmquist` corresponde ao cálculo histórico e `malmquist_global` à etapa 12.

Para recalcular a partir dos insumos arquivados, instale [uv](https://docs.astral.sh/uv/) e execute em outro terminal.

```sh
uv venv --python 3.13
uv pip install -r requirements.txt
.venv/bin/python scripts/reproduzir.py .repro/rapida --rapido
.venv/bin/python scripts/12_malmquist_global.py .repro/global --dados .repro/rapida/data/processed
.venv/bin/python scripts/auditar_transicoes.py .repro/auditoria --check
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python scripts/reproduzir.py .repro/completa
```

Cada execução exige uma pasta nova. O modo rápido executa as etapas 06 a 10. O completo inclui a etapa 11, que pode levar vários minutos. Os dois comparam os seis CSVs processados por chave, com tolerâncias relativa de 10⁻⁶ e absoluta de 10⁻⁷. Tabelas, figuras e logs ficam na pasta escolhida. O processo não sobrescreve os arquivos da pesquisa.

A reprodução começa nos [extratos arquivados](data/raw/), sem consultar APIs. As taxas anuais de câmbio foram recuperadas pela razão entre CAPEX em reais e em dólares no painel original. A execução direta da etapa 06 consulta o Banco Central e pode produzir diferenças. Os scripts 00 a 04 documentam a exploração e a coleta. As planilhas originais e os relatórios estão em [DADOS](DADOS/).

### Verificar o site e gerar o PDF

Com o servidor local acima ativo, execute os comandos a seguir. A apresentação em HTML e o PDF compartilham texto e gráficos. A impressão usa as fontes locais e o formato 16∶9. O mesmo comando gera a prévia [apresentacao.png](docs/apresentacao.png) a partir da primeira tela.

```sh
uv pip install playwright
.venv/bin/playwright install chromium
.venv/bin/python tests/browser.py http://127.0.0.1:8000/
.venv/bin/python scripts/exportar_pdf.py
```

## Pesquisa e continuidade com IA

O [guia de consulta](PESQUISA.md) indica quais arquivos abrir para conferir um resultado, localizar uma referência ou retomar a redação. O [índice do acervo](ACERVO.md) associa as obras aos textos pesquisáveis. O [documento mestre](DOCUMENTO_MESTRE_TCC.md) contém registros de versões e decisões de trabalho. Consulte a metodologia e as tabelas correspondentes antes de citar uma conclusão.

Os textos e referências de terceiros mantêm sua autoria original. A presença de uma obra no acervo não concede licença para redistribuição.
