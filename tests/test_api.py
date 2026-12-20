"""Testes da API com dados fictícios mínimos (não dependem das extrações reais).

Rodar a partir da raiz do repositório:
    python -m unittest discover -s tests -v
"""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

PASTA = Path(tempfile.mkdtemp())
INGREDIENTES = {
    "descricao": "teste", "gerado_em": "2026-01-01", "regra_de_juncao": "teste",
    "ingredientes": [{
        "id": "ING-0001", "nome": "Morango", "categoria": "fruta",
        "descricao_original": "Strawberries, raw", "base_composicao": "100 g",
        "composicao": [
            {"componente": "Vitamin C, total ascorbic acid", "valor": 59.6, "unidade": "MG"},
            {"componente": "Calcium, Ca", "valor": 16.9, "unidade": "MG"}],
        "fontes": [{"base": "FoodData Central (USDA)", "conjunto": "Foundation"}]}],
}
FORMULACOES = {
    "gerado_em": "2026-01-01", "resumo": {}, "formulacoes": [
        {"id": "FORM-OFF-1", "nome": "Pudim de leite", "marca": "Marca A", "tipo_produto": "sobremesa láctea",
         "tipo_fonte": "produto comercial", "base": "Open Food Facts", "nivel_detalhe": "qualitativo",
         "ingredientes": [{"texto": "leite", "quantidade": None}],
         "aditivos": [{"codigo": "E407", "nome": "Carragena", "funcao": "espessante/gelificante"}],
         "fontes": [{"base": "Open Food Facts"}]},
        {"id": "FORM-FDC-2", "nome": "CHOCOLATE PUDDING", "marca": "Marca B", "tipo_produto": "sobremesa láctea",
         "subtipo_produto": "pudim",
         "tipo_fonte": "produto comercial", "base": "FoodData Central (Branded)", "nivel_detalhe": "qualitativo",
         "ingredientes": [{"texto": "MILK", "quantidade": None}],
         "aditivos": [{"codigo": None, "nome": "carragena", "funcao": "espessante/gelificante"}],
         "fontes": [{"base": "FoodData Central (Branded)"}]},
        {"id": "FORM-ART-X", "nome": "Mousse com inulina", "marca": None, "tipo_produto": "sobremesa láctea",
         "subtipo_produto": "mousse",
         "tipo_fonte": "artigo científico", "base": None, "nivel_detalhe": "quantitativo",
         "ingredientes": [{"texto": "Inulina", "quantidade": 4, "funcao_no_produto": "fibra/prebiótico"}],
         "aditivos": [], "fontes": [{"tipo": "artigo", "doi": "10.0000/teste"}]},
        {"id": "FORM-OFF-9", "nome": "Iogurte sem lista", "marca": "Marca C", "tipo_produto": "leite fermentado",
         "tipo_fonte": "produto comercial", "base": "Open Food Facts",
         "nivel_detalhe": "sem lista de ingredientes",
         "ingredientes": [], "aditivos": [], "fontes": [{"base": "Open Food Facts"}]},
    ],
}
FUNCIONAIS = {
    "gerado_em": "2026-01-01", "observacao": "teste", "ingredientes_funcionais": [{
        "id": "FUN-001", "nome": "Glicosídeos de esteviol (estévia)", "sinonimos": ["estévia"],
        "categoria": "edulcorante", "ins": "960",
        "energia_kcal_por_g": {"valor": "não aplicável", "fonte": None},
        "fontes": [{"id_fonte": "F03", "referencia": "WHO/JECFA. Steviol glycosides"}]}],
}
ADITIVOS = {
    "gerado_em": "2026-01-01", "aditivos": [],
    "funcoes_para_ingredientes_ja_cadastrados": [{
        "ingrediente_cadastro": "FUN-001", "ins": "960a", "situacao_19_2": "não autorizado",
        "funcoes_19_2": [], "edulcorante_categorias": ["15.4", "15.5", "15.6", "15.7"]}],
}
(PASTA / "aditivos.json").write_text(json.dumps(ADITIVOS), encoding="utf-8")
os.environ["BIODESSERT_B_ADITIVOS"] = str(PASTA / "aditivos.json")
(PASTA / "ingredientes.json").write_text(json.dumps(INGREDIENTES), encoding="utf-8")
(PASTA / "funcionais.json").write_text(json.dumps(FUNCIONAIS), encoding="utf-8")
os.environ["BIODESSERT_B_FUNCIONAIS"] = str(PASTA / "funcionais.json")
(PASTA / "formulacoes.json").write_text(json.dumps(FORMULACOES), encoding="utf-8")
os.environ["BIODESSERT_B_INGREDIENTES"] = str(PASTA / "ingredientes.json")
os.environ["BIODESSERT_B_FORMULACOES"] = str(PASTA / "formulacoes.json")

from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402

cliente = TestClient(app)


class TestAPI(unittest.TestCase):
    def test_inicio(self):
        r = cliente.get("/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["ingredientes"]["total"], 2)
        self.assertEqual(r.json()["ingredientes"]["fichas_de_ingredientes_funcionais"]["total"], 1)
        self.assertEqual(r.json()["formulacoes"]["total"], 4)
        self.assertEqual(r.json()["formulacoes"]["com_lista_de_ingredientes"], 3)

    def test_filtro_sem_acento_e_componente(self):
        r = cliente.get("/ingredientes", params={"nome": "MORANGO", "componente": "vitamin c"})
        ing = r.json()["ingredientes"][0]
        self.assertEqual(len(ing["composicao"]), 1)
        self.assertEqual(ing["composicao"][0]["valor"], 59.6)

    def test_ingredientes_das_duas_origens(self):
        r = cliente.get("/ingredientes")
        self.assertEqual(r.json()["total"], 2)
        r = cliente.get("/ingredientes", params={"origem": "funcional"})
        self.assertEqual([i["id"] for i in r.json()["ingredientes"]], ["FUN-001"])
        r = cliente.get("/ingredientes", params={"origem": "fdc"})
        self.assertEqual([i["id"] for i in r.json()["ingredientes"]], ["ING-0001"])

    def test_ficha_por_sinonimo_ins_e_codigo(self):
        r = cliente.get("/ingredientes", params={"nome": "estevia"})
        self.assertEqual(r.json()["total"], 1)
        r = cliente.get("/ingredientes", params={"nome": "960"})
        self.assertEqual(r.json()["total"], 1)
        r = cliente.get("/ingredientes/fun-001")
        self.assertEqual(r.json()["origem"], "ficha de ingrediente funcional")
        r = cliente.get("/ingredientes", params={"componente": "calcium"})
        self.assertEqual(r.json()["total"], 2)

    def test_fontes_das_fichas(self):
        r = cliente.get("/fontes", params={"base": "jecfa"})
        self.assertEqual([f["registro_id"] for f in r.json()["fontes"]], ["FUN-001"])

    def test_interface(self):
        r = cliente.get("/interface")
        self.assertEqual(r.status_code, 200)
        self.assertIn("text/html", r.headers["content-type"])

    def test_ingrediente_inexistente(self):
        self.assertEqual(cliente.get("/ingredientes/ING-9999").status_code, 404)

    def test_formulacoes_por_nivel(self):
        r = cliente.get("/formulacoes", params={"nivel_detalhe": "quantitativo"})
        self.assertEqual([f["id"] for f in r.json()["formulacoes"]], ["FORM-ART-X"])

    def test_sem_lista_fica_de_fora_por_padrao(self):
        r = cliente.get("/formulacoes").json()
        self.assertNotIn("FORM-OFF-9", [f["id"] for f in r["formulacoes"]])
        self.assertEqual(r["ocultas_sem_lista_de_ingredientes"], 1)
        r = cliente.get("/formulacoes", params={"incluir_sem_lista": True}).json()
        self.assertIn("FORM-OFF-9", [f["id"] for f in r["formulacoes"]])
        r = cliente.get("/formulacoes", params={"nivel_detalhe": "sem lista de ingredientes"}).json()
        self.assertEqual([f["id"] for f in r["formulacoes"]], ["FORM-OFF-9"])

    def test_tipo_produto_busca_tipo_e_subtipo(self):
        r = cliente.get("/formulacoes", params={"tipo_produto": "pudim"})
        self.assertEqual([f["id"] for f in r.json()["formulacoes"]], ["FORM-FDC-2"])
        r = cliente.get("/formulacoes", params={"tipo_produto": "sobremesa lactea"})
        self.assertEqual(r.json()["total"], 3)

    def test_funcao_busca_aditivo_e_ingrediente(self):
        r = cliente.get("/formulacoes", params={"funcao": "prebiótico"})
        self.assertEqual(r.json()["total"], 1)

    def test_aditivos_junta_grafias(self):
        aditivos = cliente.get("/aditivos").json()["aditivos"]
        carragena = [a for a in aditivos if a["aditivo"].lower() == "carragena"][0]
        self.assertEqual(carragena["formulacoes"], 2)
        self.assertEqual(len(carragena["por_base"]), 2)

    def test_fontes_filtradas(self):
        r = cliente.get("/fontes", params={"base": "artigo"})
        self.assertEqual(r.json()["total"], 1)

    def test_cors_para_outras_frentes(self):
        r = cliente.get("/funcoes", headers={"Origin": "https://outra-frente.exemplo"})
        self.assertEqual(r.headers.get("access-control-allow-origin"), "*")

    # ------------------------------------------------------------ funções e qualidade
    def test_funcoes(self):
        nomes = [f["funcao"] for f in cliente.get("/funcoes").json()["funcoes"]]
        self.assertIn("adoçante", nomes)   # edulcorante da IN 211 (categorias 15.x) anexado à ficha FUN-001
        self.assertIn("prebiótico", nomes)  # descrita no artigo FORM-ART-X
        j = cliente.get("/funcoes/dulçor").json()  # termo da fonte vira a função padrão
        self.assertEqual(j["funcao"], "adoçante")
        self.assertEqual([i["id"] for i in j["ingredientes"]], ["FUN-001"])
        j = cliente.get("/funcoes/fibra").json()
        self.assertEqual(j["formulacoes"]["lista"][0]["id"], "FORM-ART-X")
        self.assertEqual(j["formulacoes"]["lista"][0]["como_se_sabe"], ["descrita no artigo"])
        self.assertEqual(cliente.get("/funcoes/voar").status_code, 404)

    def test_ingredientes_por_funcao(self):
        r = cliente.get("/ingredientes", params={"funcao": "edulcorante"}).json()
        self.assertEqual([i["id"] for i in r["ingredientes"]], ["FUN-001"])
        fontes = r["ingredientes"][0]["funcoes"][0]["fontes"]
        self.assertIn("INS 960a", fontes[0]["referencia"])

    def test_qualidade(self):
        j = cliente.get("/qualidade").json()
        self.assertIn("artigo científico", j["por_origem"])
        j = cliente.get("/qualidade/artigos").json()
        tipos = {p["tipo"] for p in j["formulacoes"][0]["pendencias"]}
        self.assertIn("campo vazio", tipos)
        self.assertEqual(cliente.get("/qualidade/ingredientes-faltantes").status_code, 200)


if __name__ == "__main__":
    unittest.main()
