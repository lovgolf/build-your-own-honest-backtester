"""Step 1: load candles (offline sample data, no keys, no network)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from honest_bt import load_candles

df = load_candles(os.path.join(os.path.dirname(__file__), "..", "data", "sample_candles.csv"))
print(df.head(3))
print(f"{len(df)} candles, {df.index[0]} to {df.index[-1]}")
