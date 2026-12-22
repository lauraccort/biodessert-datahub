# Catálogo de variáveis da Frente C

**DataHub · Frente C** — [Banco Único](dicionario_banco_unico.md) · [Guia da API](guia-api-frente-c.md)

Esta documentação reúne a C1 no repositório de integração `lauraccort/biodessert-datahub`. A API científica, os esquemas e as bases são mantidos em [DanielMoreiraFr/FrenteC_Biodessert, revisão 18cd454](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/tree/18cd454bc13070fe3df7ed89550260c558c36daf). Caminhos de dados, scripts e materiais de auditoria partem da raiz da Frente C. Os materiais locais citados podem estar ausentes no Git.

O catálogo preserva **860 campos em 74 tabelas físicas e 23 visões** das cinco bases iniciais, com 67 campos da POF/IBGE, 188 de Freire et al., 106 de Kowalska et al., 168 do FCQ Brazil e 331 da Amazon Reviews 2023. O catálogo acrescenta metadados e estatísticas de coluna. Os nomes técnicos e valores dos bancos de origem são preservados.

## Fontes e escopo

| Base | Referência | Unidade dos dados tratados | Acesso ao catálogo |
|---|---|---|---|
| POF | POF 2024–2025, Primeiros Resultados, cópia local identificada no manifesto como revisão de 30/11/2026 | Linha de aquisição ou despesa, domicílio, unidade de consumo (UC), morador, produto ou forma | Local |
| Freire | *Food Research International* 223(1), 117874, 2026 | Ficha do estudo, resultado agregado, classe textual, síntese ou limitação | Local e público agregado |
| Kowalska | *Acta Poloniae Pharmaceutica – Drug Research* 81(5), 793–811, volume de 2024 | Resultado agregado, teste, base, procedência ou anotação de auditoria | Local |
| FCQ Brazil | Mendeley Data v2, DOI `10.17632/4g5t95nnxf.2` | Perfil bruto, resposta por item, escores depositados, indicadores derivados e auditoria | Local |
| Amazon Reviews 2023 | Grocery and Gourmet Food, piloto homologado da etapa 6 | Família, variante, avaliação, classificação, evidência ou agregado | Local |
| SOLID | DOI `10.17632/24nbmf7bzz.2` | 90 campos originais ou 104 no pacote. Consulte `/solid/variaveis` | Local |
| Ávila | DOI `10.1016/j.idairyj.2020.104703` | 132 campos de 5 tabelas e 4 visões. Consulte `/avila/variaveis` | Local |
| AI4Dairy / NECTAR | DOI `10.1016/j.fufo.2026.101253` | 309 campos de 30 tabelas e 12 visões. Consulte `/pesquisa/api/filtros` | Pesquisa local por `127.0.0.1` |

Com os originais, o catálogo completo tem **1.391 campos em 119 tabelas físicas e 39 visões**. No pacote distribuído, são **1.405 campos em 118 tabelas físicas e 39 visões**. O SOLID substitui duas tabelas de observações e medidas individuais por uma de médias protegidas. Os totais contam cada combinação de base, relação e coluna uma vez. Apenas o esquema independente da AI4Dairy entra na contagem. A Amazon inclui 33 tabelas e 13 visões. Os 168 campos do FCQ incluem 90 campos de tabelas e 78 de visões. Seus 51 campos lógicos são descritos em `/fcq/dicionario`. Os 106 campos técnicos, metodológicos ou de medida são distintos das 24 variáveis analíticas descritas em `/kowalska/dicionario`. [Artigo de Kowalska](https://doi.org/10.32383/appdr/196513) O pacote bruto da POF também contém campos e arquivos fora da aplicação, entre eles os pesos de replicação. Os 84 registros de Freire incluem uma ficha do estudo e 83 linhas agregadas ou documentais. [Manifesto POF](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/recursos/pof/originais.json) · [Metodologia POF](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/docs/metodologia-pof.md) · [Artigo de Freire](https://doi.org/10.1016/j.foodres.2025.117874) · [API e metodologia da Amazon](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/docs/amazon-api.md)

## Como reconciliar os quatro totais

Na revisão `18cd454`, conte uma vez cada combinação de base, relação e coluna. Inclua colunas de visões e exclua objetos internos SQLite. Contar colunas mede estrutura. Índices de pesquisa, projeções e resultados consolidados reutilizam evidências.

| Escopo | Composição | Tabelas | Visões | Campos |
|---|---|---:|---:|---:|
| [Fichas preservadas](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/dados/publicacao/catalogo.json) | POF 67 + Freire 188 + Kowalska 106 + FCQ 168 + Amazon 331 | 74 | 23 | 860 |
| Catálogo completo com originais | 860 + SOLID 90 + Ávila 132 + AI4Dairy 309 | 119 | 39 | 1.391 |
| Catálogo completo com projeções | 860 + SOLID 104 + Ávila 132 + AI4Dairy 309 | 118 | 39 | 1.405 |
| Esquemas dos 11 SQLite distribuídos | Oito bases em sua forma física, índice, pesquisa e Banco Único | 128 | 16 | 1.250 |

O [serviço do catálogo](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/app/catalogo/servico.py) aproveita as fichas estáticas para bases projetadas e consulta os esquemas disponíveis. O [módulo complementar](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/app/catalogo/complementares.py) percorre as relações de SOLID, Ávila e AI4Dairy, busca contexto e métricas e classifica as colunas. Os totais completos pressupõem acesso local à pesquisa, sem filtros. As 309 colunas de AI4Dairy incluem visões e estruturas técnicas. As 247 posições do instrumento são outra unidade de contagem.

Para passar de 1.405 a 1.250, substitua os esquemas lógicos de POF (67 → 30), FCQ (168 → 124) e Amazon (331 → 111). Some 33 colunas do índice, 32 do consolidado de pesquisa e 81 do [Banco Único](dicionario_banco_unico.md). Assim, 1.405 − 37 − 44 − 220 + 33 + 32 + 81 = 1.250. Os [76 campos das projeções](#rastreabilidade-das-projeções-físicas) já estão nessas contagens físicas. Eles medem divergências de nomes, não a variação líquida do número de colunas.

### Critérios de preenchimento e lacunas

| Informação | Como conferir e registrar | Limite atual |
|---|---|---|
| Identidade e finalidade | Conservar base, tabela, nome técnico, nome amigável, descrição, dimensão, finalidade e aplicação. Consultar a ficha nativa antes de equiparar conceitos. | Os 860 pares tabela e coluna conferem nas respectivas origens. Nas complementares há rótulos e descrições gerados pelo nome técnico. |
| Tipo e formato | Distinguir tipo SQLite de código, data, texto serializado ou medida. Manter zeros à esquerda de códigos e registrar a máscara apenas quando conhecida. | O [modelo](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/app/catalogo/modelos.py) não possui máscara individual padronizada. Há tipos inferidos para expressões sem declaração SQL. |
| Unidade e escala | Registrar grandeza, extremos, sentido e base conforme instrumento. Em colunas heterogêneas, consultar a unidade e o denominador da linha. | As 860 fichas têm descrição, unidade e campo original preenchidos. Há 299 unidades “sem unidade” e 75 “—”. Conferir aplicabilidade antes de interpretar. Complementares admitem “não especificada”. |
| Categorias e regras | Usar códigos documentados em [FCQ](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/dados/publicacao/fcq.csv), [Kowalska](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/dados/publicacao/kowalska.csv) ou na fonte específica. Conservar nulo, zero, supressão e categoria ausente separadamente. | A ficha comum não fornece lista fechada, regra de preenchimento e exemplo individual para cada campo. Valores observados não definem todas as opções permitidas. |
| Origem e exemplo | Associar campo original, método, fonte, recorte, período de coleta e restrição quando disponíveis. Usar exemplos fictícios como SEG_A para um segmento ou agregados divulgáveis. | No índice distribuído, chave_nativa está vazia em 87 registros FCQ, seis POF e sete fichas manuais. Preservar localizadores existentes. Data de acesso não substitui período de coleta. |

O inventário local `data/etapa_9_6/dicionario_campos.csv` cobre as 309 colunas AI4Dairy. Os arquivos irmãos `dicionario_escalas.csv` e `dicionario_variaveis.csv` complementam a interpretação. Para SOLID e Ávila, use as rotas de variáveis acima. Evite transferir categorias ou escalas entre estudos sem evidência.

## Consultar e exportar

A rota `GET /dicionario` retorna `resumo` e `variaveis`. O Swagger descreve os filtros e o modelo completo de cada ficha. Os filtros são combináveis e usam os códigos técnicos.

| Filtro | Valores ou formato |
|---|---|
| `base` | `pof`, `freire`, `kowalska`, `fcq`, `amazon`, `solid`, `avila`, `ai4dairy` no modo local |
| `tabela` | Nome técnico exato, como `aquisicoes` ou `preferencias_sabores` |
| `dimensao` | Código da dimensão temática, conforme a tabela abaixo |
| `prioridade` | `analitico_prioritario`, `complementar`, `metodologico`, `tecnico` |

Exemplo de consulta:

```text
GET /dicionario?base=freire&tabela=preferencias_sabores&dimensao=preferencias_sensoriais&prioridade=analitico_prioritario
```

O resumo conta campos e tabelas distintos na seleção autorizada e distribui os campos por base, dimensão e prioridade. Grupos sem resultados ficam fora das distribuições. Um filtro válido sem ocorrências retorna HTTP 200 e uma seleção vazia. Filtros inválidos, repetidos ou desconhecidos retornam 422. Uma base necessária à consulta que esteja indisponível ou incompatível retorna 503. Uma seleção de base única só consulta a base selecionada.

O clone da Frente C inclui as métricas dos 860 campos do esquema homologado. As contagens descrevem as relações originais. As projeções locais podem usar tabelas agrupadas com estruturas diferentes.

A API omite a AI4Dairy quando a origem não tem acesso à pesquisa local. Nesse caso, o filtro explícito `base=ai4dairy` retorna 403. O exportador local inclui metadados das oito fontes. Mantenha o CSV fora do Git e observe os [limites de uso](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/docs/licencas-dados.md).

Para recalcular as contagens e exportar o CSV completo na raiz de `FrenteC_Biodessert`, use o exportador da origem.

```sh
.venv/bin/python -B -m scripts.exportar_catalogo
```

O arquivo `data/dicionario_unificado.csv` tem uma linha por combinação de base, relação e campo, com cabeçalho, codificação UTF-8 com BOM e a lista `categorias_ausencia` em JSON. No FCQ, o campo `limitacoes` começa com “Tabela SQLite.” ou “Visão SQLite.”, conforme o dicionário específico. A saída fica fora do Git e dos arquivos estáticos servidos pela API.

Após preparar uma fonte ou atualizar seu catálogo, execute o comando acima para atualizar a cópia local. O gerador consulta o mesmo serviço da API local e exige a presença de todas as fontes registradas no catálogo antes de substituir o CSV. Se a consulta retornar somente parte das fontes, o comando termina com erro e preserva a exportação anterior. Para reproduzir a versão auditada, use os bancos com os hashes do manifesto local.

## Como ler uma ficha

- `base`, `tabela` e `nome_tecnico` formam a chave da ficha. A origem inclui `fonte` e `campo_original`. Em Freire, esse último aponta para a seção, figura, tabela ou metadado editorial associado à extração. Em um campo derivado, indica a transformação ou classificação de origem.
- `nome_amigavel`, `descricao`, `tipo`, `unidade`, `dimensao` e `prioridade` permitem encontrar e comparar campos com o mesmo papel. O tipo é a declaração da coluna no SQLite.
- `finalidade_analitica`, `aplicacao_frente_c` e `limitacoes` documentam como usar a informação. `nivel_acesso` indica `local` para POF, Kowalska e FCQ ou `agregado_publico` para Freire. A ficha contém estatísticas da coluna, sem exemplos de valores de microdados.
- `total` é o número de linhas da tabela. `ausentes` soma `nulos` e `textos_vazios`. O texto é vazio se não sobram caracteres depois de remover, das extremidades, espaço, tabulação, quebras de linha, tabulação vertical, avanço de página e espaço inseparável. `preenchidos` é a diferença entre o total e os ausentes. `percentual_preenchimento` usa duas casas decimais e é nulo para tabela vazia.
- `distintos` conta valores armazenados diferentes entre os preenchidos, com a semântica do SQLite. Nenhuma categoria, chave ou valor é normalizado para fazer essa contagem. `zeros_numericos` conta valor numérico igual a zero, que permanece entre os preenchidos. A contagem por coluna não deduplica chaves compostas.
- `categorias_ausencia` e `motivo_ausencia` descrevem o significado contextual das ausências observadas. A classificação é no nível do campo e pode listar mais de uma causa possível, sem distribuir linhas por causa. Ausência estrutural decorre da aplicabilidade do instrumento ou da medida. Informação indisponível decorre da falta de valor acessível ou publicado. Também há anotação ausente, valor ignorado na fonte e causa indeterminada.

### Exemplos de fichas

| Base e campo | Leitura e uso | Total | Preenchidos | Ausentes | Distintos |
|---|---|---:|---:|---:|---:|
| POF · `aquisicoes.valor_deflacionado_centavos` | Valor de aquisição deflacionado, em centavos de real. Base da estimativa de valor da categoria, incluindo formas não monetárias quando selecionadas. | Local | Local | Local | Local |
| POF · `formas_aquisicao.monetaria` | Classificação monetária. O zero indica aquisição não monetária. “Outra” tem classificação nula. | Local | Local | Local | Local |
| POF · `produtos.subgrupo_ibge` | Subgrupo oficial de alimentação. Distingue ausência estrutural representada por texto vazio. | Local | Local | Local | Local |
| Freire · `preferencias_sabores.frequencia_absoluta` | Frequência transcrita da Tabela 2, em menções. Orienta a seleção de sabores para teste. | 10 | 10 | 0 | 8 |
| Freire · `preferencias_sabores.denominador` | Base do resultado não publicada. Sem cálculo de participação no conjunto dos respondentes. | 10 | 0 | 10 | 0 |

As estatísticas POF das fichas estão disponíveis na API local e no CSV completo.

## Prioridade para a Frente C

| Prioridade | Campos | Uso |
|---|---:|---|
| `analitico_prioritario` | 47 | Comparar categorias, aquisição e contexto. Selecionar hipóteses de sabores, ingredientes, motivações e barreiras. |
| `complementar` | 30 | Contextualizar perfil, hábito, percepção, evidência qualitativa e classificações de apoio. |
| `metodologico` | 621 | Documentar instrumentos, pesos, fontes, conflitos, cobertura e medidas indisponíveis. |
| `tecnico` | 162 | Relacionar e rastrear registros. Estes campos ficam separados da leitura de mercado pelo filtro de prioridade. |

| Dimensão | Código | Campos |
|---|---|---:|
| Produtos e categorias | `produtos_e_categorias` | 7 |
| Aquisição | `aquisicao` | 6 |
| Mercado e contexto econômico | `mercado_e_contexto_economico` | 4 |
| Perfil socioeconômico | `perfil_socioeconomico` | 1 |
| Distribuição geográfica | `distribuicao_geografica` | 2 |
| Perfil demográfico | `perfil_demografico` | 9 |
| Preferências sensoriais | `preferencias_sensoriais` | 3 |
| Ingredientes funcionais | `ingredientes_funcionais` | 4 |
| Hábitos declarados | `habitos_declarados` | 4 |
| Motivações | `motivacoes` | 3 |
| Barreiras | `barreiras` | 3 |
| Percepções | `percepcoes` | 28 |
| Evidências qualitativas | `evidencias_qualitativas` | 3 |
| Metodologia e qualidade | `metodologia_e_qualidade` | 621 |
| Campos técnicos | `campos_tecnicos` | 162 |

## Interpretação científica

| Conceito | O que o catálogo documenta |
|---|---|
| Aquisição | A POF registra obtenção ou despesa associada ao item, na caderneta coletiva ou na despesa individual. Pode incluir compra, doação, produção própria e outras formas. |
| Desembolso monetário | Aplica-se às formas monetárias. O valor total que inclui aquisições não monetárias representa valor de aquisição, com interpretação econômica distinta. |
| Consumo declarado | A frequência de iogurte em Freire é autodeclarada e tem versões conflitantes. Aquisição na POF não identifica ingestão efetiva. |
| Preferência declarada | Menções de sabores e escolhas de ingredientes no estudo ajudam a formular hipóteses. A amostra por bola de neve e a falta de denominadores específicos limitam a generalização. |
| Percepção | Associações textuais, motivos e barreiras descrevem o que participantes relataram. As classes se referem ao corpus textual, e a margem de leitura de figura é editorial. |
| Intenção de compra | Os bancos não têm medida de intenção de compra para uma sobremesa definida, quantidade física, preço unitário ou aceitação sensorial observada em teste de produto. |

A classificação incerta da POF mantém separadas as sobremesas cuja base láctea não foi confirmada para todo código. O catálogo preserva o valor publicado e a referência de Freire, com as ausências e divergências do material original.

## Prioridade para desenvolvimento de sobremesas

| Fonte | Campos | Prioritários | Complementares | Metodológicos | Técnicos |
| --- | ---: | ---: | ---: | ---: | ---: |
| POF/IBGE | 67 | 15 | 9 | 18 | 25 |
| Freire et al. | 188 | 13 | 21 | 135 | 19 |
| Kowalska et al. | 106 | 19 | 0 | 46 | 41 |
| FCQ Brazil | 168 | 0 | 0 | 134 | 34 |
| Amazon Reviews 2023 | 331 | 0 | 0 | 288 | 43 |

Em **Dados e metodologia → Dicionário**, os cartões mostram os campos por fonte. Os filtros de prioridade aplicam a classificação existente. Os campos metodológicos sustentam a leitura de denominadores, aproximações e condições de coleta. Os campos técnicos preservam o vínculo e a rastreabilidade.

Para selecionar sabores ou ingredientes para teste, consulte as menções de Freire junto à unidade e à referência. Para avaliar alcance econômico, compare categorias e formas de aquisição da POF. A combinação orienta hipóteses para teste sensorial e planejamento de pesquisa. Ainda faltam medidas de aceitação, intenção de compra e disposição a pagar para um protótipo definido. [Guia da API e contrato de evidências](guia-api-frente-c.md)

## Rastreabilidade das projeções físicas

Os 76 campos abaixo não têm o mesmo par tabela e coluna no catálogo inicial da respectiva base. A combinação **base, tabela e campo** identifica cada linha. A origem, a granularidade e os limites de cada grupo aplicam-se a todos os campos daquele grupo. Os caminhos em `testes_locais/` e os scripts de preparação citados são referências da auditoria local de 22/12/2026, fora da distribuição Git. Veja [versões e limites de reprodução](guia-api-frente-c.md).

### POF — 26 campos

Em `dados/publicacao/pof.sqlite`, o gerador local `testes_locais/revisao_final/cubo.py` parte da POF tratada. Consulte [metodologia](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/docs/metodologia-pof.md), [consultas](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/app/services/pof.py) e [leitura do cubo](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/app/services/cubo_pof.py). UC significa unidade de consumo. Aquisição não mede ingestão. Domínios e células exigem pelo menos dez UCs. Os cortes se sobrepõem e os totais incluem grupos omitidos. Não some margens para reconstruir um total.

**consulta** guarda uma resposta pré-calculada por nome, chave e dimensão. O conteúdo segue a versão dos serviços que o geraram.

| Campo | Origem e transformação | Finalidade e limites |
|---|---|---|
| `nome` | Função de origem, opcoes ou qualidade | Seleciona o relatório preparado. Não identifica uma variável individual. |
| `chave` | Parâmetros serializados em JSON, {} neste pacote | Identifica a consulta sem filtros. Não pressupor outros filtros disponíveis. |
| `dimensao` | Dimensão da consulta, texto vazio nesta revisão | Distingue cortes preparados. Vazio indica ausência de subdivisão. |
| `dados` | Saída de opções ou qualidade convertida em JSON, codificada em bytes e comprimida com zlib | Recupera o relatório após descompressão. Sem escala única. |

**produtos** contém a classificação por código. Os demais campos da tabela têm correspondência nominal no catálogo inicial.

| Campo | Origem e transformação | Finalidade e limites |
|---|---|---|
| `codigo` | Cópia de produtos.v9001 | Liga produto e categoria ao filtro. Tratar como identificador, sem operações aritméticas. |

**dominio** reúne as UCs elegíveis por geografia, situação e faixa. Uma dimensão vazia representa o total daquela dimensão.

| Campo | Origem e transformação | Finalidade e limites |
|---|---|---|
| `geo` | Região, UF ou total gerados a partir do domínio POF | Delimita a área da base. UF e região podem conter as mesmas UCs. |
| `situacao` | Situação domiciliar original ou total | Delimita o contexto territorial sem desagregar endereços. |
| `faixa` | Faixa de renda derivada pela seleção POF ou total | Define o estrato econômico. Não equivale a renda individual. |
| `n` | Contagem de UCs do domínio | Base amostral sem ponderação. Não contar pessoas. |
| `peso` | Soma de peso_final das UCs do domínio | Base expandida usada na média por UC. Não usar como tamanho amostral. |
| `perfil` | Resumo protegido de moradores e renda das UCs do domínio | Contextualiza composição familiar conforme a regra abaixo. Nulo indica perfil não disponível. |

**celula** resume aquisições por recorte, geografia, situação, faixa, item, forma e módulo. Nas dimensões que admitem total, texto vazio agrega as categorias. Os montantes usam valor mensal multiplicado pelo peso final da UC, em reais por mês.

| Campo | Origem e transformação | Finalidade e limites |
|---|---|---|
| `recorte` | Seleção conservador ou incerto da classificação POF | Separa conjuntos com graus distintos de certeza. Apresentar o recorte. |
| `geo` | Projeção da região ou UF da UC, inclusive total | Liga ao domínio territorial correspondente. Não somar níveis. |
| `situacao` | Situação da UC ou total | Seleciona o mesmo estrato do domínio. |
| `faixa` | Faixa econômica da UC ou total | Permite comparar recortes de renda com limites equivalentes. |
| `item` | Categoria, v9001 ou total da aquisição | Seleciona grupo ou produto. Os níveis se sobrepõem. |
| `forma` | v9002 textual, classe monetaria, nao_monetaria, outra ou total | Separa modalidades de aquisição. Não somar código com sua classe. |
| `modulo` | Instrumento de origem CADERNETA_COLETIVA, DESPESA_INDIVIDUAL ou total | Distingue instrumentos. Não identifica respondente. |
| `n` | Incremento por registro selecionado | Conta ocorrências de aquisição antes de deduplicar UCs. |
| `ucs` | Cardinalidade do conjunto de chaves de UC dentro da célula | Conta UCs distintas nessa célula. A deduplicação não se estende às demais. |
| `peso` | Soma de peso_final uma vez por UC da célula | Mede a expansão das UCs com ocorrência. Distinguir do peso do domínio. |
| `valor` | Soma dos três componentes mensais ponderados | Total expandido em R$/mês. Para média por UC usar o peso do domínio. |
| `monetario` | Soma ponderada com v9002 até 6 | Componente monetário mensal em reais. Já incluído em valor. |
| `nao_monetario` | Soma ponderada com v9002 acima de 6 e até 11 | Componente não monetário mensal em reais. Não equivale a desembolso. |
| `outras` | Soma ponderada das demais formas selecionadas | Componente residual mensal em reais. Não recodificar como monetário. |
| `perfil` | Mesma função de perfil aplicada às UCs distintas da célula | Descreve somente UCs do recorte com informação divulgável. |

Nos dois campos `perfil`, a sequência JSON contém UCs com moradores, total de moradores, UCs com todas as idades conhecidas, subconjunto destas com menor de 18 anos e média simples da renda convertida de centavos para reais. O gerador exige pelo menos 30 UCs e, entre as de idade completa, pelo menos cinco com menor e cinco sem menor. Não reconstruir perfis suprimidos.

### FCQ — 8 campos

Em `dados/publicacao/fcq.sqlite`, o script local `scripts/distribuir.py` reutiliza o [serviço FCQ](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/app/fcq/servico.py). Consulte o [dicionário da fonte](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/dados/publicacao/fcq.csv) e as [regras da API](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/docs/fcq-api.md).

**perfil_protegido** guarda um grupo por variável após proteção das partições. A consulta PERFIL_SQL combina v_fcq_perfil_socioeconomico sem idade pontual e faixas de v_fcq_estratos_brutos. Supressões primárias e complementares impedem recompor a distribuição completa. Não substituir grupos omitidos por zeros.

| Campo | Origem e transformação | Finalidade e limites |
|---|---|---|
| `variavel_id` | Identificador da variável original ou faixa_etaria agregada | Seleciona a partição demográfica. Não equivale a um item do questionário. |
| `grupo` | Código original convertido em texto ou rótulo da faixa | Seleciona categoria dentro da variável. Não interpretar código como quantidade. |
| `rotulo_pt` | Tradução do código ou nome da faixa | Apresenta a categoria respeitando o estado de correspondência. |
| `estado` | Estado do mapeamento original ou classificação da faixa por ausência e limite etário | Distingue rótulos aproximados, conferidos, observados e ausências. Não atesta validação global. |
| `n` | Frequência do grupo ou contagem do estrato de idade | Número de linhas da planilha bruta no grupo divulgado. |
| `n_base` | Total da variável antes de proteger a partição, incluindo ausências | Denominador em linhas da planilha. Não somar as bases dos grupos. |
| `pct_base` | Percentual da visão original ou 100 × n / n_base para a faixa | Percentual sobre a base completa. Grupos visíveis podem somar menos de 100%. |

**notas** preserva uma ficha de auditoria por linha.

| Campo | Origem e transformação | Finalidade e limites |
|---|---|---|
| `dados` | Objeto do serviço de auditoria convertido em texto JSON | Recupera a nota metodológica. O formato interno depende do serviço e não representa resposta individual. |

### Amazon — 42 campos

Em `dados/publicacao/amazon.sqlite`, o script local `scripts/distribuir.py` reduz o acervo original. Depois, `testes_locais/cobertura/gerar.py` agrupa avaliações e remove as tabelas individuais da projeção final. Consulte o [serviço Amazon](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/app/amazon/servico.py), o [conteúdo das fichas](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/app/frente_c/conteudo_cientifico.py) e os [denominadores da API](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/docs/amazon-api.md). As chaves comerciais não identificam pessoas. Não ligar agrupamentos pequenos a autores. Revisão indica presença em revisao_avaliacao, sem garantia de aprovação científica.

**objetos_origem** descreve cada relação de origem registrada antes da projeção.

| Campo | Origem e transformação | Finalidade e limites |
|---|---|---|
| `name` | Nome de sqlite_schema, excluindo objetos internos | Localiza a relação original. Ela pode não existir no pacote. |
| `type` | Tipo table ou view de sqlite_schema | Distingue tabela e visão na origem, mesmo após materialização. |

**resumo_estudo** contém uma linha para o piloto inteiro. As contagens usam unidades diferentes.

| Campo | Origem e transformação | Finalidade e limites |
|---|---|---|
| `avaliacoes` | Contagem de avaliacao antes do filtro textual | Universo bruto de 4.278 avaliações, incluindo duplicatas. |
| `avaliacoes_elegiveis` | Soma de elegivel_texto | Base textual de 4.256 avaliações. Não equivale a consumidores únicos. |
| `avaliacoes_duplicadas` | Soma de duplicata_exata | 22 duplicatas marcadas. Não mede similaridade semântica. |
| `avaliacoes_revisadas` | Soma do indicador de presença na revisão | 125 avaliações com revisão registrada. Não extrapolar para o piloto inteiro. |
| `evidencias_etapa5` | Linhas de evidencia na versão contextual_e5 | 18.093 evidências textuais. Uma avaliação pode gerar várias. |
| `avaliacao_atributo` | Linhas de percepcao na versão contextual_e5 | 9.620 pares avaliação–atributo. Não somar às avaliações. |

**notas** agrupa o universo bruto por família, variante, revisão, nota e ano.

| Campo | Origem e transformação | Finalidade e limites |
|---|---|---|
| `parent_asin` | Chave da família recebida de avaliacao | Relaciona o grupo à família comercial. Não distingue variantes. |
| `asin` | Código de variante preservado de avaliacao | Delimita a variante dentro da família. Não é chave de avaliação. |
| `revisada` | Existência do ID em revisao_avaliacao convertida em 0 ou 1 | Separa grupos sem e com revisão registrada. Não identifica o revisor. |
| `nota` | Nota original de avaliacao | Separa avaliações por nota da plataforma. Não converter em escala experimental. |
| `ano` | Ano extraído de data_utc na projeção intermediária | Define período anual sem divulgar data completa. |
| `n` | Contagem de linhas do grupo | Frequência bruta de avaliações, incluindo duplicatas marcadas. |
| `elegiveis` | Soma de elegivel_texto no grupo | Base elegível para análise textual. Não inclui todas as linhas brutas. |
| `duplicadas` | Soma de duplicata_exata no grupo | Permite conferir a diferença entre bruto e elegível sem divulgar IDs. |

**sinais** agrupa percepcao de avaliações elegíveis na versão contextual_e5 por família, variante, revisão, atributo e duas polaridades.

| Campo | Origem e transformação | Finalidade e limites |
|---|---|---|
| `parent_asin` | Chave da família recebida de avaliacao | Relaciona o grupo à família comercial. Não distingue variantes. |
| `asin` | Código de variante preservado de avaliacao | Delimita a variante dentro da família. Não é chave de avaliação. |
| `revisada` | Existência do ID em revisao_avaliacao convertida em 0 ou 1 | Separa grupos sem e com revisão registrada. Não identifica o revisor. |
| `atributo` | Rótulo do atributo extraído de percepcao | Separa dimensões textuais. Múltiplos atributos podem coexistir. |
| `polaridade` | Classe de percepcao, como positiva, negativa, neutra, mista ou indeterminada | Descreve orientação textual do atributo. Não mede aceitação experimental. |
| `polaridade_produto_provavel` | Classe inferida para o produto, preservando nulos | Permite análise alternativa. Não substituir ausência por neutralidade. |
| `n` | Contagem de linhas de percepção no grupo | Pares avaliação–atributo. Não corresponde a indivíduos. |

**experiencias** agrupa item_experiencia de avaliações elegíveis na versão contextual_e5 por família, variante, revisão e tipo.

| Campo | Origem e transformação | Finalidade e limites |
|---|---|---|
| `parent_asin` | Chave da família recebida de avaliacao | Relaciona o grupo à família comercial. Não distingue variantes. |
| `asin` | Código de variante preservado de avaliacao | Delimita a variante dentro da família. Não é chave de avaliação. |
| `revisada` | Existência do ID em revisao_avaliacao convertida em 0 ou 1 | Separa grupos sem e com revisão registrada. Não identifica o revisor. |
| `tipo` | Categoria extraída de item_experiencia, como expectativa ou preferência | Distingue experiências relatadas. Categorias podem coexistir. |
| `n` | Contagem distinta de avaliacao_id por grupo | Avaliações com o tipo. Não somar tipos para obter avaliações únicas. |

**beneficios** agrupa beneficio_percebido por família, variante, revisão, tipo de relato e validade. O gerador não aplica aqui o filtro textual de sinais.

| Campo | Origem e transformação | Finalidade e limites |
|---|---|---|
| `parent_asin` | Chave da família recebida de avaliacao | Relaciona o grupo à família comercial. Não distingue variantes. |
| `asin` | Código de variante preservado de avaliacao | Delimita a variante dentro da família. Não é chave de avaliação. |
| `revisada` | Existência do ID em revisao_avaliacao convertida em 0 ou 1 | Separa grupos sem e com revisão registrada. Não identifica o revisor. |
| `tipo_relato` | Categoria original de beneficio_percebido | Distingue experiência atribuída, promessa contestada e outros relatos. Não demonstra causalidade. |
| `validade_clinica` | Estado registrado em beneficio_percebido, nao_avaliada nesta revisão | Sinaliza ausência de avaliação clínica. Não autoriza alegação de eficácia. |
| `n` | Contagem distinta de avaliacao_id por combinação | Avaliações com o tipo e a validade. Uma avaliação pode ter mais de um relato. |

**base_beneficios** agrupa todas as avaliações vinculadas a beneficio_percebido por família, variante e revisão, sem divisão por tipo.

| Campo | Origem e transformação | Finalidade e limites |
|---|---|---|
| `parent_asin` | Chave da família recebida de avaliacao | Relaciona o grupo à família comercial. Não distingue variantes. |
| `asin` | Código de variante preservado de avaliacao | Delimita a variante dentro da família. Não é chave de avaliação. |
| `revisada` | Existência do ID em revisao_avaliacao convertida em 0 ou 1 | Separa grupos sem e com revisão registrada. Não identifica o revisor. |
| `n` | Contagem distinta de avaliacao_id antes de separar tipos | Denominador das avaliações com relatos. Não usar como total do piloto. |

**temas_categoria** agrega temas de avaliações elegíveis em contextual_e5, excluindo famílias classificadas como excluido.

| Campo | Origem e transformação | Finalidade e limites |
|---|---|---|
| `categoria` | Categoria de perfil_avaliacoes ligada pela família | Separa os recortes de mercado. Não representa composição confirmada. |
| `tema` | Código de classificacao_tema ligado pela avaliação | Identifica o tema classificado. Uma avaliação admite vários temas. |
| `n` | Contagem distinta de avaliacao_id por categoria e tema | Avaliações associadas ao tema. Não somar temas para estimar pessoas. |

**opcoes_polaridade** registra uma linha por opção encontrada.

| Campo | Origem e transformação | Finalidade e limites |
|---|---|---|
| `polaridade` | Valores distintos de percepcao.polaridade antes da remoção das linhas individuais | Alimenta o filtro. Uma opção no domínio global pode não ocorrer no recorte selecionado. |
