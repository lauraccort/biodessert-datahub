"""
BioDessert DataHub | Frente B - Extração ampla do Open Food Facts (arquivo completo)

A API do OFF é instável e limitada a poucas buscas por minuto, e o próprio OFF pede que a
extração em massa seja feita pelo arquivo completo. Este script lê esse arquivo (CSV
compactado, cerca de 0,9 GB) sem descompactá-lo e guarda só os produtos BRASILEIROS das
categorias de interesse da Frente B.

As saídas têm as mesmas colunas das do off.py e vão para a mesma pasta (data/raw/off/),
então o gerar_json/formulacoes.py funciona sem nenhuma mudança:
    produtos.csv, ingredientes.csv, aditivos.csv, produtos_excluidos.csv e resumo.txt

Como usar (a partir da raiz do repositório):
  1. Baixe o arquivo (não precisa descompactar):
       https://static.openfoodfacts.org/data/en.openfoodfacts.org.products.csv.gz
     e coloque em  data/raw/off/dump/  (a pasta está no .gitignore: o arquivo não vai para o GitHub)
  2. Rode:
       python scripts/extracao/off_dump.py
     ou, com o arquivo em outro lugar:
       python scripts/extracao/off_dump.py "C:/caminho/en.openfoodfacts.org.products.csv.gz"
  3. Depois:  python scripts/gerar_json/formulacoes.py

Leva alguns minutos: o arquivo tem milhões de produtos e é lido linha a linha.

Licença dos dados: Open Database License (ODbL). Citar "Open Food Facts contributors".
"""

import csv
import gzip
import os
import re
import sys
from datetime import date, datetime

# O dicionário de aditivos, as categorias e o tipo pelo nome são os mesmos do off.py
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from off import (CATEGORIAS, EXCLUIR_CATEGORIAS, MANTER_SE_TIVER, PAIS,  # noqa: E402
                 nome_aditivo, salvar_csv, tipo_pelo_nome)

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PASTA = os.path.join(RAIZ, "data", "raw", "off")
ARQUIVO_PADRAO = os.path.join(PASTA, "dump", "en.openfoodfacts.org.products.csv.gz")

# Limite de produtos por categoria; None = todos os produtos brasileiros da categoria
PRODUTOS_POR_CATEGORIA = None

# Lista de ingredientes: corta o que vem depois destes avisos (alergênicos etc.)
FIM_DA_LISTA = re.compile(
    r"\b(al[ée]rgicos?|cont[ée]m gl[úu]ten|n[ãa]o cont[ée]m gl[úu]ten|cont[ée]m lactose|"
    r"pode conter|cont[ée]m traços|informa[çc][ãa]o nutricional)\b", re.IGNORECASE)
PERCENTUAL = re.compile(r"(\d+(?:[.,]\d+)?)\s*%")


def separar_ingredientes(texto):
    """Separa a lista do rótulo nos ingredientes principais.

    Corta só nas vírgulas e pontos e vírgulas que estão fora de parênteses e colchetes, para
    manter juntos "leite e/ou leite reconstituído" e "espessante (goma guar, carragena)".
    """
    if not texto:
        return []
    texto = re.sub(r"^\s*ingredientes?\s*:\s*", "", texto.strip(), flags=re.IGNORECASE)
    fim = FIM_DA_LISTA.search(texto)
    if fim:
        texto = texto[:fim.start()]
    partes, atual, nivel = [], "", 0
    for c in texto:
        if c in "([":
            nivel += 1
        elif c in ")]":
            nivel = max(0, nivel - 1)
        if c in ",;" and nivel == 0:
            partes.append(atual)
            atual = ""
        else:
            atual += c
    partes.append(atual)
    limpas = []
    for p in partes:
        p = re.sub(r"\s+", " ", p).strip(" .:_*\t\r\n")
        if p:
            limpas.append(p)
    return limpas


def percentual_declarado(ingrediente):
    """Percentual do próprio ingrediente: 'morango 10%' ou 'morango (10%)'.

    Ignora os percentuais dos subingredientes, entre parênteses junto com outros textos
    ('preparado de morango (água, morango 10%)'): esse 10% é do morango, não do preparado.
    """
    # parênteses que têm só um percentual, como "(10%)", contam para o ingrediente
    texto = re.sub(r"\(\s*(\d+(?:[.,]\d+)?\s*%)\s*\)", r" \1", ingrediente)
    fora = re.sub(r"\([^)]*\)", "", texto)
    m = PERCENTUAL.search(fora)
    return float(m.group(1).replace(",", ".")) if m else None


def tags(valor):
    return [t.strip() for t in (valor or "").split(",") if t.strip()]


def numero(valor):
    try:
        return float(valor) if valor not in (None, "") else None
    except ValueError:
        return None


def main():
    arquivo = sys.argv[1] if len(sys.argv) > 1 else ARQUIVO_PADRAO
    if not os.path.exists(arquivo):
        sys.exit(f"Arquivo não encontrado: {arquivo}\n"
                 "Baixe https://static.openfoodfacts.org/data/en.openfoodfacts.org.products.csv.gz "
                 "e coloque em data/raw/off/dump/ (veja as instruções no início deste script).")
    # data do arquivo baixado = data da consulta ao OFF
    consulta = datetime.fromtimestamp(os.path.getmtime(arquivo)).date().isoformat()
    alvo = set(CATEGORIAS)
    csv.field_size_limit(2**31 - 1)

    produtos, ingredientes, aditivos, excluidos = [], [], [], []
    por_categoria = {c: 0 for c in CATEGORIAS}
    lidos = brasileiros = 0
    print(f"Lendo {arquivo} (alguns minutos)...")
    with gzip.open(arquivo, "rt", encoding="utf-8", errors="replace", newline="") as f:
        leitor = csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        for linha in leitor:
            lidos += 1
            if lidos % 500_000 == 0:
                print(f"  {lidos:,} produtos lidos; {len(produtos)} mantidos".replace(",", "."))
            if PAIS not in tags(linha.get("countries_tags")):
                continue
            brasileiros += 1
            cats = tags(linha.get("categories_tags"))
            encontradas = [c for c in CATEGORIAS if c in cats]
            if not encontradas:
                continue
            codigo = linha.get("code")
            nome = linha.get("product_name_pt") or linha.get("product_name")
            motivo = set(cats) & EXCLUIR_CATEGORIAS
            if motivo and not (set(cats) & MANTER_SE_TIVER):
                excluidos.append({"codigo_barras": codigo, "nome": nome,
                                  "categoria_busca": encontradas[0],
                                  "motivo": ", ".join(sorted(motivo))})
                continue
            categoria = encontradas[0]
            if PRODUTOS_POR_CATEGORIA and por_categoria[categoria] >= PRODUTOS_POR_CATEGORIA:
                continue
            por_categoria[categoria] += 1

            texto = linha.get("ingredients_text_pt") or linha.get("ingredients_text")
            tem_ing = bool(texto and texto.strip())
            lista_aditivos = tags(linha.get("additives_tags"))
            produtos.append({
                "codigo_barras": codigo,
                "categoria_busca": categoria,
                "nome": nome,
                "tipo_pelo_nome": tipo_pelo_nome(nome),
                "marca": linha.get("brands"),
                "quantidade": linha.get("quantity"),
                "categorias": ", ".join(cats),
                "selos": ", ".join(tags(linha.get("labels_tags"))),
                "ingredientes_texto": texto,
                "tem_ingredientes": tem_ing,
                "n_aditivos": len(lista_aditivos) if tem_ing else "",
                "prefixo_gs1_brasil": str(codigo or "").startswith(("789", "790")),
                "rotulo_em_portugues": (linha.get("lang") or linha.get("lc") or "") == "pt",
                "energia_kcal_100g": numero(linha.get("energy-kcal_100g")),
                "proteina_100g": numero(linha.get("proteins_100g")),
                "gordura_100g": numero(linha.get("fat_100g")),
                "acucares_100g": numero(linha.get("sugars_100g")),
                "fibra_100g": numero(linha.get("fiber_100g")),
                "grupo_nova": linha.get("nova_group"),
                "fonte": "Open Food Facts contributors (ODbL)",
                "link_fonte": f"https://world.openfoodfacts.org/product/{codigo}",
                "data_extracao": consulta,
            })
            for ordem, ing in enumerate(separar_ingredientes(texto), start=1):
                ingredientes.append({
                    "codigo_barras": codigo,
                    "ordem_no_rotulo": ordem,
                    "ingrediente_texto": ing,
                    "ingrediente_padronizado": "",
                    "percentual_declarado": percentual_declarado(ing),
                    "percentual_estimado_off": "",  # não existe no arquivo CSV
                })
            for tag in lista_aditivos:
                nome_adit, funcao = nome_aditivo(tag)
                aditivos.append({"codigo_barras": codigo,
                                 "codigo_aditivo": tag.split(":")[-1].upper(),
                                 "nome": nome_adit, "funcao": funcao})

    # ---- salvar (mesmas colunas do off.py)
    col_prod = list(produtos[0].keys()) if produtos else ["codigo_barras"]
    salvar_csv(os.path.join(PASTA, "produtos.csv"), produtos, col_prod)
    salvar_csv(os.path.join(PASTA, "ingredientes.csv"), ingredientes,
               ["codigo_barras", "ordem_no_rotulo", "ingrediente_texto", "ingrediente_padronizado",
                "percentual_declarado", "percentual_estimado_off"])
    salvar_csv(os.path.join(PASTA, "aditivos.csv"), aditivos,
               ["codigo_barras", "codigo_aditivo", "nome", "funcao"])
    salvar_csv(os.path.join(PASTA, "produtos_excluidos.csv"), excluidos,
               ["codigo_barras", "nome", "categoria_busca", "motivo"])

    # ---- resumo
    sem_ing = sum(1 for p in produtos if not p["tem_ingredientes"])
    com_pct = sum(1 for i in ingredientes if i["percentual_declarado"] is not None)
    por_tipo, contagem = {}, {}
    for p in produtos:
        por_tipo[p["tipo_pelo_nome"]] = por_tipo.get(p["tipo_pelo_nome"], 0) + 1
    for a in aditivos:
        chave = f"{a['codigo_aditivo']} {a['nome']}".strip()
        contagem[chave] = contagem.get(chave, 0) + 1
    sem_traducao = sorted({a["codigo_aditivo"] for a in aditivos if not a["nome"]})
    resumo = [
        f"Extração pelo arquivo completo do OFF em {date.today().isoformat()}",
        f"Arquivo: {os.path.basename(arquivo)} (baixado em {consulta})",
        "",
        f"Produtos lidos no arquivo: {lidos}",
        f"Produtos do Brasil: {brasileiros}",
        f"Produtos do Brasil nas categorias da Frente B (mantidos): {len(produtos)}",
        f"Excluídos ({', '.join(sorted(EXCLUIR_CATEGORIAS))}): {len(excluidos)}",
        "",
        "Mantidos por categoria (cada produto conta na primeira categoria da lista em que aparece):",
    ] + [f"  {k}: {v}" for k, v in por_categoria.items()] + [
        "",
        "Mantidos por tipo deduzido do nome (indicativo):",
    ] + [f"  {k}: {v}" for k, v in sorted(por_tipo.items(), key=lambda x: -x[1])] + [
        "",
        f"Produtos sem lista de ingredientes: {sem_ing} "
        f"({100 * sem_ing / max(1, len(produtos)):.0f}%)",
        f"Produtos sem prefixo GS1 Brasil (possivelmente importados): "
        f"{sum(1 for p in produtos if not p['prefixo_gs1_brasil'])}",
        f"Ingredientes (separados pelo script): {len(ingredientes)} "
        f"(com percentual escrito no rótulo: {com_pct})",
        f"Aditivos encontrados: {len(aditivos)}",
        "Aditivos sem tradução no dicionário: " + (", ".join(sem_traducao) or "nenhum"),
        "",
        "Aditivos mais frequentes:",
    ] + [f"  {k}: {v}" for k, v in sorted(contagem.items(), key=lambda x: -x[1])[:15]]
    with open(os.path.join(PASTA, "resumo.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(resumo))
    print("\n".join(resumo))
    print(f"\nArquivos salvos em: {PASTA}")
    print("Próximo passo: python scripts/gerar_json/formulacoes.py")


if __name__ == "__main__":
    main()
