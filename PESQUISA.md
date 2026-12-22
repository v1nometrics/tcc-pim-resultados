# Guia de consulta da pesquisa

## Identificar a versão antes de citar

A [síntese visual](docs/pesquisa-pim.pdf) apresenta os achados do TCC e a revisão do artigo. O [painel](https://v1nometrics.github.io/tcc-pim-resultados/) permite conferir os subsetores. Para análises com IA, identifique o documento, a tabela, a população e a regra de agregação. Não trate os resultados de versões diferentes como uma única estimação.

| Medida | Leitura dos dados |
| --- | --- |
| Eficiência técnica VRS | A média das médias dos 23 subsetores é 81,8%. A média das 137 observações é 82,1%. Couros e Similares tem cinco anos. |
| Escala | A tabela 7 do TCC e o anexo B do artigo registram 0,138 para Eletroeletrônico (cinco escores). O CRS de 2020 está ausente no arquivo histórico. A reescala da etapa 12 recupera o escore de 2020 (0,176). Com seis anos, a média de escala fica em 0,145 (VRS igual a 1). |
| Hiato tecnológico | A tabela 7 do TCC (p. 45), o anexo B do artigo e a [base anual](data/processed/dea_scores.csv) coincidem. Isqueiros, Canetas e Barbeadores tem TGR médio de 0,962 e Relojoeiro, de 0,985. O TGR médio do cluster intensivo nos 36 registros é 0,71942 (0,720 no texto do artigo). |
| Tratamento dos dados | A seção 4.3 do TCC descreve winsorização. A seção 4.1 do artigo a descarta. A [etapa 09](scripts/09_dea_vrs.py) usa a base processada sem aparar os extremos. |
| Segmentação | A seção 4.2 do artigo menciona padronização no painel empilhado. Na [etapa 08](scripts/08_kmeans_cluster.py), o algoritmo padroniza 23 médias por subsetor, atribuindo um perfil fixo para o período. |
| Insumo fiscal | Os R$ 13,24 bilhões da estimação de 2023 antecedem a revisão da SUFRAMA citada na tabela 1 do artigo (R$ 13,62 bilhões). Madeireiro em 2023 tem zero observado e R$ 1 na estimação. A exportação do painel informa ambos. |
| Malmquist | Use a [auditoria](verificacao/transicoes.md) para distinguir as 91 transições originais das 114 globais. O script 10 é histórico. A etapa 12 reestima os resultados da tabela 4 do artigo. |
| Segundo estágio | A regressão pertence ao TCC. O artigo a retirou por problemas de separabilidade. Verifique a [sensibilidade dos coeficientes](verificacao/README.md) ao retomar a análise. |

No painel, os clusters 0, 1 e 2 seguem o TCC. No CSV global, os clusters 1, 2 e 3 seguem o artigo, na mesma ordem (Brinquedos, diversificado e intensivo em capital).

## Retomar o trabalho

1. Abra o [documento mestre](DOCUMENTO_MESTRE_TCC.md) para localizar a etapa e as pendências de orientação. Registre a versão da base utilizada.
2. Confira o [texto metodológico](TCC%20ESCRITO%20%28PDF%29/DOCX%29/METODOLOGIA_ZFM_TCC1.txt) e a [versão diagramada](TCC%20ESCRITO%20%28PDF%29/DOCX%29/METODOLOGIA_ZFM_TCC1.pdf). O texto extraído facilita buscas. Equações e paginação devem ser conferidas no PDF.
3. Para continuar com um assistente, use o [prompt inicial](prompts/claude_prompt_inicial_tcc_master_brain.md), as [instruções de revisão](.claude/skills/tcc-master-brain/SKILL.md) e o [índice das obras](ACERVO.md). O índice associa cada texto pesquisável ao PDF correspondente.
4. Trate o [relatório exploratório](deep-research-report-clean.md) como roteiro de busca. Confira citações no original e registre autor, obra e página.

## Rastrear um número

| Pergunta | Arquivo de entrada | Script | Resultado |
| --- | --- | --- | --- |
| Como os valores foram deflacionados? | [Deflatores](data/raw/deflator_anual_2023.csv) | [06](scripts/06_build_panel.py) | [Painel](data/processed/painel_subsetor_ano.csv) |
| Qual era o emprego em cada ano? | [Emprego](data/raw/suframa_emprego_subsetor.csv) | [07](scripts/07_descriptive_stats.py) | [Totais anuais](outputs/tables/tab_media_ano.csv) |
| Como se formaram os clusters? | [Painel](data/processed/painel_subsetor_ano.csv) | [08](scripts/08_kmeans_cluster.py) | [Estabilidade](outputs/tables/tab_bootstrap_stability.csv) |
| Quais subsetores atingiram a fronteira? | [Painel agrupado](data/processed/painel_com_cluster.csv) | [09](scripts/09_dea_vrs.py) | [DEA](data/processed/dea_scores.csv) |
| Qual era o cálculo histórico? | [Painel agrupado](data/processed/painel_com_cluster.csv) | [10](scripts/10_malmquist.py) | [Malmquist](data/processed/malmquist_results.csv) |
| Quais associações foram estimadas? | [DEA](data/processed/dea_scores.csv) | [11](scripts/11_simar_wilson.py) | [Regressão](outputs/tables/tab_simar_wilson.csv) |
| Qual a produtividade global? | [Painel agrupado](data/processed/painel_com_cluster.csv) | [12](scripts/12_malmquist_global.py) | [114 transições](docs/malmquist-global.csv) |
| Por que o sinal mudou? | [Índices originais](data/processed/malmquist_results.csv) | [Auditoria](scripts/auditar_transicoes.py) | [Conferência das razões e da cobertura](verificacao/transicoes.md) |

Cruze os dados por `subsetor` e `ano`. Para Malmquist, `t` é o ano inicial e `t1` é o final. No painel interativo o índice aparece no ano final. O valor nulo indica ausência de comparação disponível. Preserve essa distinção ao agregar.

## Atualizar sem perder evidência

- Para experimentar outra especificação, use uma pasta nova com o [reprodutor](scripts/reproduzir.py). Compare os logs antes de substituir uma base.
- Ao reestimar o índice global, compare `malmquist_global.csv` da nova execução com `docs/malmquist-global.csv`. O painel lê esse último arquivo.
- Após revisar alterações nos CSVs, execute `python3 scripts/publicar.py` para atualizar o JSON público. O gerador confere cobertura, chaves, clusters, escores e decomposição de Malmquist. Uma nova janela temporal exige revisar esses critérios e os textos do painel.
- Ao adicionar referências, mantenha o mesmo nome de base nos pares PDF/TXT. Execute `python3 scripts/acervo.py` para renovar o índice.
- A publicação do GitHub Pages usa apenas a pasta [docs](docs/). O restante do repositório também é público. Não inclua dados pessoais de participantes, credenciais ou anotações confidenciais.
