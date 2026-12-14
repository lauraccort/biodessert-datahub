"""Liga o texto de cada ingrediente das formulações aos ingredientes cadastrados.

Cadastro: data/processed/ingredientes_fdc.json (FoodData Central),
          data/processed/ingredientes_funcionais.json (fichas FUN-xxx) e
          data/processed/aditivos_ins.json (aditivos ADI-xxx, pelo número INS).
Lista de correspondências: data/ingredientes/sinonimos.csv (separada por ;), com as colunas
    ingrediente  nome exato do ingrediente no FDC (ex.: Leite desnatado) ou código da ficha
                 ou do aditivo (ex.: FUN-010, ADI-202); "-" quer dizer "não ligar" (termo
                 genérico demais)
    termo        texto como aparece nas formulações (maiúsculas e acentos não importam)
    modo         igual  = o texto inteiro do ingrediente é o termo
                 contem = o termo aparece no texto como palavras inteiras
    observacao   anotações

Regras: "igual" vem primeiro. Em "contem", o texto entre parênteses é ignorado (em
"CREAM (MILK, CARRAGEENAN)" o ingrediente é o creme) e termos mais longos têm preferência,
por isso "leite em pó desnatado" não vira "leite desnatado". Um termo genérico marcado com
"-" (ex.: "leite", "cream") impede a ligação. Se o texto tiver mais de um ingrediente
("pectina cítrica e goma guar"), todos são ligados. Num texto longo (ingrediente composto,
como "preparado de morango: água, açúcar, goma guar..."), os termos achados ficam em
"ligacao" com o modo "citado dentro de ingrediente composto", e ingrediente_id fica vazio:
o produto contém o ingrediente, mas aquele item da lista não é ele.

Os códigos ING-xxxx mudam quando a lista do FDC muda; por isso a lista de correspondências
usa o NOME do ingrediente, e o código é buscado na hora. Gere ingredientes_fdc.json e
ingredientes_funcionais.json ANTES de formulacoes.json.

Uso sozinho (não altera nada, só mostra a cobertura e grava o relatório):
    python scripts/gerar_json/ligacao_ingredientes.py
Os sinônimos de cada aditivo (coluna sinonimos de data/ingredientes/aditivos_ins.csv) entram
sozinhos, no modo "contem", a não ser que o mesmo termo já esteja em sinonimos.csv.

Gera data/ingredientes/relatorio_ligacao.csv com os textos que ficaram sem ligação,
do mais frequente para o menos, para acrescentar novos termos em sinonimos.csv.
"""

import csv
import json
import os
import re
import unicodedata
from collections import Counter, defaultdict

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PASTA_PROC = os.path.join(RAIZ, "data", "processed")
PASTA_ING = os.path.join(RAIZ, "data", "ingredientes")
ARQ_SINONIMOS = os.path.join(PASTA_ING, "sinonimos.csv")
ARQ_RELATORIO = os.path.join(PASTA_ING, "relatorio_ligacao.csv")
ARQ_ADITIVOS = os.path.join(PASTA_PROC, "aditivos_ins.json")

# palavras que não mudam o ingrediente e só atrapalham a comparação
PALAVRAS_IGNORADAS = {"organic", "organico", "organica", "organicos", "organicas"}
CONECTIVOS_INICIAIS = {"ou", "e", "and", "or", "com", "contem", "contains", "es", "ingr",
                       "ingredientes", "ingredients"}
# Texto com mais palavras que isto é tratado como ingrediente composto (preparado, calda...)
PALAVRAS_COMPOSTO = 8
# "less than 2% of", "2% or less of", "contains less than 1% of the following" (rótulos dos EUA)
QUANTIDADE_INICIAL = re.compile(r"^(?:contains )?(?:less than \d+(?: \d+)?% of|\d+(?: \d+)?% or less of)"
                                r"(?: the following)? ")


def normalizar(texto):
    """Minúsculas, sem acentos e sem pontuação. "en:skimmed-milk" vira "en skimmed milk"."""
    t = unicodedata.normalize("NFKD", str(texto or ""))
    t = "".join(c for c in t if not unicodedata.combining(c)).lower()
    t = t.replace("&", " e ")
    t = re.sub(r"[^a-z0-9%]+", " ", t)
    palavras = [p for p in t.split() if p not in PALAVRAS_IGNORADAS]
    while palavras and palavras[0] in CONECTIVOS_INICIAIS:
        palavras = palavras[1:]
    return QUANTIDADE_INICIAL.sub("", " ".join(palavras))


def _sem_prefixo_idioma(texto):
    """'en:skimmed-milk' -> 'skimmed-milk' (padrão do Open Food Facts)."""
    return re.sub(r"^[a-z]{2}:", "", str(texto or ""))


def carregar_cadastro():
    """Dicionário nome/código -> (id, nome) dos ingredientes cadastrados."""
    cadastro, avisos = {}, []
    arq_fdc = os.path.join(PASTA_PROC, "ingredientes_fdc.json")
    if os.path.exists(arq_fdc):
        with open(arq_fdc, encoding="utf-8") as f:
            for i in json.load(f).get("ingredientes", []):
                chave = normalizar(i["nome"])
                if chave in cadastro:
                    avisos.append(f"Nome repetido no FDC: {i['nome']} ({cadastro[chave][0]} e "
                                  f"{i['id']}); usado {cadastro[chave][0]}")
                    continue
                cadastro[chave] = (i["id"], i["nome"])
    arq_fun = os.path.join(PASTA_PROC, "ingredientes_funcionais.json")
    if os.path.exists(arq_fun):
        with open(arq_fun, encoding="utf-8") as f:
            for i in json.load(f).get("ingredientes_funcionais", []):
                cadastro[normalizar(i["id"])] = (i["id"], i["nome"])
    if os.path.exists(ARQ_ADITIVOS):
        with open(ARQ_ADITIVOS, encoding="utf-8") as f:
            for i in json.load(f).get("aditivos", []):
                cadastro[normalizar(i["id"])] = (i["id"], i["nome"])
    return cadastro, avisos


def regras_dos_aditivos(cadastro, ja_existentes):
    """Sinônimos dos aditivos (aditivos_ins.json) como regras "contem"."""
    if not os.path.exists(ARQ_ADITIVOS):
        return []
    with open(ARQ_ADITIVOS, encoding="utf-8") as f:
        aditivos = json.load(f).get("aditivos", [])
    regras = []
    for a in aditivos:
        alvo = cadastro.get(normalizar(a["id"]))
        for termo in [a["nome"]] + a.get("sinonimos", []):
            t = normalizar(termo)
            if t and t not in ja_existentes:
                ja_existentes.add(t)
                regras.append((t, "contem", alvo, f"sinônimo do aditivo INS {a['ins']}"))
    return regras


def carregar_sinonimos(cadastro):
    """Lista de (termo normalizado, modo, (id, nome) ou None, observação)."""
    regras, avisos = [], []
    if not os.path.exists(ARQ_SINONIMOS):
        return regras, [f"{ARQ_SINONIMOS} não encontrado; nenhuma ligação será feita."]
    with open(ARQ_SINONIMOS, encoding="utf-8-sig", newline="") as f:
        for n, linha in enumerate(csv.DictReader(f, delimiter=";"), start=2):
            ing = (linha.get("ingrediente") or "").strip()
            termo = normalizar(_sem_prefixo_idioma(linha.get("termo")))
            modo = (linha.get("modo") or "igual").strip().lower()
            if not ing or not termo:
                continue
            if modo not in ("igual", "contem"):
                avisos.append(f"Linha {n}: modo '{modo}' inválido (use igual ou contem)")
                continue
            if ing == "-":
                alvo = None
            else:
                alvo = cadastro.get(normalizar(ing))
                if not alvo:
                    avisos.append(f"Linha {n}: '{ing}' não está no cadastro; termo '{termo}' ignorado")
                    continue
            regras.append((termo, modo, alvo, (linha.get("observacao") or "").strip()))
    return regras, avisos


def _fora_de_parenteses(texto):
    """Tira o que está entre parênteses ou colchetes: em "CREAM (MILK, CARRAGEENAN)" o
    ingrediente é o creme, e a carragena é só parte dele."""
    t = str(texto or "")
    anterior = None
    while anterior != t:
        anterior = t
        t = re.sub(r"\([^()]*\)|\[[^\[\]]*\]", " ", t)
    return t


def _achados(texto, regras):
    """Regras que servem para o texto.

    1. "igual": o texto inteiro é o termo (o termo mais longo vence).
    2. Senão, "contem" no texto fora de parênteses: pode achar mais de um ingrediente
       ("pectina cítrica e goma guar"); termos mais longos têm preferência e um termo
       dentro de outro já achado é descartado ("leite desnatado" dentro de
       "leite em pó desnatado" não conta).
    """
    texto_norm = normalizar(texto)
    iguais = [r for r in regras if r[1] == "igual" and r[0] == texto_norm]
    if iguais:
        return [max(iguais, key=lambda r: len(r[0]))]
    fora = normalizar(_fora_de_parenteses(texto))
    casos = []
    for r in regras:
        if r[1] != "contem":
            continue
        for m in re.finditer(rf"(?:^| )({re.escape(r[0])})(?= |$)", fora):
            casos.append((m.start(1), m.end(1), r))
    casos.sort(key=lambda c: -(c[1] - c[0]))
    aceitos = []
    for ini, fim, r in casos:
        if all(fim <= a_ini or ini >= a_fim for a_ini, a_fim, _ in aceitos):
            aceitos.append((ini, fim, r))
    aceitos.sort(key=lambda c: c[0])
    return [r for _, _, r in aceitos]


def ligar(texto, padronizado, regras):
    """Devolve o campo "ligacao" de um ingrediente da formulação."""
    partes = [p for p in re.split(r"\s\+\s|\+", str(texto or "")) if p.strip()]
    if len(partes) > 1:  # mistura informada no artigo, ex.: "Goma guar + goma xantana (2:1)"
        ligados = [ligar(p, None, regras) for p in partes]
        ids = [i for l in ligados for i in l["ingredientes"]]
        if ids:
            return {"ingredientes": ids, "metodo": "mistura",
                    "termo": " + ".join(l.get("termo") or "?" for l in ligados)}
    for origem in (texto, _sem_prefixo_idioma(padronizado) if padronizado else None):
        if not origem:
            continue
        achados = _achados(origem, regras)
        if not achados:
            continue
        reais = [r for r in achados if r[2] is not None]
        if not reais:  # só termos marcados com "-" ("leite", "cream"...)
            termo, _, _, obs = achados[0]
            return {"ingredientes": [], "metodo": "não ligado (termo genérico ou diferente do cadastro)", "termo": termo,
                    "observacao": obs or None}
        ids, vistos = [], set()
        for termo, modo, alvo, obs in reais:
            if alvo[0] not in vistos:
                vistos.add(alvo[0])
                ids.append({"id": alvo[0], "nome": alvo[1]})
        if achados[0][1] == "igual":
            metodo = "texto igual ao termo"
        elif len(normalizar(_fora_de_parenteses(origem)).split()) > PALAVRAS_COMPOSTO:
            # ex.: "preparado de morango agua acucar ... goma guar": o produto tem goma guar,
            # mas o ingrediente em si é o preparado
            metodo = "citado dentro de ingrediente composto"
        elif len(ids) > 1:
            metodo = "vários termos no texto"
        else:
            metodo = "termo contido no texto"
        return {"ingredientes": ids, "metodo": metodo,
                "termo": " + ".join(r[0] for r in reais)}
    return {"ingredientes": [], "metodo": "sem correspondência", "termo": None}


def preparar():
    """Carrega cadastro e sinônimos e mostra os avisos. Devolve as regras."""
    cadastro, av1 = carregar_cadastro()
    regras, av2 = carregar_sinonimos(cadastro)
    regras += regras_dos_aditivos(cadastro, {r[0] for r in regras})
    for a in av1 + av2:
        print("Aviso (ligação de ingredientes):", a)
    return regras


def aplicar(registros, regras):
    """Preenche ingrediente_id e ligacao em todas as formulações (altera a lista)."""
    for f in registros:
        for i in f.get("ingredientes", []):
            lig = ligar(i.get("texto"), i.get("padronizado_fonte"), regras)
            i["ligacao"] = lig
            unico = len(lig["ingredientes"]) == 1 and lig["metodo"] != "citado dentro de ingrediente composto"
            i["ingrediente_id"] = lig["ingredientes"][0]["id"] if unico else None
    return registros


def relatorio(registros, caminho=ARQ_RELATORIO):
    """Mostra a cobertura por base e grava os textos sem ligação, por frequência."""
    total, ligados = Counter(), Counter()
    sem = defaultdict(Counter)
    for f in registros:
        base = f.get("base") or f.get("tipo_fonte") or "?"
        for i in f.get("ingredientes", []):
            total[base] += 1
            lig = i.get("ligacao") or {}
            if lig.get("ingredientes"):
                ligados[base] += 1
            elif lig.get("metodo") == "sem correspondência":
                sem[normalizar(i.get("texto"))][base] += 1
    print("\nLigação dos ingredientes das formulações ao cadastro:")
    for base in sorted(total):
        print(f"  {base}: {ligados[base]} de {total[base]} ligados "
              f"({100 * ligados[base] / total[base]:.0f}%)")
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    linhas = sorted(sem.items(), key=lambda kv: -sum(kv[1].values()))
    with open(caminho, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["texto_sem_ligacao", "vezes", "bases"])
        for texto, por_base in linhas:
            w.writerow([texto, sum(por_base.values()),
                        ", ".join(f"{b} ({n})" for b, n in por_base.most_common())])
    print(f"  {len(linhas)} textos diferentes sem ligação -> {caminho}")


if __name__ == "__main__":
    arquivo = os.path.join(PASTA_PROC, "formulacoes.json")
    with open(arquivo, encoding="utf-8") as f:
        dados = json.load(f)
    registros = aplicar(dados["formulacoes"], preparar())
    relatorio(registros)
    print("\nNada foi alterado em formulacoes.json. Para gravar as ligações, rode "
          "scripts/gerar_json/formulacoes.py")
