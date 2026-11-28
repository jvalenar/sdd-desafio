"""Helpers para montar entradas curtas nos testes."""

import json
from decimal import Decimal

import pytest

PERIODO_JULHO = {"competencia": "2026-07", "inicio": "2026-07-01", "fim": "2026-07-31"}


def despesa(id="d-1", data="2026-07-10", categoria="alimentacao", valor=10,
            fornecedor="Fornecedor X", nf=True, descricao="teste"):
    return {"id": id, "data": data, "categoria": categoria, "descricao": descricao,
            "fornecedor": fornecedor, "valor": valor, "tem_nota_fiscal": nf}


def entrada_json(*despesas, periodo=None):
    return json.dumps({
        "colaborador": {"id": "c-1", "nome": "Teste", "centro_custo": "CC"},
        "periodo": periodo or PERIODO_JULHO,
        "despesas": list(despesas),
    })


@pytest.fixture
def mk():
    """mk(despesa(...), ...) -> texto JSON de entrada."""
    return entrada_json


def avaliar(*despesas, periodo=None):
    """Roda o motor e devolve {id: Avaliacao}."""
    from reembolso.entrada import carregar_texto
    from reembolso.motor import avaliar as _avaliar
    resultado = _avaliar(carregar_texto(entrada_json(*despesas, periodo=periodo)))
    return {a.despesa.id: a for a in resultado}


def saida(*despesas, periodo=None):
    """Roda motor + montagem e devolve o dict de saída."""
    from reembolso.entrada import carregar_texto
    from reembolso.motor import avaliar as _avaliar
    from reembolso import saida as _saida
    e = carregar_texto(entrada_json(*despesas, periodo=periodo))
    return _saida.montar(e, _avaliar(e))
