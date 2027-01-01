import unittest

from signal_engine import MarketSignalEngine


class FakeMarketData:

    def __init__(self, result=None, error=None):
        self.result = result
        self.error = error

    def get_klines(self, **kwargs):
        if self.error:
            raise self.error
        return self.result


class FakeStrategy:

    def __init__(self, result=None, error=None):
        self.result = result
        self.error = error

    def analyze(self, candles):
        if self.error:
            raise self.error
        return self.result


class TestSignalEngineSafety(unittest.TestCase):

    def test_invalid_symbol_returns_hold(self):
        engine = MarketSignalEngine()
        result = engine.analyze_market(symbol="")

        self.assertEqual(result["signal"], "HOLD")
        self.assertEqual(result["status"], "ERROR")
        self.assertFalse(result["trading_enabled"])

    def test_invalid_interval_returns_hold(self):
        engine = MarketSignalEngine()
        result = engine.analyze_market(interval="")

        self.assertEqual(result["signal"], "HOLD")
        self.assertEqual(result["status"], "ERROR")
        self.assertFalse(result["trading_enabled"])

    def test_market_request_exception_returns_hold(self):
        market = FakeMarketData(error=RuntimeError("Failed"))
        engine = MarketSignalEngine(market_data=market)

        result = engine.analyze_market()

        self.assertEqual(result["signal"], "HOLD")
        self.assertEqual(result["status"], "ERROR")
        self.assertFalse(result["trading_enabled"])

    def test_invalid_market_response_returns_hold(self):
        market = FakeMarketData(result=None)
        engine = MarketSignalEngine(market_data=market)

        result = engine.analyze_market()

        self.assertEqual(result["signal"], "HOLD")
        self.assertEqual(result["status"], "ERROR")

    def test_empty_candles_return_hold(self):
        market = FakeMarketData(result={
            "status": "SUCCESS",
            "candles": []
        })

        engine = MarketSignalEngine(market_data=market)
        result = engine.analyze_market()

        self.assertEqual(result["signal"], "HOLD")
        self.assertEqual(result["status"], "ERROR")

    def test_strategy_exception_returns_hold(self):
        market = FakeMarketData(result={
            "status": "SUCCESS",
            "candles": [{"close": 100}]
        })

        strategy = FakeStrategy(error=RuntimeError("Failed"))
        engine = MarketSignalEngine(market, strategy)

        result = engine.analyze_market()

        self.assertEqual(result["signal"], "HOLD")
        self.assertEqual(result["status"], "ERROR")
        self.assertFalse(result["trading_enabled"])

    def test_invalid_strategy_response_returns_hold(self):
        market = FakeMarketData(result={
            "status": "SUCCESS",
            "candles": [{"close": 100}]
        })

        strategy = FakeStrategy(result=None)
        engine = MarketSignalEngine(market, strategy)

        result = engine.analyze_market()

        self.assertEqual(result["signal"], "HOLD")
        self.assertEqual(result["status"], "ERROR")

    def test_unknown_signal_returns_hold(self):
        market = FakeMarketData(result={
            "status": "SUCCESS",
            "candles": [{"close": 100}]
        })

        strategy = FakeStrategy(result={
            "status": "SUCCESS",
            "signal": "UNKNOWN"
        })

        engine = MarketSignalEngine(market, strategy)
        result = engine.analyze_market()

        self.assertEqual(result["signal"], "HOLD")
        self.assertEqual(result["status"], "ERROR")
        self.assertFalse(result["trading_enabled"])


if __name__ == "__main__":
    unittest.main()
