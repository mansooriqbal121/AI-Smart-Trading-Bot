import unittest
from unittest.mock import patch

from market_data import BinanceMarketData
from signal_engine import MarketSignalEngine
from strategy import MarketStrategy


class TestMarketSignalIntegration(unittest.TestCase):

    def setUp(self):
        self.market = BinanceMarketData()
        self.strategy = MarketStrategy(
            short_period=2,
            long_period=3
        )
        self.engine = MarketSignalEngine(
            market_data=self.market,
            strategy=self.strategy
        )

    def make_row(self, close, index):
        return [
            index,
            str(close),
            str(close + 0.1),
            str(close - 0.1),
            str(close),
            "10",
            index + 1
        ]

    def make_rows(self, closes):
        return [
            self.make_row(close, index)
            for index, close in enumerate(closes)
        ]

    def test_market_data_flows_to_buy_signal(self):
        rows = self.make_rows([1, 1, 1, 2])

        with patch.object(
            self.market,
            "_request_json",
            return_value=rows
        ):
            result = self.engine.analyze_market()

        self.assertEqual(result["status"], "SUCCESS")
        self.assertEqual(result["signal"], "BUY")
        self.assertEqual(result["mode"], "DEMO")
        self.assertFalse(result["trading_enabled"])

    def test_market_data_flows_to_sell_signal(self):
        rows = self.make_rows([1, 2, 1, 1])

        with patch.object(
            self.market,
            "_request_json",
            return_value=rows
        ):
            result = self.engine.analyze_market()

        self.assertEqual(result["status"], "SUCCESS")
        self.assertEqual(result["signal"], "SELL")
        self.assertEqual(result["mode"], "DEMO")
        self.assertFalse(result["trading_enabled"])

    def test_flat_market_returns_hold(self):
        rows = self.make_rows([5, 5, 5, 5])

        with patch.object(
            self.market,
            "_request_json",
            return_value=rows
        ):
            result = self.engine.analyze_market()

        self.assertEqual(result["status"], "SUCCESS")
        self.assertEqual(result["signal"], "HOLD")
        self.assertFalse(result["trading_enabled"])

    def test_malformed_market_data_returns_hold(self):
        rows = [[1, "1"]]

        with patch.object(
            self.market,
            "_request_json",
            return_value=rows
        ):
            result = self.engine.analyze_market()

        self.assertEqual(result["status"], "ERROR")
        self.assertEqual(result["signal"], "HOLD")
        self.assertFalse(result["trading_enabled"])


if __name__ == "__main__":
    unittest.main()
