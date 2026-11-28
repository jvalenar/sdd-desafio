"""Interface fixa: reembolso calcular --input despesas.json --output resultado.json
[--politica politica.json] [--cambio cambio.json]   (opcionais, AMB-029)"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import cambio as _cambio
from . import saida
from .entrada import EntradaInvalida, carregar_arquivo
from .motor import avaliar
from .politica import carregar_tabela_arquivo, resolver

RAIZ_PROJETO = Path(__file__).resolve().parents[2]
POLITICA_PADRAO = RAIZ_PROJETO / "exemplos" / "envelope" / "politica-v4.json"  # AMB-029, DT-007
CAMBIO_PADRAO = RAIZ_PROJETO / "exemplos" / "envelope" / "cambio.json"

SAIDA_OK = 0
SAIDA_ENTRADA_INVALIDA = 2  # RN-014


def calcular(caminho_entrada: str, caminho_saida: str,
             caminho_politica: str | Path = POLITICA_PADRAO,
             caminho_cambio: str | Path = CAMBIO_PADRAO) -> int:
    try:                                                     # RN-014, AMB-030
        entrada = carregar_arquivo(caminho_entrada)
        tabela = carregar_tabela_arquivo(caminho_politica)
        cambio = _cambio.carregar_arquivo(caminho_cambio)
    except EntradaInvalida as e:
        print(f"erro: entrada inválida: {e}", file=sys.stderr)
        return SAIDA_ENTRADA_INVALIDA
    politica = resolver(tabela, entrada.colaborador.get("centro_custo"))  # RN-016
    resultado = saida.montar(entrada, avaliar(entrada, politica, cambio), politica)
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
                                     description="Motor de cálculo de reembolso (política lida de arquivo)")
    sub = parser.add_subparsers(dest="comando", required=True)
    calc = sub.add_parser("calcular", help="avalia as despesas de um JSON de entrada")
    calc.add_argument("--input", required=True, help="arquivo JSON de despesas")
    calc.add_argument("--output", required=True, help="arquivo JSON de resultado")
    calc.add_argument("--politica", default=str(POLITICA_PADRAO),
                      help="arquivo JSON da política (padrão: exemplos/envelope/politica-v4.json)")
    calc.add_argument("--cambio", default=str(CAMBIO_PADRAO),
                      help="arquivo JSON de câmbio (padrão: exemplos/envelope/cambio.json)")
    args = parser.parse_args(argv)
    return calcular(args.input, args.output, args.politica, args.cambio)


if __name__ == "__main__":
    sys.exit(main())
