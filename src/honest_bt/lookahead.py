"""Step 3: catch lookahead bias with the truncation test."""
from typing import Callable

import pandas as pd


def truncation_check(signal_fn: Callable[[pd.DataFrame], pd.Series], df: pd.DataFrame,
                     checks: int = 20, warmup: int = 60) -> bool:
    """Return True if `signal_fn` never uses the future.

    Idea: the signal on bar i must be the same whether or not later bars exist. So we compute the signal on the
    full data, then again on data cut off after bar i, and compare bar i. If they differ, the signal used the future.
    """
    full = signal_fn(df)
    step = max(1, (len(df) - warmup - 1) // checks)
    for i in range(warmup, len(df) - 1, step):
        cut = signal_fn(df.iloc[: i + 1])
        if bool(cut.iloc[i]) != bool(full.iloc[i]):
            return False
    return True
