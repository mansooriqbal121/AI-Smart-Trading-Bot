import unittest
from unittest.mock import Mock

from demo_monitor import is_valid_price, monitor_once


class TestDemoMonitorPriceBounds(unittest.TestCase):

    def test_valid_price_boundaries(self):
        valid_prices = [
            0.01,
            1,
            100,
            1e100
        ]

        for price in valid_prices:
            with self.subTest(price=price):
                self.assertTrue(is_valid_price(price))

    def test_invalid_price_boundaries(self):
        invalid_prices = [
            0,
            -1,
            -100,
            True,
            False,
            "100",
            None,
            float("nan"),
            float("inf"),
            float("-inf"),
            1.1e100,
            10 ** 1000
        ]

        for price in invalid_prices:
            with self.subTest(price=str(price)[:30]):
                self.assertFalse(is_valid_price(price))

    def test_invalid_price_never_reaches_trade_monitor(self):

        invalid_prices = [
            0,
            -1,
            True,
            float("nan"),
            float("inf"),
            1.1e100,
            10 ** 1000
        ]

        for price in invalid_prices:
            with self.subTest(price=str(price)[:30]):

                engine = Mock()

                engine.get_dashboard.return_value = {
                    "mode": "DEMO",
                    "open_trade": {
                        "symbol": "BTCUSDT"
                    }
                }

                engine.get_market_price.return_value = {
                    "status": "SUCCESS",
                    "price": price
                }

                result = monitor_once(engine)

                self.assertEqual(
                    result["status"],
                    "ERROR"
                )

                self.assertFalse(
                    result["real_trading"]
                )

                engine.monitor_open_trade.assert_not_called()


if __name__ == "__main__":
    unittest.main()
