# BioDessert DataHub — Plataforma Integrada (Frentes A, B e C)

Plataforma de dados e exploração de APIs do **BioDessert DataHub**, projeto de extensão e desenvolvimento tecnológico em parceria com a **SymbioPlus Biotecnologia** voltado à pesquisa e formulação de sobremesas e bebidas lácteas funcionais.

O repositório reúne:
1. **Motor de Dados e API da Frente B (`app/`, `scripts/`, `data/` — Python / FastAPI):** extrai dados de bases públicas e planilhas curadas, estrutura-os em JSON preservando a fonte de cada informação, calcula funções tecnológicas, restrições alimentares e indicadores de qualidade, e disponibiliza tudo via API REST e interface de apresentação.
2. **DataHub API Workbench (`datahub/` — TypeScript / Node.js / Express + Gemini AI):** ambiente web modular que integra as **3 Frentes do projeto (A, B e C)**, permitindo executar requisições HTTP via proxy local (sem bloqueio de CORS) e ler cada resposta individualmente por IA (`@google/genai`) ou pelo inspetor estrutural determinístico local.

---

## Visão Geral das 3 Frentes e Integração

A integração das frentes fica centralizada em `datahub/src/frentes/`, onde cada frente possui seu próprio módulo, catálogo de operações, regras de segurança e roteador Express (`/api/frentes/*`):

| Frente | Domínio | Status Atual no Repositório | Implementação |
|---|---|---|---|
| **Frente A** | **Microbiologia e Probióticos** — Cepas probióticas, meios de cultivo, soluções, ingredientes de cultivo e segurança genômica | **Funcional via APIs externas conectadas** (**11 endpoints** anexados no Workbench: **10** da API REST do *MediaDive / DSMZ* e **1** do portal *ProbioMinDB / NSYSU*) | `datahub/src/frentes/frenteA.ts` |
| **Frente B** | **Ingredientes e Formulações** — Composição nutricional, ingredientes funcionais, aditivos INS, funções tecnológicas, formulações, qualidade e restrições alimentares | **API própria 100% funcional neste repositório** (FastAPI em Python na porta `8000`, com **159 ingredientes**, **753 formulações**, **36 funções padronizadas**, **14 rotas REST** e interface em `/interface`) | `app/`, `scripts/`, `data/` e `datahub/src/frentes/frenteB.ts` |
| **Frente C** | **Consumo e Mercado** — Preferências de consumidores, aceitação sensorial, comportamento alimentar, aquisições (POF/IBGE), banco científico e pesquisa AI4Dairy / NECTAR | **115 operações integradas no Workbench** (`114 GET` + `1 POST /avaliacoes`), conectadas ao FastAPI local da Frente C (`http://127.0.0.1:8007`, repositório vizinho `FrenteC_Biodessert`), com inicializador conjunto (`npm run dev:frente-c`) e proteção estrita de origem local | `datahub/src/frentes/frenteC.ts`, `catalogoC.ts` e `datahub/scripts/iniciarFrenteC.ts` |

### Como funciona o Workbench, a Segurança e o Leitor Individual (`datahub/`)
- **Proxy HTTP (`src/services/httpProxy.ts`):** executa as chamadas HTTP pelo servidor Node.js em nome da interface web, evitando restrições de CORS do navegador e capturando status, headers, tempo de resposta, tamanho e JSON bruto.
- **Leitura Isolada por Requisição (`src/services/aiReader.ts`):** utiliza o modelo `gemini-2.5-flash` (`temperature: 0.1`) com schema JSON estruturado e regras invioláveis: analisa **exclusivamente** o payload da única requisição enviada, sem cruzar dados entre frentes, sem combinar consultas anteriores e sem gerar recomendações de produto. Caso `GEMINI_API_KEY` não esteja configurada no `.env`, ativa automaticamente o **Inspetor Estrutural Determinístico Local**.
- **Privacidade e Governança Local da Frente C:**
  - **Sem envio externo para IA:** respostas da `frente_c` **nunca** são enviadas para a API externa do Gemini; utilizam sempre o inspetor estrutural local (*"Acervo local da Frente C. Leitura estrutural sem envio ao Gemini."*).
  - **Restrição de loopback e allowlist:** requisições da `frente_c` no Workbench só são aceitas a partir da origem local (`127.0.0.1` / `localhost` / `::1`, sem cabeçalhos `Forwarded`/`X-Forwarded-*` e com `Cache-Control: no-store`), destinadas exclusivamente a `http://127.0.0.1:8007` e validadas contra a allowlist exata das **115 operações** do catálogo OpenAPI (`catalogoC.ts`).

---

## Estrutura do Repositório

```text
app/                        API da Frente B (Python / FastAPI)
  main.py                   cria a aplicação FastAPI, configura CORS (GET) e registra as rotas
  config.py                 caminhos dos JSONs e listas CSV (configuráveis por variáveis de ambiente)
  dados.py                  leitura dos JSONs, unificação dos ingredientes e busca textual sem acentos
  funcoes.py                reúne e padroniza as funções tecnológicas (fichas, Codex e artigos)
  restricoes.py             carrega restrições dos ingredientes e calcula restrições das formulações
  qualidade.py              auditoria e verificações de qualidade dos dados (somente leitura)
  routes/                   módulos de rotas: geral, ingredientes, formulacoes, funcoes, qualidade e restricoes
  static/
    interface.html          interface web simples de apresentação da Frente B (/interface)

datahub/                    Explorador de APIs e Integrador das 3 Frentes (TypeScript / Node.js / Express)
  src/
    server.ts               servidor Express (porta 3000), arquivos estáticos e montagem das rotas
    config.ts               leitura de variáveis de ambiente (.env) e URLs padrão por frente
    types.ts                contratos TypeScript e schemas de validação (Zod)
    frentes/                frenteA.ts, frenteB.ts, frenteC.ts, catalogoC.ts (115 rotas),
                            createFrenteRouter.ts e registry.ts
    routes/hub.ts           rotas centrais (/api/health, /api/frentes, /api/proxy/request, /api/ai/read)
                            e trava de segurança local da Frente C
    services/               httpProxy.ts (proxy anti-CORS + allowlist Frente C) e aiReader.ts
  scripts/
    iniciarFrenteC.ts       sobe o FastAPI local da Frente C (porta 8007) e o Workbench (porta 3000) juntos
    catalogo_frente_c.py    gera src/frentes/catalogoC.ts a partir dos 2 contratos OpenAPI da Frente C
  tests/
    frenteC.test.ts         testes automatizados (node:test) do catálogo, segurança e integração da Frente C
  public/                   SPA web (index.html, app.js, styles.css) com painel das 3 frentes e histórico

scripts/                    Pipeline de dados da Frente B (extrair -> estruturar -> analisar)
  extracao/                 fdc.py (USDA), off.py (API OFF), off_dump.py (dump completo OFF) e foodb.py (FooDB)
  gerar_json/               ingredientes_fdc.py, ingredientes_funcionais.py, aditivos_ins.py,
                            restricoes.py, ligacao_ingredientes.py e formulacoes.py
  analises/                 comparacao_fdc_foodb.py (compara origem dos valores entre FooDB e FDC)

data/                       Bases brutas, planilhas de curadoria e JSONs processados (Frente B)
  raw/                      saídas brutas das extrações (fdc/, off/, foodb/)
  artigos/                  modelo_formulacoes_artigos.xlsx e formulacoes_artigos.xlsx (18 formulações de artigos)
  funcionais/               fichas_ingredientes_funcionais.xlsx (polióis, edulcorantes, fibras e gomas)
  ingredientes/             CSVs curados (;): sinonimos.csv, aditivos_ins.csv, funcoes.csv, regras_restricoes.csv,
                            restricoes_revisadas.csv, restricoes_para_conferir.csv e relatorio_ligacao.csv
  processed/                JSONs finais lidos pela API (ingredientes_fdc, ingredientes_funcionais,
                            aditivos_ins, restricoes e formulacoes)

docs/                       materiais de apoio à curadoria (lista_nutrientes_relevancia.xlsx)
tests/                      testes automatizados da Frente B (unittest)
```

---

## Instalação

### 1. API da Frente B (Python / FastAPI)

Requer **Python 3.11 ou mais recente**. Na raiz do repositório:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Se o `activate` der erro de permissão no PowerShell, rode antes:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

### 2. DataHub API Workbench — 3 Frentes (Node.js / TypeScript)

Requer **Node.js 18 ou mais recente**. Entre na pasta `datahub/`:

```powershell
cd datahub
npm install
copy .env.example .env
```

Configuração do arquivo `datahub/.env`:

```env
PORT=3000
GEMINI_API_KEY=
GEMINI_MODEL=gemini-2.5-flash
AI_TEMPERATURE=0.1
AI_MAX_TOKENS=4096
PROXY_TIMEOUT_MS=20000

FRENTE_A_API_URL=
FRENTE_B_API_URL=http://127.0.0.1:8000
# Frente C (FastAPI local, porta padrão 8007)
FRENTE_C_API_URL=http://127.0.0.1:8007
# Caminho opcional do repositório vizinho da Frente C e do Python da .venv dele:
# FRENTE_C_DIR=../../FrenteC_Biodessert
# FRENTE_C_PYTHON=
```

---

## Como Rodar as APIs

### 1. Rodar a API da Frente B (Porta `8000`)

Os JSONs processados já estão disponíveis em `data/processed/`. A partir da raiz do repositório (com a `.venv` ativada):

```powershell
python -m uvicorn app.main:app --reload
```
*(Ou execute `python -m app.main`, que lê as variáveis de host e porta).*

- **Documentação interativa (Swagger):** http://127.0.0.1:8000/docs
- **Interface de apresentação (Frente B):** http://127.0.0.1:8000/interface — página simples em `app/static/interface.html` pensada para quem não é da área técnica, com busca e filtros de ingredientes e formulações, detalhes com a fonte de cada dado, frequência de aditivos, funções tecnológicas e painel de qualidade dos dados.

### 2. Rodar o DataHub Workbench das 3 Frentes (Porta `3000`)

Dentro da pasta `datahub/`:

```powershell
npm run typecheck
npm run dev
```
*(Para build de produção: `npm run build` seguido de `npm start`).*

### 3. Rodar o DataHub Workbench + API Local da Frente C Juntos (`porta 8007` + `porta 3000`)

Se você tiver o repositório vizinho da Frente C clonado (por padrão em `../../FrenteC_Biodessert`, com sua `.venv` preparada), basta executar dentro de `datahub/`:

```powershell
npm run dev:frente-c
```

Esse comando (`scripts/iniciarFrenteC.ts`) inicializa automaticamente o FastAPI da Frente C em `http://127.0.0.1:8007`, valida os contratos `/openapi.json` e em seguida sobe o DataHub Workbench em **http://localhost:3000**.

---

## Catálogo de Rotas

### 1. Rotas da API da Frente B (`http://127.0.0.1:8000`)

| Rota | O que faz |
|---|---|
| `GET /` | Resumo quantitativo dos dados disponíveis (159 ingredientes, 753 formulações, origens, datas e endpoints) |
| `GET /interface` | Interface visual HTML de apresentação da Frente B |
| `GET /ingredientes` | Lista unificada de ingredientes (FDC, fichas funcionais e aditivos INS), com filtros combináveis por `nome`, `categoria`, `origem` (`fdc`, `ficha`, `aditivo`), `funcao`, `componente` e restrições (`vegano`, `ovolactovegetariano`, `sem_alergenico`, `contem_gluten`, `contem_lactose`) |
| `GET /ingredientes/{id}` | Detalhe de um ingrediente pelo código (`ING-0001`, `FUN-014`, `ADI-202`), incluindo composição, restrições, funções e a fonte de cada informação |
| `GET /ingredientes/{id}/formulacoes` | Todas as formulações (rótulos e artigos) em que o ingrediente cadastrado aparece ligado, com o texto original e o método de ligação |
| `GET /formulacoes` | Formulações comerciais e de artigos científicos, com filtros por `tipo_fonte`, `base`, `nivel_detalhe`, `nome`, `tipo_produto`, `aditivo`, `funcao`, `ingrediente` (texto), `ingrediente_id`, `limite` e restrições (`vegano`, `ovolactovegetariano`, `sem_alergenico`, `contem_gluten`, `contem_lactose`, `transgenico`). Produtos sem lista de ingredientes ficam ocultos por padrão (`incluir_sem_lista=true` para incluir) |
| `GET /formulacoes/{id}` | Detalhe completo de uma formulação pelo código (`FORM-OFF-...`, `FORM-FDC-...`, `FORM-ART-...`) |
| `GET /aditivos` | Ranking de em quantas formulações (com lista de ingredientes) cada aditivo aparece, por base, com filtro opcional por `funcao` |
| `GET /funcoes` | Lista as **36 funções tecnológicas padronizadas** (espessante, adoçante, prebiótico…), com total de ingredientes e formulações por origem |
| `GET /funcoes/{funcao}` | Ingredientes e formulações que possuem a função (aceita sinônimos das fontes: `dulçor` ou `edulcorante` resolvem para `adoçante`) |
| `GET /qualidade` | Relatório geral de qualidade: resumo e cobertura de ligação por origem, pendências dos artigos, auditoria do cadastro e top 20 ingredientes sem cadastro |
| `GET /qualidade/artigos` | Pendências detalhadas de cada formulação de artigo científico (`?nivel=conferir`, `completar` ou `informativo`) |
| `GET /qualidade/ingredientes-faltantes` | Lista completa de textos de ingredientes sem ligação ao cadastro, ordenada do mais frequente para o menos (`?origem=...&limite=...`) |
| `GET /restricoes` | Critérios legais, fontes e contagens das restrições alimentares em ingredientes e formulações (`?a_conferir=true` lista os itens pendentes de conferência) |
| `GET /fontes` | Todas as fontes e referências bibliográficas vinculadas a cada registro (`?base=...`) |

### 2. Rotas do DataHub Workbench (`http://localhost:3000`)

| Rota | O que faz |
|---|---|
| `GET /api/health` | Status do Workbench, modo do leitor de IA (`gemini_ai` ou `local_inspector`) e contagem de endpoints por frente |
| `GET /api/frentes` | Lista as definições completas das 3 Frentes (`frente_a`, `frente_b`, `frente_c`) e seus catálogos de endpoints |
| `GET /api/frentes/frente-a/info` e `/endpoints` | Informações e catálogo dos **11 endpoints** anexados à Frente A (*MediaDive DSMZ* e *ProbioMinDB*) |
| `GET /api/frentes/frente-b/info` e `/endpoints` | Informações e catálogo anexado ao módulo da Frente B |
| `GET /api/frentes/frente-c/info` e `/endpoints` | Informações e catálogo das **115 operações** anexadas à Frente C |
| `POST /api/proxy/request` | Executa uma requisição HTTP via backend (sem bloqueio de CORS, aplicando allowlist local na Frente C) e retorna metadados + payload bruto |
| `POST /api/ai/read` | Executa a leitura técnica isolada do retorno de uma única chamada de API (via Gemini 2.5 Flash para Frentes A/B ou inspetor local obrigatório para Frente C) |

### 3. Endpoints Conectados na Frente A (`frenteA.ts` — 11 operações)
- **ProbioMinDB (NSYSU):** `GET https://probiomindb.imst.nsysu.edu.tw`
- **MediaDive (DSMZ REST API):**
  - `GET https://mediadive.dsmz.de/rest/stats` (estatísticas gerais da base)
  - `GET https://mediadive.dsmz.de/rest/media` e `/rest/medium/:id` (meios de cultivo e receitas)
  - `GET https://mediadive.dsmz.de/rest/medium-composition/:id` (composição detalhada de moléculas/ingredientes do meio)
  - `GET https://mediadive.dsmz.de/rest/medium-strains/:id` (cepas associadas ao meio)
  - `GET https://mediadive.dsmz.de/rest/solutions` e `/rest/solution/:id` (soluções químicas/estoque)
  - `GET https://mediadive.dsmz.de/rest/ingredients` e `/rest/ingredient/:id` (ingredientes de cultivo e propriedades)
  - `GET https://mediadive.dsmz.de/rest/strain/:type/:identifier` (dados de cultivo por coleção e identificador, ex.: `dsm` / `1030`)

### 4. Operações Integradas na Frente C (`catalogoC.ts` — 115 operações em `http://127.0.0.1:8007`)

Geradas por `datahub/scripts/catalogo_frente_c.py` a partir dos dois contratos OpenAPI da Frente C (`app` principal + `/pesquisa` AI4Dairy), cobrindo 8 bases locais (`pof`, `freire`, `kowalska`, `fcq`, `amazon`, `solid`, `avila` e `ai4dairy`) divididas em **8 grupos funcionais**:

| Grupo na Frente C | Operações | Exemplos de Rotas |
|---|---:|---|
| **Dados, fontes e metodologia** | **36** | `GET /fontes`, `GET /dicionario`, `GET /pof/metadados`, `GET /frente-c/banco-unico/qualidade`, `GET /frente-c/banco-unico/fontes/:id_fonte` |
| **Comportamento e percepções** | **30** | Consultas de comportamento alimentar, percepção sensorial, atitudes e recortes populacionais (FCQ, Kowalska, Ávila, SOLID, Amazon) |
| **Aquisição e mercado** | **16** | `GET /pof/publico`, `GET /pof/aquisicoes`, `GET /pof/classificacao-incerta`, `GET /pof/perfil`, `GET /pof/:indicador` |
| **Banco Único — consultas científicas** | **11** | `GET /frente-c/banco-unico/cientifico/resumo`, `/busca`, `/temas/:tema`, `/fichas/:id_ficha`, `/sinteses`, `/comparacoes`, `/lacunas`, `/exportar` |
| **Visão geral** | **10** | `GET /frente-c/visao-geral`, `GET /frente-c/banco-unico/resumo`, `GET /frente-c/banco-unico/analise`, `GET /pof/painel` |
| **AI4Dairy / NECTAR** | **5** | Rotas integradas sob `GET /pesquisa/api/...` |
| **Preferências dos consumidores** | **4** | `GET /preferencias` (tabelas agregadas de Freire et al.) e recortes associados |
| **Desenvolvimento de produtos** | **3** | Incluindo `POST /avaliacoes` (avaliação com payload sintético homologado) |

---

## Acesso por Outras Frentes e Variáveis de Ambiente

A API da Frente B libera CORS para `GET` por padrão, permitindo consulta direta pelo navegador a partir de páginas de outras frentes, além do consumo via proxy pelo **DataHub Workbench** (`http://localhost:3000`).

Variáveis de ambiente opcionais da API da Frente B:
- `BIODESSERT_B_HOST`: endereço em que a API escuta (padrão `127.0.0.1`; use `0.0.0.0` ao rodar `python -m app.main` para abrir acesso na rede local).
- `BIODESSERT_B_PORTA`: porta HTTP (padrão `8000`).
- `BIODESSERT_B_CORS`: origens autorizadas separadas por vírgula (padrão `*`).
- Sobrescrita dos caminhos de dados: `BIODESSERT_B_INGREDIENTES`, `BIODESSERT_B_FUNCIONAIS`, `BIODESSERT_B_FORMULACOES`, `BIODESSERT_B_ADITIVOS`, `BIODESSERT_B_RESTRICOES` e `BIODESSERT_B_PLANILHA_FICHAS`.

---

## Pipeline de Dados e Geração dos JSONs (Frente B)

Todos os comandos abaixo devem ser executados a partir da raiz do repositório. O fluxo segue três etapas: **extrair** (`scripts/extracao`), **estruturar** (`scripts/gerar_json`) e **disponibilizar** (`app`).

### 1. Extrair as bases brutas (`data/raw/`)

```powershell
# USDA FoodData Central (Branded + Foundation + SR Legacy)
$env:FDC_API_KEY = "sua-chave"          # gratuita em https://fdc.nal.usda.gov/api-key-signup.html
python scripts/extracao/fdc.py          # aceita também --novos ou --refazer

# Open Food Facts — amostra pela API v2 (respeita limite de 10 buscas/min)
$env:OFF_CONTATO = "email@dominio.com"  # e-mail exigido no User-Agent pela API do OFF
python scripts/extracao/off.py
```

- **Extração ampla do Open Food Facts (recomendada):** como a API do OFF é instável para grandes volumes, o script `off_dump.py` lê diretamente o dump completo compactado da plataforma sem precisar descompactar (~0,9 GB) e filtra todos os produtos brasileiros das 12 categorias lácteas da Frente B (excluindo arroz-doce). Baixe `https://static.openfoodfacts.org/data/en.openfoodfacts.org.products.csv.gz` para `data/raw/off/dump/` (pasta ignorada no `.gitignore`) e rode:
  ```powershell
  python scripts/extracao/off_dump.py
  ```
- **FooDB e comparação FDC x FooDB (opcional):** baixe o pacote CSV (`.tar.gz`) em `https://foodb.ca/downloads`, salve em `data/raw/foodb/` e execute:
  ```powershell
  python scripts/extracao/foodb.py
  python scripts/analises/comparacao_fdc_foodb.py
  ```

### 2. Gerar os JSONs processados (`data/processed/`)

Execute **nesta exata ordem**, pois as restrições e as formulações dependem do cadastro unificado gerado pelos três primeiros scripts:

```powershell
python scripts/gerar_json/ingredientes_fdc.py        # 1. Gera data/processed/ingredientes_fdc.json (ING-xxxx)
python scripts/gerar_json/ingredientes_funcionais.py # 2. Gera data/processed/ingredientes_funcionais.json (FUN-xxx)
python scripts/gerar_json/aditivos_ins.py            # 3. Gera data/processed/aditivos_ins.json (ADI-xxx e vínculos Codex)
python scripts/gerar_json/restricoes.py              # 4. Gera data/processed/restricoes.json
python scripts/gerar_json/formulacoes.py             # 5. Gera data/processed/formulacoes.json e relatorio_ligacao.csv
```

> **Nota sobre a planilha de fichas:** antes de rodar `ingredientes_funcionais.py` e `restricoes.py`, certifique-se de atualizar `data/funcionais/fichas_ingredientes_funcionais.xlsx` (as restrições das fichas funcionais são lidas das colunas **U a Z** da aba `fichas`). Após regerar os JSONs, reinicie a API.

---

## Cadastro de Ingredientes, Aditivos e Funções Tecnológicas (Frente B)

O endpoint `/ingredientes` unifica atualmente **159 ingredientes** de três origens complementares:

1. **Ingredientes básicos — FoodData Central (`ingredientes_fdc.json`, 124 registros `ING-0001` a `ING-0124`):**
   - Trazem composição nutricional analítica por **100 g** extraída dos conjuntos *Foundation* e *SR Legacy*.
   - **Regra de junção:** *Foundation* e *SR Legacy* só são unidos quando possuem exatamente o mesmo `ndb_number` (nunca pelo nome). Em caso de divergência no mesmo componente, prevalece o valor do *Foundation* (mais recente), acrescentando-se os componentes exclusivos do *SR Legacy*. Cada nutriente indica o `fonte_fdc_id` de onde veio.
2. **Fichas de ingredientes funcionais (`ingredientes_funcionais.json`, 17 registros `FUN-001` a `FUN-017`):**
   - Curadas na planilha `data/funcionais/fichas_ingredientes_funcionais.xlsx` (abas `fichas` e `fontes`), cobrindo ingredientes ausentes do FDC analítico: **polióis** (eritritol, xilitol, maltitol, sorbitol, lactitol), **açúcar raro** (alulose), **edulcorantes** (sucralose, glicosídeos de esteviol/estévia), **fibras/agentes de corpo** (polidextrose, inulina/FOS, maltodextrina, psyllium) e **gelificantes/gomas** (pectina, carragena, goma guar, goma xantana, goma jataí/alfarroba). Códigos de referência (`F01`, `F02`…) são expandidos para a citação completa.
3. **Aditivos pelo número INS (`aditivos_ins.json`, 18 novos registros `ADI-xxx` + 14 vínculos):**
   - `data/ingredientes/aditivos_ins.csv` lista 32 aditivos com número INS e **classes funcionais do Codex Alimentarius** (*CXG 36-1989, Seção 3*), com indicação da página do documento.
   - Aditivos que ainda não existiam no cadastro tornam-se registros `ADI-<INS>` (ex.: `ADI-202` sorbato de potássio, `ADI-466` CMC, `ADI-14XX` amidos modificados), cujo código vem do INS e não muda.
   - Para os 14 aditivos que já possuem ficha ou registro FDC (carragena, gomas, polióis, sucralose, estévia, gelatina…), a coluna `ingrediente_cadastro` anexa as classes do Codex diretamente ao ingrediente existente.
   - *Observação regulatória:* classe funcional descreve o uso **possível** do aditivo segundo o Codex (lido na versão em espanhol; conferir página antes de uso em relatório), não o propósito específico num rótulo nem a permissão legal na categoria no Brasil (*IN Anvisa 211/2023, Anexo III*).

### Funções Tecnológicas Padronizadas (`app/funcoes.py` — 36 funções)

O campo `funcoes` de cada ingrediente reúne evidências de **três fontes**, sempre identificadas:

| Fonte da função | De onde vem |
|---|---|
| **Ficha de ingrediente funcional** | Coluna `funcao_tecnologica` de `fichas_ingredientes_funcionais.xlsx` |
| **Codex Alimentarius** | Classes funcionais pelo número INS em `aditivos_ins.csv` (*CXG 36-1989*) |
| **Artigo científico** | Coluna `funcao_no_produto` da aba `ingredientes` de `formulacoes_artigos.xlsx` (com ID da formulação e DOI; linhas com quantidade `0` são ignoradas) |

Como cada fonte escreve de um jeito (*"dulçor"*, *"edulcorante"*, *"espessantes"*), o vocabulário controlado `data/ingredientes/funcoes.csv` mapeia cada termo para uma das **36 funções padrão** mantendo o texto original preservado. Termos novos fora da lista são apontados automaticamente em `GET /qualidade`. Nas formulações comerciais, a função indica que o produto **contém** um ingrediente/aditivo com aquela função conhecida, não necessariamente a finalidade tecnológica escolhida pelo fabricante nem comprovação de efeito fisiológico (ex.: *"prebiótico"*).

---

## Formulações, Classificação Legal e Ligação de Ingredientes (Frente B)

O arquivo `data/processed/formulacoes.json` consolida atualmente **753 formulações** de três origens, diferenciadas por `tipo_fonte`, `base` e `nivel_detalhe`:

| Origem | Registros Atuais | Nível de Detalhe | Conteúdo Principal |
|---|---:|---|---|
| **Open Food Facts** (Brasil) | **635** | `271` qualitativo · `7` parcial · `357` sem lista de ingredientes | Produtos comerciais brasileiros extraídos do dump completo (`off_dump.py`): marca, código de barras, GS1 Brasil, nutrição por 100 g, grupo NOVA, aditivos INS e selos do rótulo |
| **FoodData Central Branded** (EUA/NZ) | **100** | `100` qualitativo | Produtos comerciais estrangeiros: lista de ingredientes do rótulo, nutrição por 100 g e marcação por palavras-chave de agentes tecnológicos e culturas microbianas |
| **Artigos científicos** | **18** | `17` quantitativo · `1` parcial | Extraídos de 5 estudos científicos em `data/artigos/formulacoes_artigos.xlsx` (a partir de `modelo_formulacoes_artigos.xlsx`): quantidades exatas, função no produto, cepa probiótica, parâmetros de processamento (etapas, tempo/temperatura, pH, armazenamento) e resultados experimentais |

- **Origem das quantidades:** cada ingrediente informa de onde veio sua quantidade (`declarada no rótulo` ou `informada no artigo`). Percentuais estimados automaticamente pelo Open Food Facts são preservados em `percentual_estimado_off`, mas **não** contam como quantidade real para definir o `nivel_detalhe`.
- **Classificação pelas normas brasileiras de lácteos:** `formulacoes.py` atribui a cada registro `tipo_produto`, `subtipo_produto`, `base_legal` (*IN MAPA 46/2007* para leite fermentado, *IN SDA/MAPA 72/2020* para sobremesa láctea, *Portaria SDA/MAPA 1.174/2024* para bebida láctea, *RDC Anvisa 713/2022* para gelado comestível e *Portaria SDA/MAPA 1.170/2024* para composto lácteo) e `origem_classificacao` (denominação no rótulo brasileiro, estimada pelo nome, equivalência estrangeira ou descrição dos autores). Trata-se de referência de pesquisa — o DataHub não audita conformidade industrial com o RTIQ.
- **Ocultação padrão de produtos sem lista de ingredientes:** 357 produtos do Open Food Facts não possuem lista de ingredientes cadastrada na plataforma. Eles permanecem no JSON (úteis para levantamento de marcas, categorias e tabela nutricional), mas `GET /formulacoes` os oculta por padrão porque não servem para análise de receita, informando o total oculto em `ocultas_sem_lista_de_ingredientes`. Para exibi-los, use `?incluir_sem_lista=true` ou `?nivel_detalhe=sem lista de ingredientes`.

### Ligação dos Ingredientes das Formulações ao Cadastro (`ligacao_ingredientes.py`)

Cada linha de ingrediente de uma formulação recebe os campos `ingrediente_id` e `ligacao` a partir das regras curadas em `data/ingredientes/sinonimos.csv` (separado por `;`, editável no Excel) somadas aos sinônimos de `aditivos_ins.csv`:

| Coluna em `sinonimos.csv` | O que faz |
|---|---|
| `ingrediente` | Nome exato no FDC (ex.: `Leite desnatado` — usa-se o nome porque a numeração `ING-xxxx` muda se a extração mudar) ou código fixo da ficha/aditivo (`FUN-010`, `ADI-202`). `-` significa **"não ligar"** |
| `termo` | Como o ingrediente aparece nos rótulos ou artigos (maiúsculas, acentos e qualificadores como *orgânico/organic* são ignorados) |
| `modo` | `igual`: o texto inteiro corresponde ao termo · `contem`: o termo aparece como palavra inteira fora de parênteses |
| `observacao` | Anotações de curadoria |

- **Regras de desambiguação:** `igual` tem prioridade sobre `contem`; termos mais longos vencem termos curtos (*"leite em pó desnatado"* não vira *"leite desnatado"*); o que está entre parênteses é ignorado no modo `contem` (em `"CREAM (MILK, CARRAGEENAN)"` o ingrediente principal é o creme); termos genéricos marcados com `-` (`"leite"`, `"cream"`, `"whey"`) impedem ligação incorreta quando o teor de gordura ou processamento não é especificado.
- **Misturas e compostos:** misturas (`"Goma guar + goma xantana"`) ou itens múltiplos (`"pectina cítrica e goma guar"`) ligam todos os componentes em `ligacao.ingredientes` (deixando `ingrediente_id: null`). Textos longos (> 8 palavras, como preparados e caldas) recebem o método `"citado dentro de ingrediente composto"`.
- **Como ampliar a cobertura de ligação:** execute `python scripts/gerar_json/ligacao_ingredientes.py` para ver o percentual ligado por base (atualmente **68%** nos artigos, **52%** no OFF e **51%** no FDC Branded) e atualizar `data/ingredientes/relatorio_ligacao.csv` com os textos sem correspondência ordenados por frequência (também consultável via `GET /qualidade/ingredientes-faltantes`).

---

## Restrições Alimentares e Alergênicos (Frente B)

Geradas para os **159 ingredientes** por `scripts/gerar_json/restricoes.py` (`data/processed/restricoes.json`) e calculadas dinamicamente para as **753 formulações** ao iniciar a API (`app/restricoes.py`):

| Campo | Valores | Critério / Base Legal |
|---|---|---|
| `origem_animal` | `não`, `leite`, `ovo`, `mel`, `carne`, `peixe`, `crustáceo`, `inseto`, `a pesquisar` | Levantamento e curadoria da equipe |
| `alergenicos` | Lista dos 18 itens do Anexo III (`[]` = nenhum; `null` = a pesquisar) | **RDC Anvisa nº 727/2022**, Anexo III |
| `contem_gluten` | `sim`, `não`, `a pesquisar` (ou `não determinado` na formulação) | **Lei nº 10.674/2003** (trigo, centeio, cevada e aveia) |
| `lactose` | Teor em `mg/100 g` e booleano se ultrapassa `100 mg/100 g` | **RDC Anvisa nº 727/2022**, art. 18, medido no FDC |
| `advertencias` | Fenilalanina (aspartame, INS 951) e efeito laxativo (polióis) | **RDC Anvisa nº 727/2022**, arts. 25 e 26 |
| `vegano` | `sim`, `não`, `a pesquisar` / `não determinado` | Critério do projeto: nenhuma origem animal (não há norma federal) |
| `ovolactovegetariano` | `sim`, `não`, `a pesquisar` / `não determinado` | Critério do projeto: aceita leite, ovo e mel |
| `transgenico` | Sempre `não informado` no ingrediente; `sim`/`não` na formulação pelo rótulo | **Decreto nº 4.680/2003** (apenas o rótulo do produto informa) |

- **Hierarquia nos ingredientes:** (1) colunas **U a Z** da planilha `fichas_ingredientes_funcionais.xlsx` para fichas `FUN-xxx`; (2) lista curada `data/ingredientes/restricoes_revisadas.csv` para ingredientes FDC (pelo nome) e aditivos `ADI-xxx`; (3) fallback automático pelas regras de `data/ingredientes/regras_restricoes.csv` (que trata exceções como *leite de coco*, *manteiga de cacau* e *peanut butter*), marcando novos itens como `"automático – conferir"` em `data/ingredientes/restricoes_para_conferir.csv`.
- **Cálculo conservador nas formulações:** combina primeiro os selos declarados no rótulo do Open Food Facts (`en:no-gluten`, `en:vegan`, `en:contains-gmos`, `en:contains-milk`…) e depois os ingredientes ligados (ignorando linhas com quantidade `0`). Ingredientes compostos ou palavras soltas em textos não ligados servem **apenas para identificar presença** de origem animal/alergênico, nunca para garantir ausência. Pelos ingredientes, uma formulação só recebe `"sim"` para vegano ou `"não"` para glúten/lactose quando **todas** as linhas possuem informação completa; caso contrário, fica como `"não determinado"`.
- **Aviso importante:** os dados destinam-se exclusivamente à pesquisa, não à rotulagem comercial (a ausência de alergênico não pode ser alegada em rótulo segundo o art. 4º da RDC 727/2022 e não exclui contaminação cruzada fabril prevista no art. 14).

---

## Qualidade dos Dados (`GET /qualidade`)

O módulo `app/qualidade.py` audita continuamente toda a base sem alterar nenhum registro, classificando pendências das formulações de artigos em três níveis:

| Nível | O que identifica |
|---|---|
| `conferir` | Provável erro de digitação, extração ou atenção metodológica: soma de ingredientes em `%` distante de `100%` (±0,5 p.p.) sem justificativa registrada nas limitações; ingrediente listado com quantidade `0`; resultado com valor `0` em escala logarítmica (`0 log UFC/g` = `1 UFC/g`) |
| `completar` | Campo obrigatório deixado em branco (deveria ter valor ou `"não informado"`), ingrediente sem quantidade ou sem `funcao_no_produto`, ou resultado sem valor nem interpretação dos autores |
| `informativo` | Limitação real da fonte devidamente documentada (ex.: pH `"não informado"` no artigo, diferença de soma já explicada nas limitações) ou ingrediente específico ainda sem ligação ao cadastro |

Além dos artigos, `GET /qualidade` monitora toda a saúde do cadastro:
- **Cobertura por origem:** total de formulações, quantas não têm lista de ingredientes e percentual de ingredientes ligados em cada base.
- **Integridade do cadastro:** nomes duplicados (atualmente `0`), fichas funcionais com campos `"a pesquisar"` ou não conferidas, regras em `sinonimos.csv` apontando para ingredientes fora do cadastro (atualmente `0`), termos de função ainda não mapeados em `funcoes.csv` (atualmente `0`), ingredientes sem nenhuma função atribuída e ingredientes cadastrados nunca utilizados nas formulações.
- **Ingredientes faltantes (`/qualidade/ingredientes-faltantes`):** ranking de todos os textos de rótulos e artigos ainda sem correspondência (atualmente 865 textos distintos), sinalizando quais são prováveis ingredientes compostos.

---

## Testes Automatizados

### 1. Testes da API da Frente B (Python `unittest`)
Utilizam dados fictícios mínimos em arquivos temporários (não dependem de chaves de API nem das extrações brutas):

```powershell
pip install httpx
python -m unittest discover -s tests -v
```

### 2. Tipagem e Testes da Frente C no DataHub Workbench (Node.js)
Validam os 115 contratos de `catalogoC.ts`, o bloqueio de destinos/rotas fora da allowlist e, opcionalmente (`TESTAR_FRENTE_C=1`), a paridade fim a fim com o FastAPI local da Frente C:

```powershell
cd datahub
npm run typecheck
node --import tsx --test tests/frenteC.test.ts
```

---

## Fontes e Licenças dos Dados

| Base / Norma | Licença | Observação |
|---|---|---|
| **FoodData Central (USDA)** | Domínio público (CC0) | Citar `"FoodData Central (USDA)"` |
| **Open Food Facts** | Open Database License (ODbL) | Citar `"Open Food Facts contributors"`; bases derivadas publicadas devem manter a mesma licença |
| **FooDB** | Uso acadêmico livre; uso comercial exige permissão dos autores | Dados brutos do FooDB não são distribuídos neste repositório |
| **MediaDive (DSMZ) & ProbioMinDB (NSYSU)** | Bases públicas científicas consultadas sob demanda (Frente A) | Consultadas em tempo real pelo proxy do Workbench |
| **Acervo Frente C (POF/IBGE, Freire, Kowalska, FCQ, Amazon, SOLID, Ávila, AI4Dairy)** | Microdados públicos, literatura científica e bases locais protegidas | Servidos localmente (`127.0.0.1:8007`) sem envio a modelos externos de IA |
| **Codex Alimentarius (CXG 36-1989)** | FAO/OMS | Referência das classes funcionais de aditivos pelo número INS |
| **RDC Anvisa 727/2022, RDC 713/2022, Lei 10.674/2003, Decreto 4.680/2003 e normas MAPA** | Atos oficiais públicos, sem direito autoral (Lei 9.610/1998, art. 8º, IV) | Critérios de classificação láctea e restrições alimentares |

Cada registro nos arquivos JSON de `data/processed/` preserva a base de origem, o identificador externo, o link/DOI e a data da consulta.
