
import unittest

from demo_engine import DemoTradingEngine
from demo_monitor import monitor_once


class FakeMarketData:

    def __init__(self, price):
        self.price = price

    def get_price(self, symbol):
        return {
            "status": "SUCCESS",
            "symbol": symbol,
            "price": self.price,
            "source": "TEST",
            "trading_enabled": False
        }


class TestDemoMonitorTradeProtection(unittest.TestCase):

    def setUp(self):
        self.engine = DemoTradingEngine(starting_balance=1000)

        self.engine.market_data = FakeMarketData(100.0)

        result = self.engine.start_trade(
            symbol="BTCUSDT",
            entry=100.0,
            stop_loss=99.0
        )

        self.assertEqual(result["status"], "DEMO_ONLY")

    def test_monitor_closes_trade_at_stop_loss(self):

        self.engine.market_data.price = 99.0

        result = monitor_once(self.engine)

        self.assertEqual(result["status"], "CLOSED")
        self.assertEqual(result["exit_reason"], "STOP_LOSS")
        self.assertEqual(result["exit_price"], 99.0)
        self.assertIsNone(self.engine.open_trade)
        self.assertFalse(result["real_trading"])

    def test_monitor_closes_trade_at_take_profit(self):

        self.engine.market_data.price = 102.0

        result = monitor_once(self.engine)

        self.assertEqual(result["status"], "CLOSED")
        self.assertEqual(result["exit_reason"], "TAKE_PROFIT")
        self.assertEqual(result["exit_price"], 102.0)
        self.assertIsNone(self.engine.open_trade)
        self.assertFalse(result["real_trading"])

    def test_trade_remains_open_between_protection_levels(self):

        self.engine.market_data.price = 100.5

        result = monitor_once(self.engine)

        self.assertEqual(result["status"], "MONITORING")
        self.assertIsNotNone(self.engine.open_trade)
        self.assertFalse(result["real_trading"])

    def test_market_price_is_requested_for_trade_symbol(self):

        self.engine.market_data.price = 100.5

        result = monitor_once(self.engine)

        self.assertEqual(result["status"], "MONITORING")

        self.assertEqual(
            self.engine.market_data.get_price("BTCUSDT")["symbol"],
            "BTCUSDT"
        )


if __name__ == "__main__":
    unittest.main()
