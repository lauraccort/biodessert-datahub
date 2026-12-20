"""Visão geral dos dados e lista de fontes."""

from fastapi import APIRouter, Query

from app.dados import (ADITIVOS_INS, DADOS_ADI, DADOS_FORM, DADOS_FUN, DADOS_ING, FORMULACOES,
                       FUNCIONAIS, INGREDIENTES, INGREDIENTES_FDC, contem)

router = APIRouter(tags=["Geral"])


@router.get("/", summary="Visão geral")
def inicio():
    """Resumo dos dados disponíveis em cada parte da API."""
    return {
        "ingredientes": {
            "total": len(INGREDIENTES),
            "foodData_central": {
                "fonte": "FoodData Central (USDA), domínio público",
                "total": len(INGREDIENTES_FDC),
                "gerado_em": DADOS_ING.get("gerado_em"),
                "regra_de_juncao": DADOS_ING.get("regra_de_juncao"),
            },
            "fichas_de_ingredientes_funcionais": {
                "total": len(FUNCIONAIS),
                "gerado_em": DADOS_FUN.get("gerado_em"),
                "observacao": DADOS_FUN.get("observacao"),
            },
            "aditivos_ins": {
                "fonte": "IN Anvisa nº 211/2023, Anexo III: funções autorizadas na categoria 19.2 (outras sobremesas) e edulcorantes nas categorias 15.4 a 15.7",
                "total": len(ADITIVOS_INS),
                "gerado_em": DADOS_ADI.get("gerado_em"),
                "observacao": DADOS_ADI.get("observacao"),
            },
        },
        "formulacoes": {
            "total": len(FORMULACOES),
            "com_lista_de_ingredientes": sum(1 for f in FORMULACOES
                                             if f.get("nivel_detalhe") != "sem lista de ingredientes"),
            "observacao_lista": ("/formulacoes mostra só as com lista de ingredientes; use "
                                 "incluir_sem_lista=true para ver as demais"),
            "por_origem_e_nivel_de_detalhe": DADOS_FORM.get("resumo"),
            "niveis_de_detalhe": DADOS_FORM.get("niveis_de_detalhe"),
            "gerado_em": DADOS_FORM.get("gerado_em"),
            "observacao": DADOS_FORM.get("observacao"),
        },
        "endpoints": ["/ingredientes", "/ingredientes/{id}", "/formulacoes",
                      "/formulacoes/{id}", "/ingredientes/{id}/formulacoes", "/aditivos",
                      "/funcoes", "/funcoes/{funcao}", "/qualidade", "/qualidade/artigos",
                      "/qualidade/ingredientes-faltantes", "/restricoes", "/fontes"],
    }


@router.get("/fontes", summary="Listar fontes")
def listar_fontes(base: str | None = Query(None, description="Ex.: FoodData, Open Food Facts, artigo")):
    """Todas as fontes usadas, ligadas ao registro a que pertencem."""
    fontes = []
    for registro in INGREDIENTES + FORMULACOES:
        for f in registro["fontes"]:
            fontes.append({"registro_id": registro["id"], "registro": registro["nome"], **f})
    if base:
        fontes = [f for f in fontes
                  if contem(base, f.get("base"), f.get("tipo"), f.get("referencia"))]
    return {"total": len(fontes), "fontes": fontes}
