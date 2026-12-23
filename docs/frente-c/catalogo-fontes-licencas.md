# Frente C · Fontes, licenças e condições de uso

Revisão documental de 22/12/2026 para o DataHub. [Curadoria](curadoria-cientifica.md) · [Matriz de validação](matriz-validacao.csv)

A referência técnica é a Frente C em `18cd454`. Os caminhos abaixo partem da raiz desse repositório. Consulte as [atribuições e restrições da revisão](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/docs/licencas-dados.md), o [manifesto dos arquivos distribuídos](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/dados/publicacao/manifesto.json) e os [importadores](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/frente_c/integracao.py). Arquivos em `data/` são referências de auditoria local, sem garantia de acesso pelo Git. A C2 não incorpora bases. Nos caminhos abreviados, `pub/` significa `dados/publicacao/`. Salvo indicação diferente, o destino de cada série é `pub/unico.sqlite`, tabelas `fonte` e `resultado_agregado`, ligado por `id_fonte`. A matriz usa o nome do arquivo sem extensão.

## Decisão de uso por canal

O quadro propõe limites conservadores para o projeto acadêmico. A licença indica condições da obra ou do depósito. A decisão de compartilhar ainda depende de autorização institucional, consentimento aplicável e direitos de terceiros. **Pendente** significa que não foi comprovada autorização para aquele canal. Não encaminhar ao Gemini ou a outro serviço externo enquanto pendente. Acesso técnico e disponibilidade de uma rota não concedem permissão.

| Fonte | Licença e objeto | Pesquisa local | Demonstração | Exportação e redistribuição | Processamento externo |
|---|---|---|---|---|---|
| POF | Uso estatístico documentado, sem licença específica confirmada para republicar o tratado integral | Agregados e acervo autorizado | Indicadores protegidos | Apenas síntese estatística autorizada com crédito, sem chaves ou microdados | Pendente |
| Freire | Sem licença confirmada para reprodução substancial ou microdados | Conferência de fichas | Síntese própria atribuída | Reprodução de instrumentos, imagens, tabelas ou dados individuais pendente | Pendente, inclusive menções |
| Kowalska | Artigo BY-NC 4.0, p. 811 | Acadêmica não comercial | Agregados atribuídos | Adaptações do artigo com crédito e indicação das mudanças, sem fins comerciais. Depósito separado excluído | Pendente |
| FCQ | Depósito v2 BY 4.0 | Fonte autorizada e projeção | Distribuições protegidas | No projeto, apenas agregados protegidos com crédito. A licença do depósito não se estende automaticamente ao instrumento de terceiros | Pendente |
| Amazon | Sem licença geral atribuída pelo depositário | Piloto autorizado | Somente síntese própria após revisão do recorte | Sem autorização comprovada para republicar conteúdo ou derivados. Não redistribuir anúncios, avaliações ou identificadores individuais | Pendente |
| SOLID | Depósito v2 BY 4.0, divulgação agregada no instrumento | Acervo autorizado | Agregados | Só agregados atribuídos, sem vínculos de linha. Conferir direitos do artigo à parte | Pendente |
| Ávila | Direitos reservados conforme ficha de origem | Análise local | Síntese própria com crédito | Reprodução substancial de tabelas, figuras, exemplos literais e questionário pendente | Pendente |
| AI4Dairy | Dados BY-NC 4.0, artigo BY 4.0 | Pesquisa não comercial | Indicadores agregados respeitando coortes | Projeto limita a agregados com atribuição e citação NECTAR. Não redistribuir o SQLite individual por este fluxo | Pendente |
| Filbido | Artigo BY 4.0 | Conferência | Ficha identificada como pendente | Obra sob BY com atribuição, manter ressalva nas adaptações | Pendente |
| Gupta | Artigo BY 4.0 | Conferência | Ficha identificada como pendente | Mesmas condições BY, identificar adaptações e materiais de terceiros | Pendente |
| Morais | PDF informa Creative Commons Attribution, versão não explicitada no aviso conferido | Conferência | Ficha identificada como pendente | Preservar autoria e origem. Confirmar versão antes de redistribuir a obra | Pendente |
| Baker | Artigo BY 4.0 | Revisão bibliográfica | Referência contextual | Citação e síntese atribuída, sem contar como ensaio | Pendente |

Para [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) e [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/), preservar autoria, fonte, avisos, link da licença e alterações. NC restringe o uso comercial. Os limites internos acima podem ser mais estreitos. Não há aprovação geral para publicação irrestrita do acervo.

## Oito fontes principais

### POF/IBGE · `API_pof`

[Pesquisa de Orçamentos Familiares 2024–2025](https://ftp.ibge.gov.br/Orcamentos_Familiares/Pesquisa_de_Orcamentos_Familiares_2024_2025/Microdados/), Instituto Brasileiro de Geografia e Estatística, autor institucional. 2025 é o ano cadastrado. O [inventário original](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/recursos/pof/originais.json) identifica URLs e hashes, incluindo Dados.zip e Cadastro_de_Produtos.zip. Em `data/pof_2024_2025/tratados/pof.sqlite3`, aquisicoes, unidades_consumo, moradores e produtos sustentam a seleção de códigos, deduplicação por UC no recorte e ponderação. A [série nacional](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/recursos/pof/publicacao.json) de 30/11/2026 fornece seis despesas por UC. A projeção `pub/pof.sqlite` usa dominio e celula. Ver [método e limites](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/docs/metodologia-pof.md).

### Freire · `API_freire`

[Understanding consumer perceptions to guide the design of functional yogurts: Evidence from a Brazilian online survey](https://doi.org/10.1016/j.foodres.2025.117874), 2026. C. E. C. de A. Freire, C. de S. Moreira, V. C. de Souza, G. R. Massola, A. A. de Assis, I. Patinho, S. M. de Alencar e A. S. M. Cesar. USP e Universidade Metodista de Piracicaba entre as afiliações do [registro bibliográfico](https://pubmed.ncbi.nlm.nih.gov/41352800/). Artigo → `data/evidencias_cientificas.db` → `pub/freire.sqlite`. Uma ficha em estudos_cientificos e 83 registros em perfil_demografico, preferencias_sabores, ingredientes_funcionais_preferidos, motivacoes_consumo, barreiras_consumo, classes_tematicas, habitos_consumo e limitacoes_estudos ou evidencias_qualitativas conforme a origem. [Extração e suporte](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/docs/freire-camada-analitica.md) por figura, tabela ou texto. Microdados e apêndices não comprovados no acervo.

### Kowalska · `API_kowalska`

[Evaluation of a New Dairy Product with Potential Functional Properties](https://doi.org/10.32383/appdr/196513), M. K. Kowalska, H. Sołtysiak, M. Feszterova, P. Turek e A. Zbikowska. Polish Pharmaceutical Society, volume de 2024, publicação online em 2025. [Registro da Universidade de Economia de Cracóvia](https://drd.uek.krakow.pl/metadata/2168383910). A tabela fonte identifica `793.pdf`, hash e licença. `data/kowalska/kowalska.sqlite3` → `pub/kowalska.sqlite`. Transcrição de agregados, tradução dos rótulos e ligação de origem, base_agregacao, resultado_agregado, teste_associacao e observacao_auditoria. O [depósito separado](https://doi.org/10.58116/UEK/PUBLZH) consta localmente como BY-NC-ND 4.0, sem reconfirmação externa. Não usar sua licença para o artigo nem adaptar esse depósito.

### FCQ Brazil · `API_fcq`

[Food Choice motives in a Brazilian sample - Food Choice Questionnaire](https://data.mendeley.com/datasets/4g5t95nnxf/2), Diogo Da Cunha, Universidade Estadual de Campinas, Mendeley Data v2, 2021, DOI `10.17632/4g5t95nnxf.2`. A tabela fcq_arquivo de `data/fcq/fcq.sqlite3` registra `raw_data_file.xls` e `FCQmeans_data_file.xls` (Plan1), mais `Codebook.pdf`. Manter as duas planilhas de 525 linhas separadas. Mapear fcq_codigo e itens, contar o perfil em v_fcq_perfil_socioeconomico e proteger partições. A projeção `pub/fcq.sqlite` contém perfil_protegido e notas. As 87 linhas do consolidado descrevem o perfil original agregado. [Método](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/docs/fcq-api.md).

### Amazon Reviews 2023 · `API_amazon`

[Amazon Reviews’23](https://amazon-reviews-2023.github.io/main.html), McAuley Lab, UC San Diego. Y. Hou, J. Li, Z. He, A. Yan, X. Chen e J. McAuley. 2023 identifica a coleção. Em `data/amazon_piloto/etapa6/amazon_reviews.sqlite`, artefato_oficial registra hashes e as origens [metadados](https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023/blob/main/raw/meta_categories/meta_Grocery_and_Gourmet_Food.jsonl) e [avaliações](https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023/blob/main/raw/review_categories/Grocery_and_Gourmet_Food.jsonl). Classificação de familia, classificacao_produto e tipo_produto → produto_mercado. Avaliações elegíveis e percepções → estatísticas em `pub/amazon.sqlite` e no consolidado. [Declaração do depositário](https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023/discussions/1) e [método](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/docs/amazon-api.md).

### SOLID Consumer EU · `API_solid`

[SOLID consumer survey dataset](https://data.mendeley.com/datasets/24nbmf7bzz/2), Raffaele Zanoli, Università Politecnica delle Marche, v2 de 2019, DOI `10.17632/24nbmf7bzz.2`. O ano de 2021 no cadastro corresponde ao artigo [Consumer perception of sustainable practices in dairy production](https://doi.org/10.1186/s40100-020-00175-z), S. Naspetti, S. Mandolesi, J. Buysse, T. Latvala, P. Nicholas, S. Padel, E. J. Van Loo e R. Zanoli. Em `data/solid_auditoria/originais/`, `SOLID_CONSUMER_UK.docx` e `sCONSUMER_UE Xmplus reshaped.dat` → `data/solid/solid.sqlite`, origem, variavel, grupo_experimental, base_agregacao e resultado_agregado. Posições confirmadas, agregação por braço e revisão em anotacao_auditoria. `pub/solid.sqlite` substitui observacao_validada e medida_validada por medias_protegidas.

### Ávila · `avila_2020`

[Analysis of the perception and behaviour of consumers regarding probiotic dairy products](https://doi.org/10.1016/j.idairyj.2020.104703), 2020. B. P. Ávila, P. P. da Rosa, T. A. Fernandes, R. G. Chesini, P. A. Sedrez, A. P. T. de Oliveira, G. N. Mota, M. A. Gularte e V. F. B. Roll. UFPel e USP. PDF de `data/avila_auditoria/` identificado em fonte.sha256_pdf e CSVs 7.1–7.2 → `data/avila/avila.sqlite` → `pub/avila.sqlite`. A etapa 7.3 registra 182 resultados, 91 de auditoria e 91 integrados, além de evidencia_qualitativa e anotacao_auditoria. Preservar localizadores e operandos, sem reproduzir exemplos literais.

### AI4Dairy / NECTAR · `ai4dairy_nectar_2026_local`

[Open-source benchmarking of dairy and dairy-free products](https://doi.org/10.1016/j.fufo.2026.101253), A. O. Koosis, C. Cotto e E. Kuhl, Stanford University, 2026. A tabela referencia inclui o [preprint do mesmo estudo](https://doi.org/10.64898/2026.08.14.744929) e [Taste of the Industry 2026](https://www.nectar.org/sensory-research/2026-taste-of-the-industry), NECTAR / Food System Innovations, coleta Palate Insights. Citar também NECTAR. Na [revisão 891c56d](https://github.com/LivingMatterLab/AI4Food/tree/891c56d7306737fe9658a06e6f503f083558b97f/AI4Dairy), `data/responsesdairy_public.csv` e `data/data_dictionary.csv` sustentam a normalização de participante, avaliacao, resposta, escala e selecao_cata. `data/etapa_9_6/ai4dairy.sqlite3` → `pub/ai4dairy.sqlite`. A integração da etapa 9.7 em `frente_c_pesquisa.sqlite3` fornece apenas fonte e resultado_agregado a `pub/pesquisa.sqlite`. A licença do artigo não amplia a dos dados.

## Referências complementares

As [fontes manuais](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/dados/fontes_semente.csv) e os [resultados transcritos](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/dados/resultados_agregados_semente.csv) usam os mesmos IDs do consolidado. Consulte a [conferência das fichas](curadoria-cientifica.md#conferência-dos-sete-resultados). Para as fichas abaixo, o nome do PDF local não é identificador bibliográfico. A evidência é o artigo e o localizador indicado.

| ID e obra | Autoria, instituição e ano | Origem e uso |
|---|---|---|
| `filbido_2019` · [Perfil do consumidor de alimentos lácteos funcionais em Cuiabá-MT](https://periodicos.ifpb.edu.br/index.php/principia/article/view/2384) | G. S. Filbido, J. P. A. Siquieri e A. G. Bacarji, IFMT, 2019 | Seção 4.1, quadros de compra, percentuais R003–R004. A revista informa DOI `10.18265/1517-03062015v1n45p31-39`, embora o banco use sem_doi. |
| `gupta_2022` · [Plant and Dairy-Based Yogurts: A Comparison of Consumer Sensory Acceptability Linked to Textural Analysis](https://www.mdpi.com/2304-8158/11/3/463) | M. K. Gupta, D. D. Torrico, L. Ong, S. L. Gras, F. R. Dunshea e J. J. Cottrell, University of Melbourne e Lincoln University, 2022 | DOI `10.3390/foods11030463`, Tabela 4, médias R006–R007. |
| `morais_2023` · [Impact of Sugar Reduction on Physicochemical and Nutritional Quality of Yogurt and Sensory Response with Label Stimulation](https://doi.org/10.1155/2023/1439953) | F. A. de Morais, M. T. Cavalcanti, L. S. Olegario, T. Q. Santos, M. E. M. Evangelista, G. B. de Oliveira, A. G. Santana, M. V. Souto, S. B. da Fonseca e M. C. Gonçalves, UFCG entre as afiliações, 2023 | Tabela 4, p. 9, médias R008–R010. |
| `baker_2022` · [Consumer Acceptance toward Functional Foods: A Scoping Review](https://www.mdpi.com/1660-4601/19/3/1217) | M. T. Baker, P. Lu, J. A. Parrella e H. R. Leggette, Texas A&M University, 2022 | DOI `10.3390/ijerph19031217`. Ficha de revisão em fonte, sem linha quantitativa no consolidado. |
