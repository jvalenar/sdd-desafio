"""Montagem e serialização da saída (spec 4.2, RN-011, RN-013)."""

from __future__ import annotations

import json
from decimal import Decimal

from .entrada import Entrada
from .motor import APROVADO, PARCIAL, RECUSADO, ZERO, Avaliacao
from .politica import Politica


def _num(v: Decimal) -> float | int:
    # Decimal já quantizado (≤ 2 casas) → float de representação curta e exata.
    return float(v)


def _item(a: Avaliacao) -> dict:
    d = a.despesa
    return {
        "id": d.id,
        "data": d.data.isoformat(),
        "categoria": a.categoria,
        "moeda": a.moeda,                                                        # RN-017
        "taxa_cambio": None if a.taxa_cambio is None else _num(a.taxa_cambio),
        "data_cotacao": None if a.data_cotacao is None else a.data_cotacao.isoformat(),
        "valor_informado": _num(d.valor_informado),
        "valor_solicitado": _num(a.valor_solicitado),
        "valor_reembolsavel": _num(a.valor_reembolsavel),
        "valor_glosado": _num(a.valor_glosado),
        "status": a.status,
        "motivo": a.motivo,
        "justificativa": a.justificativa,
        "limite_diario": None if a.limite_diario is None else _num(a.limite_diario),
        "em_viagem": a.em_viagem,
        "duplicata_de": a.duplicata_de,
        "observacoes": list(a.observacoes),
    }


def _resumo(avaliacoes: list[Avaliacao]) -> dict:  # RN-011
    solicitado = sum((a.valor_solicitado for a in avaliacoes if a.valor_solicitado > ZERO), ZERO)
    reembolsavel = sum((a.valor_reembolsavel for a in avaliacoes), ZERO)
    contar = lambda s: sum(1 for a in avaliacoes if a.status == s)
    return {
        "quantidade_itens": len(avaliacoes),
        "aprovados": contar(APROVADO),
        "parciais": contar(PARCIAL),
        "recusados": contar(RECUSADO),
        "total_solicitado": _num(solicitado),
        "total_reembolsavel": _num(reembolsavel),
        "total_glosado": _num(solicitado - reembolsavel),
    }


def montar(entrada: Entrada, avaliacoes: list[Avaliacao], politica: Politica) -> dict:
    return {
        "politica": politica.versao,
        "centro_custo_aplicado": politica.centro_custo_aplicado,                 # RN-016
        "colaborador": entrada.colaborador,
        "periodo": entrada.periodo.bruto,
        "itens": [_item(a) for a in avaliacoes],
        "resumo": _resumo(avaliacoes),
    }


def _padrao(o):
    if isinstance(o, Decimal):  # números ecoados de colaborador/periodo
        return int(o) if o == o.to_integral_value() else float(o)
    raise TypeError(type(o))


def serializar(saida: dict) -> str:  # RN-013: determinístico
    return json.dumps(saida, ensure_ascii=False, indent=2, default=_padrao) + "\n"
