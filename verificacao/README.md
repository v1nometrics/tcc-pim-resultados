# Conferência do segundo estágio

A execução local com Python 3.13 em macOS arm64 e as versões de [requirements.txt](../requirements.txt) reproduziu os seis CSVs processados e 11 tabelas das etapas 06 a 10 dentro das tolerâncias declaradas. A etapa 11 produziu estimativas diferentes das [arquivadas](../outputs/tables/tab_simar_wilson.csv).

| Variável | Coeficiente original | Recalculado |
| --- | ---: | ---: |
| Constante | −2,1843 | −2,3977 |
| ln(I/Fat) | −0,1394 | −0,1409 |
| ln(K/L) | −0,5083 | −0,4944 |
| ln(W/L) | 1,1050 | 1,1096 |
| Cluster 0 | −0,0386 | −0,0409 |
| Cluster 2 | −0,4111 | −0,4321 |
| Tendência | −0,0055 | −0,0063 |

As duas execuções locais com 2.000 replicações cada geraram tabelas idênticas entre si. A estimação pontual aplicada diretamente aos CSVs originais também retornou os coeficientes recalculados. A divergência já aparece antes da reamostragem. A causa histórica não foi estabelecida.

Os sinais e as classificações de significância pelo intervalo de 95% permaneceram iguais nas sete linhas. Os limites dos intervalos e as magnitudes mudaram. [Comparação completa](comparacao_regressao.csv).

Para conferir uma execução completa, rode `python scripts/comparar_regressao.py .repro/completa` no ambiente da pesquisa. O comando grava uma comparação na pasta da execução e retorna código 1 quando encontra diferença acima da tolerância. O reprodutor também gera esse relatório no modo completo.

Antes de citar coeficientes ou intervalos, identifique a versão da tabela e o ambiente de estimação. A revisão não substituiu a tabela original nem modificou a estimação. O painel público utiliza somente as etapas anteriores.
