"""Step 4: costs. Every fill pays a fee and slippage, and both work against you."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Costs:
    fee_bps: float = 10.0        # exchange fee per side. 1 bp = 0.01%, so 10 bps = 0.10%
    slippage_bps: float = 10.0   # you get a slightly worse price than you saw, per side
    stop_extra_bps: float = 10.0  # stops fill in a falling market, so they slip more

    def buy_price(self, price: float) -> float:
        return price * (1 + self.slippage_bps / 1e4)

    def sell_price(self, price: float, is_stop: bool = False) -> float:
        extra = self.stop_extra_bps if is_stop else 0.0
        return price * (1 - (self.slippage_bps + extra) / 1e4)

    def fee(self, notional: float) -> float:
        return notional * self.fee_bps / 1e4

    def scaled(self, k: float) -> "Costs":
        """Same costs times k. k=2 is a quick stress test: does the idea survive double costs?"""
        return Costs(self.fee_bps * k, self.slippage_bps * k, self.stop_extra_bps * k)

    @staticmethod
    def zero() -> "Costs":
        return Costs(0.0, 0.0, 0.0)
