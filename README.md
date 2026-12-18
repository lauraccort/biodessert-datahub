# BioDessert DataHub – Frente B (Ingredientes e Formulações)

Protótipo da Frente B do BioDessert DataHub, projeto de extensão e desenvolvimento tecnológico com a SymbioPlus Biotecnologia sobre sobremesas lácteas funcionais. Extrai dados de bases públicas, organiza-os em JSON com a fonte de cada informação e os disponibiliza por uma API.

O fluxo tem três etapas: **extrair** (`scripts/extracao`), **estruturar** (`scripts/gerar_json`) e **disponibilizar** (`app`).

## Estrutura

```
app/                      API (FastAPI)
  main.py                 cria a aplicação e registra as rotas
  config.py               caminhos dos JSONs (podem vir de variáveis de ambiente)
  dados.py                leitura dos JSONs e funções de busca em texto
  funcoes.py              reúne as funções dos ingredientes (fichas, Codex e artigos)
  qualidade.py            verificações de qualidade dos dados
  routes/                 rotas: geral, ingredientes, formulações, funções e qualidade
scripts/
  extracao/               fdc.py, off.py e foodb.py: extraem as bases para data/raw
  gerar_json/             ingredientes_fdc.py, ingredientes_funcionais.py, aditivos_ins.py, restricoes.py e formulacoes.py: geram os JSONs em data/processed
  analises/               comparacao_fdc_foodb.py: verifica a origem dos valores do FooDB
data/
  raw/                    saídas das extrações (fdc, off, foodb)
  artigos/                planilha de formulações extraídas de artigos
  funcionais/             fichas de ingredientes funcionais fora do FDC (polióis, edulcorantes, fibras, gomas)
  ingredientes/           sinonimos.csv (liga textos das formulações aos ingredientes cadastrados), aditivos_ins.csv
                          (aditivos pelo número INS), funcoes.csv (padroniza os nomes das funções) e relatório
  processed/              JSONs lidos pela API
docs/                     materiais de apoio (lista de nutrientes para curadoria)
tests/                    testes automáticos da API
```

## Instalação

Requer Python 3.11 ou mais recente. Na raiz do repositório:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Se o `activate` der erro de permissão no PowerShell, rode antes:
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`

## Rodar a API

Com os JSONs em `data/processed/`:

```powershell
python -m uvicorn app.main:app --reload
```

Abra http://127.0.0.1:8000/docs para testar os endpoints.

Também dá para rodar com `python -m app.main`.

**Interface para apresentação:** http://127.0.0.1:8000/interface mostra os mesmos dados numa página simples, para quem não é da área: busca de ingredientes e formulações, detalhes com a fonte de cada dado, frequência dos aditivos e uma explicação sobre as bases. A página fica em `app/static/interface.html` e só lê a API, sem guardar nada.

| Rota | O que faz |
|---|---|
| `GET /` | Resumo dos dados disponíveis |
| `GET /ingredientes` | Ingredientes (FDC, fichas e aditivos), com filtros por nome, categoria, origem, função, componente e restrições (vegano, sem alergênico, glúten, lactose) |
| `GET /ingredientes/{id}` | Um ingrediente pelo código (ex.: `ING-0001`, `FUN-014`, `ADI-202`), com as funções e a fonte de cada uma |
| `GET /ingredientes/{id}/formulacoes` | Formulações em que o ingrediente aparece (ex.: `FUN-014`, carragena) |
| `GET /formulacoes` | Formulações de produtos comerciais e de artigos, com filtros por origem, nível de detalhe, tipo de produto, aditivo, função, ingrediente (texto), `ingrediente_id` e restrições (vegano, sem alergênico, glúten, lactose, transgênico). Produtos sem lista de ingredientes ficam de fora por padrão (`incluir_sem_lista=true` para ver) |
| `GET /formulacoes/{id}` | Uma formulação pelo código |
| `GET /aditivos` | Em quantas formulações aparece cada aditivo, por base |
| `GET /funcoes` | Funções padronizadas (espessante, adoçante, prebiótico…), com quantos ingredientes e formulações têm cada uma |
| `GET /funcoes/{funcao}` | Ingredientes e formulações com a função (aceita termos das fontes: `dulçor` vira `adoçante`) |
| `GET /qualidade` | Relatório de qualidade: resumo por origem, pendências dos artigos, problemas do cadastro, ingredientes sem cadastro |
| `GET /qualidade/artigos` | Pendências de cada formulação de artigo (`?nivel=conferir` mostra só os prováveis erros) |
| `GET /qualidade/ingredientes-faltantes` | Textos de ingredientes sem cadastro, do mais frequente |
| `GET /restricoes` | Critérios, fontes e contagens das restrições alimentares (`?a_conferir=true` lista o que falta conferir) |
| `GET /fontes` | Fontes de todos os registros |

## Acesso por outras frentes

A API libera CORS para `GET`, então páginas de outras frentes podem consultá-la pelo navegador. Para outra frente acessar os dados (clonando o repositório, pela rede local ou por um túnel com endereço público temporário), veja [docs/acesso_outras_frentes.md](docs/acesso_outras_frentes.md). Para conferir se a API responde num endereço:

```powershell
python scripts/teste_acesso.py https://<endereço>
```

Variáveis opcionais: `BIODESSERT_B_HOST` (padrão `127.0.0.1`; `0.0.0.0` abre para a rede local), `BIODESSERT_B_PORTA` (padrão `8000`) e `BIODESSERT_B_CORS` (sites autorizados, padrão `*`).

## Gerar os dados

Todos os comandos são rodados a partir da raiz do repositório.

**1. Extrair as bases**

```powershell
$env:FDC_API_KEY = "sua-chave"          # gratuita em https://fdc.nal.usda.gov/api-key-signup.html
python scripts/extracao/fdc.py

$env:OFF_CONTATO = "email@dominio.com"  # e-mail exigido pela API do Open Food Facts
python scripts/extracao/off.py
```

A API do Open Food Facts é instável; para extrações grandes, a plataforma recomenda o download completo da base. O FooDB (`scripts/extracao/foodb.py`) exige o pacote CSV baixado de https://foodb.ca/downloads em `data/raw/foodb/`.

**2. Gerar os JSONs**

Nesta ordem (as formulações usam o cadastro para ligar os ingredientes):

```powershell
python scripts/gerar_json/ingredientes_fdc.py
python scripts/gerar_json/ingredientes_funcionais.py
python scripts/gerar_json/aditivos_ins.py
python scripts/gerar_json/restricoes.py
python scripts/gerar_json/formulacoes.py
```

Antes de `restricoes.py`, baixe de novo a planilha de fichas do Drive (Arquivo > Fazer download > Microsoft Excel) para `data/funcionais/fichas_ingredientes_funcionais.xlsx`: as restrições das fichas vêm das colunas U a Z.

**Extração ampla do Open Food Facts:** em vez da API (`off.py`, só uma amostra), o `off_dump.py` lê o arquivo completo do OFF e guarda todos os produtos brasileiros das categorias da Frente B. Baixe `https://static.openfoodfacts.org/data/en.openfoodfacts.org.products.csv.gz` (cerca de 0,9 GB, sem descompactar) para `data/raw/off/dump/` e rode `python scripts/extracao/off_dump.py`, depois `python scripts/gerar_json/formulacoes.py`. A pasta `dump/` está no `.gitignore`.

Depois, reinicie a API.

## Formulações

O arquivo `formulacoes.json` reúne três origens, diferenciadas por `tipo_fonte`, `base` e `nivel_detalhe`:

| Origem | Nível de detalhe típico |
|---|---|
| Open Food Facts (produtos brasileiros) | qualitativo: lista de ingredientes sem quantidades |
| FoodData Central Branded (EUA/Nova Zelândia) | qualitativo |
| Artigos científicos | quantitativo: quantidades, preparo e resultados |

Cada ingrediente informa a origem da sua quantidade. Percentuais estimados pelo Open Food Facts são cálculos da plataforma e não contam como quantidade. As formulações de artigos são preenchidas na planilha `data/artigos/modelo_formulacoes_artigos.xlsx`, que deve ser salva como `data/artigos/formulacoes_artigos.xlsx`.

**Produtos sem lista de ingredientes.** Parte dos produtos do Open Food Facts não tem a lista de ingredientes preenchida na plataforma. Eles continuam na base (nome, marca, categoria e nutrição servem para estudo de mercado e podem ganhar lista numa próxima extração), mas `/formulacoes` não os mostra por padrão, porque não servem para analisar ou recomendar formulações. Para vê-los: `?incluir_sem_lista=true` ou `?nivel_detalhe=sem lista de ingredientes`. A resposta informa quantos ficaram ocultos em `ocultas_sem_lista_de_ingredientes`.

## Ligação dos ingredientes das formulações ao cadastro

Cada ingrediente de uma formulação (texto do rótulo ou do artigo) é ligado, quando possível, a um ingrediente cadastrado (FDC ou ficha funcional). Os campos `ingrediente_id` e `ligacao` do `formulacoes.json` dizem qual é e como a ligação foi feita.

A ligação usa a lista `data/ingredientes/sinonimos.csv` (abre no Excel; separada por `;`):

| Coluna | O que é |
|---|---|
| `ingrediente` | Nome exato do ingrediente no FDC (ex.: `Leite desnatado`) ou código da ficha ou do aditivo (ex.: `FUN-010`, `ADI-202`). `-` quer dizer "não ligar" |
| `termo` | Como o ingrediente aparece nas formulações (maiúsculas e acentos não importam) |
| `modo` | `igual`: o texto inteiro é o termo. `contem`: o termo aparece no texto (fora de parênteses) |
| `observacao` | Anotações |

- Usa-se o **nome**, e não o código `ING-xxxx`, porque os códigos do FDC são numerados pela ordem e mudam quando a lista muda.
- Termos mais longos têm preferência: "leite em pó desnatado" não vira "leite desnatado".
- Termos genéricos (ex.: "leite", "cream", "whey") estão marcados com `-`: o cadastro tem uma versão específica (integral, desnatado…) e o rótulo não diz qual.
- Um texto com mais de um ingrediente ("pectina cítrica e goma guar") ou uma mistura do artigo ("goma guar + goma xantana") é ligado a todos; nesse caso `ingrediente_id` fica vazio e a lista está em `ligacao`.

- Os sinônimos de cada aditivo (coluna `sinonimos` de `aditivos_ins.csv`) entram sozinhos na ligação, a não ser que o termo já esteja em `sinonimos.csv`.

**Ordem de geração:** `ingredientes_fdc.py`, `ingredientes_funcionais.py` e `aditivos_ins.py` antes de `formulacoes.py`.

**Para ampliar a lista:** rode `python scripts/gerar_json/ligacao_ingredientes.py`. Ele mostra quanto foi ligado em cada base e grava `data/ingredientes/relatorio_ligacao.csv` com os textos sem ligação, do mais frequente para o menos. Acrescente os termos em `sinonimos.csv` e gere o `formulacoes.json` de novo. A rota `/qualidade/ingredientes-faltantes` mostra a mesma lista pela API.

## Aditivos pelo número INS

`data/ingredientes/aditivos_ins.csv` lista aditivos com o número INS e as **classes funcionais do Codex Alimentarius** (CXG 36-1989, Seção 3), com a página do documento. Aditivos que ainda não estavam no cadastro viram ingredientes `ADI-<INS>` (ex.: `ADI-202`, sorbato de potássio; `ADI-14XX`, amidos modificados); o código vem do INS e não muda. Para aditivos que já têm ficha (carragena, gomas, polióis, sucralose…), a coluna `ingrediente_cadastro` indica a ficha, e as classes do Codex são anexadas a ela.

Classe funcional é o uso **possível** do aditivo. Não diz para que foi usado num produto, nem se é permitido no Brasil naquela categoria de alimento (IN Anvisa 211/2023, Anexo III, a conferir). As classes foram lidas na versão em espanhol do documento; confira a página antes de usar em relatório.

## Funções dos ingredientes

O campo `funcoes` de cada ingrediente reúne três fontes, sempre identificadas:

| Fonte | De onde vem |
|---|---|
| Ficha de ingrediente funcional | coluna `funcao_tecnologica` da planilha de fichas |
| Codex Alimentarius | classes funcionais pelo número INS (`aditivos_ins.csv`) |
| Artigo científico | coluna `funcao_no_produto` da aba ingredientes, como os autores descreveram, com a formulação e o DOI |

Cada fonte escreve a função de um jeito ("dulçor", "edulcorante", "espessantes"). A lista `data/ingredientes/funcoes.csv` (termo → função padrão) junta os sinônimos; o texto original é mantido. Termos que não estão na lista aparecem em `/qualidade` para serem acrescentados. Linhas de artigo com quantidade 0 não contam.

Nas formulações de rótulos, a função vem do ingrediente ligado ou do código INS do aditivo: diz que o produto **tem** um ingrediente com aquela função, não para que o fabricante o usou. Função descrita pela fonte não comprova efeito (ex.: "prebiótico").

## Qualidade dos dados

`GET /qualidade` só aponta; não altera nada. Cada pendência tem um nível:

| Nível | Exemplos |
|---|---|
| `conferir` | soma das quantidades longe de 100% sem explicação nas limitações; ingrediente com quantidade 0; valor 0 em escala log (0 log UFC/g = 1 UFC/g) |
| `completar` | campo vazio (deveria ter valor ou "não informado"), ingrediente sem quantidade ou sem função |
| `informativo` | limitação da fonte já registrada (pH "não informado"), ingrediente sem ligação ao cadastro |

Também lista nomes repetidos no cadastro (a ligação usa só o primeiro código), fichas com campos "a pesquisar", sinônimos que apontam para ingredientes que ainda não estão no cadastro e ingredientes sem nenhuma função.

## Restrições alimentares

Cada ingrediente tem o campo `restricoes`, gerado por `scripts/gerar_json/restricoes.py` em `data/processed/restricoes.json`:

| Campo | Valores | Critério |
|---|---|---|
| `origem_animal` | não, leite, ovo, mel, carne, peixe, crustáceo, inseto, a pesquisar | registro da equipe |
| `alergenicos` | lista do Anexo III; `[]` = nenhum; `null` = a pesquisar | RDC Anvisa 727/2022, Anexo III |
| `contem_gluten` | sim, não, a pesquisar | Lei 10.674/2003 (trigo, centeio, cevada, aveia) |
| `lactose` | teor em mg/100 g e se passa de 100 mg/100 g | RDC 727/2022, art. 18, pelo teor medido no FDC |
| `advertencias` | fenilalanina (aspartame), efeito laxativo (polióis) | RDC 727/2022, arts. 25 e 26 |
| `vegano` | sim, não, a pesquisar | critério do projeto: nenhuma origem animal |
| `ovolactovegetariano` | sim, não, a pesquisar | critério do projeto: aceita leite, ovo e mel |
| `transgenico` | sempre "não informado" no ingrediente | Decreto 4.680/2003: só o rótulo do produto informa |

Não há norma brasileira para vegano e vegetariano; o critério acima é do projeto e deriva só da `origem_animal`.

**De onde vem cada valor.** Só as fichas funcionais (FUN-xxx) têm restrições na planilha, nas colunas U a Z da aba `fichas`. Os ingredientes do FDC (pelo nome) e os aditivos (pelo código ADI-xxx) usam a lista revisada `data/ingredientes/restricoes_revisadas.csv`, mantida no repositório. O que não estiver em nenhuma das duas recebe valores automáticos pelas palavras de `data/ingredientes/regras_restricoes.csv`, com situação "automático – conferir", e vai para `data/ingredientes/restricoes_para_conferir.csv`. Ingrediente novo entra assim: confira a linha desse CSV e copie-a para `restricoes_revisadas.csv` (ou, se for ficha, preencha as colunas U a Z).

**Formulações.** O campo `restricoes` de cada formulação é calculado ao carregar a API (`app/restricoes.py`), nesta ordem: selos do rótulo no Open Food Facts (ex.: `en:no-gluten`, `en:vegan`, `en:contains-gmos`) e restrições do ingrediente ligado. Ingrediente de rótulo composto (ex.: "chocolate (açúcar, cacau, leite)") só serve para achar o que tem, não para concluir o que falta. Para texto sem ligação, as palavras de `regras_restricoes.csv` só servem para achar o que o ingrediente tem, nunca para concluir que falta algo. Uma formulação só é "sim" para vegano ou "não" para glúten pelos ingredientes quando todas as linhas têm informação; senão fica "não determinado". Linhas com quantidade 0 são ignoradas.

**Filtros.** `/ingredientes` e `/formulacoes` aceitam `vegano`, `ovolactovegetariano`, `sem_alergenico` (ex.: leite, soja, gluten), `contem_gluten` e `contem_lactose`; `/formulacoes` também aceita `transgenico`. `sem_alergenico` só devolve registros com todos os alergênicos pesquisados. `GET /restricoes` mostra critérios, fontes e contagens; com `?a_conferir=true`, lista o que falta conferir.

É informação de pesquisa, não rotulagem: a ausência de alergênico não pode ser alegada no rótulo (RDC 727/2022, art. 4º) e não exclui contaminação cruzada (art. 14). Os selos do Open Food Facts são cadastro colaborativo.

## Ingredientes básicos

O arquivo `ingredientes_fdc.json` traz os ingredientes do FoodData Central (Foundation e SR Legacy), com composição por 100 g. Foundation e SR Legacy só são unidos quando têm o mesmo `ndb_number`; em caso de divergência prevalece o Foundation, e os componentes que só existem no SR Legacy são acrescentados. Cada valor indica de qual alimento veio.

## Testes

```powershell
pip install -r requirements-test.txt
python -m unittest discover -s tests -v
```

Os testes usam dados fictícios mínimos e não dependem das extrações.

## Fontes e licenças dos dados

| Base | Licença | Observação |
|---|---|---|
| FoodData Central (USDA) | Domínio público | Citar a fonte |
| Open Food Facts | Open Database License (ODbL) | Citar “Open Food Facts contributors”; bases derivadas publicadas devem manter a mesma licença |
| FooDB | Uso comercial exige permissão dos autores | Dados do FooDB não são distribuídos neste repositório |
| RDC Anvisa 727/2022, Lei 10.674/2003, Decreto 4.680/2003 | Atos oficiais, sem direito autoral (Lei 9.610/1998, art. 8º, IV) | Critérios das restrições alimentares |

Cada registro dos JSONs guarda a base, o identificador, o link e a data da consulta.
