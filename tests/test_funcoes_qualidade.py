"""Testes das regras de padronização de funções e das verificações de qualidade.

Rodar a partir da raiz do repositório:
    python -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from app.funcoes import padronizar  # noqa: E402
from app.qualidade import CONFERIR, INFORMATIVO, pendencias_do_artigo  # noqa: E402


def artigo(ingredientes, resultados=(), limitacoes=None):
    return {"id": "FORM-ART-T", "tipo_fonte": "artigo científico", "ingredientes": ingredientes,
            "resultados": list(resultados),
            "processamento": {"ph": "não informado", "temperatura_e_tempo": "90 °C",
                              "armazenamento": "4 °C", "etapas": "1. mistura"},
            "probiotico": {"cepa": "não se aplica"},
            "curadoria": {"extraido_por": "Maria Luiza", "limitacoes": limitacoes},
            "fontes": [{"doi": "10.0/x", "link": "https://x", "pagina_tabela": "Tab. 1",
                        "data_consulta": "2026-12-12"}]}


def linha(texto, q, funcao="espessante"):
    return {"texto": texto, "quantidade": q, "unidade": "% (m/m)", "funcao_no_produto": funcao,
            "ligacao": {"ingredientes": [{"id": "X", "nome": texto}]}}


class TestPadronizar(unittest.TestCase):
    def test_divide_e_ignora_anotacao(self):
        self.assertEqual(padronizar("fibra/prebiótico; substitui parte do amido"),
                         ["fibra", "prebiótico"])

    def test_virgula_e_conjuncao(self):
        self.assertEqual(padronizar("aroma, sabor e cor; antioxidante"),
                         ["aromatizante", "sabor", "corante", "antioxidante"])

    def test_sinonimos_viram_a_mesma_funcao(self):
        self.assertEqual(padronizar("dulçor"), ["adoçante"])
        self.assertEqual(padronizar("edulcorante"), ["adoçante"])
        self.assertEqual(padronizar("espessantes"), ["espessante"])

    def test_texto_inteiro_tem_preferencia(self):
        self.assertEqual(padronizar("substituto parcial de gordura e açúcar"),
                         ["substituto de gordura", "substituto de açúcar"])

    def test_vazio(self):
        self.assertEqual(padronizar(None), [])


class TestQualidadeArtigo(unittest.TestCase):
    def tipos(self, f, nivel=None):
        return [p["tipo"] for p in pendencias_do_artigo(f) if nivel is None or p["nivel"] == nivel]

    def test_soma_100_sem_pendencia(self):
        f = artigo([linha("Leite", 90, "base láctea"), linha("Amido", 10)])
        self.assertEqual(self.tipos(f, CONFERIR), [])

    def test_soma_diferente_de_100(self):
        f = artigo([linha("Leite", 80, "base láctea"), linha("Amido", 9.3)])
        self.assertEqual(self.tipos(f, CONFERIR), ["soma das quantidades"])

    def test_soma_explicada_nas_limitacoes(self):
        f = artigo([linha("Leite", 80, "base láctea"), linha("Amido", 9.3)],
                   limitacoes="Os percentuais somam 89,3%; o artigo não informa o restante.")
        self.assertEqual(self.tipos(f, CONFERIR), [])
        self.assertIn("soma das quantidades", self.tipos(f, INFORMATIVO))

    def test_quantidade_zero(self):
        f = artigo([linha("Leite", 100, "base láctea"), linha("Mel", 0, "edulcorante")])
        self.assertEqual(self.tipos(f, CONFERIR), ["quantidade zero"])

    def test_zero_em_escala_log(self):
        f = artigo([linha("Leite", 100, "base láctea")],
                   [{"propriedade": "viabilidade", "valor": "0", "unidade": "log UFC/g"}])
        self.assertEqual(self.tipos(f, CONFERIR), ["valor zero em escala log"])

    def test_campo_vazio_e_nao_informado(self):
        f = artigo([linha("Leite", 100, "base láctea")])
        f["processamento"]["armazenamento"] = None
        self.assertIn("campo vazio", self.tipos(f))
        self.assertIn("não informado pela fonte", self.tipos(f, INFORMATIVO))


if __name__ == "__main__":
    unittest.main()
