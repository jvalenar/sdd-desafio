"""Leitura e validação da entrada (spec 4.1, RN-014)."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Any


class EntradaInvalida(Exception):
    """Entrada estruturalmente inválida — RN-014."""


@dataclass(frozen=True)
class Despesa:
    posicao: int
    id: str
    data: date
    categoria_informada: str
    descricao: str | None
    fornecedor: str
    valor_informado: Decimal
    tem_nota_fiscal: bool
    moeda: str = "BRL"                 # RN-017: ausente = BRL


@dataclass(frozen=True)
class Periodo:
    inicio: date
    fim: date
    bruto: dict


@dataclass(frozen=True)
class Entrada:
    colaborador: dict
    periodo: Periodo
    despesas: list[Despesa]


def _exigir(obj: dict, campo: str, tipo: type | tuple, onde: str) -> Any:
    if not isinstance(obj, dict) or campo not in obj or obj[campo] is None:
        raise EntradaInvalida(f"{onde}: campo obrigatório ausente: '{campo}'")
    valor = obj[campo]
    # bool é subclasse de int: não aceitar true/false como número.
    if tipo is Decimal and (isinstance(valor, bool) or not isinstance(valor, Decimal)):
        raise EntradaInvalida(f"{onde}: campo '{campo}' deve ser número")
    if tipo is not Decimal and not isinstance(valor, tipo):
        nome = tipo.__name__ if isinstance(tipo, type) else "/".join(t.__name__ for t in tipo)
        raise EntradaInvalida(f"{onde}: campo '{campo}' deve ser do tipo {nome}")
    return valor


def _data(texto: str, campo: str, onde: str) -> date:
    try:
        return date.fromisoformat(texto)
    except ValueError:
        raise EntradaInvalida(f"{onde}: campo '{campo}' não é uma data válida AAAA-MM-DD: {texto!r}")


def carregar_dict(bruto: Any) -> Entrada:
    """Valida um objeto já decodificado (números como Decimal)."""
    if not isinstance(bruto, dict):
        raise EntradaInvalida("raiz: a entrada deve ser um objeto JSON")

    colaborador = _exigir(bruto, "colaborador", dict, "raiz")
    _exigir(colaborador, "id", str, "colaborador")
    _exigir(colaborador, "nome", str, "colaborador")

    per = _exigir(bruto, "periodo", dict, "raiz")
    inicio = _data(_exigir(per, "inicio", str, "periodo"), "inicio", "periodo")
    fim = _data(_exigir(per, "fim", str, "periodo"), "fim", "periodo")
    if inicio > fim:
        raise EntradaInvalida(f"periodo: 'inicio' ({inicio}) é posterior a 'fim' ({fim})")

    lista = _exigir(bruto, "despesas", list, "raiz")
    despesas: list[Despesa] = []
    for i, d in enumerate(lista):
        onde = f"despesa[{i}]"
        if isinstance(d, dict) and isinstance(d.get("id"), str):
            onde = f"despesa '{d['id']}' (posição {i})"
        if not isinstance(d, dict):
            raise EntradaInvalida(f"{onde}: deve ser um objeto")
        id_ = _exigir(d, "id", str, onde)
        data_ = _data(_exigir(d, "data", str, onde), "data", onde)
        categoria = _exigir(d, "categoria", str, onde)
        fornecedor = _exigir(d, "fornecedor", str, onde)
        valor = _exigir(d, "valor", Decimal, onde)
        nf = _exigir(d, "tem_nota_fiscal", bool, onde)
        descricao = d.get("descricao")
        if descricao is not None and not isinstance(descricao, str):
            raise EntradaInvalida(f"{onde}: campo 'descricao' deve ser do tipo str")
        moeda = d.get("moeda")                                   # RN-017 / AMB-028
        if moeda is None:
            moeda = "BRL"
        elif not isinstance(moeda, str) or not moeda.strip():
            raise EntradaInvalida(f"{onde}: campo 'moeda' deve ser texto não vazio (ISO 4217)")
        despesas.append(Despesa(i, id_, data_, categoria, descricao, fornecedor, valor, nf,
                                moeda.strip().upper()))

    return Entrada(colaborador=colaborador, periodo=Periodo(inicio, fim, per), despesas=despesas)


def carregar_texto(texto: str) -> Entrada:
    try:
        bruto = json.loads(texto, parse_float=Decimal, parse_int=Decimal)
    except json.JSONDecodeError as e:
        raise EntradaInvalida(f"JSON malformado: {e}")
    return carregar_dict(bruto)


def carregar_arquivo(caminho: str | Path) -> Entrada:
    try:
        texto = Path(caminho).read_text(encoding="utf-8")
    except OSError as e:
        raise EntradaInvalida(f"não foi possível ler '{caminho}': {e}")
    return carregar_texto(texto)
