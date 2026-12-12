# Step 4: Fees and slippage

**Goal:** charge realistic costs on every trade.

- **Fee:** what the exchange charges. 10 basis points (bps) is 0.10% of the trade value. 1 bp = 0.01%.
- **Slippage:** you get a slightly worse price than the one you saw. Buys fill a bit higher, sells a bit lower.
- **Stop extra slippage:** stops usually trigger in a fast, falling market, so they slip more.

```python
@dataclass(frozen=True)
class Costs:
    fee_bps: float = 10.0
    slippage_bps: float = 10.0
    stop_extra_bps: float = 10.0
```

## More honesty rules in the engine
- If a bar **gaps** below your stop, you are filled at the (worse) open, not at your stop price.
- We only use candle **opens and closes** as fill prices, never a bar's best high or low. Nobody sells exactly at the top.

Our [backtest-fee-reality-check](https://github.com/lovgolf/backtest-fee-reality-check) repo explores the same thing on a list of trades.

## Run it
```bash
python steps/step04_costs.py
```
Sample output (same 62 trades each time):

| Costs | Return |
|---|---|
| none | +3.2% |
| realistic (10 + 10 bps) | -6.7% |
| double | -15.1% |

The trades did not change. Only the costs did. A strategy that needs zero costs to look good does not have an edge you can keep.

## Try this
Scale the costs down with `Costs().scaled(0.5)`. How cheap would trading need to be for this idea to break even?

[← Previous](03-no-lookahead.md) · [Next: position sizing →](05-position-sizing.md)
