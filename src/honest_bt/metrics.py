"""Steps 6 and 7: metrics, and the benchmark every strategy has to beat: just holding."""
from typing import Dict, Optional

import numpy as np
import pandas as pd

from .costs import Costs
from .engine import Result


def max_drawdown(equity: pd.Series) -> float:
    """Worst peak-to-trough fall, as a fraction (0.25 means -25%)."""
    peak = equity.cummax()
    return float(((peak - equity) / peak).max())


def buy_and_hold(df: pd.DataFrame, costs: Optional[Costs] = None, start_cash: float = 1000.0) -> pd.Series:
    """Equity if you bought at the first open and held to the end, paying the same costs once in and once out."""
    costs = costs or Costs()
    fill = costs.buy_price(float(df["open"].iloc[0]))
    qty = start_cash / (fill * (1 + costs.fee_bps / 1e4))
    eq = qty * df["close"]
    last = costs.sell_price(float(df["close"].iloc[-1]))
    eq.iloc[-1] = qty * last * (1 - costs.fee_bps / 1e4)
    return eq


def summarize(result: Result, df: Optional[pd.DataFrame] = None, costs: Optional[Costs] = None) -> Dict[str, float]:
    """Plain numbers. If you pass the candles, buy-and-hold is included for comparison."""
    eq = result.equity
    pnls = np.array([t.pnl for t in result.trades], dtype=float)
    wins, losses = pnls[pnls > 0], pnls[pnls <= 0]
    out = {
        "trades": len(pnls),
        "return_pct": float(round(100 * (eq.iloc[-1] / result.start_cash - 1), 2)),
        "max_drawdown_pct": round(100 * max_drawdown(eq), 2),
        "win_rate_pct": round(100 * float((pnls > 0).mean()), 1) if len(pnls) else 0.0,
        "profit_factor": round(float(wins.sum() / -losses.sum()), 2) if len(losses) and losses.sum() < 0 else float("nan"),
        "costs_paid": float(round(result.costs_paid, 2)),
    }
    if df is not None:
        bh = buy_and_hold(df, costs, result.start_cash)
        out["buy_hold_return_pct"] = float(round(100 * (bh.iloc[-1] / result.start_cash - 1), 2))
        out["buy_hold_drawdown_pct"] = round(100 * max_drawdown(bh), 2)
    return out
