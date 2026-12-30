import unittest

from signal_engine import MarketSignalEngine


class FakeMarketData:

    def __init__(self, result):
        self.result = result

    def get_klines(self, symbol="BTCUSDT", interval="1h", limit=100):
        return self.result


class FakeStrategy:

    def __init__(self, result):
        self.result = result
        self.received_candles = None

    def analyze(self, candles):
        self.received_candles = candles
        return self.result


class TestMarketSignalEngine(unittest.TestCase):

    def test_successful_buy_signal(self):
        candles = [{"close": 100}]

        market_data = FakeMarketData({
            "status": "SUCCESS",
            "symbol": "BTCUSDT",
            "interval": "1h",
            "candles": candles
        })

        strategy = FakeStrategy({
            "status": "SUCCESS",
            "signal": "BUY",
            "reason": "Test buy",
            "mode": "DEMO",
            "trading_enabled": False
        })

        engine = MarketSignalEngine(market_data, strategy)
        result = engine.analyze_market()

        self.assertEqual(result["signal"], "BUY")
        self.assertEqual(result["symbol"], "BTCUSDT")
        self.assertFalse(result["trading_enabled"])
        self.assertEqual(strategy.received_candles, candles)

    def test_market_data_error_returns_hold(self):
        market_data = FakeMarketData({
            "status": "ERROR",
            "message": "Market connection failed"
        })

        strategy = FakeStrategy({})

        engine = MarketSignalEngine(market_data, strategy)
        result = engine.analyze_market()

        self.assertEqual(result["signal"], "HOLD")
        self.assertEqual(result["status"], "ERROR")
        self.assertFalse(result["trading_enabled"])

    def test_sell_signal(self):
        candles = [{"close": 90}]

        market_data = FakeMarketData({
            "status": "SUCCESS",
            "symbol": "ETHUSDT",
            "interval": "15m",
            "candles": candles
        })

        strategy = FakeStrategy({
            "status": "SUCCESS",
            "signal": "SELL",
            "reason": "Test sell",
            "mode": "DEMO",
            "trading_enabled": False
        })

        engine = MarketSignalEngine(market_data, strategy)
        result = engine.analyze_market(
            symbol="ETHUSDT",
            interval="15m",
            limit=50
        )

        self.assertEqual(result["signal"], "SELL")
        self.assertEqual(result["symbol"], "ETHUSDT")
        self.assertEqual(result["interval"], "15m")
        self.assertFalse(result["trading_enabled"])


if __name__ == "__main__":
    unittest.main()
