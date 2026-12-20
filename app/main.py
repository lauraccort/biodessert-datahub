"""BioDessert DataHub | Frente B - API de ingredientes e formulações.

Rodar a partir da raiz do repositório:
    python -m app.main
Interface para apresentação: http://127.0.0.1:8000/interface
Documentação interativa:     http://127.0.0.1:8000/docs

Variáveis de ambiente (opcionais):
    BIODESSERT_B_HOST    endereço em que a API escuta (padrão 127.0.0.1, só este computador;
                         0.0.0.0 abre para a rede local)
    BIODESSERT_B_PORTA   porta (padrão 8000)
    BIODESSERT_B_CORS    sites que podem chamar a API pelo navegador, separados por vírgula
                         (padrão *, qualquer site; a API só tem leitura)
Acesso por outras frentes: docs/acesso_outras_frentes.md
"""

import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from app.routes import formulacoes, funcoes, geral, ingredientes, qualidade, restricoes

app = FastAPI(
    title="BioDessert DataHub – Frente B (protótipo)",
    description="Ingredientes básicos (FoodData Central) e formulações de produtos comerciais "
                "(Open Food Facts e FDC Branded) e de artigos científicos, com a fonte e o nível "
                "de detalhe da composição de cada registro. Funções dos ingredientes (fichas, "
                "IN Anvisa 211/2023 e artigos) e relatório de qualidade dos dados.",
    version="0.5",
)

# Permite que páginas de outras frentes (ex.: um painel em outro endereço) consultem a API pelo
# navegador. Só GET: a API não altera dados.
ORIGENS = [o.strip() for o in os.environ.get("BIODESSERT_B_CORS", "*").split(",") if o.strip()]
app.add_middleware(CORSMiddleware, allow_origins=ORIGENS, allow_methods=["GET"],
                   allow_headers=["*"])

app.include_router(geral.router)
app.include_router(ingredientes.router)
app.include_router(formulacoes.router)
app.include_router(funcoes.router)
app.include_router(qualidade.router)
app.include_router(restricoes.router)


# Interface simples para quem não é da área: uma página que consulta esta mesma API.
INTERFACE = Path(__file__).resolve().parent / "static" / "interface.html"


@app.get("/interface", include_in_schema=False)
def interface():
    return FileResponse(INTERFACE)


# Permite rodar com:  python -m app.main
if __name__ == "__main__":
    import uvicorn
    host = os.environ.get("BIODESSERT_B_HOST", "127.0.0.1")
    porta = int(os.environ.get("BIODESSERT_B_PORTA", "8000"))
    print(f"Interface: http://127.0.0.1:{porta}/interface   |   "
          f"Documentação: http://127.0.0.1:{porta}/docs")
    if host != "127.0.0.1":
        print(f"Escutando em {host}: outros computadores da rede podem acessar esta API.")
    uvicorn.run(app, host=host, port=porta)
