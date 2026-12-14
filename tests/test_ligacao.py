"""Testes da ligação ingrediente da formulação ↔ ingrediente cadastrado.

Rodar a partir da raiz do repositório:
    python -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "scripts" / "gerar_json"))

import ligacao_ingredientes as lig  # noqa: E402

LEITE_DESN = ("ING-0014", "Leite desnatado")
LEITE_PO_DESN = ("ING-0017", "Leite em pó desnatado")
CARRAGENA = ("FUN-014", "Carragena")
GUAR = ("FUN-015", "Goma guar")
XANTANA = ("FUN-016", "Goma xantana")
PECTINA = ("FUN-013", "Pectina")
REGRAS = [
    ("leite desnatado", "igual", LEITE_DESN, ""), ("skim milk", "igual", LEITE_DESN, ""),
    ("leite desnatado", "contem", LEITE_DESN, ""),
    ("leite em po desnatado", "igual", LEITE_PO_DESN, ""),
    ("leite em po desnatado", "contem", LEITE_PO_DESN, ""),
    ("carrageenan", "igual", CARRAGENA, ""), ("carragena", "contem", CARRAGENA, ""),
    ("carrageenan", "contem", CARRAGENA, ""), ("e407", "igual", CARRAGENA, ""),
    ("goma guar", "igual", GUAR, ""), ("goma guar", "contem", GUAR, ""),
    ("goma xantana", "igual", XANTANA, ""), ("goma xantana", "contem", XANTANA, ""),
    ("pectina", "contem", PECTINA, ""),
    ("leite", "igual", None, "não diz o teor de gordura"),
    ("cream", "igual", None, "teor de gordura não informado"),
]


def ids(texto, padronizado=None):
    return [i["id"] for i in lig.ligar(texto, padronizado, REGRAS)["ingredientes"]]


class TestLigacao(unittest.TestCase):
    def test_igual_ignora_maiusculas_acentos_e_organico(self):
        self.assertEqual(ids("SKIM MILK"), ["ING-0014"])
        self.assertEqual(ids("Organic Skim Milk"), ["ING-0014"])
        self.assertEqual(ids("ou leite desnatado"), ["ING-0014"])

    def test_termo_mais_longo_vence(self):
        self.assertEqual(ids("Leite em pó desnatado"), ["ING-0017"])
        self.assertEqual(ids("leite desnatado reconstituído"), ["ING-0014"])

    def test_generico_nao_liga(self):
        r = lig.ligar("Leite", None, REGRAS)
        self.assertEqual(r["ingredientes"], [])
        self.assertTrue(r["metodo"].startswith("não ligado"))

    def test_parenteses_sao_ignorados_no_contem(self):
        # o ingrediente é o creme; a carragena é só parte dele
        self.assertEqual(ids("CREAM (MILK, CARRAGEENAN)"), [])
        self.assertEqual(ids("Creme com carragena (kappa)"), ["FUN-014"])

    def test_mistura_e_varios_termos(self):
        self.assertEqual(ids("Goma guar + goma xantana (2:1)"), ["FUN-015", "FUN-016"])
        self.assertEqual(ids("espessante pectina cítrica e estabilizante goma guar"),
                         ["FUN-013", "FUN-015"])

    def test_padronizado_do_off(self):
        self.assertEqual(ids("espessante INS 407?", "en:e407"), ["FUN-014"])

    def test_sem_correspondencia(self):
        self.assertEqual(lig.ligar("sal", None, REGRAS)["metodo"], "sem correspondência")


class TestRotas(unittest.TestCase):
    def test_formulacoes_do_ingrediente(self):
        from fastapi.testclient import TestClient
        from app.main import app

        formulacoes = [
            {"id": "F1", "nome": "Pudim", "tipo_fonte": "produto comercial", "base": "Open Food Facts",
             "ingredientes": [{"texto": "carragena", "ligacao": {
                 "ingredientes": [{"id": "FUN-014", "nome": "Carragena"}],
                 "metodo": "texto igual ao termo"}}], "aditivos": []},
            {"id": "F2", "nome": "Flan", "tipo_fonte": "artigo científico", "base": None,
             "ingredientes": [{"texto": "Goma guar + carragena", "ligacao": {
                 "ingredientes": [{"id": "FUN-015", "nome": "Goma guar"},
                                  {"id": "FUN-014", "nome": "Carragena"}],
                 "metodo": "mistura"}}], "aditivos": []},
            {"id": "F3", "nome": "Sem", "tipo_fonte": "produto comercial", "base": "Open Food Facts",
             "ingredientes": [{"texto": "leite"}], "aditivos": []},
        ]
        ingredientes = [{"id": "FUN-014", "nome": "Carragena", "origem": "ficha", "fontes": []}]
        with mock.patch("app.routes.ingredientes.FORMULACOES", formulacoes), \
                mock.patch("app.routes.ingredientes.INGREDIENTES", ingredientes), \
                mock.patch("app.routes.formulacoes.FORMULACOES", formulacoes):
            cliente = TestClient(app)
            j = cliente.get("/ingredientes/fun-014/formulacoes").json()
            self.assertEqual([f["id"] for f in j["formulacoes"]], ["F1", "F2"])
            self.assertEqual(j["por_origem"], {"Open Food Facts": 1, "artigo científico": 1})
            j = cliente.get("/formulacoes", params={"ingrediente_id": "FUN-015"}).json()
            self.assertEqual([f["id"] for f in j["formulacoes"]], ["F2"])
            self.assertEqual(cliente.get("/ingredientes/ING-9/formulacoes").status_code, 404)


class TestAditivos(unittest.TestCase):
    def test_sinonimos_dos_aditivos_viram_regras(self):
        import json
        import tempfile
        dados = {"aditivos": [{"id": "ADI-202", "nome": "Sorbato de potássio", "ins": "202",
                               "sinonimos": ["potassium sorbate"]}]}
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
            json.dump(dados, f)
        with mock.patch.object(lig, "ARQ_ADITIVOS", f.name):
            cadastro = {"adi 202": ("ADI-202", "Sorbato de potássio")}
            regras = lig.regras_dos_aditivos(cadastro, {"sorbato de potassio"})
        # o nome já estava em sinonimos.csv: só o sinônimo em inglês entra
        self.assertEqual([r[0] for r in regras], ["potassium sorbate"])
        texto = "POTASSIUM SORBATE (TO MAINTAIN FRESHNESS)"
        self.assertEqual([i["id"] for i in lig.ligar(texto, None, regras)["ingredientes"]],
                         ["ADI-202"])


if __name__ == "__main__":
    unittest.main()
