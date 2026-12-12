"""Step 7: compare with simply holding."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from honest_bt import load_candles, breakout_signal, run_backtest, summarize

df = load_candles(os.path.join(os.path.dirname(__file__), "..", "data", "sample_candles.csv"))
s = summarize(run_backtest(df, breakout_signal(df, 24)), df)
print(f"strategy      return {s['return_pct']:7.2f}%   worst drawdown {s['max_drawdown_pct']:5.2f}%")
print(f"buy and hold  return {s['buy_hold_return_pct']:7.2f}%   worst drawdown {s['buy_hold_drawdown_pct']:5.2f}%")
