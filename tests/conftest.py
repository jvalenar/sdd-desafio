"""Helpers para montar entradas curtas nos testes."""

import json
from decimal import Decimal
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
POLITICA_V4 = RAIZ / "exemplos" / "envelope" / "politica-v4.json"

PERIODO_JULHO = {"competencia": "2026-07", "inicio": "2026-07-01", "fim": "2026-07-31"}


def despesa(id="d-1", data="2026-07-10", categoria="alimentacao", valor=10,
            fornecedor="Fornecedor X", nf=True, descricao="teste"):
    return {"id": id, "data": data, "categoria": categoria, "descricao": descricao,
            "fornecedor": fornecedor, "valor": valor, "tem_nota_fiscal": nf}


def entrada_json(*despesas, periodo=None, centro_custo="CC"):
    """centro_custo="CC" não está no arquivo da v4: vale o padrão (mesmos números da v3)."""
    colaborador = {"id": "c-1", "nome": "Teste"}
    if centro_custo is not None:
        colaborador["centro_custo"] = centro_custo
    return json.dumps({
        "colaborador": colaborador,
        "periodo": periodo or PERIODO_JULHO,
        "despesas": list(despesas),
    })


@pytest.fixture
def mk():
    """mk(despesa(...), ...) -> texto JSON de entrada."""
    return entrada_json


def tabela_v4():
    from reembolso.politica import carregar_tabela_arquivo
    return carregar_tabela_arquivo(POLITICA_V4)


def _rodar(despesas, periodo, centro_custo, **extra):
    from reembolso.entrada import carregar_texto
    from reembolso.motor import avaliar as _avaliar
    from reembolso.politica import resolver
    e = carregar_texto(entrada_json(*despesas, periodo=periodo, centro_custo=centro_custo))
    politica = resolver(tabela_v4(), e.colaborador.get("centro_custo"))
    return e, politica, _avaliar(e, politica, **extra)


def avaliar(*despesas, periodo=None, centro_custo="CC", **extra):
    """Roda o motor com a política v4 real e devolve {id: Avaliacao}."""
    _, _, resultado = _rodar(despesas, periodo, centro_custo, **extra)
    return {a.despesa.id: a for a in resultado}


def saida(*despesas, periodo=None, centro_custo="CC", **extra):
    """Roda motor + montagem e devolve o dict de saída."""
    from reembolso import saida as _saida
    e, politica, resultado = _rodar(despesas, periodo, centro_custo, **extra)
    return _saida.montar(e, resultado, politica)
