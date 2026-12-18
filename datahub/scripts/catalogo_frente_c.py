"""Gera apenas metadados públicos das rotas, sem respostas nem registros de pesquisa.

No repositório da Frente C, execute com o Python do ambiente virtual:
python -B ../biodessert-frente-b/datahub/scripts/catalogo_frente_c.py
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
from app.main import app
from app.ai4dairy.servidor import api_integrada

DESTINO = Path(__file__).resolve().parents[1] / "src/frentes/catalogoC.ts"


def catalogo():
    for prefixo, api in [("", app), ("/pesquisa", api_integrada())]:
        for rota, metodos in api.openapi()["paths"].items():
            for metodo, op in metodos.items():
                caminho = prefixo + re.sub(r"{(\w+)}", r":\1", rota)
                parametros = []
                for p in op.get("parameters", []):
                    param = {"name": p["name"], "location": p["in"]}
                    if p.get("required"):
                        param["required"] = True
                    if p.get("description"):
                        param["description"] = p["description"]
                    parametros.append(param)
                item = {
                    "id": "frente_c_" + op["operationId"],
                    "name": op["summary"],
                    "method": metodo.upper(),
                    "path": caminho,
                    "group": "AI4Dairy / NECTAR" if prefixo else op["tags"][0],
                    "description": op.get("description") or op["summary"],
                }
                if parametros:
                    item["params"] = parametros
                if metodo == "post":
                    assert caminho == "/avaliacoes"
                    exemplo = op["requestBody"]["content"]["application/json"]["example"]
                    assert exemplo["natureza"] == "sintetico"
                    item["sampleBody"] = exemplo
                yield item


if __name__ == "__main__":
    linhas = [
        "// Gerado por scripts/catalogo_frente_c.py a partir dos dois contratos OpenAPI.",
        'import type { AttachedEndpoint } from "../types";',
        '',
        'export const catalogoC: Omit<AttachedEndpoint, "frenteId">[] = [',
    ]
    for item in catalogo():
        linhas.append("  {")
        for campo, valor in item.items():
            linhas.append(f"    {campo}: {json.dumps(valor, ensure_ascii=False)},")
        linhas.append("  },")
    DESTINO.write_text("\n".join([*linhas, "];", ""]), encoding="utf-8")
