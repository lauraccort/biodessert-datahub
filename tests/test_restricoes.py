"""Testes das restrições alimentares (ingredientes e formulações).

Rodar a partir da raiz do repositório:
    python -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from fastapi.testclient import TestClient  # noqa: E402

from app import restricoes as R  # noqa: E402
from app.dados import INGREDIENTES  # noqa: E402
from app.main import app  # noqa: E402

cliente = TestClient(app)


def _restr(origem, alerg, gluten="não", lactose=False, adv=()):
    return {"origem_animal": origem,
            "alergenicos": None if alerg is None else [{"nome": a} for a in alerg],
            "contem_gluten": gluten, "lactose": {"contem_lactose": lactose},
            "advertencias": list(adv)}


CADASTRO_FALSO = {
    "X-LEITE": _restr("leite", ["leite"], lactose=True),
    "X-ACUCAR": _restr("não", []),
    "X-AROMA": _restr("a pesquisar", None, gluten="a pesquisar", lactose=None),
    "X-ASPARTAME": _restr("não", [], adv=[R.FENILALANINA]),
}


def ing(texto, id_=None, quantidade=None, metodo="texto igual ao termo"):
    lig = ({"ingredientes": [{"id": id_}], "metodo": metodo} if id_
           else {"ingredientes": [], "metodo": "sem correspondência"})
    return {"texto": texto, "quantidade": quantidade, "ligacao": lig}


class TestPalavras(unittest.TestCase):
    def test_leite_de_coco_nao_e_leite(self):
        origens, alerg = R.palavras_no_texto("Leite de coco")
        self.assertNotIn("leite", origens)
        self.assertNotIn("leite", alerg)

    def test_pasta_de_amendoim(self):
        self.assertEqual(R.palavras_no_texto("pasta de amendoim"), (set(), {"amendoim"}))

    def test_soro_de_leite(self):
        self.assertEqual(R.palavras_no_texto("soro de leite em pó")[0], {"leite"})


@mock.patch.object(R, "POR_INGREDIENTE", CADASTRO_FALSO)
class TestFormulacao(unittest.TestCase):
    def test_vegana_so_com_todos_conhecidos(self):
        r = R.da_formulacao({"ingredientes": [ing("açúcar", "X-ACUCAR")]})
        self.assertEqual(r["vegano"]["valor"], "sim")
        r = R.da_formulacao({"ingredientes": [ing("açúcar", "X-ACUCAR"), ing("aroma", "X-AROMA")]})
        self.assertEqual(r["vegano"]["valor"], "não determinado")
        self.assertFalse(r["alergenicos"]["lista_completa"])

    def test_com_leite_nao_e_vegana(self):
        r = R.da_formulacao({"ingredientes": [ing("leite", "X-LEITE"), ing("aroma", "X-AROMA")]})
        self.assertEqual(r["vegano"]["valor"], "não")
        self.assertEqual(r["ovolactovegetariano"]["valor"], "não determinado")
        self.assertIn("leite", r["alergenicos"]["identificados"])
        self.assertEqual(r["contem_lactose"]["valor"], "sim")

    def test_quantidade_zero_e_ignorada(self):
        r = R.da_formulacao({"ingredientes": [ing("açúcar", "X-ACUCAR"),
                                              ing("leite", "X-LEITE", quantidade=0)]})
        self.assertEqual(r["vegano"]["valor"], "sim")

    def test_texto_sem_ligacao_acha_leite_pelas_palavras(self):
        r = R.da_formulacao({"ingredientes": [ing("leite integral")]})
        self.assertEqual(r["vegano"]["valor"], "não")
        self.assertFalse(r["alergenicos"]["lista_completa"])

    def test_composto_nao_conclui_vegano(self):
        r = R.da_formulacao({"ingredientes": [
            ing("água de coco; polpa de coco; ágar", "X-ACUCAR",
                metodo="citado dentro de ingrediente composto")]})
        self.assertEqual(r["vegano"]["valor"], "não determinado")

    def test_selo_do_rotulo_vale_mais(self):
        r = R.da_formulacao({"ingredientes": [ing("aroma", "X-AROMA")],
                             "selos_rotulo": ["en:no-gluten", "en:contains-gmos",
                                              "en:contains-soy"]})
        self.assertEqual(r["contem_gluten"]["valor"], "não")
        self.assertTrue(r["contem_gluten"]["base"].startswith("rótulo"))
        self.assertEqual(r["transgenico"]["valor"], "sim")
        self.assertIn("soja", r["alergenicos"]["declarados_no_rotulo"])

    def test_transgenico_sem_selo_nao_informado(self):
        r = R.da_formulacao({"ingredientes": [ing("açúcar", "X-ACUCAR")]})
        self.assertEqual(r["transgenico"]["valor"], "não informado")

    def test_advertencia_por_aditivo_e_por_ingrediente(self):
        r = R.da_formulacao({"ingredientes": [ing("adoçante", "X-ASPARTAME")],
                             "aditivos": [{"codigo": "en:e420"}]})
        self.assertIn(R.FENILALANINA, r["advertencias"])
        self.assertIn(R.LAXATIVO, r["advertencias"])


@unittest.skipUnless(R.POR_INGREDIENTE, "restricoes.json não gerado")
class TestAPIRestricoes(unittest.TestCase):
    def test_ingredientes_tem_restricoes(self):
        self.assertTrue(all("restricoes" in i for i in INGREDIENTES))

    def test_filtro_vegano(self):
        r = cliente.get("/ingredientes", params={"vegano": "sim"}).json()
        self.assertGreater(r["total"], 0)
        self.assertTrue(all(i["restricoes"]["vegano"] == "sim" for i in r["ingredientes"]))

    def test_sem_alergenico_exige_lista_pesquisada(self):
        r = cliente.get("/ingredientes", params={"sem_alergenico": "leite"}).json()
        for i in r["ingredientes"]:
            self.assertIsNotNone(i["restricoes"]["alergenicos"])
            self.assertTrue(all(a["nome"] != "leite" for a in i["restricoes"]["alergenicos"]))

    def test_filtro_formulacoes_e_resumo(self):
        r = cliente.get("/formulacoes", params={"vegano": "não", "limite": 5}).json()
        self.assertTrue(all(f["restricoes"]["vegano"]["valor"] == "não" for f in r["formulacoes"]))
        resumo = cliente.get("/restricoes", params={"a_conferir": True})
        self.assertEqual(resumo.status_code, 200)
        self.assertIn("criterios", resumo.json())


if __name__ == "__main__":
    unittest.main()
