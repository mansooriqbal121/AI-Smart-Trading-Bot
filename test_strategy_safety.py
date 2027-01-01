import unittest

from strategy import MarketStrategy


class TestStrategySafety(unittest.TestCase):

    def setUp(self):
        self.strategy = MarketStrategy(
            short_period=2,
            long_period=3
        )

    def test_invalid_candle_list_returns_hold(self):
        result = self.strategy.analyze("invalid")

        self.assertEqual(result["signal"], "HOLD")
        self.assertEqual(result["status"], "ERROR")
        self.assertFalse(result["trading_enabled"])

    def test_insufficient_candles_returns_hold(self):
        result = self.strategy.analyze([
            {"close": 100},
            {"close": 101},
            {"close": 102}
        ])

        self.assertEqual(result["signal"], "HOLD")
        self.assertEqual(result["status"], "ERROR")

    def test_missing_close_price_returns_hold(self):
        result = self.strategy.analyze([
            {"close": 100},
            {"close": 101},
            {},
            {"close": 103}
        ])

        self.assertEqual(result["signal"], "HOLD")
        self.assertEqual(result["status"], "ERROR")

    def test_zero_price_returns_hold(self):
        result = self.strategy.analyze([
            {"close": 100},
            {"close": 101},
            {"close": 0},
            {"close": 103}
        ])

        self.assertEqual(result["signal"], "HOLD")
        self.assertEqual(result["status"], "ERROR")

    def test_negative_price_returns_hold(self):
        result = self.strategy.analyze([
            {"close": 100},
            {"close": 101},
            {"close": -5},
            {"close": 103}
        ])

        self.assertEqual(result["signal"], "HOLD")
        self.assertEqual(result["status"], "ERROR")

    def test_nan_price_returns_hold(self):
        result = self.strategy.analyze([
            {"close": 100},
            {"close": 101},
            {"close": float("nan")},
            {"close": 103}
        ])

        self.assertEqual(result["signal"], "HOLD")
        self.assertEqual(result["status"], "ERROR")

    def test_infinite_price_returns_hold(self):
        result = self.strategy.analyze([
            {"close": 100},
            {"close": 101},
            {"close": float("inf")},
            {"close": 103}
        ])

        self.assertEqual(result["signal"], "HOLD")
        self.assertEqual(result["status"], "ERROR")

    def test_valid_data_keeps_live_trading_disabled(self):
        result = self.strategy.analyze([
            {"close": 100},
            {"close": 101},
            {"close": 102},
            {"close": 103}
        ])

        self.assertIn(
            result["signal"],
            ("BUY", "SELL", "HOLD")
        )
        self.assertFalse(result["trading_enabled"])
        self.assertEqual(result["mode"], "DEMO")


if __name__ == "__main__":
    unittest.main()
