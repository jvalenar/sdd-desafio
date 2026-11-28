"""Política de Reembolso v3 representada como dados (plan.md §4).

Nenhum número da política deve aparecer fora deste arquivo.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal


@dataclass(frozen=True)
class Politica:
    versao: str
    limites_diarios: dict[str, Decimal]                  # RN-008
    fator_viagem: Decimal                                # RN-010
    categorias_ampliadas_em_viagem: frozenset[str]       # RN-010 / AMB-007
    categoria_que_caracteriza_viagem: str                # RN-010 / AMB-007
    categoria_com_limite_por_diaria: str                 # RN-015 / AMB-010
    limiar_nota_fiscal: Decimal                          # RN-007 / AMB-004

    @property
    def categorias(self) -> frozenset[str]:              # RN-004
        return frozenset(self.limites_diarios)


POLITICA_V3 = Politica(
    versao="v3",
    limites_diarios={
        "alimentacao": Decimal("60.00"),
        "transporte_urbano": Decimal("80.00"),
        "hospedagem": Decimal("250.00"),
    },
    fator_viagem=Decimal("1.5"),
    categorias_ampliadas_em_viagem=frozenset({"alimentacao", "transporte_urbano"}),
    categoria_que_caracteriza_viagem="hospedagem",
    categoria_com_limite_por_diaria="hospedagem",
    limiar_nota_fiscal=Decimal("100.00"),
)
