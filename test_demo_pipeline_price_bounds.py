import unittest

from demo_pipeline import DemoTradingPipeline, is_valid_price


class FakeSignalEngine:

    def analyze_market(self, symbol, interval, limit):
        return {
            "status": "SUCCESS",
            "signal": "BUY",
            "reason": "Safety test"
        }


class FakeDemoEngine:

    def __init__(self, price):
        self.price = price
        self.trade_calls = 0

    def get_market_price(self, symbol):
        return {
            "status": "SUCCESS",
            "price": self.price
        }

    def start_trade(self, symbol, entry, stop_loss):
        self.trade_calls += 1
        return {
            "status": "DEMO_ONLY",
            "message": "Test demo trade",
            "real_trading": False
        }


class TestDemoPipelinePriceBounds(unittest.TestCase):

    def test_valid_price_boundaries(self):

        for price in [0.01, 1, 100, 1e100]:
            with self.subTest(price=price):
                self.assertTrue(is_valid_price(price))

    def test_invalid_price_boundaries(self):

        invalid_prices = [
            0,
            -1,
            True,
            False,
            None,
            "100",
            float("nan"),
            float("inf"),
            float("-inf"),
            1.1e100,
            10 ** 1000
        ]

        for price in invalid_prices:
            with self.subTest(price=str(price)[:30]):
                self.assertFalse(is_valid_price(price))

    def test_invalid_prices_never_open_demo_trade(self):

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

                demo_engine = FakeDemoEngine(price)

                pipeline = DemoTradingPipeline(
                    signal_engine=FakeSignalEngine(),
                    demo_engine=demo_engine
                )

                result = pipeline.process(mode="DEMO_AUTO")

                self.assertEqual(result["status"], "ERROR")
                self.assertFalse(result["real_trading"])
                self.assertEqual(demo_engine.trade_calls, 0)

    def test_valid_boundary_prices_are_accepted(self):

        for price in [0.01, 1e100]:
            with self.subTest(price=price):

                demo_engine = FakeDemoEngine(price)

                pipeline = DemoTradingPipeline(
                    signal_engine=FakeSignalEngine(),
                    demo_engine=demo_engine
                )

                result = pipeline.process(mode="DEMO_AUTO")

                self.assertEqual(result["status"], "DEMO_ONLY")
                self.assertEqual(demo_engine.trade_calls, 1)
                self.assertFalse(result["real_trading"])


if __name__ == "__main__":
    unittest.main()
