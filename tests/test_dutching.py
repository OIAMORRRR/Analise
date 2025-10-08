from src.dutching import calculate_dutching


def test_calculate_dutching_total_stake():
    results = calculate_dutching([2.0, 4.0], total_stake=100)
    assert len(results) == 2
    total_stake = sum(result.stake for result in results)
    assert round(total_stake, 2) == 100.0
    profits = {round(result.profit, 2) for result in results}
    assert len(profits) == 1


def test_calculate_dutching_target_profit():
    results = calculate_dutching([2.0, 3.0], target_profit=50)
    profits = [round(result.profit, 2) for result in results]
    assert profits[0] == profits[1] == 50.0