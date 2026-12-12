# Step 7: Compare with buy-and-hold

**Goal:** know whether all that trading beat doing nothing.

*Buy-and-hold* means buying at the start and holding to the end. `buy_and_hold` in `metrics.py` pays the same costs once in and once out, so the comparison is fair.

## Run it
```bash
python steps/step07_vs_buy_and_hold.py
```
Sample output:

```
strategy      return   -6.70%   worst drawdown 12.18%
buy and hold  return  30.87%   worst drawdown 42.90%
```

Holding won on return here. The strategy had a much smaller drawdown because it spent most of the time in cash. Both facts matter, and you should report both.

## Two traps
- **Beating a falling market is not an edge.** If you sit in cash while the price drops, you "beat" holding without being smart. Regenerate the sample with `make_sample_candles(4000, seed=7)`: that path falls about 52%, and this same strategy loses only about 7%. Same strategy, very different story, because of the data.
- **One path is one story.** This data is random. Try other seeds and see how much the answer moves.

[← Previous](06-metrics.md) · [Next: out-of-sample checks →](08-out-of-sample.md)
