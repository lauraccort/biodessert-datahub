# BioDessert DataHub — Explorador de APIs (3 Frentes)

Ambiente web em **TypeScript / Node.js / Express** para enviar requisições HTTP às APIs das 3 frentes do **BioDessert DataHub**, visualizar a resposta bruta e utilizar a **Gemini AI (`@google/genai`)** exclusivamente como leitora individual do conteúdo de cada resposta requisitada (sem cruzar fontes nem gerar recomendações).

## Estrutura modular das 3 Frentes

- `src/frentes/frenteA.ts` — **Frente A** (Microbiologia e Probióticos; ProbioMinDB, MediaDive DSMZ e relatórios NCBI Datasets v2)
- `src/frentes/frenteB.ts` — **Frente B** (Ingredientes e formulações)
- `src/frentes/frenteC.ts` — **Frente C** (Consumo e mercado)
- `src/frentes/registry.ts` — Registro central das 3 frentes e montagem dos roteadores `/api/frentes/*`
- `src/services/httpProxy.ts` — Proxy HTTP para consultar APIs locais ou externas sem bloqueio de CORS
- `src/services/aiReader.ts` — Leitor individual de payload único (`gemini-2.5-flash`, `temperature: 0.1`, fallback estrutural local quando `GEMINI_API_KEY` não está configurada)
- `public/` — Interface web com navegação pelas 3 frentes, construtor de requisições, visualizador JSON e leitura isolada por IA

## Como executar

```powershell
cd c:\Users\Lira\Desktop\biodessert-frente-b\datahub
npm install
copy .env.example .env
# Opcional: adicione sua GEMINI_API_KEY no arquivo .env
# Opcional: configure NCBI_API_KEY para aumentar o limite de requisições NCBI
npm run typecheck
npm run dev
```

Depois abra **http://localhost:3000** no navegador.

## NCBI Datasets v2

A Frente A inclui consultas JSON de genomas, genes, taxonomia, BioSample, vírus e organelas. Sem chave, a API pública continua acessível sujeita ao limite padrão do NCBI. Para o limite aumentado, cada ambiente deve receber sua própria `NCBI_API_KEY` por um gerenciador de segredos ou variável de ambiente do servidor; a chave é enviada ao NCBI no cabeçalho `api-key` e redigida da resposta exibida pelo DataHub. Não envie nem salve a chave no navegador, em atalhos ou no controle de versão. Gere a chave em https://account.ncbi.nlm.nih.gov/settings/.
