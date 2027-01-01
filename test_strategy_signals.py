import unittest

from strategy import MarketStrategy


class TestStrategySignals(unittest.TestCase):

    def setUp(self):
        self.strategy = MarketStrategy(
            short_period=2,
            long_period=3
        )

    def test_buy_signal_on_upward_crossover(self):
        candles = [
            {"close": 1},
            {"close": 1},
            {"close": 1},
            {"close": 2}
        ]

        result = self.strategy.analyze(candles)

        self.assertEqual(result["signal"], "BUY")
        self.assertEqual(result["status"], "SUCCESS")
        self.assertFalse(result["trading_enabled"])

    def test_sell_signal_on_downward_crossover(self):
        candles = [
            {"close": 1},
            {"close": 2},
            {"close": 1},
            {"close": 1}
        ]

        result = self.strategy.analyze(candles)

        self.assertEqual(result["signal"], "SELL")
        self.assertEqual(result["status"], "SUCCESS")
        self.assertFalse(result["trading_enabled"])

    def test_no_crossover_returns_hold(self):
        candles = [
            {"close": 5},
            {"close": 5},
            {"close": 5},
            {"close": 5}
        ]

        result = self.strategy.analyze(candles)

        self.assertEqual(result["signal"], "HOLD")
        self.assertEqual(result["status"], "SUCCESS")

    def test_signal_output_contains_averages(self):
        candles = [
            {"close": 1},
            {"close": 1},
            {"close": 1},
            {"close": 2}
        ]

        result = self.strategy.analyze(candles)

        self.assertIn("short_average", result)
        self.assertIn("long_average", result)
        self.assertEqual(result["mode"], "DEMO")


if __name__ == "__main__":
    unittest.main()
