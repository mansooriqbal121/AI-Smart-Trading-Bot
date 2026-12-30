import unittest

from demo_engine import DemoTradingEngine


class TestDemoTradeMonitoring(unittest.TestCase):

    def setUp(self):
        self.engine = DemoTradingEngine(starting_balance=1000)

        self.engine.start_trade(
            symbol="BTCUSDT",
            entry=100.0,
            stop_loss=99.0
        )

    def test_stop_loss_closes_trade(self):
        result = self.engine.monitor_open_trade(98.5)

        self.assertEqual(result["status"], "CLOSED")
        self.assertEqual(result["exit_reason"], "STOP_LOSS")
        self.assertIsNone(self.engine.open_trade)
        self.assertEqual(result["profit_loss"], -7.5)

    def test_take_profit_closes_trade(self):
        result = self.engine.monitor_open_trade(102.5)

        self.assertEqual(result["status"], "CLOSED")
        self.assertEqual(result["exit_reason"], "TAKE_PROFIT")
        self.assertIsNone(self.engine.open_trade)
        self.assertEqual(result["profit_loss"], 12.5)

    def test_trade_stays_open_between_levels(self):
        result = self.engine.monitor_open_trade(100.5)

        self.assertEqual(result["status"], "MONITORING")
        self.assertIsNotNone(self.engine.open_trade)
        self.assertEqual(self.engine.balance, 1000)

    def test_invalid_price_does_not_close_trade(self):
        result = self.engine.monitor_open_trade(0)

        self.assertEqual(result["status"], "ERROR")
        self.assertIsNotNone(self.engine.open_trade)

    def test_no_open_trade_returns_error(self):
        self.engine.open_trade = None

        result = self.engine.monitor_open_trade(100)

        self.assertEqual(result["status"], "ERROR")


if __name__ == "__main__":
    unittest.main()
