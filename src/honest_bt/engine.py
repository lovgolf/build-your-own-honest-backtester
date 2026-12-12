"""Steps 3 to 5: the engine. One long position at a time, bar by bar, no peeking."""
from dataclasses import dataclass
from typing import List, Optional

import numpy as np
import pandas as pd

from .costs import Costs
from .signals import atr as atr_fn


@dataclass
class Trade:
    entry_time: pd.Timestamp
    exit_time: pd.Timestamp
    entry_price: float   # price actually paid, after slippage
    exit_price: float    # price actually received, after slippage
    qty: float
    pnl: float           # after every fee and slippage
    exit_reason: str     # stop | time | end


@dataclass
class Result:
    trades: List[Trade]
    equity: pd.Series    # account value at each bar's close
    start_cash: float
    costs_paid: float    # fees plus slippage, in cash


def run_backtest(df: pd.DataFrame, entries: pd.Series, costs: Optional[Costs] = None,
                 start_cash: float = 1000.0, risk_pct: float = 0.01, max_frac: float = 0.5,
                 stop_atr: float = 2.0, max_hold: int = 48, atr_len: int = 14) -> Result:
    """Run a long-only backtest.

    entries   True on a bar whose close produced a buy signal (computed from completed bars only).
    risk_pct  share of the account you are willing to lose if the stop is hit (position sizing).
    max_frac  never put more than this share of the account into one trade.
    stop_atr  stop distance in ATRs below the entry price.
    max_hold  leave after this many bars if the stop was not hit.

    The rules that keep it honest:
      1. A signal on bar i-1 fills at bar i's OPEN, never at the close that made the signal.
      2. Every fill pays fee + slippage. Stops pay extra slippage.
      3. If a bar gaps below the stop, you fill at the (worse) open, not at the stop price.
      4. Only candle opens and closes are used as fill prices, never a bar's best high or low.
    """
    costs = costs or Costs()
    a = atr_fn(df, atr_len).to_numpy(float)
    o, l, c = (df[k].to_numpy(float) for k in ("open", "low", "close"))
    sig = entries.reindex(df.index).fillna(False).to_numpy(bool)
    n = len(df)
    cash = start_cash
    paid = 0.0
    equity = np.empty(n)
    trades: List[Trade] = []
    pos = None

    def close_pos(i: int, raw: float, reason: str, is_stop: bool = False) -> None:
        nonlocal cash, paid, pos
        px = costs.sell_price(raw, is_stop)
        gross = pos["qty"] * px
        fee = costs.fee(gross)
        cash += gross - fee
        paid += fee + pos["qty"] * (raw - px)
        trades.append(Trade(df.index[pos["i"]], df.index[i], pos["fill"], px, pos["qty"],
                            gross - fee - pos["cost"], reason))
        pos = None

    for i in range(n):
        if pos is not None:
            pos["bars"] += 1
            if l[i] <= pos["stop"]:
                close_pos(i, min(o[i], pos["stop"]), "stop", is_stop=True)   # rule 3
            elif pos["bars"] >= max_hold:
                close_pos(i, c[i], "time")
        if pos is None and i > 0 and sig[i - 1] and not np.isnan(a[i - 1]) and a[i - 1] > 0:
            fill = costs.buy_price(o[i])                                      # rules 1 and 2
            stop = o[i] - stop_atr * a[i - 1]
            risk_per_unit = fill - stop
            equity_now = cash                                                  # flat, so cash is equity
            qty = min(equity_now * risk_pct / risk_per_unit, equity_now * max_frac / fill)
            cost = qty * fill + costs.fee(qty * fill)
            if qty > 0 and cost <= cash:
                cash -= cost
                paid += costs.fee(qty * fill) + qty * (fill - o[i])
                pos = {"qty": qty, "fill": fill, "cost": cost, "i": i, "bars": 0, "stop": stop}
                if l[i] <= stop:                                               # entry bar can hit the stop too
                    close_pos(i, min(o[i], stop), "stop", is_stop=True)
        equity[i] = cash + (pos["qty"] * c[i] if pos else 0.0)
    if pos is not None:
        close_pos(n - 1, c[-1], "end")
        equity[-1] = cash
    return Result(trades, pd.Series(equity, index=df.index), start_cash, paid)
