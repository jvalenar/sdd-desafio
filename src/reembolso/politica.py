"""Política de reembolso lida de arquivo (spec 4.5) e resolvida por centro de custo (RN-016).

Desde a v4 nenhum número da política vive no código: limites, valor da nota e
percentual de viagem vêm do arquivo do financeiro. Ficam aqui só as decisões da
spec que o arquivo não traz (AMB-007, AMB-022).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from typing import Any

from .entrada import EntradaInvalida

CATEGORIAS_AMPLIADAS_EM_VIAGEM = frozenset({"alimentacao", "transporte_urbano"})  # AMB-007, AMB-022
CATEGORIA_QUE_CARACTERIZA_VIAGEM = "hospedagem"                                     # AMB-007
PERIODICIDADES = frozenset({"dia", "diaria"})                                       # AMB-033
PADRAO = "padrao"                                                                   # RN-016


@dataclass(frozen=True)
class Limite:
    valor: Decimal
    periodicidade: str


@dataclass(frozen=True)
class TabelaPolitica:
    """O arquivo inteiro, já validado."""
    versao: str
    padrao: dict[str, Limite]
    centros_custo: dict[str, tuple[str, dict[str, Limite]]]  # chave normalizada -> (nome, tabela)
    limiar_nota_fiscal: Decimal
    acrescimo_percentual: Decimal


@dataclass(frozen=True)
class Politica:
    """Política já resolvida para um colaborador (RN-016). O motor só conhece isto."""
    versao: str
    centro_custo_aplicado: str
    limites_diarios: dict[str, Decimal]                  # RN-008
    categorias_por_diaria: frozenset[str]                # RN-015 / AMB-033
    categorias_do_padrao: frozenset[str]                 # RN-016 / AMB-017 (LIMITE_DO_PADRAO)
    fator_viagem: Decimal                                # RN-010
    limiar_nota_fiscal: Decimal                          # RN-007
    categorias_ampliadas_em_viagem: frozenset[str] = CATEGORIAS_AMPLIADAS_EM_VIAGEM
    categoria_que_caracteriza_viagem: str = CATEGORIA_QUE_CARACTERIZA_VIAGEM

    @property
    def categorias(self) -> frozenset[str]:              # RN-004
        return frozenset(self.limites_diarios)


def normalizar_centro_custo(texto: Any) -> str | None:
    """RN-016 / AMB-018: sem espaço nas pontas, sem diferenciar maiúscula."""
    if not isinstance(texto, str) or not texto.strip():
        return None
    return texto.strip().upper()


def resolver(tabela: TabelaPolitica, centro_custo: Any) -> Politica:
    """RN-016: tabela do centro de custo mesclada com o padrão."""
    chave = normalizar_centro_custo(centro_custo)
    if chave is None or chave not in tabela.centros_custo:      # AMB-018
        nome, limites, do_padrao = PADRAO, dict(tabela.padrao), frozenset()
    else:
        nome, propria = tabela.centros_custo[chave]
        limites = dict(tabela.padrao)
        limites.update(propria)                                 # AMB-017: o que falta vem do padrão
        do_padrao = frozenset(c for c in tabela.padrao if c not in propria)
    return Politica(
        versao=tabela.versao,
        centro_custo_aplicado=nome,
        limites_diarios={c: l.valor for c, l in limites.items()},
        categorias_por_diaria=frozenset(c for c, l in limites.items() if l.periodicidade == "diaria"),
        categorias_do_padrao=do_padrao,
        fator_viagem=1 + tabela.acrescimo_percentual / 100,
        limiar_nota_fiscal=tabela.limiar_nota_fiscal,
    )


# ------------------------------------------------------------------ leitura (spec 4.5, AMB-030)
def _erro(origem: str, msg: str) -> EntradaInvalida:
    return EntradaInvalida(f"arquivo de política '{origem}': {msg}")


def _numero(obj: dict, campo: str, origem: str, onde: str) -> Decimal:
    v = obj.get(campo) if isinstance(obj, dict) else None
    if isinstance(v, bool) or not isinstance(v, Decimal):
        raise _erro(origem, f"{onde}: campo '{campo}' ausente ou não numérico")
    if v < 0:
        raise _erro(origem, f"{onde}: campo '{campo}' não pode ser negativo")
    return v


def _tabela(bruto: Any, origem: str, onde: str) -> dict[str, Limite]:
    if not isinstance(bruto, dict):
        raise _erro(origem, f"{onde}: deve ser um objeto de categorias")
    from .normalizacao import normalizar_categoria
    tabela: dict[str, Limite] = {}
    for categoria, regra in bruto.items():
        lugar = f"{onde}.{categoria}"
        valor = _numero(regra, "limite", origem, lugar)
        per = regra.get("periodicidade")
        if per not in PERIODICIDADES:
            raise _erro(origem, f"{lugar}: periodicidade {per!r} desconhecida (aceitas: dia, diaria)")
        tabela[normalizar_categoria(categoria)] = Limite(valor, per)
    return tabela


def carregar_tabela_texto(texto: str, origem: str = "<texto>") -> TabelaPolitica:
    try:
        bruto = json.loads(texto, parse_float=Decimal, parse_int=Decimal)
    except json.JSONDecodeError as e:
        raise _erro(origem, f"JSON malformado: {e}")
    if not isinstance(bruto, dict):
        raise _erro(origem, "a raiz deve ser um objeto JSON")
    versao = bruto.get("versao")
    if not isinstance(versao, str) or not versao:
        raise _erro(origem, "campo 'versao' ausente")
    if bruto.get("moeda_base") != "BRL":
        raise _erro(origem, "campo 'moeda_base' deve ser 'BRL'")
    padrao = _tabela(bruto.get("padrao"), origem, "padrao")
    ccs_brutos = bruto.get("centros_custo", {})
    if not isinstance(ccs_brutos, dict):
        raise _erro(origem, "campo 'centros_custo' deve ser um objeto")
    centros = {}
    for nome, t in ccs_brutos.items():
        chave = normalizar_centro_custo(nome)
        if chave is None:
            raise _erro(origem, "centro de custo com nome vazio")
        centros[chave] = (nome.strip(), _tabela(t, origem, f"centros_custo.{nome}"))
    return TabelaPolitica(
        versao=versao,
        padrao=padrao,
        centros_custo=centros,
        limiar_nota_fiscal=_numero(bruto, "nota_fiscal_obrigatoria_acima_de", origem, "raiz"),
        acrescimo_percentual=_numero(bruto, "acrescimo_em_viagem_percentual", origem, "raiz"),
    )


def carregar_tabela_arquivo(caminho: str | Path) -> TabelaPolitica:
    try:
        texto = Path(caminho).read_text(encoding="utf-8")
    except OSError as e:
        raise _erro(str(caminho), f"não foi possível ler: {e}")
    return carregar_tabela_texto(texto, str(caminho))
