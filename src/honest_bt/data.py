"""Step 1: candles. Load them from CSV, or generate fake-but-realistic ones offline."""
import numpy as np
import pandas as pd

COLUMNS = ["open", "high", "low", "close", "volume"]


def make_sample_candles(n_bars: int = 4000, seed: int = 14, start_price: float = 100.0,
                        bar_minutes: int = 60) -> pd.DataFrame:
    """Synthetic OHLCV candles from a random walk with volatility that comes in waves.

    The drift is zero on purpose: there is NO real edge in this data, so an honest backtest should
    not find a reliable one. Same seed gives the same candles every time.
    """
    rng = np.random.default_rng(seed)
    vol = np.empty(n_bars)
    v = 0.006
    for i in range(n_bars):                     # volatility clustering: calm spells and wild spells
        v = 0.0005 + 0.92 * v + 0.05 * abs(rng.normal(0, 0.006))
        vol[i] = v
    rets = rng.normal(0.0, 1.0, n_bars) * vol
    close = start_price * np.exp(np.cumsum(rets))
    open_ = np.empty(n_bars)
    open_[0] = start_price
    open_[1:] = close[:-1] * (1 + rng.normal(0, 0.0005, n_bars - 1))   # small gap between bars
    wiggle_up = np.abs(rng.normal(0, 0.5, n_bars)) * vol * close
    wiggle_dn = np.abs(rng.normal(0, 0.5, n_bars)) * vol * close
    high = np.maximum(open_, close) + wiggle_up
    low = np.minimum(open_, close) - wiggle_dn
    volume = rng.lognormal(mean=6.0, sigma=0.4, size=n_bars)
    idx = pd.date_range("2025-01-01", periods=n_bars, freq=f"{bar_minutes}min", name="time")
    df = pd.DataFrame({"open": open_, "high": high, "low": low, "close": close, "volume": volume}, index=idx)
    return df.round(6)


def save_candles(df: pd.DataFrame, path: str) -> None:
    df.to_csv(path)


def load_candles(path: str) -> pd.DataFrame:
    """Read a CSV with columns time,open,high,low,close,volume and check it is sane."""
    df = pd.read_csv(path, parse_dates=["time"], index_col="time")
    missing = [c for c in COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"missing columns: {missing}")
    if not df.index.is_monotonic_increasing:
        raise ValueError("candles must be sorted oldest to newest")
    if df.index.has_duplicates:
        raise ValueError("duplicate timestamps")
    bad = (df["high"] < df[["open", "close"]].max(axis=1)) | (df["low"] > df[["open", "close"]].min(axis=1))
    if bad.any():
        raise ValueError(f"{int(bad.sum())} candles have a high/low that does not contain open/close")
    return df[COLUMNS]
