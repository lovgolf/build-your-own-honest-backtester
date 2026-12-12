import os

import numpy as np
import pandas as pd
import pytest

from honest_bt import (Costs, breakout_signal, buy_and_hold, grid_search, leaky_breakout_signal, load_candles,
                       make_sample_candles, max_drawdown, run_backtest, split_train_test, summarize,
                       truncation_check, walk_forward)

DATA = os.path.join(os.path.dirname(__file__), "..", "data", "sample_candles.csv")


def candles(opens, highs=None, lows=None, closes=None):
    n = len(opens)
    closes = closes if closes is not None else opens
    highs = highs if highs is not None else [max(o, c) + 0.5 for o, c in zip(opens, closes)]
    lows = lows if lows is not None else [min(o, c) - 0.5 for o, c in zip(opens, closes)]
    idx = pd.date_range("2025-01-01", periods=n, freq="60min")
    return pd.DataFrame({"open": opens, "high": highs, "low": lows, "close": closes, "volume": 1.0}, index=idx)


# ---- step 1: data
def test_sample_data_is_deterministic():
    a, b = make_sample_candles(300, seed=3), make_sample_candles(300, seed=3)
    pd.testing.assert_frame_equal(a, b)
    assert not a.equals(make_sample_candles(300, seed=4))


def test_sample_candles_are_valid():
    df = make_sample_candles(500)
    assert (df["high"] >= df[["open", "close"]].max(axis=1)).all()
    assert (df["low"] <= df[["open", "close"]].min(axis=1)).all()
    assert (df > 0).all().all()


def test_committed_csv_loads():
    df = load_candles(DATA)
    assert len(df) == 4000 and df.index.is_monotonic_increasing


def test_load_rejects_bad_files(tmp_path):
    p = tmp_path / "bad.csv"
    p.write_text("time,open,high,low,close,volume\n2025-01-01,10,9,8,10,1\n")   # high below open
    with pytest.raises(ValueError):
        load_candles(str(p))
    p.write_text("time,open,high,close\n2025-01-01,10,11,10\n")
    with pytest.raises(ValueError):
        load_candles(str(p))


# ---- step 2/3: signals and lookahead
def test_breakout_ignores_its_own_bar():
    df = candles([10.0] * 6, highs=[10, 10, 10, 10, 10, 50], closes=[10, 10, 10, 10, 10, 20])
    sig = breakout_signal(df, lookback=3)
    assert bool(sig.iloc[5])           # close 20 is above the prior 3 highs (10)
    assert not bool(sig.iloc[4])       # nothing happened yet


def test_truncation_check_passes_honest_and_fails_leaky():
    df = make_sample_candles(600, seed=1)
    assert truncation_check(breakout_signal, df)
    assert not truncation_check(leaky_breakout_signal, df)


def test_future_prices_cannot_change_past_trades():
    df = make_sample_candles(800, seed=2)
    sig = breakout_signal(df)
    full = run_backtest(df, sig)
    changed = df.copy()
    changed.loc[changed.index[600:], ["open", "high", "low", "close"]] *= 3
    other = run_backtest(changed, breakout_signal(changed))
    early_a = [t for t in full.trades if t.exit_time < df.index[599]]
    early_b = [t for t in other.trades if t.exit_time < df.index[599]]
    assert len(early_a) == len(early_b) and len(early_a) > 0
    assert [round(t.pnl, 8) for t in early_a] == [round(t.pnl, 8) for t in early_b]


def test_leaky_signal_looks_amazing_which_is_the_warning():
    df = make_sample_candles(2000, seed=5)
    honest = run_backtest(df, breakout_signal(df), Costs.zero())
    leaky = run_backtest(df, leaky_breakout_signal(df), Costs.zero())
    assert leaky.equity.iloc[-1] > honest.equity.iloc[-1]


# ---- step 4: fills and costs
def test_entry_fills_at_next_open_not_signal_close():
    n = 40
    opens = [100.0] * n
    closes = [100.0] * n
    df = candles(opens, closes=closes)
    df.iloc[20, df.columns.get_loc("open")] = 101.0       # bar after the signal opens at 101
    sig = pd.Series(False, index=df.index)
    sig.iloc[19] = True
    r = run_backtest(df, sig, Costs.zero(), max_hold=3)
    assert len(r.trades) == 1
    assert r.trades[0].entry_time == df.index[20]
    assert r.trades[0].entry_price == pytest.approx(101.0)


def test_costs_reduce_profit():
    df = make_sample_candles(2000, seed=14)
    sig = breakout_signal(df)
    free = run_backtest(df, sig, Costs.zero())
    real = run_backtest(df, sig, Costs())
    double = run_backtest(df, sig, Costs().scaled(2))
    assert free.equity.iloc[-1] > real.equity.iloc[-1] > double.equity.iloc[-1]
    assert real.costs_paid > 0 and free.costs_paid == 0


def test_gap_through_stop_fills_at_the_worse_open():
    n = 40
    df = candles([100.0] * n)
    # constant range of 1.0 -> ATR 1.0 (high-low); stop is 2 ATR below the entry open
    sig = pd.Series(False, index=df.index)
    sig.iloc[25] = True
    df.iloc[28, df.columns.get_loc("open")] = 90.0         # gap far below the stop (98)
    df.iloc[28, df.columns.get_loc("low")] = 89.0
    df.iloc[28, df.columns.get_loc("high")] = 90.5
    df.iloc[28, df.columns.get_loc("close")] = 90.0
    r = run_backtest(df, sig, Costs.zero())
    stop_trades = [t for t in r.trades if t.exit_reason == "stop"]
    assert len(stop_trades) == 1
    assert stop_trades[0].exit_price == pytest.approx(90.0)     # not 98


# ---- step 5: sizing
def test_loss_at_the_stop_is_about_risk_pct_of_account():
    n = 40
    df = candles([100.0] * n)
    sig = pd.Series(False, index=df.index)
    sig.iloc[25] = True
    df.iloc[27, df.columns.get_loc("low")] = 90.0          # hits the 98 stop, no gap (open stays 100)
    r = run_backtest(df, sig, Costs.zero(), start_cash=1000.0, risk_pct=0.01, max_frac=1.0)
    t = [x for x in r.trades if x.exit_reason == "stop"][0]
    assert t.pnl == pytest.approx(-10.0, rel=1e-6)           # 1% of 1000


def test_max_frac_caps_position_size():
    df = make_sample_candles(1500, seed=14)
    r = run_backtest(df, breakout_signal(df), Costs.zero(), start_cash=1000.0, risk_pct=0.5, max_frac=0.25)
    assert r.trades
    assert all(t.qty * t.entry_price <= 0.25 * 1500 for t in r.trades)    # loose upper bound for a 1000 account


def test_never_more_than_one_position_at_a_time():
    df = make_sample_candles(1500, seed=9)
    r = run_backtest(df, breakout_signal(df))
    for a, b in zip(r.trades, r.trades[1:]):
        assert b.entry_time >= a.exit_time


# ---- step 6/7: metrics and buy-and-hold
def test_max_drawdown_math():
    eq = pd.Series([100, 120, 90, 110, 60, 130.0])
    assert max_drawdown(eq) == pytest.approx((120 - 60) / 120)


def test_summary_has_buy_and_hold_and_sane_numbers():
    df = make_sample_candles(1500, seed=14)
    s = summarize(run_backtest(df, breakout_signal(df)), df)
    for k in ("trades", "return_pct", "max_drawdown_pct", "win_rate_pct", "costs_paid", "buy_hold_return_pct"):
        assert k in s
    assert 0 <= s["win_rate_pct"] <= 100 and s["max_drawdown_pct"] >= 0


def test_buy_and_hold_pays_costs():
    df = candles([100.0, 100.0, 100.0, 100.0])           # flat price
    assert buy_and_hold(df, Costs.zero()).iloc[-1] == pytest.approx(1000.0)
    assert buy_and_hold(df, Costs()).iloc[-1] < 1000.0


# ---- step 8: out of sample
def test_split_keeps_time_order_and_no_overlap():
    df = make_sample_candles(1000)
    train, test = split_train_test(df, 0.7)
    assert len(train) == 700 and len(test) == 300
    assert train.index[-1] < test.index[0]


def test_grid_search_is_sorted_best_first():
    df = make_sample_candles(1200, seed=14)
    rows = grid_search(df, [12, 24], [2.0, 3.0], Costs())
    assert len(rows) == 4
    assert [r["return"] for r in rows] == sorted((r["return"] for r in rows), reverse=True)


def test_walk_forward_windows_do_not_leak():
    df = make_sample_candles(2500, seed=14)
    rows = walk_forward(df, [12, 24], [2.0], Costs(), train_bars=1000, test_bars=500)
    assert len(rows) == 3
    starts = [pd.Timestamp(r["test_start"]) for r in rows]
    assert starts == sorted(starts)
    assert starts[0] == df.index[1000]
