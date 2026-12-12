"""Step 8: choose settings on old data, score on new data."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from honest_bt import load_candles, split_train_test, grid_search, walk_forward, Costs, breakout_signal, run_backtest

df = load_candles(os.path.join(os.path.dirname(__file__), "..", "data", "sample_candles.csv"))
costs = Costs()
train, test = split_train_test(df, 0.7)
best = grid_search(train, [12, 24, 48, 96], [1.5, 2.0, 3.0], costs)[0]
print(f"best on TRAIN: lookback {best['lookback']}, stop {best['stop_atr']} ATR -> {100*best['return']:.2f}%")
r = run_backtest(test, breakout_signal(test, int(best["lookback"])), costs, stop_atr=float(best["stop_atr"]))
print(f"same settings on unseen TEST: {100*(r.equity.iloc[-1]/r.start_cash-1):.2f}%")
print("walk-forward (settings picked on past data only):")
for row in walk_forward(df, [12, 24, 48, 96], [1.5, 2.0, 3.0], costs):
    print(f"  {row['test_start'][:10]}  train {100*row['train_return']:6.2f}%  test {100*row['test_return']:6.2f}%")
