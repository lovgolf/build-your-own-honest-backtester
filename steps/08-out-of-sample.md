# Step 8: Out-of-sample checks

**Goal:** stop fooling yourself with settings that only fit the past.

If you try 12 combinations of settings and keep the best one, that "best" one is partly luck. The fix is to **choose on one slice and judge on another the settings never saw**.

## Train/test split
`split_train_test(df, 0.7)` returns the oldest 70% (train) and the newest 30% (test). Never shuffle a time series: shuffling mixes the future into training.

`grid_search` tries every combination of breakout length and stop size on the **train** slice only.

## Walk-forward
`walk_forward` repeats that in a sliding window: pick settings on the last 1500 bars, score the next 500, slide forward, repeat. Every test slice is judged with settings chosen **only from earlier data**. Our [honest-crypto-backtester](https://github.com/lovgolf/honest-crypto-backtester) has a longer version.

## Run it
```bash
python steps/step08_out_of_sample.py
```
Sample output:

```
best on TRAIN: lookback 48, stop 3.0 ATR -> 5.87%
same settings on unseen TEST: -1.39%
  2025-03-04  train   9.33%  test  -5.97%
  2025-03-25  train   6.00%  test  -1.03%
  2025-04-15  train   3.13%  test   1.03%
  2025-05-06  train  -0.14%  test   1.32%
  2025-05-26  train   4.39%  test  -3.36%
```

Train results look better than test results almost every time. That gap is the cost of fitting. If the test numbers do not hold up, the idea does not hold up.

## A checklist before you believe a result
1. Does the signal pass the truncation test?
2. Does it survive **double** costs?
3. Are there enough trades (30+)?
4. Does it hold on data it was not tuned on?
5. Does it beat buy-and-hold on return, risk, or both, for a reason you can explain?

If any answer is no, you do not have a result yet. Not financial advice.

[← Previous](07-vs-buy-and-hold.md) · [Back to README](../README.md)
