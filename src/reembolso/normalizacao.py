"""Normalização de valor e categoria (RN-001, RN-002)."""

from __future__ import annotations

import re
import unicodedata
from decimal import ROUND_HALF_UP, Decimal

CENTAVO = Decimal("0.01")


def arredondar(valor: Decimal) -> Decimal:
    """RN-001: 2 casas, meio para cima."""
    return valor.quantize(CENTAVO, rounding=ROUND_HALF_UP)


def normalizar_categoria(texto: str) -> str:
    """RN-002: sem caixa, sem acento, pontas aparadas; espaço/hífen internos → '_'."""
    sem_acento = "".join(
        c for c in unicodedata.normalize("NFKD", texto) if not unicodedata.combining(c)
    )
    return re.sub(r"[\s\-]+", "_", sem_acento.strip().casefold())


def normalizar_fornecedor(texto: str) -> str:
    """RN-006: fornecedor comparado sem caixa e com pontas aparadas."""
    return texto.strip().casefold()


_POR_EXTENSO = {"um": 1, "uma": 1, "dois": 2, "duas": 2, "tres": 3, "quatro": 4,
                "cinco": 5, "seis": 6, "sete": 7, "oito": 8, "nove": 9, "dez": 10}
_DIARIAS = re.compile(
    r"\b(\d+|" + "|".join(_POR_EXTENSO) + r")\s*(?:diarias?|noites?|pernoites?)\b")


def diarias_da_descricao(texto: str | None) -> int | None:
    """RN-015: primeiro 'N diária(s)/noite(s)/pernoite(s)' da descrição; None se ausente ou 0."""
    if not texto:
        return None
    limpo = "".join(c for c in unicodedata.normalize("NFKD", texto)
                    if not unicodedata.combining(c)).casefold()
    m = _DIARIAS.search(limpo)
    if not m:
        return None
    n = _POR_EXTENSO.get(m.group(1)) or int(m.group(1))
    return n if n > 0 else None
