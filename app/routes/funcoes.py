"""Funções dos ingredientes: quais ingredientes e formulações têm cada função."""

from collections import Counter

from fastapi import APIRouter, HTTPException, Query

from app.dados import FORMULACOES, contem
from app.funcoes import (COMO_ARTIGO, FORMULACOES_POR_FUNCAO, FUNCOES, NOTAS, POR_ID,
                         achar_funcao, todas_as_funcoes)

router = APIRouter(prefix="/funcoes", tags=["Funções dos ingredientes"])

FORM_POR_ID = {f["id"]: f for f in FORMULACOES}
AVISO = ("Função é o uso descrito pela fonte (ficha, IN Anvisa 211/2023 ou autores do artigo). Não comprova "
         "efeito no produto. Em rótulos, a função vem do ingrediente ligado ou do código INS: "
         "diz que o produto tem um ingrediente com essa função, não para que o fabricante o usou.")


def _origem(f):
    return f.get("base") or f.get("tipo_fonte") or "?"


@router.get("", summary="Listar funções")
def listar_funcoes():
    """Todas as funções padronizadas, com quantos ingredientes e formulações têm cada uma."""
    linhas = []
    for funcao in todas_as_funcoes():
        ings = [i for i, d in FUNCOES.items() if funcao in d]
        forms = FORMULACOES_POR_FUNCAO.get(funcao, {})
        linhas.append({
            "funcao": funcao,
            "observacao": NOTAS.get(funcao),
            "ingredientes": len(ings),
            "formulacoes": len(forms),
            "formulacoes_por_origem": dict(Counter(_origem(FORM_POR_ID[f]) for f in forms)),
            "formulacoes_em_que_o_artigo_descreve": sum(COMO_ARTIGO in c for c in forms.values()),
        })
    return {"aviso": AVISO, "total": len(linhas), "funcoes": linhas}


@router.get("/{funcao}", summary="Ingredientes e formulações com uma função")
def obter_funcao(
    funcao: str,
    origem: str | None = Query(None, description="Só formulações desta origem. Ex.: artigo, "
                                                 "Open Food Facts, FoodData"),
    limite: int = Query(50, ge=1, le=10000, description="Máximo de formulações na resposta"),
):
    """Ex.: espessante, adoçante, prebiótico, emulsificante. Aceita também termos das fontes
    ("dulçor" vira "adoçante")."""
    padrao = achar_funcao(funcao)
    if not padrao:
        raise HTTPException(status_code=404, detail=f"Função '{funcao}' não encontrada. Veja /funcoes")
    ingredientes = [{"id": i, "nome": POR_ID[i]["nome"], "origem": POR_ID[i]["origem"],
                     "fontes_da_funcao": d[padrao]}
                    for i, d in sorted(FUNCOES.items(), key=lambda kv: POR_ID[kv[0]]["nome"])
                    if padrao in d]
    forms = [(FORM_POR_ID[f], como) for f, como in FORMULACOES_POR_FUNCAO.get(padrao, {}).items()]
    if origem:
        forms = [(f, c) for f, c in forms if contem(origem, _origem(f))]
    # artigos primeiro (função descrita pelos autores), depois rótulos
    forms.sort(key=lambda fc: (COMO_ARTIGO not in fc[1], fc[0]["id"]))
    return {
        "funcao": padrao,
        "observacao": NOTAS.get(padrao),
        "aviso": AVISO,
        "ingredientes": ingredientes,
        "formulacoes": {
            "total": len(forms),
            "por_origem": dict(Counter(_origem(f) for f, _ in forms)),
            "mostrando": min(limite, len(forms)),
            "lista": [{"id": f["id"], "nome": f.get("nome"), "marca": f.get("marca"),
                       "origem": _origem(f), "tipo_produto": f.get("tipo_produto"),
                       "como_se_sabe": c} for f, c in forms[:limite]],
        },
    }
