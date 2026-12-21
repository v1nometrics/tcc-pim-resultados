# Eficiência relativa no Polo Industrial de Manaus

**Como os subsetores industriais da Zona Franca de Manaus combinam investimento e incentivos estaduais para gerar faturamento e emprego?**

Este repositório reúne dados, código e materiais do trabalho de conclusão de curso de **Vinícius Torres Nóbrega Gomes**, em Ciências Econômicas na Universidade Federal da Paraíba, sob orientação do Prof. Dr. Aléssio Tony Cavalcanti de Almeida.

[Explorar o painel interativo](https://v1nometrics.github.io/tcc-pim-resultados/) · [Ler a metodologia](TCC%20ESCRITO%20%28PDF%29/DOCX%29/METODOLOGIA_ZFM_TCC1.pdf) · [Consultar o acervo](ACERVO.md) · [Reproduzir os cálculos](#reprodução)

[![Painel do Polo Industrial de Manaus com os escores de eficiência dos 23 subsetores](docs/painel-1340.png)](https://v1nometrics.github.io/tcc-pim-resultados/)

A capa mostra a eficiência média de cada subsetor. Selecione uma linha para abrir a série anual e alterne entre as 137 observações e as 23 médias na visualização dos clusters.

## Do TCC ao artigo

O [estudo no portfólio](https://v1torres.dev/pt-BR/lab/tcc-pim) apresenta a revisão metodológica. No TCC, o Malmquist com fronteiras contemporâneas cobriu 91 das 114 transições (M = 0,834, média geométrica das médias geométricas por subsetor). Com a fronteira global, o artigo recuperou as 114 transições (M = 1,016). A regressão de segundo estágio pertence ao TCC e foi retirada do artigo.

O [arquivo complementar](docs/pesquisa.json) preserva as coordenadas da projeção e os índices agregados do artigo publicados no portfólio (v1dev, revisão `ae1ea6a`, arquivos `pim-obs.json` e `pim-dea.json`). O CSV exportado pelo painel continua vinculado ao TCC. Os scripts deste repositório não reestimam a fronteira global.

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
| K-means | Os cinco critérios divergiram. A silhueta selecionou três grupos, com 1, 16 e 6 subsetores. Brinquedos ficou isolado. | [Validação](outputs/tables/tab_kmeans_validation.csv) · [Grupos](data/processed/subsetor_cluster_map.csv) |
| DEA-VRS | A fronteira anual compara faturamento e emprego dados o CAPEX e o ICMS restituído. A média simples dos 137 escores foi 0,821. | [Escores](data/processed/dea_scores.csv) · [Fronteira](outputs/figures/fig_frontier_scatter.png) |
| Metafronteira | O grupo unitário recebe eficiência de grupo igual a 1 por convenção do código. Não há comparação interna nesse grupo. | [Razão de hiato tecnológico](outputs/tables/tab_metafrontier_tgr.csv) |
| Malmquist | Há 91 estimativas em 114 pares de anos consecutivos. A composição varia por período. Valores ausentes ficam fora da média geométrica. | [Índices e componentes](data/processed/malmquist_results.csv) |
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

Abra [localhost](http://127.0.0.1:8000/). O botão **Baixar CSV** exporta os seis indicadores para todos os anos do subsetor escolhido. Sem filtro, exporta as 137 linhas. O arquivo usa ponto e vírgula e vírgula decimal.

Para recalcular a partir dos insumos arquivados, instale [uv](https://docs.astral.sh/uv/) e execute em outro terminal.

```sh
uv venv --python 3.13
uv pip install -r requirements.txt
.venv/bin/python scripts/reproduzir.py .repro/rapida --rapido
.venv/bin/python scripts/reproduzir.py .repro/completa
```

Cada execução exige uma pasta nova. O modo rápido executa as etapas 06 a 10. O completo inclui a etapa 11, que pode levar vários minutos. Os dois comparam os seis CSVs processados por chave, com tolerâncias relativa de 10⁻⁶ e absoluta de 10⁻⁷. Tabelas, figuras e logs ficam na pasta escolhida. O processo não sobrescreve os arquivos da pesquisa.

A reprodução começa nos [extratos arquivados](data/raw/), sem consultar APIs. As taxas anuais de câmbio foram recuperadas pela razão entre CAPEX em reais e em dólares no painel original. A execução direta da etapa 06 consulta o Banco Central e pode produzir diferenças. Os scripts 00 a 04 documentam a exploração e a coleta. As planilhas originais e os relatórios estão em [DADOS](DADOS/).

## Pesquisa e continuidade com IA

O [guia de consulta](PESQUISA.md) indica quais arquivos abrir para conferir um resultado, localizar uma referência ou retomar a redação. O [documento mestre](DOCUMENTO_MESTRE_TCC.md) contém registros de versões e decisões de trabalho. Consulte a metodologia e as tabelas correspondentes antes de citar uma conclusão.

Os textos e referências de terceiros mantêm sua autoria original. A presença de uma obra no acervo não concede licença para redistribuição.
