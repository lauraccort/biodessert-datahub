"""Caminhos usados pela API. Podem ser trocados por variáveis de ambiente."""

import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PASTA_PROCESSADOS = RAIZ / "data" / "processed"

ARQUIVO_INGREDIENTES = Path(
    os.environ.get("BIODESSERT_B_INGREDIENTES") or PASTA_PROCESSADOS / "ingredientes_fdc.json"
)
ARQUIVO_FUNCIONAIS = Path(
    os.environ.get("BIODESSERT_B_FUNCIONAIS") or PASTA_PROCESSADOS / "ingredientes_funcionais.json"
)
ARQUIVO_FORMULACOES = Path(
    os.environ.get("BIODESSERT_B_FORMULACOES") or PASTA_PROCESSADOS / "formulacoes.json"
)
ARQUIVO_ADITIVOS = Path(
    os.environ.get("BIODESSERT_B_ADITIVOS") or PASTA_PROCESSADOS / "aditivos_ins.json"
)
ARQUIVO_RESTRICOES = Path(
    os.environ.get("BIODESSERT_B_RESTRICOES") or PASTA_PROCESSADOS / "restricoes.json"
)

# Listas curadas usadas na hora pela API
PASTA_LISTAS = RAIZ / "data" / "ingredientes"
ARQUIVO_VOCABULARIO_FUNCOES = PASTA_LISTAS / "funcoes.csv"
ARQUIVO_SINONIMOS = PASTA_LISTAS / "sinonimos.csv"
ARQUIVO_REGRAS_RESTRICOES = PASTA_LISTAS / "regras_restricoes.csv"
