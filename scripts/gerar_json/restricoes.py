"""
BioDessert DataHub | Frente B - Restrições alimentares dos ingredientes

Gera data/processed/restricoes.json com, para cada ingrediente do cadastro (FDC, fichas FUN-xxx
e aditivos ADI-xxx):

  origem_animal        não | leite | ovo | mel | carne | peixe | crustáceo | inseto | a pesquisar
  alergenicos          alimentos do Anexo III da RDC Anvisa nº 727/2022 de que o ingrediente é
                       feito ou derivado (lista vazia = nenhum identificado)
  contem_gluten        sim | não | a pesquisar (trigo, centeio, cevada e aveia; Lei nº 10.674/2003
                       e item 1 do Anexo III da RDC 727/2022)
  lactose              teor medido no FoodData Central (mg/100 g) e se passa de 100 mg/100 g,
                       limite do art. 18 da RDC 727/2022 para a advertência "CONTÉM LACTOSE"
  advertencias         "Contém fenilalanina" (aspartame, art. 26) e efeito laxativo (polióis,
                       art. 25), quando se aplicam
  vegano               sim se origem_animal = não; não se tiver origem animal
  ovolactovegetariano  aceita leite, ovo e mel; não aceita carne, peixe, crustáceo e inseto
  transgenico          sempre "não informado" no ingrediente: só o rótulo do produto informa
                       (Decreto nº 4.680/2003)

De onde vem cada valor, em ordem de prioridade:
  1. fichas funcionais (FUN-xxx): colunas U a Z da aba fichas da planilha
     data/funcionais/fichas_ingredientes_funcionais.xlsx (origem_animal, alergenicos_rdc727,
     contem_gluten, advertencias_rdc727, situacao_restricoes, observacao_restricoes);
  2. demais ingredientes (FDC, pelo nome, e aditivos, pelo código ADI-xxx): lista revisada
     data/ingredientes/restricoes_revisadas.csv, mantida no repositório (não na planilha);
  3. regras automáticas por palavra (data/ingredientes/regras_restricoes.csv), aplicadas ao nome e à
     descrição original do ingrediente. Valores automáticos ficam com situação
     "automático – conferir" e vão para data/ingredientes/restricoes_para_conferir.csv; depois de
     conferir, copie a linha para restricoes_revisadas.csv.
Vegano e ovolactovegetariano não têm norma no Brasil: o critério acima é o do projeto.

Como usar (a partir da raiz do repositório):  python scripts/gerar_json/restricoes.py
Rode depois de ingredientes_fdc.py, ingredientes_funcionais.py e aditivos_ins.py.
"""

import csv
import json
import os
import re
import unicodedata
from datetime import date

import pandas as pd

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PROC = os.path.join(RAIZ, "data", "processed")
LISTAS = os.path.join(RAIZ, "data", "ingredientes")
PLANILHA_FICHAS = (os.environ.get("BIODESSERT_B_PLANILHA_FICHAS")
                   or os.path.join(RAIZ, "data", "funcionais", "fichas_ingredientes_funcionais.xlsx"))
ARQ_REGRAS = os.path.join(LISTAS, "regras_restricoes.csv")
ARQ_REVISADAS = os.path.join(LISTAS, "restricoes_revisadas.csv")
ARQ_SAIDA = os.path.join(PROC, "restricoes.json")
ARQ_CONFERIR = os.path.join(LISTAS, "restricoes_para_conferir.csv")

AUTOMATICO = "automático – conferir"
A_PESQUISAR = "a pesquisar"
NAO_ANIMAL = "não"
ORIGENS = {NAO_ANIMAL, "leite", "ovo", "mel", "carne", "peixe", "crustáceo", "inseto", A_PESQUISAR}
VEGETARIANO_ACEITA = {NAO_ANIMAL, "leite", "ovo", "mel"}

# Anexo III da RDC 727/2022: nome curto usado no DataHub -> item do anexo
ANEXO_III = {
    "trigo/centeio/cevada/aveia": 1, "crustáceos": 2, "ovos": 3, "peixes": 4, "amendoim": 5,
    "soja": 6, "leite": 7, "amêndoa": 8, "avelã": 9, "castanha-de-caju": 10,
    "castanha-do-pará": 11, "macadâmia": 12, "nozes": 13, "pecã": 14, "pistache": 15,
    "pinoli": 16, "castanhas (Castanea)": 17, "látex natural": 18,
}
GLUTEN = "trigo/centeio/cevada/aveia"
LIMITE_LACTOSE_MG = 100  # art. 18 da RDC 727/2022, por 100 g ou mL

# advertências por código do cadastro (arts. 25 e 26 da RDC 727/2022)
POLIOIS = {"FUN-001", "FUN-002", "FUN-003", "FUN-004", "FUN-005"}
ADVERTENCIAS_FIXAS = {
    "ADI-951": ["Contém fenilalanina (RDC 727/2022, art. 26)"],
}
for _c in POLIOIS:
    ADVERTENCIAS_FIXAS[_c] = ["Pode ter efeito laxativo acima do consumo diário previsto no "
                              "art. 25 da RDC 727/2022 (sorbitol 50 g, manitol 20 g, outros "
                              "polióis 90 g)"]

FONTES = [
    {"id_fonte": "RDC727", "referencia": "Anvisa. RDC nº 727, de 1º de julho de 2022 (rotulagem "
     "dos alimentos embalados): Anexo III (alergênicos), art. 18 (lactose), arts. 25 e 26 "
     "(polióis e aspartame). Republicada no DOU de 19/10/2022.",
     "link": "https://antigo.anvisa.gov.br/documents/10181/6503668/%281%29RDC_727_2022_COMP.pdf/"
             "8167fbac-395a-4189-ab43-024e4d3aa667"},
    {"id_fonte": "LEI10674", "referencia": "Lei nº 10.674, de 16 de maio de 2003 (declaração de "
     "glúten).",
     "link": "https://www2.camara.leg.br/legin/fed/lei/2003/lei-10674-16-maio-2003-496699-"
             "normaatualizada-pl.html"},
    {"id_fonte": "DEC4680", "referencia": "Decreto nº 4.680, de 24 de abril de 2003 (rotulagem de "
     "alimentos com transgênicos acima de 1%).",
     "link": "https://planalto.gov.br/ccivil_03/decreto/2003/D4680.htm"},
]


def simplificar(t):
    t = unicodedata.normalize("NFKD", str(t or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def celula(v):
    if v is None or (not isinstance(v, str) and pd.isna(v)):
        return None
    v = str(v).strip()
    return v or None


def lista(texto):
    return [t.strip() for t in re.split(r"[;|]", texto or "") if t.strip()]


# ---------------------------------------------------------------- cadastro
def carregar_cadastro():
    itens = []

    def ler(nome, chave):
        caminho = os.path.join(PROC, nome)
        if not os.path.exists(caminho):
            print(f"Aviso: {nome} não encontrado.")
            return []
        with open(caminho, encoding="utf-8") as f:
            return json.load(f).get(chave, [])

    for i in ler("ingredientes_fdc.json", "ingredientes"):
        itens.append({"id": i["id"], "nome": i["nome"], "origem": "FDC",
                      "texto_regras": f"{i['nome']} {i.get('descricao_original') or ''}",
                      "categoria": i.get("categoria"),
                      "lactose_g": next((c.get("valor") for c in i.get("composicao", [])
                                         if c.get("componente") == "Lactose"), None),
                      "lactose_fonte": next((c.get("fonte_fdc_id") for c in i.get("composicao", [])
                                             if c.get("componente") == "Lactose"), None)})
    for i in ler("ingredientes_funcionais.json", "ingredientes_funcionais"):
        itens.append({"id": i["id"], "nome": i["nome"], "origem": "ficha",
                      "texto_regras": " ".join([i["nome"]] + (i.get("sinonimos") or []))})
    for i in ler("aditivos_ins.json", "aditivos"):
        itens.append({"id": i["id"], "nome": i["nome"], "origem": "aditivo",
                      "texto_regras": " ".join([i["nome"]] + (i.get("sinonimos") or []))})
    return itens


# ---------------------------------------------------------------- regras automáticas
def carregar_regras():
    with open(ARQ_REGRAS, encoding="utf-8-sig", newline="") as f:
        regras = [(simplificar(r["termo"]), r["origem_animal"].strip(), (r.get("alergenico") or "").strip())
                  for r in csv.DictReader(f, delimiter=";") if r.get("termo")]
    return sorted(regras, key=lambda r: -len(r[0]))


def aplicar_regras(texto, regras):
    """Palavras inteiras; o termo mais longo vence quando dois se sobrepõem
    ("peanut butter" fica com amendoim, não com leite)."""
    t = f" {simplificar(texto)} "
    ocupado = [False] * len(t)
    origens, alergenicos, termos = set(), [], []
    for termo, origem, alerg in regras:
        for m in re.finditer(rf"(?<= ){re.escape(termo)}(?= )", t):
            if any(ocupado[m.start():m.end()]):
                continue
            for k in range(m.start(), m.end()):
                ocupado[k] = True
            termos.append(termo)
            if origem and origem != NAO_ANIMAL:
                origens.add(origem)
            if alerg and alerg != "-" and alerg not in alergenicos:
                alergenicos.append(alerg)
    return origens, alergenicos, termos


# categorias do FDC que são alimentos vegetais simples: sem palavra de origem animal, ficam "não"
CATEGORIAS_VEGETAIS = {"fruta", "fibra", "castanha/semente", "aroma/especiaria", "amido/cereal"}


def automatico(item, regras):
    origens, alergenicos, termos = aplicar_regras(item["texto_regras"], regras)
    if len(origens) > 1:
        origem = A_PESQUISAR
    elif origens:
        origem = origens.pop()
    elif item.get("categoria") in CATEGORIAS_VEGETAIS:
        origem = NAO_ANIMAL
    else:
        # produto processado, aditivo ou ficha sem palavra de origem animal: não dá para afirmar
        origem = A_PESQUISAR
    return {
        "origem_animal": origem,
        # sem palavra encontrada e origem desconhecida: não dá para dizer "nenhum"
        "alergenicos": alergenicos if (alergenicos or origem != A_PESQUISAR) else None,
        "contem_gluten": ("sim" if GLUTEN in alergenicos
                          else "não" if origem != A_PESQUISAR else A_PESQUISAR),
        "advertencias": list(ADVERTENCIAS_FIXAS.get(item["id"], [])),
        "situacao": AUTOMATICO,
        "observacao": ("palavras encontradas: " + ", ".join(dict.fromkeys(termos))) if termos
                      else ("alimento vegetal pela categoria do FDC" if origem == NAO_ANIMAL
                            else "nenhuma palavra das regras encontrada; conferir a composição"),
    }


# ---------------------------------------------------------------- planilha
def carregar_planilha():
    """Valores revisados: {chave: {...}}; chave = código (FUN/ADI) ou nome do FDC."""
    curados = {}

    def guardar(chave, linha, avisos_contexto):
        origem = celula(linha.get("origem_animal"))
        if not origem:
            return
        if origem not in ORIGENS:
            print(f"Aviso: origem_animal '{origem}' inválida em {avisos_contexto}; ignorada.")
            return
        alerg_txt = celula(linha.get("alergenicos_rdc727")) or ""
        if simplificar(alerg_txt) in ("", A_PESQUISAR):
            alergenicos = None          # ainda não pesquisado
        elif simplificar(alerg_txt) == "nenhum":
            alergenicos = []
        else:
            alergenicos = lista(alerg_txt)
        desconhecidos = [a for a in alergenicos or [] if a not in ANEXO_III]
        if desconhecidos:
            print(f"Aviso: alergênico fora do Anexo III em {avisos_contexto}: {desconhecidos}")
        curados[simplificar(chave)] = {
            "origem_animal": origem,
            "alergenicos": alergenicos,
            "contem_gluten": celula(linha.get("contem_gluten")) or A_PESQUISAR,
            "advertencias": lista(celula(linha.get("advertencias_rdc727")) or ""),
            "situacao": celula(linha.get("situacao_restricoes")) or "preenchido na planilha",
            "observacao": celula(linha.get("observacao_restricoes")),
        }

    # 2. lista revisada do repositório (FDC e aditivos)
    if os.path.exists(ARQ_REVISADAS):
        with open(ARQ_REVISADAS, encoding="utf-8-sig", newline="") as f:
            for linha in csv.DictReader(f, delimiter=";"):
                chave = celula(linha.get("ingrediente"))
                if chave:
                    guardar(chave, linha, f"restricoes_revisadas.csv/{chave}")
    # 1. fichas funcionais (a planilha vale mais que a lista)
    if os.path.exists(PLANILHA_FICHAS):
        fichas = pd.read_excel(PLANILHA_FICHAS, sheet_name="fichas", dtype=str, skiprows=[1])
        for linha in fichas.to_dict("records"):
            if celula(linha.get("id_ficha")):
                guardar(linha["id_ficha"], linha, f"fichas/{linha['id_ficha']}")
    else:
        print("Aviso: planilha de fichas não encontrada; fichas ficam com regras automáticas.")
    return curados


# ---------------------------------------------------------------- derivações
def lactose(item, origem):
    g = item.get("lactose_g")
    if g is None:
        if origem not in ("leite", A_PESQUISAR):
            return {"mg_100g": None, "contem_lactose": False,
                    "observacao": "ingrediente sem leite (pela origem_animal)"}
        return {"mg_100g": None, "contem_lactose": None,
                "observacao": "teor de lactose não medido no FoodData Central"}
    mg = round(float(g) * 1000)
    return {"mg_100g": mg, "contem_lactose": mg > LIMITE_LACTOSE_MG,
            "limite_mg_100g": LIMITE_LACTOSE_MG, "fonte_fdc_id": item.get("lactose_fonte"),
            "observacao": "teor do FoodData Central; limite do art. 18 da RDC 727/2022"}


def dieta(origem, aceita):
    if origem == A_PESQUISAR:
        return A_PESQUISAR
    return "sim" if origem in aceita else "não"


def montar(item, valores):
    return {
        "id": item["id"], "nome": item["nome"],
        "origem_animal": valores["origem_animal"],
        # None = ainda não pesquisado; [] = nenhum alergênico do Anexo III identificado
        "alergenicos": (None if valores["alergenicos"] is None else
                        [{"nome": a, "item_anexo_iii": ANEXO_III.get(a)}
                         for a in valores["alergenicos"]]),
        "alergenicos_situacao": ("a pesquisar" if valores["alergenicos"] is None
                                 else "identificados" if valores["alergenicos"] else "nenhum"),
        "contem_gluten": valores["contem_gluten"],
        "lactose": lactose(item, valores["origem_animal"]),
        "advertencias": valores["advertencias"],
        "vegano": dieta(valores["origem_animal"], {NAO_ANIMAL}),
        "ovolactovegetariano": dieta(valores["origem_animal"], VEGETARIANO_ACEITA),
        "transgenico": "não informado (só o rótulo do produto informa)",
        "situacao": valores["situacao"],
        "observacao": valores.get("observacao"),
    }


def main():
    itens = carregar_cadastro()
    regras = carregar_regras()
    curados = carregar_planilha()
    saida, para_conferir = {}, []
    for item in itens:
        valores = curados.get(simplificar(item["id"])) or curados.get(simplificar(item["nome"]))
        if valores is None:
            valores = automatico(item, regras)
            para_conferir.append(item | {"valores": valores})
        elif not valores["advertencias"]:
            valores["advertencias"] = list(ADVERTENCIAS_FIXAS.get(item["id"], []))
        saida[item["id"]] = montar(item, valores)

    with open(ARQ_SAIDA, "w", encoding="utf-8") as f:
        json.dump({
            "descricao": "Restrições alimentares de cada ingrediente do cadastro.",
            "criterios": {
                "alergenicos": "Anexo III da RDC Anvisa nº 727/2022",
                "gluten": "Lei nº 10.674/2003; trigo, centeio, cevada e aveia (item 1 do Anexo III)",
                "lactose": f"acima de {LIMITE_LACTOSE_MG} mg/100 g (art. 18 da RDC 727/2022), "
                           "pelo teor medido no FoodData Central",
                "vegano": "sem ingrediente de origem animal (critério do projeto; não há norma "
                          "brasileira)",
                "ovolactovegetariano": "aceita leite, ovo e mel (critério do projeto)",
                "transgenico": "só a declaração do rótulo do produto (Decreto nº 4.680/2003)",
                "observacao": "Ingrediente sem alergênico listado não quer dizer livre de "
                              "contaminação cruzada, que depende da fábrica (art. 14).",
            },
            "fontes": FONTES,
            "gerado_em": date.today().isoformat(),
            "total": len(saida),
            "automaticos_a_conferir": len(para_conferir),
            "ingredientes": saida,
        }, f, ensure_ascii=False, indent=2)

    with open(ARQ_CONFERIR, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["ingrediente", "id_atual", "origem_animal", "alergenicos_rdc727",
                    "contem_gluten", "advertencias_rdc727", "situacao_restricoes",
                    "observacao_restricoes"])
        for p in para_conferir:
            v = p["valores"]
            chave = p["id"] if p["origem"] != "FDC" else p["nome"]
            alerg = (A_PESQUISAR if v["alergenicos"] is None
                     else "; ".join(v["alergenicos"]) or "nenhum")
            w.writerow([chave, p["id"], v["origem_animal"], alerg,
                        v["contem_gluten"], "; ".join(v["advertencias"]), v["situacao"],
                        v["observacao"]])

    print(f"{len(saida)} ingredientes com restrições -> {ARQ_SAIDA}")
    print(f"{len(para_conferir)} preenchidos automaticamente, a conferir -> {ARQ_CONFERIR}")


if __name__ == "__main__":
    main()
