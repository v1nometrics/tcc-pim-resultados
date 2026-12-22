# Seis subsetores bastam para produzir um hiato grande?

Decisão de análise de 22 de dezembro de 2026, registrada em Git local antes da enumeração. Conhecemos as médias anuais e a versão com todos os anos reunidos. Este é um diagnóstico retrospectivo, sem pré-registro público. A pergunta nasceu da limitação de tamanho discutida no artigo. Não há atribuição aleatória dos perfis.

## O que manter

Usar o painel histórico da etapa 08, com os quatro valores reais gravados, incluindo a convenção de R$ 1. Em cada ano entre 2018 e 2023, manter a fronteira VRS comum e reestimar a fronteira interna a produtos. Calcular o TGR de cada observação dividindo a eficiência no polo pela eficiência no grupo do mesmo ano. Tirar primeiro a média aritmética dos anos disponíveis por subsetor, depois a dos subsetores por grupo.

Manter Brinquedos isolado por ser o único membro do grupo 1. Preservar Couros no grupo 2, pois falta uma observação sua em 2018. Assim os tamanhos continuam 1, 15 e 6 em 2018 e 1, 16 e 6 nos demais anos. As 21 trajetórias completas restantes mudam de grupo inteiras. Não permutar valores nem anos.

## O que comparar

1. Considerar com o mesmo peso todas as 54.264 escolhas de seis entre os 21. Os demais vão para o grupo maior. Calcular, em cada divisão, D = média de TGR do grupo maior menos média do menor. Informar média, extremos, mediana, quantis 5% e 95% da distribuição empírica e quantas divisões têm D pelo menos igual ao observado, incluindo a divisão original. Usar o primeiro valor cuja distribuição acumulada atinge a proporção pedida. Mostrar o resultado qualquer que seja a posição observada.
2. Para cada subsetor, calcular a média do seu TGR nas divisões em que pertence ao grupo menor e nas em que pertence ao maior, quando existirem. Comparar o resultado observado com a média sob o mesmo tamanho. Para cada um dos seis originais há 15.504 quintetos possíveis de companheiros.
3. Decompor a diferença observada por uma ordem explícita. Começar pela média de D em todas as divisões. Em seguida, manter os avaliados reais de cada grupo e, para cada um, usar sua média condicional do passo 2 sob o tamanho observado. Por fim, usar os companheiros reais. A primeira parcela inclui as duas posições fixas, a segunda descreve quem é avaliado e a terceira compara os colegas efetivos às alternativas. São identidades descritivas. A segunda linha não precisa corresponder a uma partição realizável.
4. Cruzar ambas as fronteiras anuais com as duas estimadas sobre todo o período para estudar o efeito de reunir anos. Distinguir conjuntos de referência encaixados de quocientes que podem ultrapassar 1. Não corrigir esses últimos por truncamento para fins de inferência.

## Limites da leitura

Nenhuma dessas divisões substitui o critério econômico do agrupamento. A fração no extremo da distribuição mede uma posição entre possibilidades, sem interpretação de valor p. A participação de investimento, emprego, faturamento e ICMS na construção dos próprios perfis impede dar interpretação causal à separação. O exercício também não estima uma tecnologia que opere fora das combinações observadas.
