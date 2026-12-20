"""Funções dos ingredientes (espessante, adoçante, prebiótico...), reunidas de três fontes.

1. Fichas de ingredientes funcionais: coluna funcao_tecnologica (planilha das colegas).
2. IN Anvisa nº 211/2023: funções autorizadas para o aditivo (pelo número INS) na categoria
   19.2 "Outras sobremesas", onde entram as sobremesas lácteas, e a função edulcorante nas
   categorias 15.4 a 15.7, vindas de data/ingredientes/aditivos_ins.csv. Para os aditivos
   ADI-xxx e para as fichas ou ingredientes do FDC indicados na coluna ingrediente_cadastro.
3. Artigos científicos: coluna funcao_no_produto da aba ingredientes, como os autores
   descreveram, ligada ao ingrediente cadastrado pela ligação de ingredientes. Linhas com
   quantidade 0 (ingrediente não usado naquela formulação) não contam.

Cada fonte escreve a função de um jeito ("dulçor", "edulcorante", "espessantes"). A lista
data/ingredientes/funcoes.csv traduz cada termo para uma função padrão; termos que não estão
na lista aparecem em /qualidade, para serem acrescentados. O texto original é sempre mantido.

Uma função listada diz para que o ingrediente É ou PODE SER usado segundo a fonte. Não
comprova efeito no produto (ex.: "prebiótico" é como a fonte descreve).
"""

import csv
import re
from collections import defaultdict

from app.config import ARQUIVO_VOCABULARIO_FUNCOES
from app.dados import DADOS_ADI, FORMULACOES, FUNCIONAIS, INGREDIENTES, simplificar

ORIGEM_FICHA = "ficha de ingrediente funcional"
ORIGEM_IN211 = "IN Anvisa 211/2023 (função autorizada)"
ORIGEM_ARTIGO = "artigo científico (como os autores descreveram)"

COMO_ARTIGO = "descrita no artigo"
COMO_INGREDIENTE = "função conhecida do ingrediente"
COMO_ADITIVO = "aditivo declarado no rótulo (código INS)"

LIGACAO_COMPOSTO = "citado dentro de ingrediente composto"


def _norm(texto):
    return re.sub(r"\s+", " ", simplificar(texto)).strip(" .")


def carregar_vocabulario(caminho=ARQUIVO_VOCABULARIO_FUNCOES):
    """termo normalizado -> lista de funções padrão; e função -> observação."""
    vocab, notas = {}, {}
    if not caminho.exists():
        print(f"Aviso: {caminho.name} não encontrado; funções ficam sem padronizar.")
        return vocab, notas
    with open(caminho, encoding="utf-8-sig", newline="") as f:
        for linha in csv.DictReader(f, delimiter=";"):
            termo, funcoes = _norm(linha.get("termo")), (linha.get("funcao") or "").strip()
            if not termo or not funcoes:
                continue
            vocab[termo] = [x.strip() for x in funcoes.split("|") if x.strip()]
            obs = (linha.get("observacao") or "").strip()
            for x in vocab[termo]:
                if obs and x != "-" and x not in notas:
                    notas[x] = obs
    return vocab, notas


VOCABULARIO, NOTAS = carregar_vocabulario()
NAO_PADRONIZADOS = defaultdict(set)  # texto -> onde apareceu


def padronizar(texto, onde=None):
    """'fibra/prebiótico; substitui parte do amido' -> ['fibra', 'prebiótico'].

    Primeiro tenta o texto inteiro; senão divide em ; / , e " e ". Pedaços que não estão no
    vocabulário ficam registrados em NAO_PADRONIZADOS."""
    if not texto:
        return []
    inteiro = _norm(texto)
    if inteiro in VOCABULARIO:
        return [f for f in VOCABULARIO[inteiro] if f != "-"]
    achadas = []
    for pedaco in re.split(r"\s*[;/,]\s*|\s+e\s+", str(texto)):
        n = _norm(pedaco)
        if not n:
            continue
        if n in VOCABULARIO:
            achadas += [f for f in VOCABULARIO[n] if f != "-"]
        else:
            NAO_PADRONIZADOS[pedaco.strip()].add(onde or "?")
    return list(dict.fromkeys(achadas))


def _ins(codigo):
    """'E340II' -> '340ii'; '407' -> '407'."""
    return re.sub(r"^e", "", simplificar(codigo or "").replace(" ", ""))


# ---------------------------------------------------------------- funções por ingrediente
POR_ID = {i["id"]: i for i in INGREDIENTES}
_ID_POR_NOME = {}
for _i in INGREDIENTES:
    _ID_POR_NOME.setdefault(_norm(_i["nome"]), _i["id"])

FUNCOES = defaultdict(lambda: defaultdict(list))  # id -> função -> evidências
ID_POR_INS = {}                                    # '407' -> 'FUN-014'


def _evidencia(id_ing, funcao, evid):
    FUNCOES[id_ing][funcao].append(evid)


for ficha in FUNCIONAIS:
    for texto in ficha.get("funcao_tecnologica") or []:
        for funcao in padronizar(texto, f"ficha {ficha['id']}"):
            _evidencia(ficha["id"], funcao, {
                "origem": ORIGEM_FICHA, "texto_original": texto,
                "referencia": f"ficha {ficha['id']}",
                "situacao": (ficha.get("curadoria") or {}).get("situacao_conferencia")})

_in211 = ([(a["id"], a) for a in DADOS_ADI.get("aditivos", [])]
          + [(a["ingrediente_cadastro"], a)
             for a in DADOS_ADI.get("funcoes_para_ingredientes_ja_cadastrados", [])])
for destino, aditivo in _in211:
    id_ing = destino if destino in POR_ID else _ID_POR_NOME.get(_norm(destino))
    if not id_ing:
        NAO_PADRONIZADOS[f"INS {aditivo['ins']}: '{destino}' não está no cadastro"].add(
            "aditivos_ins.csv")
        continue
    ID_POR_INS[_ins(aditivo["ins"])] = id_ing
    for classe in aditivo.get("funcoes_19_2", []):
        for funcao in padronizar(classe, f"INS {aditivo['ins']}"):
            _evidencia(id_ing, funcao, {
                "origem": ORIGEM_IN211, "texto_original": classe,
                "referencia": f"INS {aditivo['ins']} – IN 211/2023, Anexo III, categoria 19.2",
                "condicoes": aditivo.get("condicoes_19_2")})
    if aditivo.get("edulcorante_categorias"):
        cats = ", ".join(aditivo["edulcorante_categorias"])
        for funcao in padronizar("edulcorante", f"INS {aditivo['ins']}"):
            _evidencia(id_ing, funcao, {
                "origem": ORIGEM_IN211, "texto_original": "edulcorante",
                "referencia": f"INS {aditivo['ins']} – IN 211/2023, Anexo III, categorias {cats} "
                              "(não na 19.2)",
                "condicoes": "somente em alimentos das categorias " + cats})


def _usado(linha):
    """Quantidade 0 quer dizer que o ingrediente não entrou naquela formulação."""
    q = linha.get("quantidade")
    try:
        return q is None or float(q) != 0
    except (TypeError, ValueError):
        return True


def _ids_ligados(linha, incluir_composto=False):
    lig = linha.get("ligacao") or {}
    if lig.get("metodo") == LIGACAO_COMPOSTO and not incluir_composto:
        return []
    return [x["id"] for x in lig.get("ingredientes", []) if x["id"] in POR_ID]


_artigos = defaultdict(lambda: defaultdict(lambda: {"textos": set(), "formulacoes": set(),
                                                    "dois": set()}))
for form in FORMULACOES:
    if form.get("tipo_fonte") != "artigo científico":
        continue
    doi = next((f.get("doi") for f in form.get("fontes", []) if f.get("doi")), None)
    for linha in form.get("ingredientes", []):
        texto = linha.get("funcao_no_produto")
        if not texto or not _usado(linha):
            continue
        for id_ing in _ids_ligados(linha):
            for funcao in padronizar(texto, form["id"]):
                reg = _artigos[id_ing][funcao]
                reg["textos"].add(texto)
                reg["formulacoes"].add(form["id"])
                if doi:
                    reg["dois"].add(doi)
for id_ing, por_funcao in _artigos.items():
    for funcao, reg in por_funcao.items():
        _evidencia(id_ing, funcao, {
            "origem": ORIGEM_ARTIGO, "texto_original": sorted(reg["textos"]),
            "formulacoes": sorted(reg["formulacoes"]), "doi": sorted(reg["dois"])})


def funcoes_do_ingrediente(id_ing):
    """[{funcao, fontes: [...]}, ...] em ordem alfabética."""
    return [{"funcao": f, **({"observacao": NOTAS[f]} if f in NOTAS else {}), "fontes": ev}
            for f, ev in sorted(FUNCOES.get(id_ing, {}).items())]


# Acrescenta o campo "funcoes" a cada ingrediente (os mesmos objetos que a API devolve)
for _i in INGREDIENTES:
    _i["funcoes"] = funcoes_do_ingrediente(_i["id"])


# ---------------------------------------------------------------- funções por formulação
def funcoes_da_formulacao(form):
    """função -> conjunto de 'como se soube' (artigo, ingrediente ligado, aditivo do rótulo)."""
    achadas = defaultdict(set)
    artigo = form.get("tipo_fonte") == "artigo científico"
    for linha in form.get("ingredientes", []):
        if not _usado(linha):
            continue
        if artigo and linha.get("funcao_no_produto"):
            for funcao in padronizar(linha["funcao_no_produto"], form["id"]):
                achadas[funcao].add(COMO_ARTIGO)
            continue
        for id_ing in _ids_ligados(linha, incluir_composto=True):
            for funcao in FUNCOES.get(id_ing, {}):
                achadas[funcao].add(COMO_INGREDIENTE)
    for aditivo in form.get("aditivos", []):
        id_ing = ID_POR_INS.get(_ins(aditivo.get("codigo")))
        for funcao in FUNCOES.get(id_ing, {}) if id_ing else []:
            achadas[funcao].add(COMO_ADITIVO)
    return achadas


FORMULACOES_POR_FUNCAO = defaultdict(dict)  # função -> {id da formulação: [como]}
for _f in FORMULACOES:
    for _funcao, _como in funcoes_da_formulacao(_f).items():
        FORMULACOES_POR_FUNCAO[_funcao][_f["id"]] = sorted(_como)


def todas_as_funcoes():
    return sorted(set(FORMULACOES_POR_FUNCAO) | {f for d in FUNCOES.values() for f in d})


def achar_funcao(nome):
    """Aceita a função padrão ou qualquer termo do vocabulário ('dulçor' -> 'adoçante')."""
    n = _norm(nome)
    for f in todas_as_funcoes():
        if _norm(f) == n:
            return f
    padrao = VOCABULARIO.get(n)
    return padrao[0] if padrao and padrao[0] != "-" else None
