# Step 6: Metrics

**Goal:** a few honest numbers, in plain words.

| Metric | Meaning |
|---|---|
| trades | how many closed trades. Under about 30, treat everything as noise |
| return % | end account value vs start |
| max drawdown % | the worst fall from a peak to a later low. Ask: could I sit through this? |
| win rate % | share of trades that made money. Alone, it says little |
| profit factor | total wins divided by total losses. Below 1.0 means losing |
| costs paid | fees plus slippage in cash |

`summarize(result)` in `metrics.py` returns all of these.

## Run it
```bash
python steps/step06_metrics.py
```
Sample output: 62 trades, return -6.7%, max drawdown 12.2%, win rate 27.4%, profit factor 0.85, costs 96.

A low win rate is fine for a breakout strategy that takes small stops and sometimes catches a big run. What matters is the profit factor **after costs**, and here it is below 1.

## Common mistakes
- Judging a strategy on a handful of trades.
- Quoting return without drawdown.
- Quoting a win rate without the size of wins and losses.

[← Previous](05-position-sizing.md) · [Next: vs buy and hold →](07-vs-buy-and-hold.md)
