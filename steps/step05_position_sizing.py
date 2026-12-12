"""Step 5: risk a fixed share of the account per trade."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from honest_bt import load_candles, breakout_signal, run_backtest, summarize

df = load_candles(os.path.join(os.path.dirname(__file__), "..", "data", "sample_candles.csv"))
sig = breakout_signal(df, 24)
for risk in (0.005, 0.01, 0.02):
    s = summarize(run_backtest(df, sig, risk_pct=risk))
    print(f"risk {risk*100:.1f}% per trade -> return {s['return_pct']:6.2f}%  worst drawdown {s['max_drawdown_pct']:5.2f}%")
