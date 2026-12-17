"""Restrições alimentares: dos ingredientes (restricoes.json) e calculadas para as formulações.

Ingrediente: vem pronto de data/processed/restricoes.json (scripts/gerar_json/restricoes.py),
que junta as fichas da planilha, a lista restricoes_revisadas.csv e regras automáticas.

Formulação: calculada aqui, ao carregar a API, a partir de duas coisas, nesta ordem:
  1. declarações do rótulo (selos do Open Food Facts, ex.: en:no-gluten, en:vegan,
     en:contains-gmos). Transgênico só vem daqui (Decreto nº 4.680/2003);
  2. restrições do ingrediente cadastrado ligado ao texto e, para texto sem ligação, palavras
     de data/ingredientes/regras_restricoes.csv (só para achar o que o texto TEM, nunca para
     concluir que algo falta).
Linhas com quantidade 0 (ingrediente não usado naquela formulação) são ignoradas.
Uma formulação só é "vegana" ou "sem glúten" pelos ingredientes se TODAS as linhas tiverem
restrição conhecida; senão o valor é "não determinado".
"""

import csv
import json
import re
import unicodedata

from app.config import ARQUIVO_RESTRICOES, ARQUIVO_REGRAS_RESTRICOES

A_PESQUISAR = "a pesquisar"
NAO_DETERMINADO = "não determinado"
VEGETARIANO_ACEITA = {"não", "leite", "ovo", "mel"}

# Selos do Open Food Facts que contam como declaração do rótulo. São dados colaborativos:
# o DataHub repete o que foi cadastrado, sem conferir a embalagem.
SELOS = {
    "en:no-gluten": ("gluten", "não"),
    "en:gluten-free": ("gluten", "não"),
    "en:contains-gluten": ("gluten", "sim"),
    "en:no-lactose": ("lactose", "não"),
    "en:lactose-free": ("lactose", "não"),
    "pt:alimentos-para-intolerantes-a-lactose": ("lactose", "não"),
    "en:contains-lactose": ("lactose", "sim"),
    "en:vegan": ("vegano", "sim"),
    "en:non-vegan": ("vegano", "não"),
    "en:vegetarian": ("ovolactovegetariano", "sim"),
    "en:non-vegetarian": ("ovolactovegetariano", "não"),
    "en:contains-gmos": ("transgenico", "sim"),
    "en:no-gmos": ("transgenico", "não"),
    "en:non-gmo-project": ("transgenico", "não"),
}
# en:contains-milk, en:contains-soy... -> alergênico declarado no rótulo
SELO_CONTEM = {"milk": "leite", "soy": "soja", "soybeans": "soja", "eggs": "ovos",
               "peanuts": "amendoim", "nuts": "castanhas", "gluten": "trigo/centeio/cevada/aveia",
               "fish": "peixes", "crustaceans": "crustáceos"}


FENILALANINA = "Contém fenilalanina (RDC 727/2022, art. 26)"
LAXATIVO = ("Pode ter efeito laxativo acima do consumo diário previsto no art. 25 da RDC 727/2022 "
            "(sorbitol 50 g, manitol 20 g, outros polióis 90 g)")
# número INS -> advertência (aspartame e polióis)
ADVERTENCIA_ADITIVO = {"951": FENILALANINA, "420": LAXATIVO, "421": LAXATIVO, "953": LAXATIVO,
                       "965": LAXATIVO, "966": LAXATIVO, "967": LAXATIVO, "968": LAXATIVO}


# ligações em que o ingrediente cadastrado é só uma parte do texto (ingrediente composto)
LIGACAO_PARCIAL = {"citado dentro de ingrediente composto", "vários termos no texto"}


def _carregar_json():
    if not ARQUIVO_RESTRICOES.exists():
        print("Aviso: restricoes.json não encontrado; rode scripts/gerar_json/restricoes.py.")
        return {}
    with open(ARQUIVO_RESTRICOES, encoding="utf-8") as f:
        return json.load(f)


DADOS_RESTRICOES = _carregar_json()
POR_INGREDIENTE = DADOS_RESTRICOES.get("ingredientes", {})


def simplificar(t):
    t = unicodedata.normalize("NFKD", str(t or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def _carregar_regras():
    if not ARQUIVO_REGRAS_RESTRICOES.exists():
        return []
    with open(ARQUIVO_REGRAS_RESTRICOES, encoding="utf-8-sig", newline="") as f:
        regras = [(simplificar(r["termo"]), r["origem_animal"].strip(),
                   (r.get("alergenico") or "").strip())
                  for r in csv.DictReader(f, delimiter=";") if r.get("termo")]
    return sorted(regras, key=lambda r: -len(r[0]))


REGRAS = _carregar_regras()


def palavras_no_texto(texto):
    """Origens animais e alergênicos que aparecem no texto (palavras inteiras; o termo mais
    longo vence, então "leite de coco" não conta como leite)."""
    t = f" {simplificar(texto)} "
    ocupado = [False] * len(t)
    origens, alergenicos = set(), set()
    for termo, origem, alerg in REGRAS:
        for m in re.finditer(rf"(?<= ){re.escape(termo)}(?= )", t):
            if any(ocupado[m.start():m.end()]):
                continue
            for k in range(m.start(), m.end()):
                ocupado[k] = True
            if origem and origem != "não":
                origens.add(origem)
            if alerg and alerg != "-":
                alergenicos.add(alerg)
    return origens, alergenicos


def do_ingrediente(id_ingrediente):
    return POR_INGREDIENTE.get(id_ingrediente)


# ---------------------------------------------------------------- formulações
def _linha(item):
    """Restrição de uma linha de ingrediente: (origem, alergenicos|None, gluten, lactose,
    advertencias, de_onde). origem/gluten podem ser 'a pesquisar'."""
    ligados = [do_ingrediente(l["id"]) for l in (item.get("ligacao") or {}).get("ingredientes", [])]
    ligados = [r for r in ligados if r]
    metodo = (item.get("ligacao") or {}).get("metodo")
    if ligados and metodo in LIGACAO_PARCIAL:
        # ingrediente composto: o cadastro cobre só parte do texto. Junta o que se sabe dos
        # ligados com as palavras do texto, mas sem concluir que falta algo.
        o_txt, a_txt = palavras_no_texto(item.get("texto"))
        animais = ({r["origem_animal"] for r in ligados} | o_txt) - {"não", A_PESQUISAR}
        alerg = {a["nome"] for r in ligados for a in r["alergenicos"] or []} | a_txt
        return (";".join(sorted(animais)) if animais else A_PESQUISAR, {"parcial": sorted(alerg)},
                "sim" if any(r["contem_gluten"] == "sim" for r in ligados)
                or "trigo/centeio/cevada/aveia" in alerg else A_PESQUISAR,
                True if any(r["lactose"]["contem_lactose"] for r in ligados) or "leite" in animais
                else None,
                [a for r in ligados for a in r.get("advertencias", [])], "ingrediente composto")
    if ligados:
        origens = {r["origem_animal"] for r in ligados}
        animais = origens - {"não", A_PESQUISAR}
        origem = (A_PESQUISAR if A_PESQUISAR in origens and not animais
                  else ";".join(sorted(animais)) if animais else "não")
        alerg = (None if any(r["alergenicos"] is None for r in ligados)
                 else sorted({a["nome"] for r in ligados for a in r["alergenicos"]}))
        glutens = {r["contem_gluten"] for r in ligados}
        gluten = "sim" if "sim" in glutens else A_PESQUISAR if A_PESQUISAR in glutens else "não"
        lact = [r["lactose"]["contem_lactose"] for r in ligados]
        lactose = True if True in lact else None if None in lact else False
        adv = [a for r in ligados for a in r.get("advertencias", [])]
        return origem, alerg, gluten, lactose, adv, "ingrediente ligado"
    origens, alerg = palavras_no_texto(item.get("texto"))
    if origens or alerg:
        # o texto mostra que TEM algo; não prova que não tem mais nada
        # alergênicos como {"parcial": [...]}: achados, mas a lista pode estar incompleta
        return (";".join(sorted(origens)) if origens else A_PESQUISAR,
                {"parcial": sorted(alerg)},
                "sim" if "trigo/centeio/cevada/aveia" in alerg else A_PESQUISAR,
                True if "leite" in origens else None, [], "palavras no texto")
    return A_PESQUISAR, None, A_PESQUISAR, None, [], "sem informação"


def _dieta(origens_linhas, aceita):
    """sim se todas as linhas têm origem conhecida e aceita; não se alguma não é aceita."""
    todas = [o for linha in origens_linhas for o in linha.split(";")]
    if any(o not in aceita and o != A_PESQUISAR for o in todas):
        return "não"
    if any(o == A_PESQUISAR for o in todas):
        return NAO_DETERMINADO
    return "sim"


def da_formulacao(formulacao):
    """Restrições calculadas de uma formulação (ver docstring do módulo)."""
    selos = [s.strip().lower() for s in formulacao.get("selos_rotulo") or []]
    rotulo = {}
    alerg_rotulo = set()
    for s in selos:
        if s in SELOS:
            campo, v = SELOS[s]
            rotulo[campo] = v
        elif s.startswith("en:contains-") and s[12:] in SELO_CONTEM:
            alerg_rotulo.add(SELO_CONTEM[s[12:]])

    linhas = [i for i in formulacao.get("ingredientes", []) if i.get("quantidade") != 0]
    info = [(_linha(i), i.get("texto")) for i in linhas]

    origens = [r[0] for r, _ in info]
    alerg, alerg_completo = set(alerg_rotulo), True
    for r, _ in info:
        a = r[1]
        if a is None:
            alerg_completo = False
        elif isinstance(a, dict):
            alerg.update(a["parcial"])
            alerg_completo = False
        else:
            alerg.update(a)
    glutens = [r[2] for r, _ in info]
    lactoses = [r[3] for r, _ in info]
    advertencias = {a for r, _ in info for a in r[4]}
    for a in formulacao.get("aditivos", []):  # aditivos do rótulo pelo número INS/E
        n = re.sub(r"[^0-9]", "", str(a.get("codigo") or ""))
        if n in ADVERTENCIA_ADITIVO:
            advertencias.add(ADVERTENCIA_ADITIVO[n])
    advertencias = sorted(advertencias)
    sem_info = [t for r, t in info if r[5] == "sem informação"]

    def pelos_ingredientes(valores, sim, nao):
        if not linhas:
            return NAO_DETERMINADO
        if sim in valores:
            return "sim"
        if all(v == nao for v in valores):
            return "não"
        return NAO_DETERMINADO

    def campo(nome, calculado):
        if nome in rotulo:
            return {"valor": rotulo[nome], "base": "rótulo (selo do Open Food Facts)",
                    "pelos_ingredientes": calculado}
        return {"valor": calculado, "base": "ingredientes" if linhas else "sem ingredientes"}

    gluten_ing = ("sim" if "trigo/centeio/cevada/aveia" in alerg
                  else pelos_ingredientes(glutens, "sim", "não"))
    lactose_ing = ("sim" if True in lactoses
                   else pelos_ingredientes(lactoses, True, False) if lactoses else NAO_DETERMINADO)
    return {
        "vegano": campo("vegano", _dieta(origens, {"não"}) if linhas else NAO_DETERMINADO),
        "ovolactovegetariano": campo("ovolactovegetariano",
                                     _dieta(origens, VEGETARIANO_ACEITA) if linhas
                                     else NAO_DETERMINADO),
        "alergenicos": {
            "identificados": sorted(alerg),
            "lista_completa": bool(linhas) and alerg_completo,
            "declarados_no_rotulo": sorted(alerg_rotulo),
        },
        "contem_gluten": campo("gluten", gluten_ing),
        "contem_lactose": campo("lactose", lactose_ing),
        "transgenico": ({"valor": rotulo["transgenico"], "base": "rótulo (selo do Open Food Facts)"}
                        if "transgenico" in rotulo else
                        {"valor": "não informado", "base": "só o rótulo informa "
                                                           "(Decreto nº 4.680/2003)"}),
        "advertencias": advertencias,
        "selos_considerados": [s for s in selos if s in SELOS or s.startswith("en:contains-")],
        "cobertura": {"linhas": len(linhas), "sem_informacao": len(sem_info),
                      "textos_sem_informacao": sem_info},
    }


def valor(r, campo):
    """Valor de um campo de restrição da formulação ('sim', 'não', 'não determinado'...)."""
    v = r.get(campo)
    return v.get("valor") if isinstance(v, dict) else v


# ---------------------------------------------------------------- filtros usados nas rotas
def _alergenico(nome):
    """Aceita 'leite', 'ovo', 'gluten'... e devolve o nome do Anexo III usado no DataHub."""
    n = simplificar(nome)
    if n in ("gluten", "trigo", "centeio", "cevada", "aveia"):
        return "trigo/centeio/cevada/aveia"
    if n in ("ovo",):
        return "ovos"
    return nome.strip().lower()


def filtrar_ingredientes(itens, vegano=None, ovolactovegetariano=None, sem_alergenico=None,
                         contem_gluten=None, contem_lactose=None):
    def r(i):
        return i.get("restricoes") or {}
    if vegano:
        itens = [i for i in itens if simplificar(r(i).get("vegano")) == simplificar(vegano)]
    if ovolactovegetariano:
        itens = [i for i in itens
                 if simplificar(r(i).get("ovolactovegetariano")) == simplificar(ovolactovegetariano)]
    if sem_alergenico:
        alvo = simplificar(_alergenico(sem_alergenico))
        # só entra quem tem a lista de alergênicos conhecida e sem esse alergênico
        itens = [i for i in itens if r(i).get("alergenicos") is not None
                 and all(simplificar(a["nome"]) != alvo for a in r(i)["alergenicos"])]
    if contem_gluten:
        itens = [i for i in itens if simplificar(r(i).get("contem_gluten")) == simplificar(contem_gluten)]
    if contem_lactose:
        quer = {"sim": True, "nao": False}.get(simplificar(contem_lactose), "?")
        itens = [i for i in itens if (r(i).get("lactose") or {}).get("contem_lactose") is quer]
    return itens


def filtrar_formulacoes(itens, vegano=None, ovolactovegetariano=None, sem_alergenico=None,
                        contem_gluten=None, contem_lactose=None, transgenico=None):
    def v(f, campo):
        return simplificar(valor(f["restricoes"], campo))
    if vegano:
        itens = [f for f in itens if v(f, "vegano") == simplificar(vegano)]
    if ovolactovegetariano:
        itens = [f for f in itens if v(f, "ovolactovegetariano") == simplificar(ovolactovegetariano)]
    if sem_alergenico:
        alvo = simplificar(_alergenico(sem_alergenico))
        itens = [f for f in itens if f["restricoes"]["alergenicos"]["lista_completa"]
                 and all(simplificar(a) != alvo
                         for a in f["restricoes"]["alergenicos"]["identificados"])]
    if contem_gluten:
        itens = [f for f in itens if v(f, "contem_gluten") == simplificar(contem_gluten)]
    if contem_lactose:
        itens = [f for f in itens if v(f, "contem_lactose") == simplificar(contem_lactose)]
    if transgenico:
        itens = [f for f in itens if v(f, "transgenico") == simplificar(transgenico)]
    return itens
