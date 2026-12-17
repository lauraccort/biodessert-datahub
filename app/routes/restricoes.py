"""Restrições alimentares: critérios, fontes e resumo do que já foi conferido."""

from collections import Counter

from fastapi import APIRouter, Query

from app.dados import FORMULACOES, INGREDIENTES
from app.restricoes import DADOS_RESTRICOES, valor

router = APIRouter(tags=["Restrições alimentares"])


@router.get("/restricoes", summary="Critérios e resumo das restrições alimentares")
def resumo_restricoes(
    a_conferir: bool = Query(False, description="Listar os ingredientes cujas restrições "
                                                "ainda não foram conferidas"),
):
    """Critérios usados (RDC Anvisa 727/2022, Lei 10.674/2003, Decreto 4.680/2003 e o
    critério do projeto para vegano e ovolactovegetariano), fontes e contagens nos
    ingredientes e nas formulações."""
    ing = [i for i in INGREDIENTES if i.get("restricoes")]
    nao_conferidos = [i for i in ing if "conferido" not in (i["restricoes"].get("situacao") or "")
                      or "conferir" in (i["restricoes"].get("situacao") or "")]

    def conta_ing(campo):
        return dict(Counter(i["restricoes"].get(campo) for i in ing))

    def conta_form(campo):
        return dict(Counter(valor(f["restricoes"], campo) for f in FORMULACOES))

    resposta = {
        "criterios": DADOS_RESTRICOES.get("criterios"),
        "fontes": DADOS_RESTRICOES.get("fontes"),
        "gerado_em": DADOS_RESTRICOES.get("gerado_em"),
        "ingredientes": {
            "com_restricoes": len(ing), "sem_restricoes": len(INGREDIENTES) - len(ing),
            "a_conferir": len(nao_conferidos),
            "vegano": conta_ing("vegano"),
            "ovolactovegetariano": conta_ing("ovolactovegetariano"),
            "contem_gluten": conta_ing("contem_gluten"),
            "alergenicos": dict(Counter(a["nome"] for i in ing
                                        for a in i["restricoes"].get("alergenicos") or [])),
            "alergenicos_a_pesquisar": sum(1 for i in ing
                                           if i["restricoes"].get("alergenicos") is None),
        },
        "formulacoes": {
            "total": len(FORMULACOES),
            "vegano": conta_form("vegano"),
            "ovolactovegetariano": conta_form("ovolactovegetariano"),
            "contem_gluten": conta_form("contem_gluten"),
            "contem_lactose": conta_form("contem_lactose"),
            "transgenico": conta_form("transgenico"),
            "alergenicos_com_lista_completa": sum(
                1 for f in FORMULACOES if f["restricoes"]["alergenicos"]["lista_completa"]),
        },
        "observacao": ("Restrições são informação de pesquisa, não rotulagem: a ausência de "
                       "alergênico não pode ser alegada no rótulo (RDC 727/2022, art. 4º) e não "
                       "exclui contaminação cruzada (art. 14). Selos do Open Food Facts são "
                       "cadastro colaborativo."),
    }
    if a_conferir:
        resposta["ingredientes_a_conferir"] = [
            {"id": i["id"], "nome": i["nome"], "situacao": i["restricoes"].get("situacao"),
             "observacao": i["restricoes"].get("observacao")} for i in nao_conferidos]
    return resposta
