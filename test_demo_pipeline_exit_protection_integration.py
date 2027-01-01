import unittest

from demo_pipeline import DemoTradingPipeline
from demo_engine import DemoTradingEngine


class FakeSignalEngine:

    def analyze_market(self, symbol, interval, limit):
        return {
            "status": "SUCCESS",
            "signal": "BUY",
            "reason": "Exit protection integration test"
        }


class FakeMarketData:

    def get_price(self, symbol):
        return {
            "status": "SUCCESS",
            "price": 100.0
        }


class TestDemoPipelineExitProtectionIntegration(unittest.TestCase):

    def create_pipeline(self):

        engine = DemoTradingEngine(
            starting_balance=1000
        )

        engine.market_data = FakeMarketData()

        pipeline = DemoTradingPipeline(
            signal_engine=FakeSignalEngine(),
            demo_engine=engine
        )

        result = pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.assertEqual(
            result["status"],
            "DEMO_ONLY"
        )

        return engine

    def test_stop_loss_closes_pipeline_trade(self):

        engine = self.create_pipeline()

        result = engine.monitor_open_trade(99.0)

        self.assertEqual(result["status"], "CLOSED")
        self.assertEqual(result["exit_reason"], "STOP_LOSS")
        self.assertEqual(result["exit_price"], 99.0)

        self.assertIsNone(engine.open_trade)

        self.assertAlmostEqual(
            engine.balance, 995.0, places=6
        )

        self.assertFalse(result["real_trading"])

    def test_take_profit_closes_pipeline_trade(self):

        engine = self.create_pipeline()

        result = engine.monitor_open_trade(102.0)

        self.assertEqual(result["status"], "CLOSED")
        self.assertEqual(result["exit_reason"], "TAKE_PROFIT")
        self.assertEqual(result["exit_price"], 102.0)

        self.assertIsNone(engine.open_trade)

        self.assertAlmostEqual(
            engine.balance, 1010.0, places=6
        )

        self.assertFalse(result["real_trading"])

    def test_trade_stays_open_between_protection_levels(self):

        engine = self.create_pipeline()

        result = engine.monitor_open_trade(100.5)

        self.assertEqual(result["status"], "MONITORING")
        self.assertIsNotNone(engine.open_trade)

        self.assertFalse(result["real_trading"])

    def test_exit_protection_never_enables_live_trading(self):

        engine = self.create_pipeline()

        result = engine.monitor_open_trade(102.0)

        self.assertFalse(result["real_trading"])
        self.assertEqual(result["mode"], "DEMO")


if __name__ == "__main__":
    unittest.main()
