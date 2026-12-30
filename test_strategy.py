
import unittest

from strategy import MarketStrategy


class TestMarketStrategy(unittest.TestCase):

    def setUp(self):
        self.strategy = MarketStrategy(
            short_period=5,
            long_period=10
        )

    def make_candles(self, prices):
        return [{"close": price} for price in prices]

    def test_buy_signal(self):
        prices = [
            100, 100, 100, 100, 100,
            100, 100, 100, 100, 100,
            110
        ]

        result = self.strategy.analyze(
            self.make_candles(prices)
        )

        self.assertEqual(result["signal"], "BUY")
        self.assertFalse(result["trading_enabled"])

    def test_sell_signal(self):
        prices = [
            110, 110, 110, 110, 110,
            110, 110, 110, 110, 110,
            100
        ]

        result = self.strategy.analyze(
            self.make_candles(prices)
        )

        self.assertEqual(result["signal"], "SELL")
        self.assertFalse(result["trading_enabled"])

    def test_hold_signal(self):
        prices = [
            100, 100, 100, 100, 100,
            100, 100, 100, 100, 100,
            100
        ]

        result = self.strategy.analyze(
            self.make_candles(prices)
        )

        self.assertEqual(result["signal"], "HOLD")

    def test_insufficient_candles(self):
        result = self.strategy.analyze(
            self.make_candles([100, 101, 102])
        )

        self.assertEqual(result["signal"], "HOLD")
        self.assertEqual(result["status"], "ERROR")

    def test_invalid_candle(self):
        result = self.strategy.analyze(
            [{"close": "invalid"}] * 11
        )

        self.assertEqual(result["signal"], "HOLD")


if __name__ == "__main__":
    unittest.main()
