# As perguntas do TCC alcançam 2024 e 2025?

Decisão de análise de 22 de dezembro de 2026, registrada em Git local antes de calcular as fronteiras por grupo e as parcelas. Ao escrever, eu já conhecia pela [extensão](ritmo.md) quantos escores VRS iguais a 1 havia em cada ano de 2021 a 2025 e a média de escala de cada subsetor nesse período. Não havia calculado fronteiras internas, TGR nem a decomposição. É um diagnóstico retrospectivo, sem pré-registro público.

## Por que esta conta

O TCC organizou a avaliação em três perguntas. A terceira, sobre a produtividade, já tem resposta com 2024 e 2025 na extensão. Faltam as duas primeiras.

1. Em que medida os subsetores diferem na eficiência relativa de conversão?
2. As diferenças são distância à melhor prática do próprio perfil, hiato entre fronteiras de clusters ou inadequação de escala?

## O que manter

- **Especificação da etapa 09.** DEA radial orientada a produtos, com ICMS restituído e investimento como insumos e faturamento e emprego como produtos. Cada ano tem uma fronteira VRS e outra CRS formadas por todos os subsetores daquele ano. Escala é CRS ÷ VRS. A fronteira interna, também VRS, usa só os membros do mesmo grupo no mesmo ano. TGR é o VRS no polo dividido pelo VRS no grupo. Os problemas são resolvidos com a aritmética exata do recálculo.
- **Grupos fixos do TCC.** Uso os rótulos da etapa 08, formados com as médias de 2018 a 2023: Brinquedos sozinho no grupo 1, 16 subsetores no diversificado e seis no intensivo em capital. Não reclassifico. A massa salarial do painel do TCC não coincide com a tabela de salários dos cadernos. Em 2021, no Eletroeletrônico, são R$ 203,3 milhões e R$ 91,4 milhões. Refazer o k-means exigiria reconstruir aquela série.
- **Três recortes.** (A) A resposta do TCC recalculada, com os valores congelados da edição de dezembro de 2023 e R$ 1 no zero de Madeireiro em 2023, de 2018 a 2023. (B) A edição de outubro de 2026 nos anos de 2021 a 2023. (C) A mesma edição em 2024 e 2025. B contra C isola os anos novos dentro de uma única edição. A contra B mostra o efeito da revisão nos anos em comum.
- **Zeros.** Na edição de outubro de 2026 a restituição é zero em Madeireiro de 2023 a 2025 e em Couros em 2024 e 2025. O cálculo principal preserva o zero observado. A sensibilidade usa R$ 1 a preços de 2023, a convenção do TCC. Marco as observações com zero. Com insumos não negativos, só unidades também sem restituição podem receber peso na sua projeção, e o escore compara apenas esse subconjunto.
- **Edições.** Repito as estatísticas de 2024 e 2025 nas nove edições que trazem os dois anos completos.

## O que calcular

Peso igual por subsetor. Primeiro a média dos anos de cada subsetor, depois a dos subsetores. Nos anos balanceados isso equivale à média das observações.

**Pergunta 1.** Por ano e por recorte, média e mediana do VRS e do CRS e o menor VRS. Quantos VRS iguais a 1 e quantos deles têm restituição zero. Dos cinco subsetores com VRS igual a 1 nos seis anos do TCC (Diversos, Eletroeletrônico, Madeireiro, Têxtil e Duas Rodas), quais continuam na fronteira em 2024 e 2025. Quem chega à fronteira nos dois anos novos sem ter estado lá nos seis do TCC.

**Pergunta 2.** Em cada observação, CRS = interno × TGR × escala. Em logaritmos, a distância −ln CRS se divide exatamente em três parcelas não negativas: −ln interno, −ln TGR e −ln escala. A divisão não depende da ordem. Informo a participação média de cada parcela no total, por grupo e para o polo, nos três recortes e nas nove edições. Ordeno os subsetores pela maior parcela em 2024 e 2025.

## Limites da leitura

Não há inferência nem causalidade. Os escores medem distâncias até combinações observadas de outros subsetores. Com 23 unidades, dois insumos e dois produtos, a fronteira discrimina pouco e muitos escores ficam em 1. As parcelas são identidades descritivas. Um grupo de um único membro tem escore interno igual a 1 por construção. Os grupos descrevem os perfis de 2018 a 2023 e podem não descrever os anos novos.

## Adendo de 22 de dezembro de 2026

Depois dos resultados, acrescentei duas verificações descritivas sobre os grupos. Não estavam neste protocolo, e vi as médias por grupo e a ordem do investimento por trabalhador antes de formalizá-las.

1. **Onde cada grupo perde.** Os níveis médios do escore interno, do TGR e da escala por grupo, com os mesmos recortes A, B e C e a retirada de Brinquedos e Couros. Já estavam em `perguntas_resumo.csv`.
2. **Os perfis ainda valem?** Duas das três razões do k-means por subsetor, em 2018–2023, 2021–2023 e 2024–2025: investimento por trabalhador em reais de 2023 e ICMS restituído por real faturado. O salário médio fica de fora pela razão dada em *Grupos fixos*. Com os dados do TCC, a conta deve reproduzir a tabela de perfis do trabalho. Não reclassifico.
