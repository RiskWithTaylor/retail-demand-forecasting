"""Generate and evaluate a seasonal-naive forecast."""


def seasonal_naive(history: list[int], season: int, horizon: int) -> list[int]:
    if season < 1 or horizon < 1 or len(history) < season:
        raise ValueError("Forecast requires a positive horizon and one full season")
    cycle = history[-season:]
    return [cycle[step % season] for step in range(horizon)]


def absolute_errors(series: list[int], season: int, holdout: int) -> list[int]:
    if holdout < 1 or len(series) < season + holdout:
        raise ValueError("Backtesting requires one training season plus the holdout")
    predictions = seasonal_naive(series[:-holdout], season, holdout)
    return [abs(actual - forecast) for actual, forecast in zip(series[-holdout:], predictions)]
