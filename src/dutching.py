"""Dutching calculator utilities."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List


@dataclass
class DutchingResult:
    odds: float
    stake: float
    potential_return: float
    profit: float


def calculate_dutching(odds: Iterable[float], total_stake: float | None = None, target_profit: float | None = None) -> List[DutchingResult]:
    """Calculate dutching stakes for multiple selections.

    Args:
        odds: Decimal odds for each selection.
        total_stake: Total bankroll to distribute among selections.
        target_profit: Desired profit regardless of which selection wins.

    Returns:
        A list of :class:`DutchingResult` entries describing the stake for each selection.

    Raises:
        ValueError: if neither ``total_stake`` nor ``target_profit`` are provided.
        ValueError: if any odds are less than or equal to 1.
    """
    odds_list = list(odds)
    if not odds_list:
        return []

    if total_stake is None and target_profit is None:
        raise ValueError("É necessário informar 'total_stake' ou 'target_profit'.")

    if any(odd <= 1 for odd in odds_list):
        raise ValueError("As odds devem ser maiores que 1.0 para utilizar dutching.")

    inverse_odds = [1 / odd for odd in odds_list]
    denominator = sum(inverse_odds)

    if target_profit is not None:
        if denominator >= 1:
            raise ValueError(
                "Com as odds fornecidas não é possível garantir lucro positivo."
            )
        total_stake = (denominator * target_profit) / (1 - denominator)
    elif total_stake is None:
        raise ValueError("Total stake inválido.")

    guaranteed_payout = total_stake / denominator
    guaranteed_profit = guaranteed_payout - total_stake

    results: List[DutchingResult] = []
    for odd in odds_list:
        stake = guaranteed_payout / odd
        potential_return = stake * odd
        results.append(
            DutchingResult(
                odds=odd,
                stake=stake,
                potential_return=potential_return,
                profit=guaranteed_profit,
            )
        )
    return results