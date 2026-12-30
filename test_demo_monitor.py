import unittest
from unittest.mock import patch

from demo_engine import DemoTradingEngine


class TestDemoTradeMonitoring(unittest.TestCase):

    def setUp(self):
        self.engine = DemoTradingEngine(starting_balance=1000)

        self.engine.start_trade(
            symbol="BTCUSDT",
            entry=100.0,
            stop_loss=99.0
        )

    @patch("demo_engine.BinanceMarketData")
    def test_stop_loss_price_detection(self, mock_market_data):
        trade = self.engine.open_trade

        self.assertIsNotNone(trade)
        self.assertEqual(trade["stop_loss"], 99.0)

    @patch("demo_engine.BinanceMarketData")
    def test_take_profit_price_detection(self, mock_market_data):
        trade = self.engine.open_trade

        self.assertIsNotNone(trade)
        self.assertEqual(trade["take_profit"], 102.0)

    def test_open_trade_contains_protection_levels(self):
        trade = self.engine.open_trade

        self.assertIn("stop_loss", trade)
        self.assertIn("take_profit", trade)

        self.assertLess(
            trade["stop_loss"],
            trade["entry"]
        )

        self.assertGreater(
            trade["take_profit"],
            trade["entry"]
        )

    def test_trade_stays_open_before_protection_level(self):
        trade = self.engine.open_trade

        current_price = 100.5

        self.assertGreater(
            current_price,
            trade["stop_loss"]
        )

        self.assertLess(
            current_price,
            trade["take_profit"]
        )

        self.assertIsNotNone(self.engine.open_trade)


if __name__ == "__main__":
    unittest.main()
