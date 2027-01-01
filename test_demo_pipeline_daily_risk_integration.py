import unittest

from demo_pipeline import DemoTradingPipeline
from demo_engine import DemoTradingEngine


class FakeSignalEngine:

    def analyze_market(self, symbol, interval, limit):
        return {
            "status": "SUCCESS",
            "signal": "BUY",
            "reason": "Daily risk integration test"
        }


class FakeMarketData:

    def get_price(self, symbol):
        return {
            "status": "SUCCESS",
            "price": 100.0
        }


class TestDemoPipelineDailyRiskIntegration(unittest.TestCase):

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

    def test_pipeline_blocks_trade_when_daily_budget_is_used(self):

        engine, pipeline = self.create_pipeline()

        engine.risk.daily_pnl_percent = -1.0
        engine.risk.reserve_trade_risk(0.5)

        result = pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.assertEqual(result["status"], "BLOCKED")
        self.assertIsNone(engine.open_trade)

        self.assertAlmostEqual(
            engine.risk.used_daily_risk(),
            1.5,
            places=4
        )

        self.assertFalse(result["real_trading"])

    def test_pipeline_allows_trade_at_exact_remaining_budget(self):

        engine, pipeline = self.create_pipeline()

        engine.risk.daily_pnl_percent = -1.0

        result = pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.assertEqual(result["status"], "DEMO_ONLY")
        self.assertIsNotNone(engine.open_trade)

        self.assertAlmostEqual(
            engine.risk.used_daily_risk(),
            1.5,
            places=4
        )

        self.assertAlmostEqual(
            engine.risk.get_status()["remaining_daily_risk_percent"],
            0.0,
            places=4
        )

        self.assertFalse(result["real_trading"])

    def test_stop_loss_reaching_daily_limit_blocks_next_trade(self):

        engine, pipeline = self.create_pipeline()

        engine.risk.daily_pnl_percent = -1.0

        first_result = pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.assertEqual(
            first_result["status"],
            "DEMO_ONLY"
        )

        close_result = engine.monitor_open_trade(99.0)

        self.assertEqual(close_result["status"], "CLOSED")
        self.assertEqual(close_result["exit_reason"], "STOP_LOSS")

        self.assertTrue(engine.risk.daily_stop)

        second_result = pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.assertEqual(
            second_result["status"],
            "BLOCKED"
        )

        self.assertIsNone(engine.open_trade)

        self.assertFalse(second_result["real_trading"])

    def test_daily_risk_protection_never_enables_live_trading(self):

        engine, pipeline = self.create_pipeline()

        result = pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.assertEqual(result["status"], "DEMO_ONLY")
        self.assertFalse(result["real_trading"])
        self.assertFalse(engine.open_trade["real_trading"])
        self.assertEqual(engine.open_trade["mode"], "DEMO")


if __name__ == "__main__":
    unittest.main()
