# Step 2: Signals

**Goal:** turn candles into "buy now" flags, using only information that already exists.

A *signal* is a True/False value per bar. Ours is a **breakout**: the bar's close is above the highest high of the previous 24 bars.

## The idea
The signal on bar *i* may use bars up to and including *i*. Never *i+1*.

```python
def breakout_signal(df, lookback=24):
    prior_high = df["high"].rolling(lookback).max().shift(1)
    return (df["close"] > prior_high).fillna(False)
```

The `.shift(1)` matters: without it, the bar being tested would be part of its own comparison window and could never be "above" its own high in the way you intend. The `atr` helper in the same file measures the typical bar size (Average True Range); we use it for stops and sizing later.

## Run it
```bash
python steps/step02_signals.py
```
Expect roughly 230 of 4000 bars flagged, which is about 6%.

## Remember
A signal is only a *wish to buy*. When and at what price you actually get filled is the engine's job (steps 3 and 4).

[← Previous](01-load-candles.md) · [Next: no lookahead →](03-no-lookahead.md)
