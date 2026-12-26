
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


if __name__ == "__main__":
    unittest.main()
