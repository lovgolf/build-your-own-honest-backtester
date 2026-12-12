# Step 5: Position sizing

**Goal:** decide how much to buy, so one bad trade cannot hurt much.

We use **fixed-fraction risk**: pick the share of the account you accept losing if the stop is hit (`risk_pct`), then work out the size.

```
stop distance = stop_atr x ATR
quantity      = (account x risk_pct) / (entry price - stop price)
```

A cap (`max_frac`) stops any trade from being more than a set share of the account, even when the stop is very tight.

Example: account 1000, risk 1%, entry 100, stop 98. You may lose 10, so you buy 10/2 = 5 units (500 in value). If the stop is hit with no gap, you lose about 10. A test in `tests/` checks exactly that.

## Run it
```bash
python steps/step05_position_sizing.py
```
Sample output:

| Risk per trade | Return | Worst drawdown |
|---|---|---|
| 0.5% | -3.1% | 6.3% |
| 1.0% | -6.7% | 12.2% |
| 2.0% | -13.3% | 20.1% |

Bigger size only made a losing idea lose faster. Sizing controls how *big* the swings are. It cannot create an edge.

## Remember
Gaps and extra slippage can make a real loss bigger than the planned risk. That is why the engine fills gapped stops at the open.

[← Previous](04-fees-and-slippage.md) · [Next: metrics →](06-metrics.md)
