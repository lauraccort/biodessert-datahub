# Governança de dados, homologação da stack e Docker

**Estado deste documento:** inventário técnico do repositório e proposta de homologação.  
**Aprovação formal:** pendente. O repositório não contém ata, responsável aprovador ou registro de assinatura para a stack nem para a validação científica das bases.

Este documento separa evidência que pode ser verificada no código/arquivos de decisões que precisam ser confirmadas pela equipe. Números em relatórios de execução e testes são snapshots ou fixtures; não substituem validação atual nem assinatura.

## 1. Stack central: situação e proposta

### O que está implementado

| Componente | Implementação no repositório | Papel atual |
|---|---|---|
| Workbench/integração central | TypeScript, Node.js, Express (`datahub/`) | Serve a interface das três frentes, catálogo/registro de frentes, proxy HTTP e leitor opcional de uma resposta com Gemini. Porta padrão 3000. |
| API de dados da Frente B | Python, FastAPI (`app/`) | Carrega os JSONs processados, fornece rotas de ingredientes, formulações, funções, qualidade e restrições. Porta padrão 8000. |
| Serviço da Frente C | Referenciado pelo Workbench em `http://127.0.0.1:8007` | O catálogo de contratos está em `datahub/src/frentes/catalogoC.ts`; a implementação do serviço e seus arquivos de dados não estão neste repositório. |

### Proposta para aprovação

**Manter Node.js/TypeScript como camada central de integração e interface; manter FastAPI como serviço de domínio/dados da Frente B.** Não são duas implementações concorrentes da mesma API: o Workbench Node.js já registra as frentes e faz proxy, enquanto FastAPI fornece os dados próprios da Frente B. A proposta evita reescrever o motor de dados existente e define um único ponto de entrada para a integração.

| Decisão | Estado | Evidência/ação para fechar |
|---|---|---|
| Node.js/TypeScript será a camada central de integração? | **Proposta — aprovação pendente** | Aprovação do responsável técnico/produto registrada com nome, data e versão. |
| FastAPI continuará como API de dados da Frente B? | **Implementado — homologação formal pendente** | Confirmar contrato, operação e ciclo de vida do serviço. |
| FastAPI ou Node.js é a stack central homologada? | **Não há homologação formal registrada** | Não apresentar esta proposta como decisão assinada até a aprovação. |

## 2. Empacotamento Docker

**Estado atual:** não há `Dockerfile`, `compose.yaml`/`docker-compose.yml` nem `.dockerignore` no repositório. Portanto, a arquitetura abaixo é a proposta de empacotamento, não uma imagem já construída ou homologada.

### Topologia proposta

| Serviço Compose | Imagem/conteúdo | Rede e configuração |
|---|---|---|
| `datahub` | Node.js/TypeScript: compilar `datahub/src` e servir `datahub/public` no mesmo serviço. Instalar a partir de `datahub/package-lock.json` com `npm ci`. | Publicar a porta 3000. Configurar `FRENTE_B_API_URL=http://api-frente-b:8000`. Segredos (`GEMINI_API_KEY`, `NCBI_API_KEY`) somente por secret store/ambiente de execução. |
| `api-frente-b` | Python/FastAPI: instalar `requirements.txt` e iniciar `python -m app.main`. | Escutar em `0.0.0.0:8000` dentro da rede Compose; não publicar a porta no host por padrão. Montar `data/` como somente leitura. |
| `frente-c` | **Não incluído até incorporar e revisar a implementação de Frente C.** | O endereço `127.0.0.1:8007` configurado hoje é loopback do próprio container e não alcançará outro serviço. Se a Frente C for empacotada, usar nome DNS Compose, por exemplo `http://frente-c:8007`, após validar sua API e suas proteções de origem. |

O navegador acessa o Workbench; o Node.js acessa o FastAPI e os serviços externos pela rede. Não se deve tentar usar `localhost` entre containers para referenciar outro container. Os arquivos `data/processed/*.json` e entradas locais necessárias devem ser incluídos na imagem ou montados como volume de dados somente leitura. Segredos não entram em imagem, camada de build, JSON, atalhos ou Git. Recomenda-se executar como usuário não-root, fixar versões de runtime/dependências, adicionar health checks e documentar backup/atualização dos dados.

**Critérios mínimos antes de chamar Docker de homologado:** build reproduzível das duas imagens; teste de saúde e comunicação Node→FastAPI; confirmação de que consultas externas funcionam; validação de volume somente leitura; confirmação de que nenhuma chave aparece em logs/respostas/imagens; e decisão documentada sobre incluir ou não a Frente C.

## 3. Dicionário de dados mínimo

| Entidade/registro | Chaves e campos de rastreabilidade | Interpretação e limite |
|---|---|---|
| Ingrediente FDC | `id` (`ING-####`), `fontes[].fdc_id`, `ndb_number`, `composicao[].componente`, `valor`, `unidade`, `fonte_fdc_id`; composição por 100 g. | O ID interno sequencial pode mudar quando o JSON é regenerado. Usar o identificador USDA para rastreabilidade; Foundation/SR Legacy são unidos por `ndb_number`, com prioridade documentada para Foundation. |
| Ingrediente funcional | `id` (`FUN-xxx`), `fontes[].id_fonte`, `fontes[].referencia/link/data_consulta`, `curadoria.situacao_conferencia`; fatos como energia, IDA e situação legal guardam `valor` e fonte. | `"a pesquisar"`, `"a conferir"` e `"parcialmente conferido"` são estados explícitos, não valores confirmados. Faixas de artigos são contexto daquele estudo, não recomendação geral. |
| Aditivo INS | `id` (`ADI-<INS>` quando novo), número INS, classes funcionais e referência Codex. | Classe funcional possível do Codex não prova uso no produto, autorização para uma categoria brasileira nem conformidade regulatória. |
| Formulação/produto | `id` (`FORM-OFF-<código>`, `FORM-FDC-<id>` ou `FORM-ART-<id>`), `tipo_fonte`, `base`, `fontes[]`; ingredientes preservam `texto`, quantidade/unidade e origem da quantidade. | Rótulo, artigo e estimativa da plataforma são evidências diferentes. `percentual_estimado_off` não é quantidade declarada nem medida experimental. Correspondência por sinônimo não prova identidade química/composicional. |
| Dado de API externa | URL/rota consultada, identificador aceito pelo endpoint, resposta e data da consulta no Workbench. | O catálogo não congela o conteúdo da fonte. Para reprodutibilidade, registrar endpoint, parâmetros não secretos, instante, versão/data da base e licença/termos aplicáveis. |
| Tabelas da Frente C | O catálogo menciona POF, Freire, Kowalska, FCQ, Amazon Reviews 2023, SOLID, Ávila e AI4Dairy; contratos incluem `/fontes`, `/dicionario` e metodologias específicas. | A implementação e os arquivos dessas bases não estão neste checkout. A fonte exata, versão, licença e estado de cada coluna devem ser confirmados no serviço da Frente C e registrados aqui antes de homologar seus resultados. |

## 4. Inventário de origem, rastreabilidade e licença

| Arquivo/tabela ou serviço | Origem rastreável no repositório | Licença/condição documentada | Pendência |
|---|---|---|---|
| `data/raw/fdc/produtos.csv`, `nutrientes.csv`, `ingredientes.csv`, `produtos_excluidos.csv`; amostra `fdc_amostra.xlsx`; `resumo.txt` | Extração da API USDA FoodData Central; script `scripts/extracao/fdc.py`. O resumo registra data da extração, buscas, IDs divergentes e filtros. | Documentada no README como domínio público/CC0; registros derivados guardam `fdc_id`, link e data. | Confirmar os IDs divergentes anotados no resumo antes de republicar os valores afetados. Atualizar snapshots na próxima extração controlada. |
| `data/processed/ingredientes_fdc.json` | Gerado por `scripts/gerar_json/ingredientes_fdc.py` a partir dos CSVs FDC; cada componente aponta `fonte_fdc_id`. | Herdada da fonte USDA. | Conferir resultado do processo e preservar resumo/versão da extração usada na geração. |
| `data/raw/off/produtos.csv`, `ingredientes.csv`, `aditivos.csv`, `produtos_excluidos.csv`, `off_amostra.xlsx`, `resumo.txt`, `resumo_off.txt` | Open Food Facts; extrações por `scripts/extracao/off.py` e/ou dump por `scripts/extracao/off_dump.py`. Os registros de formulação preservam código, URL e data de consulta. | ODbL; atribuir a Open Food Facts contributors e avaliar compartilhamento pela mesma licença para bases derivadas publicadas. | Registrar versão/data do dump efetivamente usado em cada JSON. Não misturar amostras de API com dump integral sem identificar o método. |
| `data/raw/off/dump/` | Dump completo Open Food Facts utilizado por `off_dump.py`. | Mesmos termos ODbL. | Ignorado no Git; registrar URL, data e checksum do arquivo em cada execução de produção. |
| `data/processed/formulacoes.json` | Derivado por `scripts/gerar_json/formulacoes.py` de Open Food Facts, USDA FDC Branded e `data/artigos/formulacoes_artigos.xlsx`; metadados de cada registro identificam base/DOI/URL/data quando aplicável. | Combina licenças distintas; aplicar atribuição e obrigações por registro/base. | Fazer revisão de licença e compatibilidade antes de redistribuir o JSON agregado, especialmente para artigos e cada fonte de produto. |
| `data/artigos/formulacoes_artigos.xlsx`, `modelo_formulacoes_artigos.xlsx` | Transcrição de estudos publicados; as abas guardam autores, ano, título, DOI, link, página/tabela e data da consulta para cada formulação. | Não há uma licença única documentada para os artigos; copyright e permissões dependem de cada publicação e do uso dos dados extraídos. | Publicar um manifesto por estudo com DOI, páginas, quem transcreveu, revisão, licença/termo e permissão de redistribuição. |
| `data/funcionais/fichas_ingredientes_funcionais.xlsx` e `data/processed/ingredientes_funcionais.json` | Planilha interna de curadoria (abas `fichas` e `fontes`); saída de `scripts/gerar_json/ingredientes_funcionais.py`. Algumas fontes oficiais aparecem em `fontes`; descrições/valores de levantamento interno são explicitamente marcados como a conferir. | Planilha e conteúdo interno: titularidade, autorização e condições de compartilhamento não estão formalizadas no repositório. Fontes externas obedecem aos respectivos termos. | Identificar autor(es)/responsável, confirmar as informações sem fonte e obter assinatura de revisão. O JSON já marca parte dos registros como parcialmente conferida. |
| `data/ingredientes/aditivos_ins.csv`, `data/processed/aditivos_ins.json` | Curadoria de números INS e classes da referência Codex; transformação por `scripts/gerar_json/aditivos_ins.py`. | Referência FAO/OMS/Codex; licença de reutilização do documento não está registrada em detalhe. | Registrar versão oficial consultada, página e avaliação de reutilização. Não inferir autorização brasileira a partir da classe Codex. |
| `data/ingredientes/funcoes.csv`, `sinonimos.csv`, `regras_restricoes.csv`, `restricoes_revisadas.csv`, `restricoes_para_conferir.csv`, `relatorio_ligacao.csv` | Vocabulário, sinônimos, regras e decisões locais de curadoria; gerados/consumidos por `scripts/gerar_json/` e `app/`. | Material curado pelo projeto; autor, aprovador e licença de redistribuição não estão consistentes em todos os arquivos. | Identificar responsável, data, fonte da decisão e estado de revisão para cada linha/versão. Linhas "a conferir" não podem ser promovidas silenciosamente a aprovadas. |
| `data/processed/restricoes.json` | Derivado de ingredientes, fichas, CSVs e regras por `scripts/gerar_json/restricoes.py`; cálculos de formulação em `app/restricoes.py`. | Herdada das fontes; textos legais devem manter referência normativa. | Tratar como apoio de pesquisa. Conferência automatizada ou regras conservadoras não equivalem a parecer legal nem a validação laboratorial. |
| `docs/lista_nutrientes_relevancia.xlsx` | Planilha de apoio presente no checkout. | Não informada no repositório. | Registrar origem, autor, licença e vínculo com os campos da API. |
| FooDB (`scripts/extracao/foodb.py`, `scripts/analises/comparacao_fdc_foodb.py`) | Pipeline opcional; `data/raw/foodb/` contém apenas `.gitkeep` no repositório. | README registra uso acadêmico livre e permissão dos autores para uso comercial. | Nenhum dado FooDB é distribuído aqui; não usar/redistribuir sem validar os termos atuais. |
| MediaDive/DSMZ, ProbioMinDB/NSYSU e NCBI Datasets v2 (`datahub/src/frentes/frenteA.ts`, `catalogoNcbi.ts`) | Consultas ao vivo pelo Workbench; o endpoint/URL está no catálogo. NCBI inclui metadados de genomas, genes, taxonomia, BioSample, vírus e organelas. | Consultar e registrar os termos/licenças aplicáveis de cada provedor e produto de dados. | Resposta ao vivo não é snapshot validado. Registrar data, versão e parâmetros para qualquer resultado citado. |
| POF, Freire, Kowalska, FCQ, Amazon Reviews 2023, SOLID, Ávila e AI4Dairy | Referenciados em `datahub/src/frentes/catalogoC.ts`; os testes validam contratos contra serviço configurado localmente. Arquivos/implementação de dados não estão presentes neste repositório. | Não estabelecida neste checkout; algumas fontes podem ter condições próprias ou dados pessoais. | Dono da Frente C deve fornecer inventário por tabela, URL/citação, versão, licença, transformações e aprovação de privacidade. |

## 5. Quadro de validação e pendências

Use estes estados em relatórios e telas:

- **Verificação técnica no repositório:** teste, esquema ou auditoria automática passou; não significa confirmação científica nem aprovação da equipe.
- **Revisão de conteúdo registrada:** a fonte/decisão foi examinada e há evidência, responsável e data.
- **Assinado/homologado:** aprovação explícita de responsável autorizado, com escopo e versão. **Nenhuma assinatura geral das bases ou da stack foi localizada no repositório.**
- **Pendente:** fonte, licença, número, cruzamento ou responsável ainda precisa ser confirmado.
- **Fixture/teste:** dado artificial ou valor esperado usado apenas por teste; não é observação de produção.

| Item | Evidência disponível | Estado correto | Para fechar |
|---|---|---|---|
| FDC: coleta e junção Foundation/SR Legacy | Script registra chave de junção, precedência e ID da fonte por nutriente; `data/raw/fdc/resumo.txt` registra conferência e divergências de IDs. | **Processo técnico documentado; revisão de divergências pendente; sem assinatura no repositório.** | Validar individualmente IDs de Laranja, Leite integral e Leite em pó integral anotados como divergentes; assinar snapshot de entrada/saída. |
| Open Food Facts | Extração e resumo preservam fonte, código e data; rotina de ligação e critérios de exclusão estão em scripts/README. | **Rastreabilidade parcial; cobertura/duplicidade e atualização variam por snapshot; sem assinatura.** | Reconciliar método API vs dump, data/checksum, códigos duplicados e licença ODbL de cada publicação derivada. |
| Formulações de artigos | Planilha guarda DOI/página e parâmetros; `app/qualidade.py` e `/qualidade/artigos` verificam campos, somas e pendências. | **Auditoria automatizada disponível; extração e interpretação científica precisam revisão humana por artigo.** | Fechar níveis `conferir`, `completar` e `informativo`, registrar revisor e validar transcrição contra tabela/figura original. |
| Ingredientes funcionais | JSON marca fontes e `situacao_conferencia`; há valores descritos como levantamento interno/a conferir. | **Parcialmente conferido por registro; não homologado como conjunto.** | Resolver `a pesquisar`, confirmar valores sem fonte, situação legal por categoria e identificar quem assina a planilha. |
| Restrições e regras | Há CSV de revisão e CSV separado para conferência; API de qualidade expõe pendências. | **Revisão parcial; não é certificação regulatória ou de rótulo.** | Fechar cada pendência com evidência; manter `"não determinado"` quando dados são incompletos. |
| Probio Matrix / números divulgados | Este checkout contém compatibilidade de configuração com `PROBIO_MATRIX_API_URL` e migração de um nome antigo de preferência local; também cadastra o portal ProbioMinDB. Não há tabela/snapshot/relatório de métricas Probio Matrix neste repositório. | **Pendente de identificação e confirmação; esses nomes legados não provam origem nem validade dos números.** | Confirmar se Probio Matrix é fonte distinta de ProbioMinDB, URL oficial, versão, método, denominadores, unidade, licença e responsável pelos números. |
| Amazon Reviews 2023 | O catálogo descreve rotas de produtos, avaliações, percepções e experiências; polaridade é automatizada. `tests/frenteC.test.ts` contém contagens esperadas de catálogo/contrato, não uma extração independente da base de produção. | **Contrato documentado; snapshot, duplicidade e validação de sentimento não demonstrados neste checkout.** | Registrar identificador e release exatos do dataset, licenças, datas, recortes, linhas de entrada/saída e auditoria da classificação automatizada. |
| Sobreposição Amazon × OFF/FDC e entre fontes | Há códigos de produto (por exemplo, ASIN, GTIN/código de barras e IDs de fonte) em famílias diferentes; não há relatório versionado de interseção entre essas bases. | **Pendente; não afirmar que há ou não há duplicatas.** | Medir interseções com chaves normalizadas, preservar chave e fonte originais, distinguir produto, variante, anúncio, avaliação e lote; revisar falsos positivos e publicar contagens por regra. |
| Cruzamentos entre frentes | O Workbench registra/proxy consultas; o leitor de IA diz não cruzar fontes. Não há protocolo ou relatório assinado de validação científica entre frentes. | **Não homologado.** | Definir hipótese, unidade observacional, chaves e critérios antes de cruzar; validar origem, temporalidade e denominadores por fonte e obter revisão científica. |
| Testes e fixtures | Testes FastAPI usam dados mínimos artificiais conforme README; testes do DataHub verificam contratos e incluem valores esperados. | **Somente teste; nunca dado de usuário/produção.** | Isolar fixtures e rotulá-los como sintéticos em saídas de demonstração; não usar seus totais como resultados reais. |

### Regra de duplicidade para Amazon Reviews 2023

Não deduplicar somente pelo nome de produto. Registrar separadamente `dataset_id/release`, identificador de review, ASIN, ASIN pai/variante, código de barras/GTIN quando disponível, origem e timestamp. A mesma avaliação pode aparecer em versões/reprocessamentos do mesmo dataset; o mesmo produto pode existir em OFF/FDC sem que isso seja uma avaliação duplicada. Publicar:

1. duplicatas exatas de review pela chave estável da avaliação;
2. possíveis duplicatas de produto por ASIN/código normalizado, separadas de avaliações;
3. correspondências aproximadas por nome/marca apenas como candidatas para revisão manual;
4. inclusões/exclusões e regras aplicadas, com dataset release e denominadores.

As avaliações Amazon são relatos observacionais/autoselecionados. Contagem, nota, texto, polaridade ou categoria não demonstram aceitação representativa, causalidade, benefício à saúde nem eficácia clínica.

## 6. Limites de interpretação científica

- Menção em rótulo de cultura ou microrganismo não comprova viabilidade, dose, identidade de cepa nem efeito probiótico.
- Correspondência de um ingrediente por texto/sinônimo é uma ligação para navegação, não uma confirmação de composição química ou equivalência.
- Classe funcional Codex não demonstra função efetiva no produto, permissão de uso na categoria ou conformidade com regra brasileira.
- Associação/correlação, coocorrência, avaliação de consumidor e saída automatizada de sentimento não provam mecanismo, causalidade, preferência da população ou efeito experimental.
- Resultados de artigo devem conservar método, condição, unidade, armazenamento e limitações do estudo. Não generalizar condições experimentais para recomendação de formulação.
- Resposta Gemini/LLM é uma transformação de texto, não fonte científica, anotação assinada, validação experimental nem substituto da fonte original.
- Ausência de dado significa **não informado/não determinado**, não ausência do fenômeno.

## 7. Proxy, Gemini e privacidade

### Fluxo atual verificado

1. `POST /api/proxy/request` aceita método, URL, cabeçalhos, query, corpo e frente. O proxy os encaminha ao destino e devolve URL resolvida, cabeçalhos e corpo/resposta bruta à interface.
2. A leitura Gemini é uma ação explícita separada (`POST /api/ai/read`). A interface envia `frenteId`, método, URL resolvida, status, `contentType` e `response.data`; não envia ao leitor os cabeçalhos nem o corpo da requisição.
3. Com Gemini configurado, o serviço inclui os metadados acima e serializa o payload de resposta até os primeiros **32.000 caracteres**. Não há allowlist de campos nem redator geral de dados pessoais antes do envio.
4. A Frente C usa inspetor local. Sem `GEMINI_API_KEY`, as demais frentes também usam inspetor local. Isso não substitui a revisão de conteúdo antes de configurar Gemini.
5. O limite de 32.000 caracteres é truncamento, **não** anonimização. URLs/query e dados retornados podem conter identificadores ou segredos. A chave NCBI anexada pelo servidor é ocultada na resposta do proxy, mas credenciais fornecidas pelo usuário não devem ser inseridas em consultas nem presumidas seguras.

### Política mínima proposta antes do envio ao Gemini

| Permitido após curadoria | Não enviar sem avaliação/curadoria e autorização específicas |
|---|---|
| Campos estritamente necessários, provenientes de fonte pública e licenciada para o uso; metadados bibliográficos públicos; atributos não pessoais e agregados; valores/unidades cuja interpretação e proveniência foram revisadas. | Chaves de API, tokens, cabeçalhos `Authorization`/cookies, URLs com credenciais ou parâmetros secretos; nomes, e-mails, usernames, IDs de autores/revisores ou outros identificadores; texto bruto de avaliações/reviews e conteúdo livre; localização precisa; dados pessoais ou sensíveis; dados de participantes; dados laboratoriais não publicados, formulações confidenciais ou material de parceiro sem autorização. |

Antes de habilitar Gemini para uma fonte, documentar finalidade, base legal/consentimento quando aplicável, licença/termos do provedor e condições do serviço de IA (retenção, treinamento, região e contrato). Implementar allowlist por endpoint/campo, remoção de identificadores, agregação e teste de vazamento; se não houver aprovação, usar apenas o inspetor local. Não encaminhar para IA automaticamente.

## 8. Checklist de homologação e responsáveis

| Ação de fechamento | Evidência exigida |
|---|---|
| Aprovar stack central e fronteira dos serviços | Decisão assinada pelo responsável técnico, com data, versão e diagrama. |
| Aprovar empacotamento Docker | `Dockerfile`/Compose implementados, build/testes em ambiente limpo e checklist de segredos/volumes/rede aprovado. |
| Completar dicionário de fontes da Frente C | Por arquivo/tabela: origem oficial, versão, responsável, janela temporal, licença, transformação e classificação de privacidade. |
| Validar números Probio Matrix e integração entre frentes | Fonte identificada, método reproduzível, denominadores, checagem independente e assinatura científica. |
| Resolver duplicidades Amazon Reviews 2023 | Release exato, chaves de comparação, relatório de sobreposição e revisão de casos ambíguos. |
| Aprovar fluxo Gemini | Lista de campos permitidos por fonte, avaliação de privacidade/termos e evidência de que campos bloqueados não chegam ao provedor. |

Atualizar este documento junto com cada snapshot de dados homologado. A aprovação deve citar commit/tag ou checksums dos arquivos validados; não reutilizar uma assinatura para uma nova extração ou nova versão de dataset.
