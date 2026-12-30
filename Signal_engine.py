
from market_data import BinanceMarketData
from strategy import MarketStrategy


class MarketSignalEngine:

    def __init__(self, market_data=None, strategy=None):
        self.market_data = market_data or BinanceMarketData()
        self.strategy = strategy or MarketStrategy()

    def analyze_market(self, symbol="BTCUSDT", interval="1h", limit=100):

        market_result = self.market_data.get_klines(
            symbol=symbol,
            interval=interval,
            limit=limit
        )

        if market_result.get("status") != "SUCCESS":
            return {
                "status": "ERROR",
                "symbol": symbol,
                "signal": "HOLD",
                "reason": market_result.get(
                    "message", "Market data unavailable"
                ),
                "mode": "DEMO",
                "trading_enabled": False
            }

        strategy_result = self.strategy.analyze(
            market_result["candles"]
        )

        return {
            **strategy_result,
            "symbol": market_result["symbol"],
            "interval": market_result["interval"],
            "source": "BINANCE_PUBLIC",
            "trading_enabled": False
        }
