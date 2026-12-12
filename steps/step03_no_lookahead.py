"""Step 3: catch a signal that peeks at the future."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from honest_bt import load_candles, breakout_signal, leaky_breakout_signal, truncation_check, run_backtest, Costs

df = load_candles(os.path.join(os.path.dirname(__file__), "..", "data", "sample_candles.csv"))
print("honest signal passes truncation test: ", truncation_check(breakout_signal, df))
print("leaky signal passes truncation test:  ", truncation_check(leaky_breakout_signal, df))
for name, fn in (("honest", breakout_signal), ("leaky", leaky_breakout_signal)):
    r = run_backtest(df, fn(df), Costs.zero())
    print(f"{name:7s} return with ZERO costs: {100 * (r.equity.iloc[-1] / r.start_cash - 1):8.1f}%")
