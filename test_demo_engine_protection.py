import unittest

from demo_engine import DemoTradingEngine


class TestDemoEngineProtection(unittest.TestCase):

    def setUp(self):
        self.engine = DemoTradingEngine(starting_balance=1000)

    def test_start_trade_creates_protected_demo_trade(self):
        result = self.engine.start_trade(
            symbol="BTCUSDT",
            entry=100,
            stop_loss=99
        )

        self.assertEqual(result["status"], "DEMO_ONLY")
        self.assertEqual(result["mode"], "DEMO")
        self.assertFalse(result["real_trading"])
        self.assertEqual(result["trade"]["take_profit"], 102.0)
        self.assertEqual(result["trade"]["quantity"], 5.0)

    def test_second_trade_is_blocked_while_one_is_open(self):
        self.engine.start_trade("BTCUSDT", 100, 99)

        result = self.engine.start_trade("ETHUSDT", 100, 99)

        self.assertEqual(result["status"], "ERROR")
        self.assertEqual(result["message"], "Trade already open")

    def test_invalid_buy_stop_loss_is_blocked(self):
        result = self.engine.start_trade("BTCUSDT", 100, 101)

        self.assertEqual(result["status"], "BLOCKED")
        self.assertIsNone(self.engine.open_trade)

    def test_close_trade_updates_demo_balance_and_history(self):
        self.engine.start_trade("BTCUSDT", 100, 99)

        result = self.engine.close_trade(1.0)

        self.assertEqual(result["symbol"], "BTCUSDT")
        self.assertEqual(result["profit_loss"], 10.0)
        self.assertEqual(result["balance"], 1010.0)
        self.assertEqual(result["mode"], "DEMO")
        self.assertIsNone(self.engine.open_trade)
        self.assertEqual(len(self.engine.history), 1)

    def test_cannot_close_when_no_trade_is_open(self):
        result = self.engine.close_trade(1.0)

        self.assertEqual(result["status"], "ERROR")
        self.assertEqual(result["message"], "No open trade")

    def test_empty_symbol_is_rejected(self):
        result = self.engine.start_trade("", 100, 99)

        self.assertEqual(result["status"], "ERROR")
        self.assertIsNone(self.engine.open_trade)

    def test_invalid_entry_price_is_blocked(self):
        result = self.engine.start_trade(
            "BTCUSDT", "invalid", 99
        )

        self.assertEqual(result["status"], "BLOCKED")
        self.assertIsNone(self.engine.open_trade)

    def test_nan_entry_price_is_blocked(self):
        result = self.engine.start_trade(
            "BTCUSDT", float("nan"), 99
        )

        self.assertEqual(result["status"], "BLOCKED")
        self.assertIsNone(self.engine.open_trade)
if __name__ == "__main__":
    unittest.main()
