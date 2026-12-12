"""Step 8: out-of-sample checks. Pick settings on one slice of history, judge them on a slice they never saw."""
from typing import Callable, Dict, Iterable, List, Tuple

import pandas as pd

from .costs import Costs
from .engine import run_backtest
from .signals import breakout_signal


def split_train_test(df: pd.DataFrame, train_frac: float = 0.7) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Oldest part for choosing settings, newest part for the final exam. Never shuffle time series."""
    cut = int(len(df) * train_frac)
    return df.iloc[:cut], df.iloc[cut:]


def _ret(df: pd.DataFrame, lookback: int, stop_atr: float, costs: Costs) -> float:
    r = run_backtest(df, breakout_signal(df, lookback), costs, stop_atr=stop_atr)
    return float(r.equity.iloc[-1] / r.start_cash - 1)


def grid_search(df: pd.DataFrame, lookbacks: Iterable[int], stops: Iterable[float],
                costs: Costs) -> List[Dict[str, float]]:
    """Try every combination on `df`, best first. Run this on TRAIN data only."""
    rows = [{"lookback": lb, "stop_atr": s, "return": _ret(df, lb, s, costs)} for lb in lookbacks for s in stops]
    return sorted(rows, key=lambda r: r["return"], reverse=True)


def walk_forward(df: pd.DataFrame, lookbacks: Iterable[int], stops: Iterable[float], costs: Costs,
                 train_bars: int = 1500, test_bars: int = 500) -> List[Dict[str, float]]:
    """Slide a window: choose settings on the last `train_bars`, then score on the next `test_bars`.

    Each test slice is only ever scored with settings picked from data before it.
    """
    lookbacks, stops = list(lookbacks), list(stops)
    out = []
    start = 0
    while start + train_bars + test_bars <= len(df):
        train = df.iloc[start: start + train_bars]
        test = df.iloc[start + train_bars: start + train_bars + test_bars]
        best = grid_search(train, lookbacks, stops, costs)[0]
        out.append({"test_start": str(test.index[0]), "lookback": best["lookback"], "stop_atr": best["stop_atr"],
                    "train_return": best["return"], "test_return": _ret(test, int(best["lookback"]),
                                                                          float(best["stop_atr"]), costs)})
        start += test_bars
    return out
