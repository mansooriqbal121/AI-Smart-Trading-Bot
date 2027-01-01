from market_data import BinanceMarketData
from strategy import MarketStrategy


class MarketSignalEngine:

    VALID_SIGNALS = ("BUY", "SELL", "HOLD")

    def __init__(self, market_data=None, strategy=None):
        self.market_data = market_data or BinanceMarketData()
        self.strategy = strategy or MarketStrategy()

    def _error(self, symbol, interval, reason):
        return {
            "status": "ERROR",
            "symbol": symbol,
            "interval": interval,
            "signal": "HOLD",
            "reason": reason,
            "mode": "DEMO",
            "trading_enabled": False
        }

    def analyze_market(
        self,
        symbol="BTCUSDT",
        interval="1h",
        limit=100
    ):

        if not isinstance(symbol, str) or not symbol.strip():
            return self._error(
                "UNKNOWN", interval, "Invalid symbol"
            )

        if not isinstance(interval, str) or not interval.strip():
            return self._error(
                symbol, "UNKNOWN", "Invalid interval"
            )

        try:
            market_result = self.market_data.get_klines(
                symbol=symbol,
                interval=interval,
                limit=limit
            )

        except Exception:
            return self._error(
                symbol, interval, "Market data request failed"
            )

        if not isinstance(market_result, dict):
            return self._error(
                symbol, interval, "Invalid market data response"
            )

        if market_result.get("status") != "SUCCESS":
            return self._error(
                symbol,
                interval,
                market_result.get(
                    "message", "Market data unavailable"
                )
            )

        candles = market_result.get("candles")

        if not isinstance(candles, list) or not candles:
            return self._error(
                symbol, interval, "Invalid candle data"
            )

        try:
            strategy_result = self.strategy.analyze(candles)

        except Exception:
            return self._error(
                symbol, interval, "Market analysis failed"
            )

        if not isinstance(strategy_result, dict):
            return self._error(
                symbol, interval, "Invalid strategy response"
            )

        if strategy_result.get("status") != "SUCCESS":
            return self._error(
                symbol,
                interval,
                strategy_result.get(
                    "reason", "Strategy analysis unavailable"
                )
            )

        signal = strategy_result.get("signal")

        if signal not in self.VALID_SIGNALS:
            return self._error(
                symbol, interval, "Unknown trading signal"
            )

        result = dict(strategy_result)

        result.update({
            "status": "SUCCESS",
            "signal": signal,
            "symbol": market_result.get("symbol", symbol),
            "interval": market_result.get("interval", interval),
            "source": "BINANCE_PUBLIC",
            "mode": "DEMO",
            "trading_enabled": False
        })

        return result
