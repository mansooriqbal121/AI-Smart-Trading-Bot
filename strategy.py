
import math


class MarketStrategy:

    def __init__(self, short_period=5, long_period=10):
        if (
            not isinstance(short_period, int)
            or not isinstance(long_period, int)
            or short_period < 2
            or long_period <= short_period
        ):
            raise ValueError("Invalid moving average periods")

        self.short_period = short_period
        self.long_period = long_period

    def analyze(self, candles):

        if not isinstance(candles, list):
            return self._hold("Invalid candle data")

        if len(candles) < self.long_period + 1:
            return self._hold("Not enough candle data")

        try:
            closes = []

            for candle in candles:
                price = float(candle["close"])

                if not math.isfinite(price) or price <= 0:
                    return self._hold("Invalid closing price")

                closes.append(price)

            previous = closes[:-1]
            current = closes

            previous_short = sum(
                previous[-self.short_period:]
            ) / self.short_period

            previous_long = sum(
                previous[-self.long_period:]
            ) / self.long_period

            current_short = sum(
                current[-self.short_period:]
            ) / self.short_period

            current_long = sum(
                current[-self.long_period:]
            ) / self.long_period

            signal = "HOLD"
            reason = "No clear moving average crossover"

            if (
                previous_short <= previous_long
                and current_short > current_long
            ):
                signal = "BUY"
                reason = "Short average crossed above long average"

            elif (
                previous_short >= previous_long
                and current_short < current_long
            ):
                signal = "SELL"
                reason = "Short average crossed below long average"

            return {
                "status": "SUCCESS",
                "signal": signal,
                "short_average": round(current_short, 6),
                "long_average": round(current_long, 6),
                "reason": reason,
                "mode": "DEMO",
                "trading_enabled": False
            }

        except (KeyError, TypeError, ValueError, OverflowError):
            return self._hold("Invalid candle format")

    def _hold(self, reason):
        return {
            "status": "ERROR",
            "signal": "HOLD",
            "reason": reason,
            "mode": "DEMO",
            "trading_enabled": False
        }
