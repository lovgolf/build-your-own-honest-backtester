"""A small, honest backtester you build step by step. See the chapters in steps/."""
from .data import make_sample_candles, load_candles, save_candles
from .costs import Costs
from .signals import breakout_signal, leaky_breakout_signal, atr
from .engine import run_backtest, Result, Trade
from .metrics import summarize, max_drawdown, buy_and_hold
from .lookahead import truncation_check
from .oos import split_train_test, grid_search, walk_forward

__all__ = [
    "make_sample_candles", "load_candles", "save_candles", "Costs", "breakout_signal",
    "leaky_breakout_signal", "atr", "run_backtest", "Result", "Trade", "summarize",
    "max_drawdown", "buy_and_hold", "truncation_check", "split_train_test", "grid_search",
    "walk_forward",
]
