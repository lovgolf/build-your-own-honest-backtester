"""Step 2: a signal that only uses completed bars."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from honest_bt import load_candles, breakout_signal

df = load_candles(os.path.join(os.path.dirname(__file__), "..", "data", "sample_candles.csv"))
sig = breakout_signal(df, lookback=24)
print(f"breakout signals: {int(sig.sum())} of {len(df)} bars")
