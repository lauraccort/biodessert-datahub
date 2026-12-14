"""
BioDessert DataHub | Frente B - Aditivos pelo número INS (Codex Alimentarius)

Lê data/ingredientes/aditivos_ins.csv (separado por ;) e gera data/processed/aditivos_ins.json.

Cada linha é um aditivo com número INS e as classes funcionais que o Codex atribui a ele
(CXG 36-1989, Seção 3). Duas situações:
  - ingrediente_cadastro vazio: o aditivo vira um ingrediente novo do cadastro, com código
    ADI-<INS> (ex.: ADI-202, sorbato de potássio). O código não muda quando a lista muda.
  - ingrediente_cadastro preenchido (código FUN-xxx ou nome de ingrediente do FDC): o aditivo
    já está no cadastro; as classes do Codex são anexadas a esse ingrediente.

Classes funcionais dizem para que o aditivo PODE ser usado. Não dizem para que foi usado num
produto, nem se o uso é permitido no Brasil naquela categoria (isso está na IN Anvisa
211/2023, Anexo III, a conferir).

Como usar (a partir da raiz do repositório):  python scripts/gerar_json/aditivos_ins.py
Rode ANTES de formulacoes.py, para que os aditivos entrem na ligação dos ingredientes.
"""

import csv
import json
import os
from datetime import date

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ARQ_CSV = os.path.join(RAIZ, "data", "ingredientes", "aditivos_ins.csv")
ARQ_SAIDA = os.path.join(RAIZ, "data", "processed", "aditivos_ins.json")

FONTE_CODEX = {
    "id_fonte": "CODEX-INS",
    "referencia": "FAO/OMS. Codex Alimentarius. CXG 36-1989 – Nombres genéricos y Sistema "
                  "Internacional de Numeración de Aditivos Alimentarios (adotado em 1989, "
                  "revisado em 2008, emendado em 2018, 2019, 2021, 2023 e 2024), Seção 3.",
    "link": "https://www.fao.org/fao-who-codexalimentarius/codex-texts/guidelines/en/",
    "copia_consultada": "https://proe.info/files/docs/2508/CXG-36-1989-es.pdf",
    "data_consulta": "2026-12-14",
}
SITUACAO = ("classes lidas na versão em espanhol do documento; conferir a página indicada "
            "antes de usar em relatório")


def lista(texto):
    return [t.strip() for t in (texto or "").split("|") if t.strip()]


def main():
    with open(ARQ_CSV, encoding="utf-8-sig", newline="") as f:
        linhas = list(csv.DictReader(f, delimiter=";"))
    novos, anexos = [], []
    for l in linhas:
        ins = l["ins"].strip()
        base = {
            "ins": ins,
            "classes_funcionais_codex": lista(l["classes_funcionais"]),
            "nome_no_codex": l["nome_no_codex"].strip(),
            "pagina_codex": l["pagina"].strip(),
            "observacao": (l.get("observacao") or "").strip() or None,
        }
        destino = (l.get("ingrediente_cadastro") or "").strip()
        if destino:
            anexos.append({"ingrediente_cadastro": destino, **base})
            continue
        novos.append({
            "id": f"ADI-{ins.upper()}",
            "nome": l["nome"].strip(),
            "categoria": "aditivo",
            "sinonimos": lista(l["sinonimos"]),
            **base,
            "fontes": [dict(FONTE_CODEX, pagina=f"CXG 36-1989, p. {base['pagina_codex']}")],
            "curadoria": {"situacao_conferencia": SITUACAO},
        })
    saida = {
        "descricao": "Aditivos identificados pelo número INS, com as classes funcionais do "
                     "Codex Alimentarius (CXG 36-1989).",
        "observacao": "Classe funcional é o uso possível do aditivo, não o uso num produto "
                      "específico. A permissão de uso no Brasil depende da categoria do "
                      "alimento (IN Anvisa 211/2023, Anexo III) e não foi conferida aqui.",
        "gerado_em": date.today().isoformat(),
        "fonte": FONTE_CODEX,
        "total": len(novos),
        "aditivos": novos,
        "classes_para_ingredientes_ja_cadastrados": anexos,
    }
    os.makedirs(os.path.dirname(ARQ_SAIDA), exist_ok=True)
    with open(ARQ_SAIDA, "w", encoding="utf-8") as f:
        json.dump(saida, f, ensure_ascii=False, indent=2)
    print(f"{len(novos)} aditivos novos (ADI-xxx) e {len(anexos)} anexados a ingredientes já "
          f"cadastrados -> {ARQ_SAIDA}")


if __name__ == "__main__":
    main()
