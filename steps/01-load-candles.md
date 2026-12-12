# Step 1: Load candles

**Goal:** get price data into a table you can trust.

A *candle* (or bar) summarises one time slice: the **open**, **high**, **low** and **close** price, plus **volume**. Every backtest starts here, and most silent bugs start here too: unsorted rows, duplicate timestamps, or a "high" that is lower than the close.

## The idea
- One row per bar, oldest first, with a time index.
- Check the data before using it. A loader that refuses bad files saves you from a pretty but fake result.
- This repo ships fake-but-realistic hourly candles in `data/sample_candles.csv` (a random walk with calm and wild spells), so you need no keys and no network. Because the drift is zero by design, **there is no real edge hiding in it**. That makes it a good place to learn: an honest backtester should find nothing reliable here.

## The code
`src/honest_bt/data.py` has `make_sample_candles`, `save_candles` and `load_candles`. The loader raises an error if columns are missing, rows are out of order, timestamps repeat, or a high/low does not contain the open/close.

```python
from honest_bt import load_candles
df = load_candles("data/sample_candles.csv")
```

## Run it
```bash
python steps/step01_load_candles.py
```
You should see the first three candles and "4000 candles".

## Using your own data
Save any candles as a CSV with the columns `time,open,high,low,close,volume` and point `load_candles` at it. Public exchange APIs (see [free-crypto-data-apis](https://github.com/lovgolf/free-crypto-data-apis)) are a good source, but this guide never needs them.

## Try this
Open the CSV, change one `high` to a value below its `close`, and watch the loader refuse it.

[Next: signals →](02-signals.md)
