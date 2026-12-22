# Incentivos fiscais no Polo Industrial de Manaus

[**Edição 2026.3**](https://v1nometrics.github.io/tcc-pim-resultados/edicao-2026-3.html) · [Arquivos e citação](https://github.com/v1nometrics/tcc-pim-resultados/releases/tag/v2026.3) · [Painel de 2021 a 2025 em CSV](docs/painel-2021-2025.csv)

Quais subsetores do polo transformam incentivos fiscais e investimento em faturamento e emprego com mais eficiência? O TCC comparou 23 subsetores entre 2018 e 2023 com a melhor prática observada entre eles. O artigo acompanhou a produtividade ao longo desses seis anos. Com os dados completos de 2024 e 2025, refiz as três perguntas do trabalho.

**Em 2024 e 2025, a eficiência técnica média ficou em 0,838, contra 0,840 em 2021–2023 no mesmo caderno. A escala continua sendo a maior parte da distância até a fronteira, 86% contra 81% no TCC. Ótico e Mineral Não Metálico seguem na fronteira do próprio cluster, mas longe da fronteira do polo.**

[Ler as respostas e os limites](pos_artigo/perguntas.md) · [Ver de onde vem a distância](https://v1torres.dev/pt-BR/lab/tcc-pim#anos-novos) · [Ver as provas e as fontes](pos_artigo/README.md)

[Ler o estudo](https://v1torres.dev/pt-BR/lab/tcc-pim) · [Consultar os dados](https://v1nometrics.github.io/tcc-pim-resultados/) · [Apresentar em tela cheia](https://v1nometrics.github.io/tcc-pim-resultados/apresentacao.html) · [Baixar a síntese em PDF](https://v1nometrics.github.io/tcc-pim-resultados/pesquisa-pim.pdf) · [Reproduzir os cálculos](#reprodução)

[![Painel de dados do Polo Industrial de Manaus com a eficiência média dos 23 subsetores](docs/painel-1340.png)](https://v1nometrics.github.io/tcc-pim-resultados/)

TCC de **Vinícius Torres Nóbrega Gomes** em Ciências Econômicas, Universidade Federal da Paraíba, 2026. Orientação do Prof. Dr. Aléssio Tony Cavalcanti de Almeida. A pesquisa compara o faturamento e o emprego gerados com o investimento e o ICMS restituído a cada subsetor entre 2018 e 2023.

## Três caminhos para ler a pesquisa

- [Compare o Eletroeletrônico com o Têxtil](https://v1torres.dev/pt-BR/lab/tcc-pim#eficiencia). Ambos atingem eficiência técnica de 1 com retornos variáveis nos seis anos. A eficiência média de escala foi de 95,9% no Têxtil e 14,5% no Eletroeletrônico. No arquivo original, a média do Eletroeletrônico cobria cinco anos e era de 13,8%. Em 2024 e 2025, os dois continuam na fronteira técnica, e a escala ainda explica a maior parte da distância. [Veja as perguntas do TCC com os anos novos](pos_artigo/perguntas.md).
- [Explore os três perfis produtivos](https://v1torres.dev/pt-BR/lab/tcc-pim#perfis). Ótico e Mineral Não Metálico atingem a fronteira do cluster em todos os anos. Diante do polo, seus escores médios são 0,383 e 0,341.
- [Acompanhe a produtividade](https://v1nometrics.github.io/tcc-pim-resultados/?indicador=malmquist_global&ano=2023#dados). Selecione um dos 23 subsetores, altere o ano, copie o link da seleção ou baixe a série completa.

## As perguntas do TCC com 2024 e 2025

- **Quanto os subsetores diferem?** Em cada ano novo, 13 dos 23 ficaram na fronteira técnica, 2 deles sem restituição de ICMS. Eletroeletrônico, Têxtil e Duas Rodas continuaram lá. Diversos saiu, e entraram Vestuário e Calçados e Produtos Alimentícios. Ótico, Químico e Mineral Não Metálico ficaram mais longe da fronteira.
- **De onde vem a distância?** A escala respondeu por 86% da distância até a fronteira CRS, contra 81% no TCC e 79% sem Brinquedos e Couros. Com 49 empregados e restituição quase nula, Brinquedos passou a ser a referência de escala de 18 dos outros 22 subsetores em 2024.
- **Os clusters continuam diferentes?** O diversificado segue cerca de 0,2 acima do intensivo em capital em eficiência técnica média. No diversificado, a fronteira do polo quase coincide com a do cluster, com TGR de 0,985 a 0,991. No intensivo em capital, o TGR foi 0,719 no TCC e passou de 0,744 para 0,789 entre 2021–2023 e 2024–2025. O investimento por trabalhador ainda separa esse cluster. O ICMS restituído de Brinquedos, que o isolava, caiu de 0,839 do faturamento para 0,0003. [Os perfis e os níveis por cluster](pos_artigo/perguntas.md#os-grupos-com-2024-e-2025).
- **A produtividade cresceu?** [Mantendo uma só fronteira em 2021–2025](https://v1nometrics.github.io/tcc-pim-resultados/revisoes.html#extensao), o ganho por transição passou de 3,26% para 10,45% entre biênios. Só 11 dos 23 subsetores melhoraram o próprio ritmo. [Testei a retirada de cada um e das 253 duplas](pos_artigo/ritmo.md). Com a fronteira fixa, só a dupla Brinquedos e Couros inverte a comparação ao sair da média.

Os clusters são os do TCC, e as respostas descrevem o que aconteceu sem atribuí-lo à política. [A nota](pos_artigo/perguntas.md) registra o protocolo, a verificação independente e os limites.

## Do TCC ao artigo e à conferência dos cálculos

**O índice global reproduzido é 1,016, um ganho médio de 1,6% por transição.** A [etapa 12](scripts/12_malmquist_global.py) reestima as fronteiras a partir dos insumos e produtos. Na reprodução histórica, os 45 valores da tabela 4 do artigo coincidem a três casas decimais. Os [114 pares anuais](docs/malmquist-global.csv) incluem os componentes da produtividade.

Refiz os cálculos com frações exatas e [verificação da solução e de seu limite](pos_artigo/resultados/certificados.jsonl). O Malmquist global passou de 1,016209 a 1,016234 e algumas parcelas da [tabela 4](pos_artigo/resultados/tabela4.csv) mudaram. Na [DEA anual](pos_artigo/resultados/auditoria.csv), cinco subsetores ficaram na fronteira em todos os anos. Brinquedos saiu da lista. Em 2023, [uma combinação de Têxtil e Naval](https://v1nometrics.github.io/tcc-pim-resultados/revisoes.html#prova-brinquedos) já basta para refutar o escore 1.

O TCC registrou 0,834 em 91 pares. A [auditoria das transições](verificacao/transicoes.md) encontrou uma razão invertida no cálculo da mudança tecnológica da etapa 10. Corrigindo só essa razão, o índice já passa a 1,007. Com a fronteira global nos mesmos pares, resulta em 0,978. A diferença entre o TCC e o artigo envolve fórmula, fronteira e cobertura. O código e os valores históricos continuam disponíveis para conferência.

O [estudo](https://v1torres.dev/pt-BR/lab/tcc-pim) interpreta a pesquisa em português, inglês e espanhol. O [painel](https://v1nometrics.github.io/tcc-pim-resultados/) abre no recálculo. Troque a versão para [consultar os números do TCC e do artigo](https://v1nometrics.github.io/tcc-pim-resultados/?base=arquivo#dados). Cada indicador inclui uma ligação ao capítulo correspondente. O [arquivo complementar](docs/pesquisa.json) preserva as coordenadas da projeção e os índices históricos por período do portfólio (v1dev, revisão `ae1ea6a`), com as médias dos três clusters da etapa 12. O [guia de consulta](PESQUISA.md) identifica as versões, divergências e fontes para cada medida.

**Quanto depende de quem ficou no mesmo grupo?** Para o Ótico, o TGR de 0,383 foi o menor entre 15.504 quintetos de pares possíveis. Para o Químico, o grupo real ficou perto da média das alternativas. O [experimento](https://v1nometrics.github.io/tcc-pim-resultados/revisoes.html#grupos) permite escolher os seis subsetores e localizar cada divisão no conjunto de 54.264. A [nota de método](pos_artigo/grupos.md) explica por que essa posição não mede significância estatística.

## Quanto os resultados dependem da edição da SUFRAMA

**O referencial pode mudar mesmo quando os dados do subsetor permanecem iguais.** Reconstituí as tabelas de 33 cadernos distintos, de dezembro de 2023 a outubro de 2026. A [nota de pesquisa](pos_artigo/README.md) acompanha uma revisão, testa explicações alternativas e mostra o que se repete fora de 2023.

- [O salto de Couros](https://v1nometrics.github.io/tcc-pim-resultados/revisoes.html#edicoes) aparece entre outubro e novembro de 2024. O total de ICMS de 2023 permaneceu igual. Uma única célula, o ICMS de Diversos, basta para reproduzir o salto numa simulação. A SUFRAMA publica as tabelas. Os escores são cálculos desta pesquisa.
- [Uma hipótese que falhou](https://v1nometrics.github.io/tcc-pim-resultados/revisoes.html#blocos) associava grandes mudanças a revisões que se compensavam. Fora de 2023 e das quatro datas de origem, ela não capturou nenhuma das sete mudanças acima de um ponto. Uma [verificação por limites](https://v1nometrics.github.io/tcc-pim-resultados/revisoes.html#triagem) permite descartar variações dessa magnitude em 1.898 de 2.112 comparações com linha própria intacta e tabela revista.
- [Os mesmos 92 pares de 2019 a 2023](https://v1nometrics.github.io/tcc-pim-resultados/revisoes.html#produtividade) indicam −0,93% ou +1,94% por transição, conforme a edição usada para estimar a fronteira global. A mudança de janela impede comparar esses ritmos diretamente com os +6,8% de 2021 a 2025.
- [Quem entra na conta do emprego?](https://v1nometrics.github.io/tcc-pim-resultados/revisoes.html#emprego) Incluir temporários e terceirizados só em 2023 inverte a comparação dos ritmos. A troca é simulada. [Os dados e a prova](pos_artigo/ocupacao/README.md) mostram por que é importante manter a definição ao longo do tempo.
- [Uma verba hipotética do mesmo tamanho](https://v1nometrics.github.io/tcc-pim-resultados/revisoes.html#rateio), distribuída de quatro formas, leva a médias entre 75,79% e 91,31%. A [prova com três unidades](pos_artigo/rateio.md) explica por que o rateio pelo faturamento não pode reduzir a eficiência VRS anual nas condições descritas. O teste fiscal do artigo exige reconferência.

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

¹ Bilhões de reais a preços médios de 2023. O investimento produtivo é a média mensal. ² Pessoas ocupadas, média mensal. [Tabela original](outputs/tables/tab_media_ano.csv) · [Base por subsetor e ano](data/processed/painel_com_cluster.csv).

A amostra tem **137 observações de 23 subsetores**. O caderno não identifica o ICMS de Couros e Similares em 2018. Bens de Informática está agregado a Eletroeletrônico. O ICMS restituído aproxima o incentivo estadual. A análise não permite atribuir mudanças de emprego ou faturamento à política fiscal.

## Como ler os resultados

| Etapa | Interpretação e limites | Evidência |
| --- | --- | --- |
| K-means | Os cinco critérios divergiram. A silhueta selecionou três clusters, com 1, 16 e 6 subsetores. Brinquedos ficou isolado. | [Validação](outputs/tables/tab_kmeans_validation.csv) · [Clusters](data/processed/subsetor_cluster_map.csv) |
| DEA-VRS | A fronteira anual compara faturamento e emprego dados o investimento produtivo médio mensal e o ICMS restituído. A média dos 137 escores foi 0,821 no arquivo e 0,820 no recálculo. Com peso igual por subsetor, passou de 0,818 a 0,817. | [Arquivo](data/processed/dea_scores.csv) · [Recálculo](pos_artigo/resultados/auditoria.csv) |
| Metafronteira | Brinquedos forma um cluster unitário. Sem pares para comparação interna, seu escore no cluster é 1 por convenção. | [Razão de hiato tecnológico](pos_artigo/resultados/subsetores.csv) |
| Malmquist original | O índice da etapa 10 preserva a razão invertida. Para análise, consulte a [reestimativa global](pos_artigo/resultados/pares.csv) e a [auditoria](verificacao/transicoes.md). | [Índices e componentes](data/processed/malmquist_results.csv) |
| Segundo estágio | Regressão truncada com 2.000 replicações de bootstrap. Os coeficientes representam associações condicionais. | [Estimativas e intervalos](outputs/tables/tab_simar_wilson.csv) |

A [classificação ambiental](outputs/tables/tabela_anexo_classificacao_ambiental.md) complementa a análise. A classificação por atividade não mede diretamente emissões ou impactos de cada estabelecimento.

## Reprodução

**Ressalva sobre o segundo estágio.** A nova execução manteve os sinais e as classificações de significância da regressão, mas os coeficientes e os intervalos diferiram dos arquivados. Consulte a [comparação das duas versões](verificacao/README.md) antes de citar valores. Essa comparação diz respeito aos escores históricos. O recálculo não inclui uma nova regressão.

Use Python 3.13 a partir da raiz. A verificação dos arquivos publicados usa apenas a biblioteca padrão.

```sh
python3 -m pos_artigo --provas
python3 -m pos_artigo --check
python3 -m pos_artigo.pacote --check
python3 scripts/publicar.py --check
python3 scripts/acervo.py --check
python3 -m unittest discover -s tests -v
python3 -m http.server 8000 --bind 127.0.0.1 --directory docs
```

Abra [localhost](http://127.0.0.1:8000/). O botão **Baixar CSV** exporta os 11 indicadores e o ICMS do modelo para todos os anos do subsetor escolhido. Sem filtro, exporta as 137 linhas. O arquivo usa ponto e vírgula e vírgula decimal. Na exportação, `malmquist` corresponde ao cálculo histórico e `malmquist_global` ao recálculo ou à etapa 12, conforme a versão selecionada.

O [pacote de reprodução da nota](https://v1nometrics.github.io/tcc-pim-resultados/reproducao-pim.zip) inclui dados tabulados, código, testes e provas. Pode ser verificado offline, sem instalar dependências. A [coleta opcional](pos_artigo/README.md#reproduzir) confere os cadernos de origem, o IPCA e a PTAX.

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

### Verificar o site e gerar os dois PDFs

Com o servidor local acima ativo, execute os comandos a seguir. A apresentação em HTML e o PDF compartilham texto e gráficos. A impressão usa as fontes locais e o formato 16∶9. O mesmo comando gera a prévia [apresentacao.png](docs/apresentacao.png) a partir da primeira tela. A [nota de pesquisa](docs/revisoes.pdf) tem quatorze páginas A4 e uma versão de leitura sem JavaScript na [página interativa](https://v1nometrics.github.io/tcc-pim-resultados/revisoes.html).

```sh
uv pip install playwright
.venv/bin/playwright install chromium
.venv/bin/python tests/browser.py http://127.0.0.1:8000/
.venv/bin/python scripts/exportar_pdf.py
.venv/bin/python tests/revisoes_browser.py http://127.0.0.1:8000/
.venv/bin/python scripts/exportar_nota.py --url http://127.0.0.1:8000/revisoes.html
```

## Pesquisa e continuidade com IA

O [guia de consulta](PESQUISA.md) indica quais arquivos abrir para conferir um resultado, localizar uma referência ou retomar a redação. O [índice do acervo](ACERVO.md) associa as obras aos textos pesquisáveis. O [documento mestre](DOCUMENTO_MESTRE_TCC.md) contém registros de versões e decisões de trabalho. Consulte a metodologia e as tabelas correspondentes antes de citar uma conclusão.

Os textos e referências de terceiros mantêm sua autoria original. A presença de uma obra no acervo não concede licença para redistribuição.
