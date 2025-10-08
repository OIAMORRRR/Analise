"""Command line interface for the betting operations manager."""
from __future__ import annotations

import argparse
from typing import Iterable

from .dutching import calculate_dutching
from .operations_manager import Operation, OperationStore, tabulate_operations


def float_positive(value: str) -> float:
    try:
        number = float(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"'{value}' não é um número válido.") from exc
    if number <= 0:
        raise argparse.ArgumentTypeError("Informe um valor numérico positivo.")
    return number


def int_positive(value: str) -> int:
    try:
        number = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"'{value}' não é um número inteiro válido.") from exc
    if number <= 0:
        raise argparse.ArgumentTypeError("Informe um número inteiro positivo.")
    return number


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Gerenciador de operações e calculadora de dutching para métodos de apostas.",
    )
    subparsers = parser.add_subparsers(dest="command")

    add_parser = subparsers.add_parser("add", help="Cadastra uma nova operação")
    add_parser.add_argument("name", help="Nome da operação")
    add_parser.add_argument("method", help="Nome do método utilizado")
    add_parser.add_argument("investment", type=float_positive, help="Valor investido na operação")
    add_parser.add_argument("accounts", type=int_positive, help="Quantidade de contas utilizadas")
    add_parser.add_argument("potential_return", type=float_positive, help="Retorno potencial da operação")
    add_parser.add_argument("max_loss", type=float_positive, help="Perda máxima tolerada")
    add_parser.add_argument(
        "--notes",
        help="Observações adicionais para a operação",
        default=None,
    )

    subparsers.add_parser("list", help="Lista todas as operações cadastradas")

    dutching_parser = subparsers.add_parser("dutching", help="Calcula a divisão de stakes via dutching")
    dutching_parser.add_argument("odds", nargs="+", type=float_positive, help="Odds decimais das seleções")
    dutching_parser.add_argument(
        "--total-stake",
        type=float_positive,
        help="Valor total a ser distribuído entre as seleções",
    )
    dutching_parser.add_argument(
        "--target-profit",
        type=float_positive,
        help="Lucro desejado independentemente da seleção vencedora",
    )

    return parser


def handle_add(args: argparse.Namespace, store: OperationStore) -> None:
    operation = Operation(
        name=args.name,
        method=args.method,
        investment=args.investment,
        accounts=args.accounts,
        potential_return=args.potential_return,
        max_loss=args.max_loss,
        notes=args.notes,
    )
    store.add_operation(operation)
    print("Operação cadastrada com sucesso!\n")
    print(tabulate_operations([operation]))


def handle_list(store: OperationStore) -> None:
    operations = store.load()
    print(tabulate_operations(operations))


def render_dutching(results: Iterable) -> str:
    lines = [
        "Odds  | Stake   | Retorno Potencial | Lucro"
    ]
    lines.append("------+---------+-------------------+--------")
    for result in results:
        lines.append(
            f"{result.odds:5.2f} | R$ {result.stake:7.2f} | R$ {result.potential_return:15.2f} | R$ {result.profit:7.2f}"
        )
    return "\n".join(lines)


def handle_dutching(args: argparse.Namespace) -> None:
    results = calculate_dutching(
        args.odds,
        total_stake=args.total_stake,
        target_profit=args.target_profit,
    )
    if not results:
        print("Nenhuma seleção informada.")
        return

    total_stake = sum(result.stake for result in results)
    guaranteed_profit = results[0].profit
    print(render_dutching(results))
    print("\nResumo:")
    print(f"Stake total: R$ {total_stake:.2f}")
    print(f"Lucro garantido: R$ {guaranteed_profit:.2f}")


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        return

    store = OperationStore()

    if args.command == "add":
        handle_add(args, store)
    elif args.command == "list":
        handle_list(store)
    elif args.command == "dutching":
        handle_dutching(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()