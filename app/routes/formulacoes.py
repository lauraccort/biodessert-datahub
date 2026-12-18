"""Formulações: produtos comerciais (Open Food Facts e FDC Branded) e artigos científicos."""

from collections import defaultdict

from fastapi import APIRouter, HTTPException, Query

from app.dados import FORMULACOES, contem, simplificar
from app.restricoes import filtrar_formulacoes

router = APIRouter(tags=["Formulações"])

SEM_LISTA = "sem lista de ingredientes"


def usa_ingrediente(formulacao, id_ingrediente):
    """True se algum ingrediente da formulação foi ligado ao ingrediente cadastrado
    (inclusive em misturas, como "goma guar + goma xantana")."""
    alvo = id_ingrediente.lower()
    return any(alvo == ligado["id"].lower()
               for i in formulacao["ingredientes"]
               for ligado in (i.get("ligacao") or {}).get("ingredientes", []))


@router.get("/formulacoes", summary="Listar formulações")
def listar_formulacoes(
    tipo_fonte: str | None = Query(None, description="produto comercial ou artigo científico"),
    base: str | None = Query(None, description="Ex.: Open Food Facts, FoodData Central"),
    nivel_detalhe: str | None = Query(None, description="qualitativo, parcial, quantitativo "
                                                        "ou sem lista de ingredientes"),
    nome: str | None = Query(None, description="Parte do nome ou da marca. Ex.: pudim, Vigor"),
    tipo_produto: str | None = Query(None, description="Categoria legal ou subtipo. Ex.: "
                                                       "sobremesa láctea, leite fermentado, bebida "
                                                       "láctea, gelado comestível, iogurte, pudim"),
    aditivo: str | None = Query(None, description="Nome ou código do aditivo. Ex.: carragena, E407"),
    funcao: str | None = Query(None, description="Função de algum aditivo ou ingrediente. "
                                                 "Ex.: espessante, edulcorante, prebiótico"),
    ingrediente: str | None = Query(None, description="Texto em algum ingrediente. Ex.: inulina"),
    ingrediente_id: str | None = Query(None, description="Código do ingrediente cadastrado ligado "
                                                         "a algum ingrediente da formulação. "
                                                         "Ex.: FUN-010 (inulina), ING-0014"),
    vegano: str | None = Query(None, description="sim, não ou não determinado"),
    ovolactovegetariano: str | None = Query(None, description="sim, não ou não determinado"),
    sem_alergenico: str | None = Query(None, description="Alergênico que NÃO pode ter. Ex.: "
                                                         "leite, soja, gluten. Só entram "
                                                         "formulações com todos os alergênicos "
                                                         "pesquisados"),
    contem_gluten: str | None = Query(None, description="sim, não ou não determinado"),
    contem_lactose: str | None = Query(None, description="sim, não ou não determinado"),
    transgenico: str | None = Query(None, description="sim, não ou não informado (só pelo "
                                                      "rótulo, Decreto nº 4.680/2003)"),
    incluir_sem_lista: bool = Query(False, description="Incluir produtos sem lista de "
                                                       "ingredientes (só nome, marca e "
                                                       "nutrição). Ficam de fora por padrão"),
    limite: int = Query(50, ge=1, le=10000, description="Máximo de formulações na resposta"),
):
    """Lista as formulações das três origens, com filtros que podem ser combinados.
    Produtos sem lista de ingredientes ficam de fora, a não ser com incluir_sem_lista=true
    ou nivel_detalhe=sem lista de ingredientes.
    O campo "restricoes" de cada formulação é calculado pelo rótulo (selos do Open Food
    Facts) e pelos ingredientes; "não determinado" quando falta informação de algum
    ingrediente."""
    r = FORMULACOES
    ocultas = 0
    pediu_sem_lista = simplificar(nivel_detalhe) == simplificar(SEM_LISTA)
    if not (incluir_sem_lista or pediu_sem_lista):
        antes = len(r)
        r = [f for f in r if f.get("nivel_detalhe") != SEM_LISTA]
        ocultas = antes - len(r)
    if tipo_fonte:
        r = [f for f in r if contem(tipo_fonte, f["tipo_fonte"])]
    if base:
        r = [f for f in r if contem(base, f.get("base"))]
    if nivel_detalhe:
        r = [f for f in r if simplificar(nivel_detalhe) == simplificar(f["nivel_detalhe"])]
    if nome:
        r = [f for f in r if contem(nome, f.get("nome"), f.get("marca"))]
    if tipo_produto:
        r = [f for f in r if contem(tipo_produto, f.get("tipo_produto"), f.get("subtipo_produto"))]
    if aditivo:
        r = [f for f in r if any(contem(aditivo, a.get("codigo"), a.get("nome"))
                                 for a in f["aditivos"])]
    if funcao:
        r = [f for f in r
             if any(contem(funcao, a.get("funcao")) for a in f["aditivos"])
             or any(contem(funcao, i.get("funcao_no_produto")) for i in f["ingredientes"])]
    if ingrediente:
        r = [f for f in r if any(contem(ingrediente, i.get("texto")) for i in f["ingredientes"])]
    if ingrediente_id:
        r = [f for f in r if usa_ingrediente(f, ingrediente_id)]
    r = filtrar_formulacoes(r, vegano, ovolactovegetariano, sem_alergenico, contem_gluten,
                            contem_lactose, transgenico)
    return {"total": len(r), "mostrando": min(limite, len(r)),
            "ocultas_sem_lista_de_ingredientes": ocultas, "formulacoes": r[:limite]}


@router.get("/formulacoes/{id_formulacao}", summary="Obter formulação")
def obter_formulacao(id_formulacao: str):
    """Uma formulação pelo código. Ex.: FORM-OFF-7891025124177, FORM-FDC-123456"""
    for f in FORMULACOES:
        if f["id"].lower() == id_formulacao.lower():
            return f
    raise HTTPException(status_code=404, detail=f"Formulação {id_formulacao} não encontrada")


@router.get("/aditivos", summary="Resumo dos aditivos")
def resumo_aditivos(
    funcao: str | None = Query(None, description="Filtrar por função. Ex.: espessante"),
):
    """Em quantas formulações aparece cada aditivo, por base. Só conta formulações com
    lista de ingredientes. Os nomes do OFF (pelo código INS) e do FDC Branded (por
    palavra-chave no rótulo) ainda não estão totalmente padronizados entre si."""
    com_lista = [f for f in FORMULACOES if f["ingredientes"]]
    uso = defaultdict(lambda: defaultdict(set))
    info = {}
    for f in com_lista:
        for a in f["aditivos"]:
            nome = a.get("nome") or a.get("codigo")
            chave = simplificar(nome)  # "Carragena" (OFF) e "carragena" (FDC) contam juntos
            uso[chave][f.get("base") or f["tipo_fonte"]].add(f["id"])
            info.setdefault(chave, (nome, a.get("funcao")))
    itens = [{"aditivo": info[k][0], "funcao": info[k][1],
              "formulacoes": sum(len(v) for v in por_base.values()),
              "por_base": {b: len(v) for b, v in por_base.items()}}
             for k, por_base in uso.items()]
    if funcao:
        itens = [i for i in itens if contem(funcao, i["funcao"])]
    itens.sort(key=lambda i: -i["formulacoes"])
    return {"formulacoes_consideradas": len(com_lista), "total_aditivos": len(itens),
            "aditivos": itens}
