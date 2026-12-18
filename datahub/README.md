# BioDessert DataHub — Explorador de APIs (3 Frentes)

Ambiente web em **TypeScript / Node.js / Express** para enviar requisições HTTP às APIs das 3 frentes do **BioDessert DataHub**, visualizar a resposta bruta e utilizar a **Gemini AI (`@google/genai`)** exclusivamente como leitora individual do conteúdo de cada resposta requisitada (sem cruzar fontes nem gerar recomendações).

## Estrutura modular das 3 Frentes

- `src/frentes/frenteA.ts` — **Frente A** (Microbiologia e Probióticos; com 11 endpoints conectados: ProbioMinDB + MediaDive DSMZ)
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
npm run typecheck
npm run dev
```

Depois abra **http://localhost:3000** no navegador.
