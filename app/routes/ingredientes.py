"""Ingredientes: básicos do FoodData Central e fichas de ingredientes funcionais."""

from fastapi import APIRouter, HTTPException, Query

from app.dados import FORMULACOES, INGREDIENTES, contem, simplificar
from app.funcoes import achar_funcao
from app.restricoes import filtrar_ingredientes
from app.routes.formulacoes import usa_ingrediente

router = APIRouter(prefix="/ingredientes", tags=["Ingredientes"])


@router.get("", summary="Listar ingredientes")
def listar_ingredientes(
    nome: str | None = Query(None, description="Parte do nome, em português ou inglês, sinônimo "
                                               "ou código INS. Ex.: morango, estévia, 407"),
    categoria: str | None = Query(None, description="Ex.: fruta, base láctea, poliol, edulcorante, "
                                                    "gelificante"),
    origem: str | None = Query(None, description="FoodData Central, ficha de ingrediente "
                                                 "funcional ou aditivo (basta parte: fdc, ficha, "
                                                 "aditivo)"),
    funcao: str | None = Query(None, description="Função em alguma fonte (ficha, IN 211/2023 ou "
                                                 "artigo). Ex.: espessante, adoçante, prebiótico"),
    componente: str | None = Query(None, description="Mostrar só os componentes que contêm "
                                                     "este texto. Ex.: calcium, vitamin c"),
    vegano: str | None = Query(None, description="sim, não ou a pesquisar (critério do projeto: "
                                                 "sem ingrediente de origem animal)"),
    ovolactovegetariano: str | None = Query(None, description="sim, não ou a pesquisar (aceita "
                                                              "leite, ovo e mel)"),
    sem_alergenico: str | None = Query(None, description="Alergênico do Anexo III da RDC "
                                                         "727/2022 que NÃO pode ter. Ex.: leite, "
                                                         "soja, ovos, gluten. Só entram "
                                                         "ingredientes com alergênicos pesquisados"),
    contem_gluten: str | None = Query(None, description="sim, não ou a pesquisar"),
    contem_lactose: str | None = Query(None, description="sim ou não (acima de 100 mg/100 g, "
                                                         "pelo teor do FDC ou pela origem)"),
):
    """Lista os ingredientes do FoodData Central, as fichas de ingredientes funcionais
    (polióis, edulcorantes, fibras e gomas) e os aditivos identificados pelo INS, com filtros
    opcionais. O campo "funcoes" reúne as funções de cada ingrediente e a fonte de cada uma, e
    o campo "restricoes" traz origem animal, alergênicos (RDC 727/2022), glúten, lactose,
    vegano e ovolactovegetariano. Valores com situação "– conferir" ainda não foram conferidos."""
    resultado = INGREDIENTES
    if origem:
        alvo = "FoodData Central" if simplificar(origem) in ("fdc", "usda") else origem
        resultado = [i for i in resultado if contem(alvo, i["origem"])]
    if nome:
        resultado = [i for i in resultado
                     if contem(nome, i["nome"], i.get("descricao_original"), i.get("ins"),
                               *i.get("sinonimos", []))]
    if categoria:
        resultado = [i for i in resultado if contem(categoria, i.get("categoria"))]
    if funcao:
        padrao = achar_funcao(funcao)
        resultado = [i for i in resultado if any(f["funcao"] == padrao for f in i["funcoes"])]
    resultado = filtrar_ingredientes(resultado, vegano, ovolactovegetariano, sem_alergenico,
                                     contem_gluten, contem_lactose)
    if componente:
        # só os ingredientes do FDC têm composição; as fichas passam sem alteração
        resultado = [dict(i, composicao=[c for c in i["composicao"]
                                         if contem(componente, c["componente"])])
                     if "composicao" in i else i
                     for i in resultado]
    return {"total": len(resultado), "ingredientes": resultado}


@router.get("/{id_ingrediente}", summary="Obter ingrediente")
def obter_ingrediente(id_ingrediente: str):
    """Um ingrediente pelo código do DataHub. Ex.: ING-0001 (FDC), FUN-001 (ficha) ou
    ADI-202 (aditivo pelo INS)"""
    for i in INGREDIENTES:
        if i["id"].lower() == id_ingrediente.lower():
            return i
    raise HTTPException(status_code=404, detail=f"Ingrediente {id_ingrediente} não encontrado")


@router.get("/{id_ingrediente}/formulacoes", summary="Formulações que usam o ingrediente")
def formulacoes_do_ingrediente(
    id_ingrediente: str,
    limite: int = Query(100, ge=1, le=10000, description="Máximo de formulações na resposta"),
):
    """Formulações (rótulos e artigos) em que algum ingrediente foi ligado a este ingrediente
    cadastrado, com o texto original e o modo da ligação. Ex.: FUN-014 (carragena)"""
    ingrediente = next((i for i in INGREDIENTES if i["id"].lower() == id_ingrediente.lower()), None)
    if not ingrediente:
        raise HTTPException(status_code=404, detail=f"Ingrediente {id_ingrediente} não encontrado")
    achadas = []
    for f in FORMULACOES:
        if not usa_ingrediente(f, id_ingrediente):
            continue
        trechos = [{"texto": i.get("texto"), "quantidade": i.get("quantidade"),
                    "unidade": i.get("unidade"), "ligacao": i["ligacao"]["metodo"]}
                   for i in f["ingredientes"]
                   if any(l["id"].lower() == id_ingrediente.lower()
                          for l in (i.get("ligacao") or {}).get("ingredientes", []))]
        achadas.append({"id": f["id"], "nome": f.get("nome"), "marca": f.get("marca"),
                        "tipo_fonte": f.get("tipo_fonte"), "base": f.get("base"),
                        "tipo_produto": f.get("tipo_produto"), "como_aparece": trechos})
    por_origem = {}
    for f in achadas:
        chave = f["base"] or f["tipo_fonte"]
        por_origem[chave] = por_origem.get(chave, 0) + 1
    return {"ingrediente": {"id": ingrediente["id"], "nome": ingrediente["nome"]},
            "total": len(achadas), "por_origem": por_origem,
            "mostrando": min(limite, len(achadas)), "formulacoes": achadas[:limite]}
