"""Interface de linha de comando do LicitaAlerta.

Exemplos:
    python -m licita_alerta --exemplo --palavras merenda,alimentos --uf PE
    python -m licita_alerta --palavras informatica,computadores --uf PE --valor-maximo 200000
"""

from __future__ import annotations

import argparse
import sys
from datetime import date, timedelta
from pathlib import Path

from .alerta import gerar_alertas
from .filtro import filtrar
from .fontes import buscar_pncp, carregar_exemplo
from .modelos import PerfilEmpresa

EXEMPLO_PADRAO = Path(__file__).resolve().parent.parent / "examples" / "licitacoes-exemplo.json"


def montar_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="licita-alerta",
        description="Alerta pequenas empresas sobre licitações públicas do ramo delas.",
    )
    parser.add_argument(
        "--palavras",
        required=True,
        help="Palavras-chave do ramo, separadas por vírgula (ex.: merenda,alimentos)",
    )
    parser.add_argument("--empresa", default="Minha empresa", help="Nome da empresa")
    parser.add_argument("--municipio", default="", help="Município da empresa (bônus de relevância)")
    parser.add_argument("--uf", default="", help="UF da empresa (ex.: PE)")
    parser.add_argument(
        "--valor-maximo",
        type=float,
        default=None,
        help="Ignora licitações acima deste valor estimado (em reais)",
    )
    parser.add_argument(
        "--exemplo",
        action="store_true",
        help="Usa as licitações fictícias de examples/ (funciona offline)",
    )
    parser.add_argument(
        "--arquivo",
        default="",
        help="Arquivo JSON próprio com licitações (mesmo formato de examples/)",
    )
    parser.add_argument(
        "--dias",
        type=int,
        default=7,
        help="Na consulta ao PNCP, quantos dias para trás buscar (padrão: 7)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = montar_parser().parse_args(argv)
    perfil = PerfilEmpresa(
        palavras_chave=[p.strip() for p in args.palavras.split(",") if p.strip()],
        municipio=args.municipio,
        uf=args.uf.upper(),
        valor_maximo=args.valor_maximo,
        nome=args.empresa,
    )
    if not perfil.palavras_chave:
        print("Informe ao menos uma palavra-chave em --palavras.", file=sys.stderr)
        return 2

    if args.arquivo:
        licitacoes = carregar_exemplo(args.arquivo)
    elif args.exemplo:
        licitacoes = carregar_exemplo(EXEMPLO_PADRAO)
        print("⚠️  Modo exemplo: licitações fictícias, só para demonstração.\n")
    else:
        hoje = date.today()
        inicio = hoje - timedelta(days=args.dias)
        try:
            licitacoes = buscar_pncp(
                inicio.strftime("%Y%m%d"), hoje.strftime("%Y%m%d"), uf=perfil.uf
            )
        except RuntimeError as erro:
            print(str(erro), file=sys.stderr)
            return 1

    resultados = filtrar(licitacoes, perfil)
    print(gerar_alertas(resultados, perfil))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
