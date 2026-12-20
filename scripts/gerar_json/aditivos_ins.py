"""
BioDessert DataHub | Frente B - Aditivos pelo número INS (IN Anvisa nº 211/2023)

Lê data/ingredientes/aditivos_ins.csv (separado por ;) e gera data/processed/aditivos_ins.json.

Cada linha é um aditivo com número INS e o que a IN Anvisa nº 211/2023 (Anexo III) diz sobre
ele na categoria 19.2 "Outras sobremesas (com ou sem gelatina, com ou sem amidos, com ou sem
gelificantes)", onde se enquadram as sobremesas lácteas:
  - situacao_19_2: autorizado | não autorizado | não consta na IN 211/2023;
  - funcoes_19_2: funções tecnológicas autorizadas nessa categoria;
  - condicoes_19_2: limites máximos e notas, como estão na norma;
  - edulcorante_categorias: categorias 15.x em que o aditivo é autorizado como edulcorante
    (alimentos para controle de peso, para dietas com ingestão controlada ou restrição de
    açúcares e com alegação de substituição de açúcares).

O número INS é o do Sistema Internacional de Numeração do Codex Alimentarius, que a própria
Anvisa usa para identificar aditivos (RDC 727/2022, art. 12, II, e IN 211/2023).

Duas situações para cada linha:
  - ingrediente_cadastro vazio: o aditivo vira um ingrediente novo do cadastro, com código
    ADI-<INS> (ex.: ADI-202, sorbato de potássio). O código não muda quando a lista muda.
  - ingrediente_cadastro preenchido (código FUN-xxx ou nome de ingrediente do FDC): o aditivo
    já está no cadastro; as funções da IN 211 são anexadas a esse ingrediente.

Função autorizada é o uso permitido no Brasil, não o uso num produto específico.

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

CATEGORIA = "19.2 Outras sobremesas (com ou sem gelatina, com ou sem amidos, com ou sem gelificantes)"
FONTE_IN211 = {
    "id_fonte": "IN-ANVISA-211-2023",
    "referencia": "BRASIL. Anvisa. Instrução Normativa - IN nº 211, de 1º de março de 2023. "
                  "Estabelece as funções tecnológicas, os limites máximos e as condições de uso "
                  "para os aditivos alimentares e os coadjuvantes de tecnologia autorizados para "
                  "uso em alimentos. Texto compilado (AnvisaLegis), com alterações até a IN nº "
                  "481, de 16/12/2026. Anexo III.",
    "link": "https://anvisalegis.datalegis.net/action/UrlPublicasAction.php?acao=abrirAtoPublico"
            "&num_ato=00000211&sgl_tipo=INM&sgl_orgao=DC%2FANVISA%2FMS&vlr_ano=2023&seq_ato=000"
            "&cod_modulo=134&cod_menu=1696",
    "data_consulta": "2026-12-20",
    "licenca": "Ato normativo oficial, sem proteção de direito autoral (Lei 9.610/1998, art. 8º, IV)",
}
SITUACAO = ("lido no texto compilado da IN 211/2023 (categorias 19.2 e 15.4 a 15.7) em "
            "20/12/2026; conferir no PDF antes de usar em relatório: no texto compilado, o "
            "trecho riscado das alterações não aparece separado do texto em vigor")
VALIDAS = {"autorizado", "não autorizado", "não consta na IN 211/2023"}


def lista(texto):
    return [t.strip() for t in (texto or "").split("|") if t.strip()]


def main():
    with open(ARQ_CSV, encoding="utf-8-sig", newline="") as f:
        linhas = list(csv.DictReader(f, delimiter=";"))
    novos, anexos = [], []
    for l in linhas:
        ins = l["ins"].strip()
        situacao = l["situacao_19_2"].strip()
        if situacao not in VALIDAS:
            raise SystemExit(f"INS {ins}: situacao_19_2 '{situacao}' não é {sorted(VALIDAS)}")
        base = {
            "ins": ins,
            "nome_in211": l["nome_in211"].strip(),
            "situacao_19_2": situacao,
            "funcoes_19_2": lista(l["funcoes_19_2"]),
            "condicoes_19_2": l["condicoes_19_2"].strip() or None,
            "edulcorante_categorias": lista(l.get("edulcorante_categorias")),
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
            "fontes": [dict(FONTE_IN211, local=f"Anexo III, categoria {CATEGORIA}")],
            "curadoria": {"situacao_conferencia": SITUACAO},
        })
    saida = {
        "descricao": "Aditivos identificados pelo número INS, com as funções, limites e notas "
                     "da IN Anvisa nº 211/2023 para a categoria 19.2 (outras sobremesas, onde "
                     "entram as sobremesas lácteas).",
        "observacao": "Função autorizada é o uso permitido no Brasil nessa categoria, não o uso "
                      "num produto específico. Edulcorantes (acessulfame, aspartame, sucralose, "
                      "esteviol) não são autorizados na 19.2: só em alimentos das categorias "
                      "15.4 a 15.7.",
        "categoria": CATEGORIA,
        "gerado_em": date.today().isoformat(),
        "fonte": FONTE_IN211,
        "total": len(novos),
        "aditivos": novos,
        "funcoes_para_ingredientes_ja_cadastrados": anexos,
    }
    os.makedirs(os.path.dirname(ARQ_SAIDA), exist_ok=True)
    with open(ARQ_SAIDA, "w", encoding="utf-8") as f:
        json.dump(saida, f, ensure_ascii=False, indent=2)
    print(f"{len(novos)} aditivos novos (ADI-xxx) e {len(anexos)} anexados a ingredientes já "
          f"cadastrados -> {ARQ_SAIDA}")


if __name__ == "__main__":
    main()
