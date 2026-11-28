"""Arquivo de câmbio (spec 4.5) e busca da cotação (RN-017, AMB-024, AMB-025)."""

from __future__ import annotations

import bisect
import json
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from pathlib import Path

from .entrada import EntradaInvalida

MOEDA_BASE = "BRL"


@dataclass(frozen=True)
class Cotacao:
    taxa: Decimal      # reais por unidade da moeda
    data: date         # data da cotação usada (pode ser anterior à da despesa)


@dataclass(frozen=True)
class Cambio:
    # moeda -> lista ordenada de (data, taxa)  (DT-006)
    taxas: dict[str, list[tuple[date, Decimal]]] = field(default_factory=dict)

    def cotacao(self, moeda: str, quando: date) -> Cotacao | None:
        """Cotação da data ou, se não houver, a mais recente antes dela (AMB-024).
        None quando a moeda não existe ou não há nenhuma cotação até a data (AMB-025)."""
        serie = self.taxas.get(moeda)
        if not serie:
            return None
        i = bisect.bisect_right([d for d, _ in serie], quando)
        if i == 0:
            return None
        d, taxa = serie[i - 1]
        return Cotacao(taxa=taxa, data=d)


def _erro(origem: str, msg: str) -> EntradaInvalida:
    return EntradaInvalida(f"arquivo de câmbio '{origem}': {msg}")


def carregar_texto(texto: str, origem: str = "<texto>") -> Cambio:
    try:
        bruto = json.loads(texto, parse_float=Decimal, parse_int=Decimal)
    except json.JSONDecodeError as e:
        raise _erro(origem, f"JSON malformado: {e}")
    if not isinstance(bruto, dict):
        raise _erro(origem, "a raiz deve ser um objeto JSON")
    if bruto.get("moeda_base") != MOEDA_BASE:
        raise _erro(origem, "campo 'moeda_base' deve ser 'BRL'")
    taxas = bruto.get("taxas")
    if not isinstance(taxas, dict):
        raise _erro(origem, "campo 'taxas' ausente ou não é um objeto")
    series: dict[str, list[tuple[date, Decimal]]] = {}
    for texto_data, por_moeda in taxas.items():
        try:
            dia = date.fromisoformat(texto_data)
        except ValueError:
            raise _erro(origem, f"data inválida em 'taxas': {texto_data!r}")
        if not isinstance(por_moeda, dict):
            raise _erro(origem, f"taxas.{texto_data}: deve ser um objeto de moedas")
        for moeda, taxa in por_moeda.items():
            if isinstance(taxa, bool) or not isinstance(taxa, Decimal) or taxa <= 0:
                raise _erro(origem, f"taxas.{texto_data}.{moeda}: taxa deve ser número maior que zero")
            series.setdefault(moeda.strip().upper(), []).append((dia, taxa))
    return Cambio({m: sorted(s) for m, s in series.items()})


def carregar_arquivo(caminho: str | Path) -> Cambio:
    try:
        texto = Path(caminho).read_text(encoding="utf-8")
    except OSError as e:
        raise _erro(str(caminho), f"não foi possível ler: {e}")
    return carregar_texto(texto, str(caminho))
