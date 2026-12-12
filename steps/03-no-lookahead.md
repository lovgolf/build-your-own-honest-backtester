# Step 3: No lookahead

**Goal:** make sure the backtest never uses tomorrow's price, and learn to catch it when it does.

*Lookahead bias* means a backtest quietly uses information from the future. It is the classic reason a result looks amazing and then falls apart. Our own [lookahead-bias-checker](https://github.com/lovgolf/lookahead-bias-checker) scans code for it; here we build the core idea in a few lines.

## Two rules in the engine
1. A signal produced by bar **i-1's close** is filled at **bar i's open**. You cannot trade at the close that created the signal, because you only know that close after it happens.
2. The engine only looks at the current bar and earlier ones.

## The truncation test
If a signal is honest, the value on bar *i* is the same whether or not later bars exist. So:
1. Compute the signal on all the data.
2. Compute it again on data cut off after bar *i*.
3. If bar *i* changed, the signal used the future.

```python
from honest_bt import truncation_check, breakout_signal, leaky_breakout_signal
truncation_check(breakout_signal, df)        # True: honest
truncation_check(leaky_breakout_signal, df)  # False: it peeks at the next close
```

## Run it
```bash
python steps/step03_no_lookahead.py
```
On the sample data, with **zero costs**, the honest signal ends near +3% while the leaky one shows about +70%. A result that good on random data is a warning, not a discovery.

## Common leaks
`.shift(-1)`, centered rolling windows, back-filling missing values, and fitting on all data before splitting it.

[← Previous](02-signals.md) · [Next: fees and slippage →](04-fees-and-slippage.md)
