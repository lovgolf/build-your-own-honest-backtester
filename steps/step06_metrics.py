"""Step 6: numbers that tell the truth."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from honest_bt import load_candles, breakout_signal, run_backtest, summarize

df = load_candles(os.path.join(os.path.dirname(__file__), "..", "data", "sample_candles.csv"))
for k, v in summarize(run_backtest(df, breakout_signal(df, 24))).items():
    print(f"{k:18s} {v}")
