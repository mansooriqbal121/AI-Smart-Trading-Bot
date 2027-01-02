
import math

from demo_engine import DemoTradingEngine
from signal_engine import MarketSignalEngine


MAX_PRICE_VALUE = 1e100


def is_valid_price(value):
    """Safely validate a market price."""

    if isinstance(value, bool):
        return False

    if not isinstance(value, (int, float)):
        return False

    try:
        return (
            value > 0
            and abs(value) <= MAX_PRICE_VALUE
            and math.isfinite(value)
        )
    except (OverflowError, TypeError, ValueError):
        return False


class DemoTradingPipeline:

    VALID_MODES = ("SIGNAL", "DEMO_AUTO")
    VALID_SIGNALS = ("BUY", "SELL", "HOLD")

    def __init__(self, signal_engine=None, demo_engine=None):

        self.signal_engine = (
            signal_engine
            if signal_engine is not None
            else MarketSignalEngine()
        )

        self.demo_engine = (
            demo_engine
            if demo_engine is not None
            else DemoTradingEngine(starting_balance=1000)
        )

    def _result(self, status, message, **details):

        result = {
            "status": status,
            "message": message,
            "mode": details.pop("mode", "SIGNAL"),
            "real_trading": False
        }

        result.update(details)

        return result

    def process(
        self,
        symbol="BTCUSDT",
        mode="SIGNAL",
        interval="1h",
        limit=100
    ):

        if mode not in self.VALID_MODES:
            return self._result(
                "ERROR",
                "Invalid trading mode.",
                mode=mode
            )

        if not isinstance(symbol, str) or not symbol.strip():
            return self._result(
                "ERROR",
                "Invalid trading symbol.",
                mode=mode
            )

        if not isinstance(interval, str) or not interval.strip():
            return self._result(
                "ERROR",
                "Invalid market interval.",
                mode=mode
            )

        if (
            isinstance(limit, bool)
            or not isinstance(limit, int)
            or limit <= 0
        ):
            return self._result(
                "ERROR",
                "Invalid candle limit.",
                mode=mode
            )

        symbol = symbol.strip().upper()

        try:
            signal_result = self.signal_engine.analyze_market(
                symbol=symbol,
                interval=interval,
                limit=limit
            )

        except Exception:
            return self._result(
                "ERROR",
                "Market analysis failed safely.",
                mode=mode,
                symbol=symbol
            )

        if not isinstance(signal_result, dict):
            return self._result(
                "ERROR",
                "Invalid signal response.",
                mode=mode,
                symbol=symbol
            )

        if signal_result.get("status") != "SUCCESS":
            return self._result(
                "ERROR",
                "Market signal unavailable.",
                mode=mode,
                symbol=symbol
            )

        signal = signal_result.get("signal")

        if signal not in self.VALID_SIGNALS:
            return self._result(
                "ERROR",
                "Unknown market signal.",
                mode=mode,
                symbol=symbol
            )

        if mode == "SIGNAL":
            return self._result(
                "SIGNAL_ONLY",
                "Signal generated. No trade opened.",
                mode=mode,
                symbol=symbol,
                signal=signal,
                reason=signal_result.get(
                    "reason",
                    "No reason provided"
                )
            )

        if signal != "BUY":
            return self._result(
                "NO_TRADE",
                "Only BUY signals can open a demo trade.",
                mode=mode,
                symbol=symbol,
                signal=signal
            )

        try:
            price_result = self.demo_engine.get_market_price(symbol)

        except Exception:
            return self._result(
                "ERROR",
                "Market price request failed safely.",
                mode=mode,
                symbol=symbol,
                signal=signal
            )

        if not isinstance(price_result, dict):
            return self._result(
                "ERROR",
                "Invalid market price response.",
                mode=mode,
                symbol=symbol,
                signal=signal
            )

        if price_result.get("status") != "SUCCESS":
            return self._result(
                "ERROR",
                "Market price unavailable.",
                mode=mode,
                symbol=symbol,
                signal=signal
            )

        entry = price_result.get("price")

        if not is_valid_price(entry):
            return self._result(
                "ERROR",
                "Invalid market price.",
                mode=mode,
                symbol=symbol,
                signal=signal
            )

        try:
            trade_result = self.demo_engine.start_trade(
                symbol=symbol,
                entry=entry,
                stop_loss=entry * 0.99
            )

        except Exception:
            return self._result(
                "ERROR",
                "Demo trade failed safely.",
                mode=mode,
                symbol=symbol,
                signal=signal
            )

        if not isinstance(trade_result, dict):
            return self._result(
                "ERROR",
                "Invalid demo trade response.",
                mode=mode,
                symbol=symbol,
                signal=signal
            )

        return self._result(
            trade_result.get("status", "ERROR"),
            trade_result.get(
                "message",
                "Demo trade processing completed."
            ),
            mode=mode,
            symbol=symbol,
            signal=signal,
            trade=trade_result
        )


if __name__ == "__main__":
    print("AI SMART TRADING BOT")
    print("DEMO PIPELINE")
    print("Real Trading: False")
    print("No real orders are placed.")
