"""Qualidade dos dados: pendências para conferir, completar ou cadastrar."""

from collections import Counter

from fastapi import APIRouter, Query

from app import qualidade as q
from app.dados import contem

router = APIRouter(prefix="/qualidade", tags=["Qualidade dos dados"])

NIVEIS = {q.CONFERIR: "provável erro de digitação ou de extração",
          q.COMPLETAR: "campo vazio que deveria ter valor ou \"não informado\"",
          q.INFORMATIVO: "limitação da fonte, registrada corretamente"}


@router.get("", summary="Relatório de qualidade")
def relatorio():
    """Resumo por origem, pendências dos artigos, problemas do cadastro e os ingredientes sem
    cadastro mais frequentes. Só aponta; não altera os dados."""
    artigos = q.artigos()
    cad = q.cadastro()
    faltantes = q.ingredientes_faltantes()
    por_nivel = Counter()
    for a in artigos:
        por_nivel.update(a["por_nivel"])
    return {
        "niveis": NIVEIS,
        "resumo": {
            "artigos": {"formulacoes": len(artigos), "pendencias_por_nivel": dict(por_nivel),
                        "formulacoes_com_algo_a_conferir": sum(q.CONFERIR in a["por_nivel"]
                                                               for a in artigos)},
            "cadastro": {k: len(v) for k, v in cad.items()},
            "textos_de_ingrediente_sem_cadastro": len(faltantes),
        },
        "por_origem": q.resumo_por_origem(),
        "cadastro": cad,
        "ingredientes_sem_cadastro_mais_frequentes": faltantes[:20],
    }


@router.get("/artigos", summary="Pendências das formulações de artigos")
def pendencias_artigos(
    nivel: str | None = Query(None, description="conferir, completar ou informativo"),
):
    """Uma lista por formulação de artigo. Use nivel=conferir para ver só os prováveis erros."""
    artigos = q.artigos()
    if nivel:
        artigos = [dict(a, pendencias=[p for p in a["pendencias"] if p["nivel"] == nivel])
                   for a in artigos]
        artigos = [a for a in artigos if a["pendencias"]]
    return {"niveis": NIVEIS, "total": len(artigos), "formulacoes": artigos}


@router.get("/ingredientes-faltantes", summary="Ingredientes sem cadastro")
def faltantes(
    origem: str | None = Query(None, description="Ex.: artigo, Open Food Facts, FoodData"),
    limite: int = Query(100, ge=1, le=10000),
):
    """Textos de ingredientes das formulações que não correspondem a nenhum ingrediente
    cadastrado, do mais frequente para o menos. Servem para decidir o que cadastrar (FDC,
    ficha ou aditivo) ou que sinônimo acrescentar em data/ingredientes/sinonimos.csv."""
    lista = q.ingredientes_faltantes()
    if origem:
        lista = [x for x in lista if any(contem(origem, o) for o in x["origens"])]
    return {"total": len(lista), "mostrando": min(limite, len(lista)), "ingredientes": lista[:limite]}
