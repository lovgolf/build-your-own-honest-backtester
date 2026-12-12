"""Regenerate data/sample_candles.csv (deterministic, fake data, no network)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from honest_bt import make_sample_candles, save_candles

save_candles(make_sample_candles(4000, seed=14), os.path.join(os.path.dirname(__file__), "..", "data", "sample_candles.csv"))
print("wrote data/sample_candles.csv")
