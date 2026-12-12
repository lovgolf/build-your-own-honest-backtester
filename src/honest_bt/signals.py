"""Steps 2 and 3: signals. A signal on bar i may only use bars up to and including i."""
import pandas as pd


def atr(df: pd.DataFrame, n: int = 14) -> pd.Series:
    """Average True Range: the typical size of a bar, used for stops and position size."""
    prev_close = df["close"].shift(1)
    tr = pd.concat([df["high"] - df["low"], (df["high"] - prev_close).abs(),
                    (df["low"] - prev_close).abs()], axis=1).max(axis=1)
    return tr.rolling(n).mean()


def breakout_signal(df: pd.DataFrame, lookback: int = 24) -> pd.Series:
    """True on a bar whose CLOSE is above the highest high of the previous `lookback` bars.

    shift(1) is what keeps this honest: the bar being tested is not part of its own comparison window.
    """
    prior_high = df["high"].rolling(lookback).max().shift(1)
    return (df["close"] > prior_high).fillna(False)


def leaky_breakout_signal(df: pd.DataFrame, lookback: int = 24) -> pd.Series:
    """A deliberately BROKEN signal for teaching: it peeks at the next bar's close.

    It "buys" when the next bar closes higher than this one. Never do this. Chapter 3 shows how to catch it.
    """
    return (df["close"].shift(-1) > df["close"]).fillna(False)
