
import unittest
from demo_engine import DemoTradingEngine


class FakeMarketData:

    def get_price(self, symbol):
        return {
            "status": "SUCCESS",
            "symbol": symbol,
            "price": 87500.0,
            "source": "TEST",
            "trading_enabled": False
        }


class TestDemoEngineMarketData(unittest.TestCase):

    def setUp(self):
        self.engine = DemoTradingEngine()
        self.engine.market_data = FakeMarketData()

    def test_default_market_price(self):
        result = self.engine.get_market_price()

        self.assertEqual(result["status"], "SUCCESS")
        self.assertEqual(result["symbol"], "BTCUSDT")
        self.assertEqual(result["price"], 87500.0)

    def test_custom_market_symbol(self):
        result = self.engine.get_market_price("ETHUSDT")

        self.assertEqual(result["symbol"], "ETHUSDT")
        self.assertEqual(result["status"], "SUCCESS")

    def test_market_data_is_read_only(self):
        result = self.engine.get_market_price()

        self.assertFalse(result["trading_enabled"])


class TestDemoTradeProtection(unittest.TestCase):

    def setUp(self):
        self.engine = DemoTradingEngine(starting_balance=1000)

        result = self.engine.start_trade(
            symbol="BTCUSDT",
            entry=100.0,
            stop_loss=99.0
        )

        self.assertEqual(result["status"], "DEMO_ONLY")

    def test_stop_loss_closes_demo_trade(self):
        result = self.engine.monitor_open_trade(99.0)

        self.assertEqual(result["status"], "CLOSED")
        self.assertEqual(result["exit_reason"], "STOP_LOSS")
        self.assertEqual(result["exit_price"], 99.0)
        self.assertIsNone(self.engine.open_trade)
        self.assertFalse(result["real_trading"])

    def test_take_profit_closes_demo_trade(self):
        result = self.engine.monitor_open_trade(102.0)

        self.assertEqual(result["status"], "CLOSED")
        self.assertEqual(result["exit_reason"], "TAKE_PROFIT")
        self.assertEqual(result["exit_price"], 102.0)
        self.assertIsNone(self.engine.open_trade)
        self.assertFalse(result["real_trading"])


if __name__ == "__main__":
    unittest.main()
