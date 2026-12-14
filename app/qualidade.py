"""Verificações de qualidade dos dados: o que falta preencher, o que parece estranho e o que
ainda não está ligado ao cadastro. Nada aqui altera os dados; só aponta para quem confere.

Níveis:
  conferir     provável erro de digitação ou de extração (ex.: soma das quantidades ≠ 100%)
  completar    campo vazio que deveria ter valor ou "não informado"
  informativo  limitação da fonte, registrada corretamente (ex.: pH "não informado")
"""

import csv
import re
from collections import Counter, defaultdict

from app.config import ARQUIVO_SINONIMOS
from app.dados import FORMULACOES, FUNCIONAIS, INGREDIENTES, simplificar
from app.funcoes import FUNCOES, NAO_PADRONIZADOS, POR_ID

CONFERIR, COMPLETAR, INFORMATIVO = "conferir", "completar", "informativo"
SEM_VALOR = {"nao informado", "a pesquisar", "nao se aplica"}
TOLERANCIA_SOMA = 0.5  # pontos percentuais


def _vazio(v):
    return v is None or (isinstance(v, str) and not v.strip())


def _norm(t):
    return re.sub(r"[^a-z0-9]+", " ", simplificar(t)).strip()


def _numero(v):
    try:
        return float(str(v).replace(",", "."))
    except (TypeError, ValueError):
        return None


def _origem(f):
    return f.get("base") or f.get("tipo_fonte") or "?"


# ---------------------------------------------------------------- resumo por origem
def resumo_por_origem():
    por = defaultdict(lambda: {"formulacoes": 0, "sem_lista_de_ingredientes": 0,
                               "ingredientes": 0, "ingredientes_ligados": 0,
                               "nivel_de_detalhe": Counter()})
    for f in FORMULACOES:
        r = por[_origem(f)]
        r["formulacoes"] += 1
        r["nivel_de_detalhe"][f.get("nivel_detalhe")] += 1
        if not f.get("ingredientes"):
            r["sem_lista_de_ingredientes"] += 1
        for i in f.get("ingredientes", []):
            r["ingredientes"] += 1
            if (i.get("ligacao") or {}).get("ingredientes"):
                r["ingredientes_ligados"] += 1
    saida = {}
    for origem, r in sorted(por.items()):
        r["nivel_de_detalhe"] = dict(r["nivel_de_detalhe"])
        r["ingredientes_ligados_pct"] = (round(100 * r["ingredientes_ligados"] / r["ingredientes"])
                                        if r["ingredientes"] else None)
        saida[origem] = r
    return saida


# ---------------------------------------------------------------- artigos
CAMPOS_ARTIGO = [
    ("pH", lambda f: (f.get("processamento") or {}).get("ph")),
    ("temperatura e tempo", lambda f: (f.get("processamento") or {}).get("temperatura_e_tempo")),
    ("armazenamento", lambda f: (f.get("processamento") or {}).get("armazenamento")),
    ("etapas do processamento", lambda f: (f.get("processamento") or {}).get("etapas")),
    ("cepa probiótica", lambda f: (f.get("probiotico") or {}).get("cepa")),
    ("DOI", lambda f: _fonte(f, "doi")),
    ("link", lambda f: _fonte(f, "link")),
    ("página/tabela", lambda f: _fonte(f, "pagina_tabela")),
    ("data da consulta", lambda f: _fonte(f, "data_consulta")),
    ("extraído por", lambda f: (f.get("curadoria") or {}).get("extraido_por")),
]


def _fonte(f, campo):
    return next((x.get(campo) for x in f.get("fontes", []) if x.get(campo)), None)


def pendencias_do_artigo(f):
    p = []

    def add(nivel, tipo, detalhe):
        p.append({"nivel": nivel, "tipo": tipo, "detalhe": detalhe})

    for nome, ler in CAMPOS_ARTIGO:
        v = ler(f)
        if _vazio(v):
            add(COMPLETAR, "campo vazio", f"{nome}: preencher ou escrever \"não informado\"")
        elif simplificar(v).strip() == "nao informado":
            add(INFORMATIVO, "não informado pela fonte", nome)

    ings = f.get("ingredientes", [])
    if not ings:
        add(COMPLETAR, "sem ingredientes", "a formulação não tem linhas na aba ingredientes")
    percentuais = [i for i in ings if str(i.get("unidade") or "").startswith("%")]
    if ings and len(percentuais) == len(ings) and all(_numero(i.get("quantidade")) is not None
                                                     for i in ings):
        soma = sum(_numero(i["quantidade"]) for i in ings)
        if abs(soma - 100) > TOLERANCIA_SOMA:
            limitacoes = simplificar((f.get("curadoria") or {}).get("limitacoes"))
            if "soma" in limitacoes:
                add(INFORMATIVO, "soma das quantidades",
                    f"os ingredientes somam {soma:.2f}%; diferença já explicada nas limitações")
            else:
                add(CONFERIR, "soma das quantidades",
                    f"os ingredientes somam {soma:.2f}% (esperado perto de 100%). Se o artigo "
                    f"não informa o restante, registrar nas limitações")
    for i in ings:
        nome = i.get("texto") or f"linha {i.get('ordem')}"
        q = _numero(i.get("quantidade"))
        if i.get("quantidade") is None:
            add(COMPLETAR, "quantidade vazia", f"{nome}: preencher ou explicar na observação")
        elif q == 0:
            add(CONFERIR, "quantidade zero",
                f"{nome}: listado com 0 (não usado nesta formulação). Pode ficar, mas não "
                f"conta como ingrediente da formulação")
        if _vazio(i.get("funcao_no_produto")):
            add(COMPLETAR, "função vazia", f"{nome}: preencher funcao_no_produto")
        if not (i.get("ligacao") or {}).get("ingredientes"):
            add(INFORMATIVO, "ingrediente sem ligação ao cadastro",
                f"{nome}: acrescentar termo em sinonimos.csv ou cadastrar o ingrediente")

    for r in f.get("resultados", []):
        v, unidade = _numero(r.get("valor")), simplificar(r.get("unidade"))
        prop = r.get("propriedade")
        if v == 0 and "log" in unidade:
            add(CONFERIR, "valor zero em escala log",
                f"{prop}: 0 {r.get('unidade')} quer dizer 1 UFC/g. Se o artigo diz \"abaixo "
                f"do limite\", registrar como \"< limite\" (ex.: \"< 6\")")
        if _vazio(r.get("valor")) and _vazio(r.get("interpretacao_autores")):
            add(COMPLETAR, "resultado sem valor e sem interpretação", str(prop))
    return p


def artigos():
    lista = []
    for f in FORMULACOES:
        if f.get("tipo_fonte") != "artigo científico":
            continue
        p = pendencias_do_artigo(f)
        lista.append({"id": f["id"], "nome": f.get("nome"),
                      "por_nivel": dict(Counter(x["nivel"] for x in p)), "pendencias": p})
    return lista


# ---------------------------------------------------------------- cadastro
def nomes_repetidos():
    por_nome = defaultdict(list)
    for i in INGREDIENTES:
        por_nome[_norm(i["nome"])].append(i["id"])
    return [{"nome": POR_ID[ids[0]]["nome"], "ids": ids,
             "efeito": "a ligação por nome usa só o primeiro código; os outros nunca são ligados"}
            for ids in por_nome.values() if len(ids) > 1]


def fichas_incompletas():
    saida = []
    for f in FUNCIONAIS:
        faltando = []
        for campo, v in f.items():
            valor = v.get("valor") if isinstance(v, dict) and "valor" in v else v
            if isinstance(valor, str) and simplificar(valor).strip() in ("a pesquisar",
                                                                         "nao informado"):
                faltando.append(campo)
        situacao = (f.get("curadoria") or {}).get("situacao_conferencia")
        if faltando or simplificar(situacao) != "conferido":
            saida.append({"id": f["id"], "nome": f["nome"], "situacao_conferencia": situacao,
                          "campos_a_pesquisar": faltando})
    return saida


def sinonimos_sem_destino(caminho=ARQUIVO_SINONIMOS):
    if not caminho.exists():
        return []
    nomes = {_norm(i["nome"]) for i in INGREDIENTES} | {_norm(i["id"]) for i in INGREDIENTES}
    faltam = Counter()
    with open(caminho, encoding="utf-8-sig", newline="") as fh:
        for linha in csv.DictReader(fh, delimiter=";"):
            ing = (linha.get("ingrediente") or "").strip()
            if ing and ing != "-" and _norm(ing) not in nomes:
                faltam[ing] += 1
    return [{"ingrediente": k, "termos": n,
             "efeito": "termos ignorados até o ingrediente entrar no cadastro"}
            for k, n in faltam.most_common()]


def cadastro():
    usados = Counter()
    for f in FORMULACOES:
        ids = {x["id"] for i in f.get("ingredientes", [])
               for x in (i.get("ligacao") or {}).get("ingredientes", [])}
        usados.update(ids)
    return {
        "nomes_repetidos": nomes_repetidos(),
        "fichas_a_completar": fichas_incompletas(),
        "sinonimos_para_ingrediente_fora_do_cadastro": sinonimos_sem_destino(),
        "ingredientes_sem_funcao": [{"id": i["id"], "nome": i["nome"], "origem": i["origem"]}
                                    for i in INGREDIENTES if not FUNCOES.get(i["id"])],
        "ingredientes_nunca_usados_em_formulacoes": [
            {"id": i["id"], "nome": i["nome"], "origem": i["origem"]}
            for i in INGREDIENTES if not usados[i["id"]]],
        "termos_de_funcao_sem_padronizar": [
            {"termo": t, "onde": sorted(o)[:10],
             "o_que_fazer": "acrescentar em data/ingredientes/funcoes.csv"}
            for t, o in sorted(NAO_PADRONIZADOS.items())],
    }


# ---------------------------------------------------------------- ingredientes que faltam
PALAVRAS_COMPOSTO = 8


def ingredientes_faltantes():
    """Textos de ingredientes sem nenhuma correspondência no cadastro, do mais frequente."""
    por_texto = defaultdict(lambda: {"vezes": 0, "origens": Counter(), "exemplos": []})
    for f in FORMULACOES:
        for i in f.get("ingredientes", []):
            if (i.get("ligacao") or {}).get("metodo") != "sem correspondência":
                continue
            chave = _norm(i.get("texto"))
            if not chave:
                continue
            r = por_texto[chave]
            r["vezes"] += 1
            r["origens"][_origem(f)] += 1
            if len(r["exemplos"]) < 3:
                r["exemplos"].append(f["id"])
    saida = []
    for texto, r in sorted(por_texto.items(), key=lambda kv: -kv[1]["vezes"]):
        saida.append({"texto": texto, "vezes": r["vezes"], "origens": dict(r["origens"]),
                      "provavel_ingrediente_composto": len(texto.split()) > PALAVRAS_COMPOSTO,
                      "exemplos": r["exemplos"]})
    return saida
