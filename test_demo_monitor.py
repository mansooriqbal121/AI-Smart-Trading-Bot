
import unittest
from unittest.mock import Mock

from demo_monitor import monitor_once


class TestDemoMonitorRunner(unittest.TestCase):

    def setUp(self):
        self.engine = Mock()

    def prepare_valid_trade(self):
        self.engine.get_dashboard.return_value = {
            "mode": "DEMO",
            "open_trade": {
                "symbol": "BTCUSDT"
            }
        }

    def test_invalid_dashboard(self):
        self.engine.get_dashboard.return_value = None

        result = monitor_once(self.engine)

        self.assertEqual(result["status"], "ERROR")
        self.assertFalse(result["real_trading"])
        self.engine.get_market_price.assert_not_called()

    def test_dashboard_exception(self):
        self.engine.get_dashboard.side_effect = RuntimeError(
            "Dashboard unavailable"
        )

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

    def test_invalid_open_trade(self):
        self.engine.get_dashboard.return_value = {
            "mode": "DEMO",
            "open_trade": "INVALID"
        }

        result = monitor_once(self.engine)

        self.assertEqual(result["status"], "ERROR")
        self.assertFalse(result["real_trading"])

    def test_invalid_trade_symbol(self):
        self.engine.get_dashboard.return_value = {
            "mode": "DEMO",
            "open_trade": {
                "symbol": ""
            }
        }

        result = monitor_once(self.engine)

        self.assertEqual(result["status"], "ERROR")
        self.engine.get_market_price.assert_not_called()

    def test_market_price_exception(self):
        self.prepare_valid_trade()
        self.engine.get_market_price.side_effect = RuntimeError(
            "Market unavailable"
        )

        result = monitor_once(self.engine)

        self.assertEqual(result["status"], "ERROR")
        self.assertFalse(result["real_trading"])
        self.engine.monitor_open_trade.assert_not_called()

    def test_market_price_unavailable(self):
        self.prepare_valid_trade()
        self.engine.get_market_price.return_value = {
            "status": "ERROR"
        }

        result = monitor_once(self.engine)

        self.assertEqual(result["status"], "ERROR")
        self.engine.monitor_open_trade.assert_not_called()

    def test_invalid_market_response(self):
        self.prepare_valid_trade()
        self.engine.get_market_price.return_value = None

        result = monitor_once(self.engine)

        self.assertEqual(result["status"], "ERROR")
        self.engine.monitor_open_trade.assert_not_called()

    def test_invalid_market_prices_are_rejected(self):
        invalid_prices = [
            0,
            -10,
            float("nan"),
            float("inf"),
            True
        ]

        for price in invalid_prices:
            with self.subTest(price=price):
                self.setUp()
                self.prepare_valid_trade()
                self.engine.get_market_price.return_value = {
                    "status": "SUCCESS",
                    "price": price
                }

                result = monitor_once(self.engine)

                self.assertEqual(result["status"], "ERROR")
                self.assertFalse(result["real_trading"])
                self.engine.monitor_open_trade.assert_not_called()

    def test_monitoring_exception(self):
        self.prepare_valid_trade()
        self.engine.get_market_price.return_value = {
            "status": "SUCCESS",
            "price": 100.0
        }
        self.engine.monitor_open_trade.side_effect = RuntimeError(
            "Monitoring failed"
        )

        result = monitor_once(self.engine)

        self.assertEqual(result["status"], "ERROR")
        self.assertFalse(result["real_trading"])

    def test_invalid_monitoring_result(self):
        self.prepare_valid_trade()
        self.engine.get_market_price.return_value = {
            "status": "SUCCESS",
            "price": 100.0
        }
        self.engine.monitor_open_trade.return_value = None

        result = monitor_once(self.engine)

        self.assertEqual(result["status"], "ERROR")
        self.assertFalse(result["real_trading"])

    def test_successful_monitoring(self):
        self.prepare_valid_trade()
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
