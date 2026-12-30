import unittest
from unittest.mock import Mock

from demo_monitor import monitor_once


class TestDemoMonitorRunner(unittest.TestCase):

    def setUp(self):
        self.engine = Mock()

    def test_invalid_dashboard(self):
        self.engine.get_dashboard.return_value = None

        result = monitor_once(self.engine)

        self.assertEqual(result["status"], "ERROR")
        self.assertFalse(result["real_trading"])
        self.engine.get_market_price.assert_not_called()

    def test_wrong_trading_mode(self):
        self.engine.get_dashboard.return_value = {
            "mode": "LIVE",
            "open_trade": None
        }

        result = monitor_once(self.engine)

        self.assertEqual(result["status"], "BLOCKED")
        self.assertFalse(result["real_trading"])
        self.engine.get_market_price.assert_not_called()

    def test_no_open_trade(self):
        self.engine.get_dashboard.return_value = {
            "mode": "DEMO",
            "open_trade": None
        }

        result = monitor_once(self.engine)

        self.assertEqual(result["status"], "NO_OPEN_TRADE")
        self.assertFalse(result["real_trading"])
        self.engine.get_market_price.assert_not_called()

    def test_market_price_unavailable(self):
        self.engine.get_dashboard.return_value = {
            "mode": "DEMO",
            "open_trade": {
                "symbol": "BTCUSDT"
            }
        }

        self.engine.get_market_price.return_value = {
            "status": "ERROR"
        }

        result = monitor_once(self.engine)

        self.assertEqual(result["status"], "ERROR")
        self.assertFalse(result["real_trading"])

    def test_invalid_market_price(self):
        self.engine.get_dashboard.return_value = {
            "mode": "DEMO",
            "open_trade": {
                "symbol": "BTCUSDT"
            }
        }

        self.engine.get_market_price.return_value = {
            "status": "SUCCESS",
            "price": 0
        }

        self.engine.monitor_open_trade.return_value = {
            "status": "ERROR",
            "message": "Invalid market price",
            "real_trading": False
        }

        result = monitor_once(self.engine)

        self.assertEqual(result["status"], "ERROR")
        self.assertFalse(result["real_trading"])

    def test_successful_monitoring(self):
        self.engine.get_dashboard.return_value = {
            "mode": "DEMO",
            "open_trade": {
                "symbol": "BTCUSDT"
            }
        }

        self.engine.get_market_price.return_value = {
            "status": "SUCCESS",
            "price": 100.0
        }

        self.engine.monitor_open_trade.return_value = {
            "status": "MONITORING",
            "message": "Trade remains open"
        }

        result = monitor_once(self.engine)

        self.assertEqual(result["status"], "MONITORING")
        self.assertFalse(result["real_trading"])
        self.engine.monitor_open_trade.assert_called_once_with(100.0)


if __name__ == "__main__":
    unittest.main()
