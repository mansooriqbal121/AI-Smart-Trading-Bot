import unittest

from demo_pipeline import DemoTradingPipeline
from demo_engine import DemoTradingEngine


class FakeSignalEngine:

    def analyze_market(self, symbol, interval, limit):
        return {
            "status": "SUCCESS",
            "signal": "BUY",
            "reason": "Trade limits integration test"
        }


class FakeMarketData:

    def get_price(self, symbol):
        return {
            "status": "SUCCESS",
            "price": 100.0
        }


class TestDemoPipelineTradeLimitsIntegration(unittest.TestCase):

    def create_pipeline(self):

        engine = DemoTradingEngine(
            starting_balance=1000
        )

        engine.market_data = FakeMarketData()

        pipeline = DemoTradingPipeline(
            signal_engine=FakeSignalEngine(),
            demo_engine=engine
        )

        return engine, pipeline

    def test_six_trades_allowed_and_seventh_blocked(self):

        engine, pipeline = self.create_pipeline()

        for trade_number in range(6):

            result = pipeline.process(
                symbol="BTCUSDT",
                mode="DEMO_AUTO"
            )

            self.assertEqual(
                result["status"],
                "DEMO_ONLY"
            )

            self.assertIsNotNone(engine.open_trade)

            close_result = engine.close_trade(0.0)

            self.assertIsNotNone(close_result)
            self.assertIsNone(engine.open_trade)

        self.assertEqual(
            engine.risk.trades_today,
            6
        )

        seventh_result = pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.assertEqual(
            seventh_result["status"],
            "BLOCKED"
        )

        self.assertIsNone(engine.open_trade)
        self.assertFalse(seventh_result["real_trading"])

    def test_two_consecutive_losses_stop_new_trades(self):

        engine, pipeline = self.create_pipeline()

        for _ in range(2):

            result = pipeline.process(
                symbol="BTCUSDT",
                mode="DEMO_AUTO"
            )

            self.assertEqual(
                result["status"],
                "DEMO_ONLY"
            )

            close_result = engine.monitor_open_trade(99.0)

            self.assertEqual(
                close_result["status"],
                "CLOSED"
            )

            self.assertEqual(
                close_result["exit_reason"],
                "STOP_LOSS"
            )

        self.assertEqual(
            engine.risk.consecutive_losses,
            2
        )

        self.assertTrue(engine.risk.daily_stop)

        next_result = pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.assertEqual(
            next_result["status"],
            "BLOCKED"
        )

        self.assertIsNone(engine.open_trade)
        self.assertFalse(next_result["real_trading"])

    def test_trade_limit_never_enables_live_trading(self):

        engine, pipeline = self.create_pipeline()

        result = pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.assertEqual(
            result["status"],
            "DEMO_ONLY"
        )

        self.assertEqual(
            engine.open_trade["mode"],
            "DEMO"
        )

        self.assertFalse(result["real_trading"])
        self.assertFalse(engine.open_trade["real_trading"])


if __name__ == "__main__":
    unittest.main()
