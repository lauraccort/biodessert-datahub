# Guia da API da Frente C

**DataHub · Frente C** — [Banco Único](dicionario_banco_unico.md) · [Catálogo e projeções](catalogo-variaveis.md)

Esta documentação reúne a C1 no repositório de integração `lauraccort/biodessert-datahub`. A API científica, os esquemas e as bases são mantidos em [DanielMoreiraFr/FrenteC_Biodessert, revisão 18cd454](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/tree/18cd454bc13070fe3df7ed89550260c558c36daf). Caminhos de dados, scripts e materiais de auditoria partem da raiz da Frente C. Os materiais locais citados podem estar ausentes no Git.

A API de origem da Frente C pode ser explorada pelo Swagger em `/docs` ou pelo ReDoc em `/redoc`. No servidor local, abra `http://127.0.0.1:8007/docs`. Escolha o grupo temático, abra uma consulta GET, clique em **Try it out**, preencha os filtros que desejar e clique em **Execute**. A resposta aparece na tela. Também é possível abrir uma rota GET diretamente no navegador. [Execução local](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/README.md)

A execução é única e restrita ao próprio computador. A cobertura depende dos dados disponíveis. Consulte [licenças e disponibilidade](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/docs/licencas-dados.md).

## Consultar pelo DataHub

Na base de integração `Back` (`05b6326`), consulte `GET /api/frentes/frente-c/endpoints` no Hub para listar as 115 operações do [catálogo integrado](../../datahub/src/frentes/catalogoC.ts). O [registro de frentes](../../datahub/src/frentes/registry.ts) associa o segmento `frente-c` ao identificador `frente_c`.

No explorador, selecione a Frente C e uma operação, por exemplo `GET /dicionario`. O [proxy](../../datahub/src/services/httpProxy.ts) recebe `POST /api/proxy/request` e confere a origem local, o caminho e o método. A [configuração](../../datahub/src/config.ts) usa `FRENTE_C_API_URL`, com padrão `http://127.0.0.1:8007`. A presença de uma operação no catálogo não garante que o serviço ou a base esteja disponível.

Para respostas identificadas como `frente_c`, o [leitor do Hub](../../datahub/src/services/aiReader.ts) usa o inspetor local sem envio ao Gemini. Essa regra vale para esse fluxo. Preserve as restrições de uso da fonte ao exportar ou compartilhar resultados.

As rotas do inventário abaixo são relativas à API de origem. Nos exemplos diretos, use a URL da Frente C em `BIODESSERT_API_URL` (Python) ou em `base` (JavaScript).

## Inventário por grupo do Swagger

Na tabela, `/pa/` abrevia `/pof/analitica/` **somente para leitura do inventário**. Todas as rotas listadas são GET, exceto o POST indicado.

| Grupo | Local | Público |
|---|---|---|
| Visão geral | `/frente-c/visao-geral`, `/pof/painel`, `/freire/resumo` | — |
| Aquisição e mercado | `/pof/aquisicoes`, `/pof/classificacao-incerta`, `/pof/perfil`, `/pof/{indicador}`, `/pa/resumo-economico`, `/pa/categorias`, `/pa/produtos`, `/pa/monetariedade`, `/pa/ocorrencia`, `/pa/geografia`, `/pa/perfil-socioeconomico`, `/pa/contexto` | `/pof/publico` |
| Preferências dos consumidores | `/preferencias`, `/freire/sabores`, `/freire/ingredientes-funcionais` | `/preferencias` |
| Comportamento e percepções | `/freire/evidencias`, `/freire/motivacoes`, `/freire/barreiras`, `/freire/habitos`, `/freire/perfil-demografico`, `/freire/classes-tematicas`, `POST /avaliacoes` | — |
| Desenvolvimento de produtos | `/freire/aplicacoes` | — |
| Dados, fontes e metodologia | `/fontes`, `/dicionario`, `/pof/metadados`, `/pof/opcoes`, `/pa/qualidade`, `/pa/precisao`, `/pa/indicadores`, `/freire/qualidade`, `/freire/indicadores` | `/fontes`, `/dicionario`, `/pof/metadados` |

`/pof/{indicador}` aceita `categorias`, `despesas`, `geografia`, `comparacoes-regionais`, `faixas-renda`, `formas-aquisicao`, `situacao-domiciliar` e `indicadores`. As rotas de infraestrutura continuam nos dois modos: `/`, `/static/{path}`, `/docs`, `/docs/oauth2-redirect`, `/redoc` e `/openapi.json`.

O caminho novo é **`GET /frente-c/visao-geral`**. Os demais permanecem disponíveis na mesma aplicação. `/pof/categorias` e `/pof/despesas` são equivalentes. Os detalhes e agregados da POF anterior continuam para os consumidores atuais, inclusive `/pof/painel`. Em novas integrações, o resumo e os recortes tipados da POF permitem requisitar só o necessário. As rotas temáticas de Freire e `/freire/evidencias` reutilizam as mesmas fichas. O endpoint `/preferencias` mantém o acervo agregado completo. [POF analítica](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/docs/pof-camada-analitica.md) · [Freire analítico](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/docs/freire-camada-analitica.md)

## Exemplos de uso e filtros

| Objetivo | Consulta |
|---|---|
| Obter cartões nacionais e destaques das duas fontes | `/frente-c/visao-geral` |
| Comparar UFs do Nordeste | `/pof/analitica/geografia?dimensao=uf&regiao=Nordeste` |
| Listar cinco aquisições em área rural de Pernambuco | `/pof/aquisicoes?uf=26&situacao=2&limite=5&offset=0` |
| Ordenar os sabores pela contagem de menções | `/freire/sabores?ordem=frequencia_desc&tipo_medida=contagem_de_mencoes` |
| Explorar necessidades e percepções | `/freire/evidencias?dimensao=necessidades_e_percepcoes` |
| Consultar os campos originais de sabores | `/dicionario?base=freire&tabela=preferencias_sabores` |

**POF.** `uf`, `regiao`, `faixa` e `situacao` delimitam as UCs elegíveis. `categoria`, `forma`, `modulo`, e, nas rotas analíticas, `codigo_produto` e `contexto` selecionam as linhas usadas no numerador. O código oficial tem oito dígitos. `dimensao` define o agrupamento nas rotas que o admitem. Nos detalhes paginados, `limite` vai de 1 a 100 e `offset` pula registros. A instância pública não aceita esses filtros na tabela fixa.

**Freire.** Consulte o esquema no dicionário. As rotas científicas dependem da fonte original.

**Visão geral.** A consulta não aceita filtros. O resumo POF tem escopo nacional conservador e as fichas de Freire mantêm o universo do estudo ou do corpus. Os dois universos não são somados. Para refinar uma consulta, siga o caminho em `consulta_detalhada`. O guia lista os filtros por fonte, que não produzem cruzamentos entre bases.

### Como ler a resposta

O cartão referencia `fontes` para período, domínio, filtros e limitações comuns. A ficha do cartão fornece resultado, unidade, estado, denominador quando conhecido, metodologia e aplicação. O exemplo abaixo projeta alguns campos de dois cartões reais.

```json
[
  {
    "id": "aquisicao_media",
    "fonte": "pof",
    "resultado": 13.9,
    "unidade": "R$/UC/mês",
    "estado_resultado": "disponivel",
    "precisao_estatistica": "nao_determinada"
  },
  {
    "id": "preco",
    "fonte": "freire",
    "resultado": 71,
    "unidade": "menções",
    "denominador": null,
    "estado_resultado": "aproximado",
    "margem_editorial": 2
  }
]
```

- **Zero** é um valor quando a medida o sustenta. **Sem registros** indica ausência de linhas selecionadas. Se o domínio da POF existe, uma ocorrência sem registros pode corresponder a zero.
- **Indisponível** indica que falta a informação ou a fonte. Uma base que falha na visão geral é marcada como indisponível. A outra base continua sendo devolvida.
- **Aproximado** indica valor do artigo ou de leitura editorial de figura. A margem editorial não é intervalo de confiança.
- **Precisão não determinada** identifica estimativas pontuais da POF. A disponibilidade da estimativa e a validação da variância são estados distintos.

| HTTP | Leitura |
|---|---|
| 200 | Consulta válida, inclusive resultado vazio ou visão geral com uma fonte disponível |
| 404 | Caminho ou registro inexistente |
| 415 | Tipo de conteúdo incompatível no POST de avaliações |
| 422 | Filtro inválido, repetido ou ausente do contrato |
| 503 | Fonte necessária indisponível. Na visão geral, ocorre quando ambas as fontes estão indisponíveis. |

O `POST /avaliacoes` mantém os erros específicos para tamanho, conteúdo e autorização. Consulte seu contrato no Swagger local.

## Qual versão fornece a resposta?

Para reproduzir uma consulta, registre a revisão do código, o arquivo selecionado e seu SHA-256, os filtros e a data. Na revisão `18cd454`, os três arquivos abaixo compartilham 11 fontes, 978 resultados e 7.264 IDs de produtos. São versões dos mesmos registros. Consulte o [dicionário dos 81 campos](dicionario_banco_unico.md) e as [condições de uso](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/docs/licencas-dados.md).

| Arquivo na raiz da Frente C ou abaixo dela | Formação e uso | Seleção pela API |
|---|---|---|
| `frente_c.db` | Acervo de conferência local. A [CLI](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/frente_c/cli.py) usa o [esquema](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/frente_c/banco/esquema.py), as sementes de `dados/` e os [importadores](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/frente_c/integracao.py) de Freire, Kowalska, FCQ, Amazon, POF, SOLID e Ávila. | Primeira opção automática quando o arquivo existe. |
| `dados/homologados/unico.sqlite` | Projeção intermediária de conferência gerada pelo script local `scripts/distribuir.py`. Preserva a ficha bruta bibliográfica de Kowalska, aplica a máscara FCQ e reduz os campos comerciais. | Sem seleção automática. Configuração explícita pode exigir índice compatível. |
| `dados/publicacao/unico.sqlite` | Projeção acadêmica versionada em `74b2630`. O gerador local `testes_locais/cobertura/gerar.py` lê a intermediária e restringe novamente as marcas. | Alternativa na ausência do original, validada contra o [manifesto](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/dados/publicacao/manifesto.json). |

### Resolução por família de rotas

- [Banco Único](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/app/frente_c/banco_unico.py) e [resolução de arquivos](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/app/acervo.py). `FRENTE_C_DB_PATH` prevalece sobre a seleção automática. Um caminho explícito inexistente não aciona a alternativa. O manifesto protege o pacote. Abertura local em leitura não certifica um arquivo arbitrário.
- Sob `/frente-c/banco-unico/`, as rotas `resumo`, `analise`, `qualidade`, `fontes`, `fontes/{id_fonte}`, `resultados`, `produtos`, `auditoria`, `raw/{id_registro}` e `exportar` usam esse banco. A análise também consulta contexto POF. Qualidade mede o preenchimento da versão lida. Resultados, detalhe da fonte e análise aplicam supressão. A exportação reutiliza as listagens. Produtos e sua exportação podem incluir títulos e lojas do original local. Confira a versão antes de compartilhar. A rota bruta é separada da exportação tabular.
- As rotas `cientifico/*` consultam o [índice](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/app/frente_c/indice_cientifico.py). A seleção padrão usa `data/banco_unico/indice.sqlite` ou o índice distribuído se faltar o índice local ou houver origem projetada. `FRENTE_C_INDICE_PATH` permite indicação explícita. O índice verifica a revisão das origens. A [recuperação de valores](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/app/frente_c/cientifico.py) lê o Banco Único ou o consolidado de pesquisa para AI4Dairy, respeitando o estado do valor e da base. O índice pode ficar indisponível quando as revisões divergem.
- [Visão geral](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/app/frente_c/servico.py), conectores temáticos e [catálogo](catalogo-variaveis.md) combinam origens próprias. A [pesquisa](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/app/ai4dairy/consultas.py) distingue o banco independente de respostas e o consolidado de 585 indicadores. A presença de um arquivo na distribuição não autoriza divulgar os seus registros individuais.

### Como conferir as diferenças

**FCQ.** Na importação, grupos com frequência inferior a cinco recebem `Não informado` e observação de supressão. A função `_resultado_com_supressao` converte os 31 valores protegidos em nulos (29 idade, um filhos e um sexo). Oculta `amostra_n` e `denominador` nesses registros e também em dois outros de sexo e dois de filhos. Assim, 35 linhas mudam e os dois bancos projetados concordam. Não deduza grupos ocultos por subtração.

**Amazon.** O importador associa o título a `nome_comercial` e a loja a `marca`. A primeira projeção elimina 7.264 títulos e omite 87 marcas pelo limite de 40 caracteres ou presença de dígito, arroba ou barra. A segunda exige texto não vazio de até 32 caracteres e quatro palavras, limitado a caracteres de palavra, espaço, apóstrofos reto ou curvo, ampersand, ponto, vírgula, mais e hífen. Exclui dígitos, `www` e `https` sem distinguir caixa. Saem outras 133 marcas. Restam 7.044 valores. Essas omissões editoriais preservam os IDs.

### Limites de reprodução

Na auditoria de 22/12/2026, os oito hashes de origem do índice coincidiram com o acervo local. Cada manifesto cobria 14 arquivos. O [verificador](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/scripts/acervo.py) confere integridade do pacote existente. A geração completa depende de materiais locais fora do Git, incluindo os originais, a pasta intermediária, `scripts/distribuir.py`, `scripts/agregar_pof.py` e os geradores em `testes_locais/`. Faltava `scripts/origens_homologadas.sha256`, exigido pelo distribuidor. O manifesto final não substitui essa lista de entradas. Não há uma sequência versionada única que reproduza todas as projeções. Não publique os arquivos privados para preencher essa lacuna.

## Dicionário e camadas de informação

| Camada | Onde consultar | O que representa |
|---|---|---|
| Campos originais | `/dicionario` | 860 campos originais de POF, Freire, Kowalska, FCQ e Amazon, mais SOLID, Ávila e AI4Dairy. Total local autorizado de 1.391 campos com os originais ou 1.405 no pacote distribuído |
| Variáveis analíticas e metadados técnicos | `/dicionario?prioridade=analitico_prioritario` ou `prioridade=tecnico` | Classificação de uso dos próprios campos, sem adicionar colunas |
| Indicadores derivados | `/pof/analitica/indicadores`, `/freire/indicadores` | Fórmulas, unidades e vínculos com os campos originais |
| Evidências científicas | `/preferencias`, `/freire/evidencias` | Registros e fichas existentes, com proveniência e estado editorial |
| Hipóteses de desenvolvimento | `/freire/aplicacoes` | Possibilidades a testar e informação adicional para validação |

No modo local, o cabeçalho `Link` de `/dicionario` aponta para os catálogos derivados com `rel="related"`. O filtro `base` determina os destinos. O Swagger também documenta os vínculos. O JSON do dicionário mantém `resumo` e `variaveis`, e os derivados seguem contabilizados à parte. [Catálogo de variáveis](catalogo-variaveis.md)

## Consultas do dashboard

| Página | Modo local |
|---|---|
| Início | `/frente-c/visao-geral` para cartões e links |
| Aquisição e mercado | `/pof/opcoes` para filtros. Resumo, categorias, produtos, geografia, contexto e perfil sob `/pof/analitica/` para gráficos e tabelas. Rotas de detalhe para paginação. |
| Preferências dos consumidores | `/freire/sabores` e `/freire/ingredientes-funcionais` para gráficos e fichas |
| Comportamento e percepções | `/freire/evidencias`, `/freire/motivacoes`, `/freire/barreiras`, `/freire/habitos` e `/freire/classes-tematicas` |
| Oportunidades de desenvolvimento | `/freire/aplicacoes` para hipóteses e referências |
| Dados e metodologia | `/fontes`, `/pof/metadados`, `/dicionario` e as rotas de qualidade, precisão e indicadores derivados |

## Integração entre frentes

A API usa a origem local do painel.

| Endpoint GET | Identificação e medidas |
| --- | --- |
| `/pof/publico` | Identifique a série por `revisao` e `categoria`. A tabela fixa cobre o Brasil. A contagem amostral é arredondada para múltiplos de dez e a média para R$ 0,10 por UC por mês. O denominador da média é a soma de pesos das UCs do domínio, inclusive as sem registro. O valor de aquisição inclui formas não monetárias. |
| `/pof/metadados` | Fornece edição, revisão, fonte, metodologia e critérios de divulgação. Consulte antes de interpretar a tabela. |
| `/preferencias` | Identifique o resultado pela tabela e pelo `id` dentro da tabela. Guarde DOI, página, figura/tabela, unidade, denominador e `status_validacao`. Menções, participantes e percentual do corpus são unidades distintas. Preserve os valores nulos e os campos de aproximação. |
| `/fontes` | Identificadores `pof` e `freire`, referências e limites de cada fonte. |
| `/dicionario` | Identifique a variável por base, tabela e nome técnico. Campos de esquema podem ter métricas nulas. |

Não há chave de junção entre participantes de Freire e UCs da POF. Para integrar resultados, mantenha a fonte, a revisão e a unidade junto a cada medida. Aquisição, desembolso monetário, consumo declarado e preferência declarada respondem a perguntas distintas. Uma frequência declarada não mede ingestão observada. As sugestões sobre sobremesas são hipóteses para teste.

### Python

```python
import json
import os
from urllib.request import urlopen

base = os.environ["BIODESSERT_API_URL"].rstrip("/")
with urlopen(f"{base}/pof/publico", timeout=90) as resposta:
    publicacao = json.load(resposta)
for linha in publicacao["categorias"]:
    print(publicacao["revisao"], linha["categoria"],
          linha["despesa_media_mensal_por_uc_rs_aproximada"], "R$/UC/mês (aprox.)")
```

### JavaScript

```javascript
async function consultarPreferencias(base) {
  const resposta = await fetch(new URL("/preferencias", base), { credentials: "omit" });
  if (!resposta.ok) throw new Error(`Falha na API (HTTP ${resposta.status})`);
  const dados = await resposta.json();
  return dados.tabelas.preferencias_sabores.map(
    ({ id, variavel, frequencia_absoluta, unidade, denominador, status_validacao }) =>
      ({ id, variavel, frequencia_absoluta, unidade, denominador, status_validacao })
  );
}
```

HTTP 422 indica filtros inválidos. HTTP 503 indica ausência ou falha da base de origem. HTTP 403 protege consultas restritas. Consulte [as condições das fontes](https://github.com/DanielMoreiraFr/FrenteC_Biodessert/blob/18cd454bc13070fe3df7ed89550260c558c36daf/docs/licencas-dados.md).

## Escolher a primeira consulta

| Quero… | Comece por | Modo |
| --- | --- | --- |
| Conferir a edição e a revisão da POF | `/pof/metadados` | Ambos |
| Ver o agregado nacional que acompanha o Git | `/pof/publico` | Público |
| Comparar valor de aquisição, desembolso e ocorrência | `/pof/analitica/resumo-economico` | Local |
| Comparar UFs do Nordeste | `/pof/analitica/geografia?dimensao=uf&regiao=Nordeste` | Local |
| Ler registros paginados de uma UF | `/pof/aquisicoes?uf=26&limite=5&offset=0` | Local |
| Investigar sabores e a origem das medidas | `/freire/sabores?ordem=frequencia_desc` | Local |
| Obter de uma vez as tabelas agregadas de Freire | `/preferencias` | Ambos, com base autorizada |
| Localizar campos prioritários da POF | `/dicionario?base=pof&prioridade=analitico_prioritario` | Local |

Os contratos existentes permanecem disponíveis. Para tratar erros, primeiro leia o status HTTP. O campo `detail` pode ser uma mensagem de texto ou uma lista de erros de validação no HTTP 422. Use o status para definir o comportamento do cliente e apresente a mensagem para orientar a correção. HTTP 200 com lista vazia indica uma seleção válida sem resultados. HTTP 503 indica fonte indisponível ou inválida para aquela consulta.

## Intercâmbio de evidências científicas

Proposta para integração entre projetos independentes. Cada aplicação pode mapear seus próprios registros para esta ficha em JSON. O contrato se aplica a **resultados agregados** e depende de aprovação da fonte e do acesso para uso em cada projeto.

| Campo | Uso |
| --- | --- |
| `doi` ou `url` | Referência do estudo. Use o DOI normalizado quando existir. |
| `id_resultado_origem`, `sistema_origem` | Identificador da ficha no sistema emissor e nome desse sistema. |
| `populacao`, `produto`, `metodo`, `condicao` | Público estudado, produto avaliado, método e condição experimental, se aplicável. |
| `tamanho_amostra` | Número de participantes no estudo ou grupo descrito. Aceita `null` se indisponível. |
| `variavel`, `tipo_medida`, `unidade` | Resultado observado, natureza da medida e unidade ou escala. |
| `valor`, `denominador` | Valor publicado e base específica da medida. Preserve `null` quando o denominador não for informado. |
| `aproximado`, `margem_editorial`, `estado_validacao` | Identifica estimativas de leitura, conflitos, indisponibilidade e verificação. A margem editorial é distinta de incerteza estatística. |
| `referencia` | Página, tabela, figura ou seção que permita conferir o resultado. |

**Exemplo existente:** morango tem 50 menções na Tabela 2 de Freire, com tamanho amostral de 177 e denominador da medida nulo. Preserve as unidades e esses dois campos distintos. Para conciliar duplicatas, compare DOI ou URL, referência, população, variável e condição. Retenha fichas divergentes com sua proveniência até conferência no original. Mantenha os dados domiciliares da POF fora desse intercâmbio, assim como textos de avaliações e documentos restritos. O DataHub fornece a API de análise e apresentação, enquanto o projeto de Daniel oferece triagem bibliográfica e fichas. A comparação orienta o contrato. Nenhuma fonte ou ficha externa foi incorporada.
