"""Step 4: the same trades with and without costs."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from honest_bt import load_candles, breakout_signal, run_backtest, Costs, summarize

df = load_candles(os.path.join(os.path.dirname(__file__), "..", "data", "sample_candles.csv"))
sig = breakout_signal(df, 24)
for label, costs in (("no costs", Costs.zero()), ("realistic", Costs()), ("double costs", Costs().scaled(2))):
    s = summarize(run_backtest(df, sig, costs))
    print(f"{label:13s} return {s['return_pct']:7.2f}%  trades {s['trades']:3d}  costs paid {s['costs_paid']:8.2f}")
