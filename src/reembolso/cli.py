"""Interface fixa: reembolso calcular --input despesas.json --output resultado.json"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import saida
from .entrada import EntradaInvalida, carregar_arquivo
from .motor import avaliar

SAIDA_OK = 0
SAIDA_ENTRADA_INVALIDA = 2  # RN-014


def calcular(caminho_entrada: str, caminho_saida: str) -> int:
    try:
        entrada = carregar_arquivo(caminho_entrada)
    except EntradaInvalida as e:
        print(f"erro: entrada inválida: {e}", file=sys.stderr)
        return SAIDA_ENTRADA_INVALIDA
    resultado = saida.montar(entrada, avaliar(entrada))
    Path(caminho_saida).write_text(saida.serializar(resultado), encoding="utf-8")
    r = resultado["resumo"]
    print(f"{r['quantidade_itens']} despesas · reembolsável R$ {r['total_reembolsavel']:.2f} "
          f"de R$ {r['total_solicitado']:.2f} → {caminho_saida}")
    return SAIDA_OK


def main(argv: list[str] | None = None) -> int:
    # No Windows a saída padrão usa cp1252, que não codifica '→' (falha vista em 28/11).
    for fluxo in (sys.stdout, sys.stderr):
        if hasattr(fluxo, "reconfigure"):
            fluxo.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(prog="reembolso",
                                     description="Motor de cálculo de reembolso (política v3)")
    sub = parser.add_subparsers(dest="comando", required=True)
    calc = sub.add_parser("calcular", help="avalia as despesas de um JSON de entrada")
    calc.add_argument("--input", required=True, help="arquivo JSON de despesas")
    calc.add_argument("--output", required=True, help="arquivo JSON de resultado")
    args = parser.parse_args(argv)
    return calcular(args.input, args.output)


if __name__ == "__main__":
    sys.exit(main())
