# Frente C · Curadoria científica e pendências

C2 · 22/12/2026 · DataHub. [Catálogo e regras por canal](catalogo-fontes-licencas.md) · [Matriz em CSV](matriz-validacao.csv)

## Como revisar a matriz

Recorte da Frente C em `18cd454`. Para reproduzir as contagens, agrupar resultado_agregado por id_fonte, status_verificacao e tipo_evidencia em cada SQLite de dados/publicacao. Filtrar destino antes de somar registros. A matriz cobre 1.563 resultados em 31 grupos (978 + 585). Essa conferência por grupo não equivale à validação científica individual dos resultados. As 37 linhas descrevem quatro universos.

| Unidade | Cobertura |
|---|---|
| Resultado de unico | 978 em 28 grupos. POF 6, Freire 83, Kowalska 273, FCQ 87, Amazon 324, SOLID 107, Ávila 91 e fichas manuais 7. |
| Resultado de pesquisa | 585 em três grupos de AI4Dairy. Aceitação sensorial 292, intenção de compra 194 e preferência declarada 99. Há 573 bases de pessoas e 12 de comparações pareadas. Não somar como participantes. |
| Referência de contexto | Baker, uma ficha sem resultado. Completa as 11 fontes de unico. Artigo, preprint e relatório NECTAR do conjunto adicional não representam três amostras independentes. |
| Família Amazon | Cinco classes de uma mesma triagem, antes da integração. |

A coluna estado_original preserva a grafia da camada indicada. correspondencia_proposta serve para filtragem, sem alterar cadastros. CONFERIDO indica cotejo, OBSERVADO indica ocorrência registrada, HOMOLOGADO_NO_ESCOPO e HOMOLOGADO_LOCAL mantêm os limites da revisão de origem. CONTEXTO não fornece estimativa de efeito. MERCADO identifica evidência comercial ou seleção de produto. EXCLUÍDO fica fora do recorte. PENDENTE requer exame humano. As outras classes são detalhadas abaixo. protegidos_valor conta supressões da medida, sem cobrir todos os riscos de identificação.

Não herdar automaticamente o estado de fonte. Por exemplo, Ávila tem fonte homologada e resultados candidatos. Freire tem ficha conferida no PDF e resultados conflitantes. As três fontes manuais permanecem ficha_da_equipe_a_conferir. A presença em sinal_empirico, inclusive de 85 conflitos e sete pendências, não constitui aprovação.

### Evidências reaproveitadas

Na origem, consultar `data/banco_unico_auditoria/relatorio_8_1.md`, `classificacao_978.csv` na mesma pasta e `etapa_8_8/relatorio_8_8.md`. O inventário local `testes_locais/cobertura/registros.csv` distingue 594 resultados de origem, 324 estatísticas da equipe, 44 cálculos derivados (17 SOLID e 27 Ávila) e 16 sem medida informada. É uma classificação operacional. Os 594 podem incluir reproduções a partir de dados da fonte. Manter separados os 7.264 produtos.

Os testes em `testes_locais/cobertura/max-audit.log` sustentam verificações técnicas. A recomendação em `data/etapa_9_9/relatorio_final.md` e a aprovação relatada em `data/etapa_9_10/relatorio_final.md` limitam AI4Dairy à pesquisa local não comercial. A data de 12/12/2026 corresponde à etapa 9.10. Não foi identificado signatário individual ou termo coletivo de homologação científica geral. Data da publicação, autoria bibliográfica e data desta conferência não substituem esses metadados.

### O que cada medida permite dizer

- POF observa aquisições domiciliares registradas e despesas ponderadas por unidade de consumo. Não mede ingestão individual. FCQ descreve o perfil de respondentes. Freire reúne declarações, hábitos autorrelatados e temas de pesquisa online.
- Em Kowalska separar resultados sensoriais, perfil e testes de associação. Conferir teste_associacao e observacao_auditoria antes de interpretar correlações. Associação não estabelece causalidade.
- SOLID combina seis resultados publicados, 84 reproduzidos e 17 derivados em cenários experimentais. Comparar braços compatíveis e preservar a distinção entre intenção e compra efetiva. Ver `data/solid_auditoria/`.
- Ávila registra percepções e contrastes entre grupos. AI4Dairy reúne 1.437 participantes e 3.220 avaliações. Respostas repetidas, escolhas múltiplas e comparações pareadas exigem bases próprias. Aceitação experimental e intenção declarada não demonstram benefício clínico.

## Decisões por grupo

### 89 conflitos · CONFLITO

- Kowalska, 67. Conferir a inversão de grupos etários e seus limites nas Tabelas 3 (24, p. 801), 5 (24, p. 802), 6 (12, p. 803) e Figura 1 (4, p. 796). Os três casos restantes envolvem recálculo de índice sensorial, interesse em provar versus comprar e identificação do material de pH nas pp. 807–808. Preservar leituras concorrentes. Suspender contrastes que dependam delas.
- Freire, 21. Escolaridade na Figura 6E tem seis leituras de texto e seis gráficas. Há seis entradas de hábitos entre método (três com base 177) e resultados (três sem denominador seguro, Figura 6F), mais três notas metodológicas. Não somar versões nem selecionar a mais conveniente para gráficos.
- FCQ, um registro de idade abaixo do critério de 18 anos. Manter a supressão e revisar elegibilidade com a fonte. Não corrigir idade por inferência.

### 33 aproximações · APROXIMADO

Freire tem 13 estimativas (Figura 4A, duas, 4B e 4C, cinco cada, e seção 3.3, uma). Evitar precisão além da leitura disponível. FCQ tem seis categorias de escolaridade e cinco de renda com deslocamento de um código. A ordem das frequências frente à Tabela 1 apoia o mapeamento aproximado dos rótulos. Preservar as contagens e conferir o código antes de cruzar. Kowalska tem nove ingredientes na Figura 3, p. 806, totalizando 178,9%. A hipótese de múltiplas respostas permanece sem base confirmada. Não normalizar para 100%.

### Ávila · 36 RESSALVA e 51 CANDIDATO

Conforme `data/avila/relatorio_7_3.md`, Tabela 2, p. 3, as distribuições de idade, gênero, escolaridade e consumo por grupo não trazem contagens suficientes para reconstruir as bases. Manter 11 zeros observados e 25 outras medidas como descrições. Na Tabela 4, p. 3, separar 24 medidas publicadas e 27 diferenças calculadas. Conferir operandos, sentido, escala e arredondamento antes da homologação. Quatro itens de contexto completam os 91. A cópia de auditoria não constitui nova amostra.

## Conferência dos sete resultados

Cotejo documental da C2. Todos permanecem `a_conferir_no_original`. Os sete valores têm correspondência nos artigos. A revisão da equipe deve incluir população, base, condição e localizador antes de eventual mudança de estado.

| ID | Localizador | Correspondência e limite |
|---|---|---|
| R003 | [Filbido, seção 4.1](https://periodicos.ifpb.edu.br/index.php/principia/article/viewFile/2384/1073), pp. 34–35 | Grupo A, frequentadores de parques, qualidade nutricional 50%. |
| R004 | Filbido, mesma seção | Grupo B, universitários, sabor 58,3%. Fatores gerais de compra em amostra de conveniência. O texto informa 120 questionários distribuídos proporcionalmente. Falta comprovação explícita dos 60 por grupo registrados nas duas fichas. |
| R006 | [Gupta, Tabela 4](https://www.mdpi.com/2304-8158/11/3/463) | Berry, aceitação global 1,89 em escala de 1 a 9. |
| R007 | Gupta, mesma tabela | Cookies, 7,20. Teste cego com 117 participantes, separado dos grupos focais de 32. Formulações diferentes impedem isolar o efeito de um ingrediente. |
| R008 | [Morais, Tabela 4](https://doi.org/10.1155/2023/1439953), p. 9 | Intenção de compra, RSY SC, sem informação sobre açúcar, 3,90. Evitar confusão com igual valor de aceitação de TY SC. |
| R009 | Morais, mesma tabela | RSY CC, com informação, 4,14. |
| R010 | Morais, mesma tabela | TY CC, com informação, 3,20. Nas três linhas a escala é 1 a 5, por imagens, sem degustação. Métodos e resultados (pp. 4 e 6) sustentam 131 respostas completas. A menção a 327 na seção ética requer esclarecimento. |

## Ausência e proteção

- No FCQ, RESPOSTA_AUSENTE (três) pode ter frequência da própria ausência. INDISPONÍVEL inclui uma categoria de sexo sem mapeamento seguro. Em Freire, seis indisponibilidades abrangem quatro perguntas sem frequência, incerteza sobre reutilização de microdados e apêndices ausentes.
- No FCQ há 31 supressões por célula pequena (n menor que cinco), 29 de idade, uma de sexo e uma de filhos. A projeção troca sentinelas por nulos e oculta bases complementares de mais quatro linhas de sexo e filhos. São 35 alterações de proteção. Não recuperar por subtração. Das 47 medidas sem valor utilizável no consolidado, 31 são protegidas e 16 não informadas.
- Denominador nulo ou “Não informado” passa de 512 na origem para 547 na publicação. A classificação de origem separa 466 disponíveis, 369 não aplicáveis, 74 desconhecidos na projeção e 69 não publicados. Não imputar zero, tamanho total da pesquisa ou base de outro grupo.

## Amazon Reviews 2023 · trilha de contagem

1. Em familia há 7.327 famílias. A chave parent_asin liga classificação e produto, com prefixo AMZ_ no consolidado. revisao_produto cobre 524 famílias distintas. A classificação distribui 263 diretas, 183 adjacentes, 15 ambíguas, 6.803 pendentes automáticas e 63 excluídas. As primeiras quatro classes formam 7.264 produtos integrados. A inclusão técnica não resolve a pertinência das 6.803 pendências.
2. Das 4.278 avaliações de origem, 22 marcadas duplicata_exata deixam 4.256 elegivel_texto. Há 125 revisadas. A classificação existente vale para esse recorte. Não presumir remoção de paráfrases ou equivalência com o filtro de outra frente. A soma das bases de notas inclui o universo anterior ao filtro textual.
3. O método contextual_e5 registra 18.093 evidências. As menções classificadas por contexto e polaridade produzem 9.620 pares avaliação–atributo. A soma de n em sinais e a dos valores dos 324 agregados por categoria, atributo e polaridade reconciliam esses pares. Uma avaliação pode contribuir para vários atributos. Em experiência, contar avaliações distintas por tipo. Em benefícios, respeitar tipo e validade. Relatos e inferência automática não demonstram eficácia clínica ou experimental.
4. A projeção remove os 7.264 nomes e 220 marcas (87 + 133 na revisão), mantendo códigos. Evitar texto, identificadores individuais, datas e reconstrução de vínculos. Há células unitárias em notas (1.062), sinais (2.400) e resultados Amazon no consolidado (73). Exigir revisão de granularidade antes de compartilhar. A retirada de nomes não elimina esse risco.
5. A origem Amazon Reviews 2023 é compartilhada com o Probio Matrix. A interseção de avaliações individuais permanece desconhecida. Família comum só indica produto potencialmente comum. Para futura comparação autorizada, alinhar versão, categoria, período, filtros e unidade de deduplicação em ambiente protegido e divulgar apenas totais seguros. Não somar as aplicações como independentes. Também não contar artigo, depósito e projeção de uma mesma pesquisa como replicações.

## Simulação e próximos controles

A [rota de consulta da origem](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/app/consulta/rotas.py) prevê POST /avaliacoes com natureza sintetico ou autorizado, declaração explícita e processamento em memória de 1 a 100 textos desidentificados de até 2.000 caracteres cada. O rótulo de origem da consulta não constitui histórico persistente de validação. Separar testes de observações científicas. Não foram identificadas linhas declaradas simuladas nos dois conjuntos de resultados. Isso não certifica a procedência de entradas futuras.

Antes de liberar um grupo, registrar responsável, data, evidência e decisão por finalidade. Priorizar conflitos, denominadores e proteção de células pequenas. As regras por canal do catálogo são recomendações de uso. A C2 não verifica nem altera filtros do DataHub, proxy ou Gemini.
