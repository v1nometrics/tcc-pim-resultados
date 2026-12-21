# Guia de consulta da pesquisa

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
| Como se formaram os grupos? | [Painel](data/processed/painel_subsetor_ano.csv) | [08](scripts/08_kmeans_cluster.py) | [Estabilidade](outputs/tables/tab_bootstrap_stability.csv) |
| Quais subsetores atingiram a fronteira? | [Painel agrupado](data/processed/painel_com_cluster.csv) | [09](scripts/09_dea_vrs.py) | [DEA](data/processed/dea_scores.csv) |
| Como a produtividade mudou? | [Painel agrupado](data/processed/painel_com_cluster.csv) | [10](scripts/10_malmquist.py) | [Malmquist](data/processed/malmquist_results.csv) |
| Quais associações foram estimadas? | [DEA](data/processed/dea_scores.csv) | [11](scripts/11_simar_wilson.py) | [Regressão](outputs/tables/tab_simar_wilson.csv) |

Cruze os dados por `subsetor` e `ano`. Para Malmquist, `t` é o ano inicial e `t1` é o final. No painel interativo o índice aparece no ano final. O valor nulo indica ausência de comparação disponível. Preserve essa distinção ao agregar.

## Atualizar sem perder evidência

- Para experimentar outra especificação, use uma pasta nova com o [reprodutor](scripts/reproduzir.py). Compare os logs antes de substituir uma base.
- Após revisar alterações nos CSVs, execute `python3 scripts/publicar.py` para atualizar o JSON público. O gerador confere cobertura, chaves, grupos, escores e decomposição de Malmquist. Uma nova janela temporal exige revisar esses critérios e os textos do painel.
- Ao adicionar referências, mantenha o mesmo nome de base nos pares PDF/TXT. Execute `python3 scripts/acervo.py` para renovar o índice.
- A publicação do GitHub Pages usa apenas a pasta [docs](docs/). O restante do repositório também é público. Não inclua dados pessoais de participantes, credenciais ou anotações confidenciais.
