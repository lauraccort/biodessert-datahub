# Dicionário de Dados — Banco Único da Frente C (`frente_c.db`)

**DataHub · Frente C** — [Catálogo e projeções](catalogo-variaveis.md) · [Guia da API](guia-api-frente-c.md)

Esta documentação reúne a C1 no repositório de integração `lauraccort/biodessert-datahub`. A API científica, os esquemas e as bases são mantidos em [DanielMoreiraFr/FrenteC_Biodessert, revisão 18cd454](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/tree/18cd454bc13070fe3df7ed89550260c558c36daf). Caminhos de dados, scripts e materiais de auditoria partem da raiz da Frente C. Os materiais locais citados podem estar ausentes no Git.

As nove tabelas e 81 colunas abaixo seguem o [esquema](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/frente_c/banco/esquema.py) conferido nas [três versões](guia-api-frente-c.md). A origem de cada seção vale para suas linhas, salvo indicação específica. Consulte os [importadores](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/frente_c/integracao.py), o [catálogo das bases](catalogo-variaveis.md) e as [restrições por fonte](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/docs/licencas-dados.md).

**Como preencher.** PK identifica a linha e FK referencia a chave indicada. Somente `resultado_agregado.id_fonte` tem declaração explícita `NOT NULL`. Preserve identificadores únicos e preenchidos. O SQLite não impõe listas fechadas de categorias, máscaras de texto nem intervalos científicos nesses campos. Os domínios citados são observados ou orientativos. Conserve o vocabulário e a escala da fonte. Sem unidade indicada, o campo é descritivo ou técnico, sem escala quantitativa própria. Exemplos ilustrativos não constituem observações ou categorias adicionais autorizadas.

**Ausências e acesso.** Preserve zero observado. Diferencie `NULL`, a sentinela `Não informado`, ausência de resposta, supressão e medida inaplicável por meio do contexto e da observação. Não impute valores omitidos. Use exemplos agregados ou fictícios, sem identificadores pessoais, comentários, credenciais ou reprodução de texto restrito. Respeite o nível de acesso da fonte em todos os campos.

## 1. `fonte`

Uma referência por estudo, base ou publicação. Origem em [sementes bibliográficas](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/dados/fontes_semente.csv), metadados dos conectores e coleta bibliográfica. Onze linhas na revisão auditada.

| Campo | Tipo SQLite | Descrição e finalidade | Origem, formato, domínio e restrições | Exemplo |
|---|---|---|---|---|
| `id_fonte` | `TEXT PK` | Código estável para vincular evidências | Prefixo PM_, CR_, OA_, API_ ou chave manual. Preserve a origem. | `API_fcq` |
| `titulo` | `TEXT` | Nome da obra para localizar a referência | Texto bibliográfico conforme a fonte. Registrar ausência sem criar título. | `Estudo fictício` |
| `autores_ou_instituicao` | `TEXT` | Crédito de autoria para citação | Nomes ou instituição na ordem publicada, separados por ponto e vírgula quando aplicável. | `IBGE` |
| `ano` | `TEXT` | Ano de publicação para situar a obra | AAAA quando conhecido. Distinguir do período de coleta. | `2021` |
| `tipo_fonte` | `TEXT` | Classe documental para filtrar referências | Observados artigo, revisão, dataset, pesquisa_oficial, marketplace e artigo e depósito de dados. | `dataset` |
| `pais_ou_regiao` | `TEXT` | Área do estudo para limitar generalizações | Texto geográfico da amostra. Não deduzir da afiliação. | `Brasil` |
| `doi_ou_url` | `TEXT` | Referência para localizar e deduplicar a obra | DOI normalizado, URL canônica ou chave sem_doi documentada. Índice único ux_fonte_doi no original, ausente nas projeções. | `10.17632/4g5t95nnxf.2` |
| `data_de_acesso` | `TEXT` | Data de consulta ou importação para identificar a revisão | Data ISO AAAA-MM-DD. Não usar como data de coleta. | `2026-12-07` |
| `base_origem` | `TEXT` | Canal de ingestão para reconstruir o percurso | Nome da API, leitura_manual ou BioDessert_* conforme o importador. | `BioDessert_FCQ` |
| `resumo` | `TEXT` | Síntese bibliográfica para triagem | Texto de metadados ou síntese da equipe. Conferir direitos antes de reproduzir resumo externo. | `Questionário alimentar` |
| `status_verificacao` | `TEXT` | Estado editorial da referência para orientar revisão | Preservar rótulo, inclusive ficha_da_equipe_a_conferir ou lido_na_integra. Não propagar aos resultados. | `conferido` |
| `limitacoes` | `TEXT` | Restrições do estudo para qualificar o uso | Texto com ressalvas dos autores ou equipe, identificando a origem. Ausência não libera o uso. | `Amostra de conveniência` |

## 2. `resultado_agregado`

Uma medida ou ficha documental por ID. As 978 linhas vêm dos conectores e das [fichas manuais](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/dados/resultados_agregados_semente.csv). A auditoria local `testes_locais/cobertura/registros.csv` distingue 594 resultados de origem, 324 estatísticas da equipe, 44 cálculos derivados (17 SOLID e 27 Ávila) e 16 fichas sem medida. Para cálculos, conservar a indicação dos operandos e da transformação. Disponibilidade de valor não certifica aprovação científica.

| Campo | Tipo SQLite | Descrição e finalidade | Origem, formato, domínio e restrições | Exemplo |
|---|---|---|---|---|
| `id_resultado` | `TEXT PK` | Chave de recuperação da medida ou ficha | Código do importador (FR_, KW_, FCQ_, POF_PUB_, AMZ_PERC_, entre outros) ou da semente. Não renumerar. | `R003` |
| `id_fonte` | `TEXT FK` | Vínculo obrigatório com a referência | Usar fonte.id_fonte existente, inclusive nos derivados. | `API_freire` |
| `publico_descricao` | `TEXT` | População para avaliar a aplicabilidade | Descrição agregada do estudo. Distinguir avaliadores, painel e amostra geral. | `Adultos do painel` |
| `local` | `TEXT` | Área de coleta para delimitar extrapolações | País, região ou município publicado. Não inferir de outra amostra. | `Limeira-SP` |
| `amostra_n` | `TEXT` | Tamanho da amostra para contextualizar a medida | Contagem textual na unidade amostral do estudo. Pode diferir da base da linha. Respeitar máscara FCQ. | `177` |
| `metodo` | `TEXT` | Procedimento para interpretar o resultado | Texto do instrumento, ensaio ou tratamento computacional. Identificar classificação automática. | `Questionário` |
| `produto_avaliado` | `TEXT` | Estímulo para comparar produtos equivalentes | Nome técnico ou categoria documentada. Não atribuir produto específico ao perfil geral. | `Iogurte` |
| `variavel` | `TEXT` | Medida ou atributo para busca temática | Rótulo de origem ou mapeamento do conector. Conservar distinção entre menção e avaliação. | `Textura` |
| `categoria` | `TEXT` | Opção ou estrato que delimita a medida | Categoria do instrumento ou recorte. Manter limites e códigos confirmados. | `Faixa A` |
| `condicao_experimental` | `TEXT` | Condição ou marcador para separar recortes | Descrição ou indicadores do importador. Amazon usa dado_comercial=true e fonte_secundaria_mercado. | `recorte=conservador` |
| `valor` | `TEXT` | Resultado para interpretação ou comparação | Número em texto, literal ou ausência documentada. Ler com unidade, base e estado. FCQ protegido passa de sentinela a NULL na projeção. | `0` |
| `unidade_ou_escala` | `TEXT` | Unidade do valor para evitar conversões indevidas | Preservar unidade e extremos da escala quando conhecidos, como %, menções ou R$/UC/mês. | `menções` |
| `tipo_evidencia` | `TEXT` | Natureza da informação para orientar o uso | Usar o domínio observado abaixo. Preservar a distinção entre tendência e medida experimental. | `intenção de compra` |
| `denominador` | `TEXT` | Base da medida para interpretar taxa ou percentual | Número textual com tipo_denominador. Não preencher com amostra_n por conveniência nem reconstruir bases protegidas. | `100` |
| `tipo_denominador` | `TEXT` | Unidade ou condição da base para aferir comparabilidade | Participantes, marcações, avaliações, repetições, UCs ou indicação de base sem divulgação ou inaplicável. | `participantes` |
| `margem_editorial` | `TEXT` | Incerteza de leitura para sinalizar aproximação | Texto de estimativa e margem na unidade original, quando informada. Não interpretar como intervalo estatístico. | `Leitura aproximada da figura` |
| `precisao_estatistica` | `TEXT` | Medida ou estado da precisão para avaliar incerteza | Registrar intervalo, nível e unidade se publicados ou marcador de ausência. Não estimar sem método. | `nao_determinada` |
| `pagina_ou_tabela` | `TEXT` | Localizador para conferir a extração | Página, seção, figura, tabela ou versão de consulta. Um localizador genérico pode exigir o banco original. | `p. 3, Tabela 4` |
| `status_verificacao` | `TEXT` | Classificação editorial da linha para indicar cautela | Conservar grafia original. Distinguir conferido, homologado, homologável, aproximado, conflitante, com ressalvas, pendente, indisponível, ausente e dado comercial. | `a_conferir_no_original` |
| `observacao` | `TEXT` | Contexto da auditoria para explicar exceções | Nota textual ou JSON do conector. Registrar supressão, diferenças entre versões ou operandos sem revelar dados protegidos. | `Suprimido por privacidade (n < 5)` |

Os nove rótulos observados em `tipo_evidencia` são preferência declarada, intenção de compra, comportamento observado, aceitação sensorial, medição físico-química, tendência de mercado, associação espontânea, evidência complementar de mercado lácteo e evidência complementar sobre lácteos probióticos. O campo sozinho não determina o desenho do estudo.

## 3. `produto_mercado`

Uma família comercial por linha no recorte Amazon. O importador exclui 63 das 7.327 famílias. Das 7.264 restantes, 6.803 têm estado `pendente_automatica`. A inclusão no catálogo não comprova revisão manual, eficácia ou composição.

| Campo | Tipo SQLite | Descrição e finalidade | Origem, formato, domínio e restrições | Exemplo |
|---|---|---|---|---|
| `id_produto` | `TEXT PK` | Identificador para ligar a família ao conector | Amazon usa AMZ_ seguido de familia.parent_asin. OFF_ identifica outra origem quando aplicável. Não confundir com variante. | `AMZ_EXEMPLO` |
| `nome_comercial` | `TEXT` | Título de familia.titulo para consulta local | Texto de anúncio restrito. Ambas as projeções o omitem integralmente. | `NULL` |
| `categoria` | `TEXT` | Tipo para agrupar produtos | Rótulos de tipo_produto em ordem de posição, separados por barra vertical quando múltiplos. Não confundir com alegação. | `iogurte` |
| `marca` | `TEXT` | Indicação comercial para pesquisa exploratória | Texto vindo de familia.loja. Pode indicar vendedor. Duas filtragens omitem 220 valores. Não usar como prova de fabricante. | `Loja Exemplo` |
| `atributos_declarados` | `TEXT` | Resumo da classificação para triagem | Pares chave=valor separados por ponto e vírgula, vindos de classificacao_produto (estado, alegacao, confianca). Não representam análise laboratorial. | `estado=direto` |
| `ingredientes_declarados` | `TEXT` | Composição declarada para consulta de rótulo | Texto quando fornecido. O importador Amazon preenche sentinela. Não concluir ausência de ingrediente. | `Não informado` |
| `preco_e_data` | `TEXT` | Cotação contextual para comparação histórica | Preservar moeda, base de preço e data quando disponíveis. Amazon usa sentinela aqui. Sem máscara fixa. | `Não informado` |
| `fonte` | `TEXT` | Nome da coleção para atribuição | Texto do importador, sem FK para a tabela fonte. Não combinar mercados automaticamente. | `Amazon Reviews 2023` |
| `data_de_acesso` | `TEXT` | Data de importação para localizar o recorte | ISO AAAA-MM-DD. Não representa data de avaliação ou venda. | `2026-12-07` |

## 4. `raw_resposta`

Uma resposta bruta por chave de coleta. Na revisão distribuída há somente a ficha bibliográfica API_kowalska. A exportação CSV convencional não inclui esta tabela.

| Campo | Tipo SQLite | Descrição e finalidade | Origem, formato, domínio e restrições | Exemplo |
|---|---|---|---|---|
| `id_registro` | `TEXT PK` | Chave para recuperar o objeto bruto | Código da origem, sem FK declarada. Verificar correspondência com fonte ou produto antes de associar. | `API_kowalska` |
| `base_origem` | `TEXT` | Provedor para interpretar o objeto | Nome do coletor ou base parceira conforme recebido. | `BioDessert_Kowalska` |
| `json_original` | `TEXT` | Conteúdo para conferência técnica | JSON em texto. Validar estrutura no consumidor. Preservar no ambiente autorizado, sem reproduzir conteúdo privado. | `{}` |
| `data_de_acesso` | `TEXT` | Data da captura para conferir versão | ISO AAAA-MM-DD conforme a coleta. | `2026-12-07` |

## 5. `log_busca`

Uma execução de coleta por linha. Tabela vazia nesta revisão. Aqui e nas quatro seções seguintes, as origens são previstas pelo esquema e os exemplos são fictícios. Não há dados para confirmar domínios fechados ou formatos adicionais.

| Campo | Tipo SQLite | Descrição e finalidade | Origem, formato, domínio e restrições | Exemplo |
|---|---|---|---|---|
| `id` | `INTEGER PK` | Sequência interna para ordenar execuções | Inteiro gerado pelo SQLite com AUTOINCREMENT. Escopo local. | `1` |
| `base` | `TEXT` | Serviço consultado para identificar o provedor | Nome do conector da busca. | `PubMed` |
| `expressao` | `TEXT` | Termos para reproduzir a busca | Consulta textual conforme sintaxe da base. Excluir credenciais e dados pessoais. | `yogurt AND preference` |
| `data` | `TEXT` | Momento para delimitar a busca | Texto temporal da execução. Preferir data ISO e explicitar fuso se houver hora. | `2026-12-07` |
| `n_retornado` | `INTEGER` | Volume de registros devolvidos para avaliar cobertura | Contagem inteira não negativa da resposta, em registros. Distinguir página e universo total. | `10` |
| `n_novos` | `INTEGER` | Volume incorporado para avaliar duplicação | Contagem inteira não negativa de registros inéditos no mesmo escopo da busca. | `4` |
| `erro` | `TEXT` | Diagnóstico de falha para orientar revisão | Mensagem técnica sem chaves, URLs privadas ou conteúdo recebido. Manter vazio se não aplicável. | `Tempo limite` |

## 6. `publico`

Um segmento descrito na fonte por linha. Usar apenas características de grupo, sem identificação de indivíduos.

| Campo | Tipo SQLite | Descrição e finalidade | Origem, formato, domínio e restrições | Exemplo |
|---|---|---|---|---|
| `id_publico` | `TEXT PK` | Código do segmento para ligar preferências | Chave textual local única. Não reutilizar ID de participante. | `SEG_A` |
| `descricao_publico` | `TEXT` | Caracterização para definir a população | Descrição coletiva conforme estudo. Evitar combinações que individualizem pessoas. | `Painel adulto` |
| `faixa_etaria` | `TEXT` | Intervalo para comparar públicos | Faixa em anos conforme a fonte. Manter limites e inclusão das extremidades. | `18 a 24 anos` |
| `contexto` | `TEXT` | Cenário para interpretar o segmento | Texto do ambiente ou situação de consumo documentada. | `Consumo domiciliar` |
| `criterio_segmentacao` | `TEXT` | Regra para reproduzir o agrupamento | Texto com variável e corte da fonte. Distinguir recorte criado pela equipe. | `Faixa de idade publicada` |
| `id_fonte` | `TEXT FK` | Referência para auditar a segmentação | Vincular ao código existente em fonte.id_fonte. | `API_fcq` |

## 7. `preferencia_atributo`

Uma evidência sobre um atributo e um segmento, conforme instrumento ou tabela do estudo. Preservar método e base de resposta.

| Campo | Tipo SQLite | Descrição e finalidade | Origem, formato, domínio e restrições | Exemplo |
|---|---|---|---|---|
| `id_registro` | `TEXT PK` | Chave para recuperar a observação agregada | Código textual único da ficha. | `PREF_A` |
| `id_publico` | `TEXT FK` | Segmento para contextualizar a preferência | Referenciar publico.id_publico existente. Não inferir correspondência pela idade apenas. | `SEG_A` |
| `atributo` | `TEXT` | Característica para agrupar evidências | Categoria da fonte, por exemplo sabor, textura ou preço. Preservar o conceito original. | `textura` |
| `preferencia_ou_resultado` | `TEXT` | Resposta ou tendência para interpretar a escolha | Texto ou valor textual da fonte. Manter distinção entre menção e preferência. | `Opção A mencionada` |
| `medida` | `TEXT` | Métrica para comparar respostas | Indicar unidade, escala e base quando aplicáveis. Distinguir frequência de percentual. | `menções` |
| `metodo` | `TEXT` | Procedimento para qualificar a medida | Nome do método publicado. Não tratar associação livre como teste hedônico. | `Associação livre` |
| `produto_avaliado` | `TEXT` | Estímulo para limitar a generalização | Texto ou categoria de produto segundo o estudo. | `Iogurte` |
| `tamanho_amostra` | `TEXT` | Base amostral para avaliar alcance | Contagem textual e unidade amostral da fonte. Não somar escolhas múltiplas. | `100 participantes` |
| `id_fonte` | `TEXT FK` | Origem para conferir o resultado | Referenciar fonte.id_fonte e verificar compatibilidade com o segmento. | `API_freire` |

## 8. `necessidade_interesse`

Uma necessidade ou interesse descrito na fonte. Registrar o escopo da declaração sem atribuir eficácia a ingredientes ou produtos.

| Campo | Tipo SQLite | Descrição e finalidade | Origem, formato, domínio e restrições | Exemplo |
|---|---|---|---|---|
| `id_necessidade` | `TEXT PK` | Chave para recuperar o tema | Código textual único da ficha. | `NEC_A` |
| `categoria` | `TEXT` | Classe para organizar necessidades | Rótulo temático do estudo ou classificação identificada da equipe. | `conveniência` |
| `descricao` | `TEXT` | Conteúdo para explicar o interesse | Síntese fiel da declaração ou interpretação identificada como tal. | `Interesse por porção individual` |
| `publico_relacionado` | `TEXT` | Grupo para delimitar aplicabilidade | Descrição agregada da fonte. Sem FK declarada e sem ligação automática por nome. | `Painel adulto` |
| `contexto` | `TEXT` | Cenário para interpretar a necessidade | Texto da situação de consumo ou da pergunta. | `Compra semanal` |
| `tipo_evidencia` | `TEXT` | Natureza para distinguir declaração e inferência | Rótulo sustentado pelo método. Sem vocabulário fechado confirmado nesta tabela. | `interesse declarado` |
| `id_fonte` | `TEXT FK` | Referência para localizar a evidência | Vincular a fonte.id_fonte existente. | `API_freire` |

## 9. `comportamento`

Uma evidência agregada de comportamento por linha. Distinguir aquisição, ingestão e hábito relatado.

| Campo | Tipo SQLite | Descrição e finalidade | Origem, formato, domínio e restrições | Exemplo |
|---|---|---|---|---|
| `id_comportamento` | `TEXT PK` | Chave para recuperar o comportamento | Código textual único da ficha. | `COMP_A` |
| `categoria` | `TEXT` | Classe para reunir comportamentos comparáveis | Conceito documentado pela fonte, como aquisição ou frequência declarada. | `aquisição` |
| `descricao` | `TEXT` | Definição para delimitar o evento | Texto com produto, período e contexto quando disponíveis. | `Aquisição mensal de iogurte` |
| `resultado` | `TEXT` | Medida ou síntese para interpretar o evento | Texto com unidade, escala, período e base da fonte quando pertinentes. Não deduzir ingestão. | `2 ocorrências por mês` |
| `metodo` | `TEXT` | Procedimento para avaliar o alcance | Método publicado ou cálculo identificado. Separar registro de compra e autorrelato. | `Caderneta coletiva` |
| `publico_relacionado` | `TEXT` | População para delimitar a interpretação | Descrição agregada, sem FK declarada. Manter a unidade de observação. | `Unidades de consumo` |
| `id_fonte` | `TEXT FK` | Vínculo para localizar a origem | Usar fonte.id_fonte existente. | `API_pof` |
