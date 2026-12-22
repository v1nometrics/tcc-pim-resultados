# Guia de consulta da pesquisa

## Edição 2026.3 · 22 de dezembro de 2026

[Registro e referência](https://v1nometrics.github.io/tcc-pim-resultados/edicao-2026-3.html) · [Arquivos da edição](https://github.com/v1nometrics/tcc-pim-resultados/releases/tag/v2026.3) · [Citação para gestores bibliográficos](CITATION.cff) · [Edição 2026.2](https://github.com/v1nometrics/tcc-pim-resultados/releases/tag/v2026.2) · [Edição 2026.1](https://github.com/v1nometrics/tcc-pim-resultados/releases/tag/v2026.1)

A numeração identifica o ano de publicação e a ordem da edição naquele ano. O número do caderno da SUFRAMA identifica a fonte. Por exemplo, a edição 2026.3 da pesquisa usa o caderno de outubro de 2026 para estudar a produtividade, as perguntas de eficiência do TCC e a diferença entre os grupos até 2025.

Cada nova edição deve descrever o que mudou, distinguir alterações na fonte e no método, registrar os anos completos, atualizar os metadados de citação e distribuir os arquivos com seus hashes. Preserve as tags anteriores. A 2026.2 manteve os dados e os PDFs da 2026.1 e acrescentou as [perguntas do TCC com 2024 e 2025](pos_artigo/perguntas.md). A 2026.3 mantém tudo isso e acrescenta [os grupos com 2024 e 2025](pos_artigo/perguntas.md#os-grupos-com-2024-e-2025). Para conferir esta entrega, na tag `v2026.3` execute `python3 scripts/edicao_2026_3.py --check`. Para as anteriores, use as tags `v2026.2` e `v2026.1` com `scripts/edicao_2026_2.py` e `scripts/edicao_2026_1.py`. O CSV da extensão junta os insumos e produtos do caderno de outubro de 2026 aos escores de `pos_artigo/resultados/extensao.csv` pela chave subsetor e ano. O CSV das perguntas reproduz `pos_artigo/resultados/perguntas.csv`, e o dos perfis, `pos_artigo/resultados/perguntas_perfis.csv`.

## Identificar a versão antes de citar

A [síntese visual](docs/pesquisa-pim.pdf) apresenta os achados do TCC e a revisão do artigo. O [painel](https://v1nometrics.github.io/tcc-pim-resultados/) permite conferir os subsetores. Para análises com IA, identifique o documento, a tabela, a população e a regra de agregação. Não trate os resultados de versões diferentes como uma única estimação.

A [nota posterior](pos_artigo/README.md) faz duas coisas distintas. Primeiro, refaz os cálculos sobre os mesmos dados do trabalho. Depois, altera a edição dos dados. Na primeira comparação, o modelo histórico preserva o R$ 1 em Madeireiro. Na segunda, o zero observado permanece zero. Os escores são estimativas da pesquisa.

| Versão | Como citar ou reproduzir |
| --- | --- |
| TCC | Use as tabelas arquivadas e as etapas 09 e 10. Informe as lacunas e a razão invertida no Malmquist. |
| Artigo | Use a versão efetivamente lida e a etapa 12 para a tabela 4. A reprodução histórica confere as 45 células a três casas. |
| Mesma base, nova solução | Consulte [os escores lado a lado](pos_artigo/resultados/auditoria.csv) e [a decomposição](pos_artigo/resultados/tabela4.csv). Esta é a leitura padrão do painel. |
| Nova edição | Identifique o ano do dado, a data do caderno, o universo e a referência, própria ou conjunta. Veja o [manifesto](pos_artigo/dados/fontes.csv). |
| Simulação | Informe quais linhas ou células foram trocadas. A conta com só o ICMS de Diversos alterado não fecha o total da tabela oficial. O [experimento com compensação](pos_artigo/resultados/simulacao.csv) conserva o total. |

## O que se mantém e o que muda

| Medida | Leitura dos dados |
| --- | --- |
| Eficiência técnica VRS | Com o mesmo peso para cada subsetor, 81,8% no arquivo e 81,7% no recálculo. Nas 137 observações, 82,1% e 82,0%. Em Brinquedos, 2023 passa de 1 a 0,863. Há 67 casos de VRS igual a 1 no recálculo. |
| Escala | A tabela 7 do TCC e o anexo B do artigo registram 0,138 para Eletroeletrônico (cinco escores). O CRS de 2020 está ausente no arquivo histórico. A reescala da etapa 12 recupera o escore de 2020 (0,176). Com seis anos, a média de escala fica em 0,145 (VRS igual a 1). O CRS de Duas Rodas em 2022 cai de 0,146 para 0,098. |
| Hiato tecnológico | A tabela 7 do TCC (p. 45), o anexo B do artigo e a [base anual](data/processed/dea_scores.csv) coincidem. Isqueiros, Canetas e Barbeadores tem TGR médio de 0,962 e Relojoeiro, de 0,985. O TGR médio do cluster intensivo nos 36 registros é 0,71942 (0,720 no texto do artigo). |
| Grupos e anos | Ao reunir os anos tanto para o polo quanto para o grupo intensivo em capital, o TGR médio passa de 0,719421 para 0,743725. A [conferência](pos_artigo/grupos.md) distingue a conta que reproduz 0,784 no manuscrito e testa 54.264 divisões com os tamanhos anuais preservados. |
| Tratamento dos dados | A seção 4.3 do TCC descreve winsorização. A seção 4.1 do artigo a descarta. A [etapa 09](scripts/09_dea_vrs.py) usa a base processada sem aparar os extremos. |
| Segmentação | A seção 4.2 do artigo menciona padronização no painel empilhado. Na [etapa 08](scripts/08_kmeans_cluster.py), o algoritmo padroniza 23 médias por subsetor, atribuindo um perfil fixo para o período. |
| Insumo fiscal | Os R$ 13,24 bilhões da estimação de 2023 antecedem a revisão da SUFRAMA citada na tabela 1 do artigo (R$ 13,62 bilhões). Madeireiro em 2023 tem zero observado e R$ 1 na estimação. O campo `icms_modelo` no CSV distingue os dois. A [conferência](pos_artigo/dados/conferencia.csv) separa o total publicado e as exclusões em cada caderno. |
| Malmquist | Use a [auditoria](verificacao/transicoes.md) para distinguir as 91 transições originais das 114 globais. O script 10 é histórico. A etapa 12 reestima os resultados da tabela 4 do artigo. A verificação racional muda o índice de 1,016209 a 1,016234. Não transplante a decomposição histórica para a série nova. |
| Depois de 2023 | A [extensão a 2025](pos_artigo/ritmo.md) usa a mesma referência global para os dois biênios. Registre a edição e o tratamento do zero. Retirar duas trajetórias só da média preserva os escores dos demais. Retirá-las da fronteira também exige reavaliá-los. |
| Perguntas do TCC até 2025 | As [respostas com 2024 e 2025](pos_artigo/perguntas.md) usam fronteiras anuais e os grupos fixos do TCC no caderno de outubro de 2026. Compare 2021–2023 com 2024–2025 dentro dessa edição. Madeireiro e Couros não têm restituição nos anos novos e só se comparam entre si. A queda da escala média depende de Brinquedos como referência. |
| Grupos até 2025 | Os [grupos com 2024 e 2025](pos_artigo/perguntas.md#os-grupos-com-2024-e-2025) continuam os do TCC. Compare os níveis de eficiência dentro do grupo, TGR e escala, não só as parcelas: a parcela entre grupos do intensivo em capital cai de 23,4% para 11,2% com Brinquedos e Couros e fica em 19,2% sem eles. Os perfis usam duas das três razões do k-means. Não trate isso como reclassificação. |
| Sensibilidade do insumo fiscal | A [nota de rateio](pos_artigo/rateio.md) prova a direção esperada mantendo a base anual. Não use a queda de 0,821 a 0,820 como evidência de robustez. Os [pesos descritivos antigos](pos_artigo/resultados/pesos_rateio.csv) diferem dos da base final, sem comprovação de uso no artigo. |
| Segundo estágio | A regressão pertence ao TCC. O artigo a retirou por problemas de separabilidade. Verifique a [sensibilidade dos coeficientes](verificacao/README.md) ao retomar a análise. |

No painel, os clusters 0, 1 e 2 seguem o TCC. No CSV global, os clusters 1, 2 e 3 seguem o artigo, na mesma ordem (Brinquedos, diversificado e intensivo em capital).

## De onde vêm os R$ 34,28 bilhões de 2023

Na coluna de 2023 das informações adicionais da [Prestação de Contas do Presidente da República de 2025, pp. 6, 8 e 9](https://www.gov.br/cgu/pt-br/assuntos/auditoria-e-fiscalizacao/avaliacao-da-gestao-dos-administradores/prestacao-de-contas-do-presidente-da-republica/2025/PCPR2025InformaesAdicionais.pdf#page=9), li a linha **Zona Franca de Manaus** em três tributos. Os valores do Imposto de Importação (R$ 4.169.383.576), do [IPI interno](https://www.gov.br/cgu/pt-br/assuntos/auditoria-e-fiscalizacao/avaliacao-da-gestao-dos-administradores/prestacao-de-contas-do-presidente-da-republica/2025/PCPR2025InformaesAdicionais.pdf#page=11) (R$ 12.455.214.069) e do [IPI vinculado à importação](https://www.gov.br/cgu/pt-br/assuntos/auditoria-e-fiscalizacao/avaliacao-da-gestao-dos-administradores/prestacao-de-contas-do-presidente-da-republica/2025/PCPR2025InformaesAdicionais.pdf#page=12) (R$ 4.034.619.530) somam R$ 20.659.217.175. Esse recorte federal cobre a ZFM. A restituição de ICMS a seguir se refere às indústrias do PIM.

| ICMS de 2023 em reais | Total do caderno | Linha de Limpeza | Após exclusão |
| --- | ---: | ---: | ---: |
| [Dezembro de 2023, p. 107 do PDF](https://www.gov.br/suframa/pt-br/centrais-de-conteudo/indicadores/2023/CADERNO_INDICADORES_JANEIRO_DEZEMBRO_2023__Gerado_em_20.02.2024_.pdf#page=107) | 13.240.248.317 | 1.354.301 | 13.238.894.016 |
| [Agosto de 2026, p. 104 do PDF](https://www.gov.br/suframa/pt-br/centrais-de-conteudo/indicadores/2026/caderno_indicadores_janeiro_agosto_2026___07-10-2026.pdf#page=104) | 13.620.083.359 | 1.354.290 | 13.618.729.069 |

Para dimensionar os benefícios da tabela 1 do artigo, somei os três itens federais e o ICMS total da segunda linha. São **R$ 34.279.300.534**, cerca de 0,31% do [PIB de 2023 a preços correntes, de R$ 10.943.345 milhões (IBGE, tabela 6, ODS)](https://ftp.ibge.gov.br/Contas_Nacionais/Sistema_de_Contas_Nacionais/2023/tabelas_ods/sinoticas/tab06.ods). A soma descritiva combina universos diferentes. Ela não mede custo líquido, retorno social nem a receita que seria arrecadada sem o regime.

Para estimar a eficiência em 2023, parti da **primeira linha após a exclusão**. A convenção de R$ 1 em Madeireiro entra só no modelo histórico e em sua reprodução sobre a mesma base. Os testes com novas edições mantêm o zero original. Os três valores federais não entram na fronteira principal.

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
| Quais subsetores atingiram a fronteira no TCC? | [Painel agrupado](data/processed/painel_com_cluster.csv) | [09](scripts/09_dea_vrs.py) | [DEA](data/processed/dea_scores.csv) |
| Qual era o cálculo histórico? | [Painel agrupado](data/processed/painel_com_cluster.csv) | [10](scripts/10_malmquist.py) | [Malmquist](data/processed/malmquist_results.csv) |
| Quais associações foram estimadas? | [DEA](data/processed/dea_scores.csv) | [11](scripts/11_simar_wilson.py) | [Regressão](outputs/tables/tab_simar_wilson.csv) |
| Qual a produtividade global do artigo? | [Painel agrupado](data/processed/painel_com_cluster.csv) | [12](scripts/12_malmquist_global.py) | [114 transições](docs/malmquist-global.csv) |
| Por que o sinal mudou do TCC para o artigo? | [Índices originais](data/processed/malmquist_results.csv) | [Auditoria](scripts/auditar_transicoes.py) | [Conferência das razões e da cobertura](verificacao/transicoes.md) |
| Quais escores mudam ao resolver em frações? | [Painel](data/processed/painel_com_cluster.csv) | [Análise](pos_artigo/analise.py) | [Resultados por grupo](pos_artigo/resultados/grupos.csv) |
| O que mudou nos cadernos? | [35 endereços](pos_artigo/dados/fontes.csv) | [Extração](pos_artigo/extrair.py) | [168 cortes](pos_artigo/dados/conferencia.csv) · [3.863 linhas](pos_artigo/dados/cadernos.csv) |
| Por que o escore de Couros saltou? | [23 subsetores](docs/revisoes-2023.csv) | [Confronto](pos_artigo/confronto.py) | [Células](pos_artigo/resultados/celulas.csv) · [Limiares](pos_artigo/resultados/simulacao.csv) |
| O padrão se repete? | [Protocolo](pos_artigo/protocolo.md) | [Blocos](pos_artigo/blocos.py) e [limites](pos_artigo/triagem.py) | [Cortes por ano e edição](pos_artigo/resultados/cortes.csv) · [Triagem](pos_artigo/resultados/triagem.csv) |
| As perguntas do TCC valem para 2024 e 2025? | [Protocolo](pos_artigo/protocolo_perguntas.md) | [Perguntas](pos_artigo/perguntas.py) e [controle](pos_artigo/validar_perguntas.py) | [Recortes e parcelas](pos_artigo/resultados/perguntas_resumo.csv) · [Subsetores](pos_artigo/resultados/perguntas_subsetores.csv) |
| Os grupos continuam diferentes? | [Adendo ao protocolo](pos_artigo/protocolo_perguntas.md) | [Perfis](pos_artigo/perguntas.py) | [Níveis por grupo](pos_artigo/resultados/perguntas_resumo.csv) · [Razões por subsetor](pos_artigo/resultados/perguntas_perfis.csv) |
| O que muda ao repartir a mesma verba? | [Painel](data/processed/painel_com_cluster.csv) | [Quatro regras](pos_artigo/rateio.py) | [Médias, contagens e direção](pos_artigo/resultados/rateio_resumo.csv) |
| Como explicar o sinal de 2019–2023? | [Dados por edição](pos_artigo/dados/cadernos.csv) | [Referências](pos_artigo/ponte.py) | [64 cenários](pos_artigo/resultados/cenarios.csv) · [Referências](pos_artigo/resultados/referenciais.csv) |

Cruze os dados por `subsetor` e `ano` na base congelada. Nos cadernos inclua `edicao` na chave. Para Malmquist, `t` é o ano inicial e `t1` é o final. No painel interativo o índice aparece no ano final. O valor nulo indica ausência de comparação disponível. Preserve essa distinção ao agregar.

## Atualizar sem perder evidência

- Para experimentar outra especificação, use uma pasta nova com o [reprodutor](scripts/reproduzir.py). Compare os logs antes de substituir uma base.
- Ao reestimar o índice global, compare `malmquist_global.csv` da nova execução com `docs/malmquist-global.csv`. Essa é a série do arquivo. O painel usa `painel.json` para o arquivo e `painel-verificado.json` para a reestimação.
- Após revisar alterações nos CSVs, execute `python3 scripts/publicar.py` para atualizar o JSON histórico. O gerador confere cobertura, chaves, clusters, escores e decomposição de Malmquist. Uma nova janela temporal exige revisar esses critérios e os textos do painel.
- Para a nota, use `python3 -m pos_artigo --check` e `python3 -m pos_artigo.pacote --check`. Antes de trocar os arquivos, examine os resultados em diretório separado. Para acrescentar edições, preserve os hashes e separe descobertas exploratórias de testes posteriores.
- Ao adicionar referências, mantenha o mesmo nome de base nos pares PDF/TXT. Execute `python3 scripts/acervo.py` para renovar o índice.
- A publicação do GitHub Pages usa apenas a pasta [docs](docs/). O restante do repositório também é público. Não inclua dados pessoais de participantes, credenciais ou anotações confidenciais.
