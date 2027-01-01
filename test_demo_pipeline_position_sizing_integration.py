import unittest

from demo_pipeline import DemoTradingPipeline
from demo_engine import DemoTradingEngine
from trade_protection import TradeProtection


class FakeSignalEngine:

    def analyze_market(self, symbol, interval, limit):
        return {
            "status": "SUCCESS",
            "signal": "BUY",
            "reason": "Position sizing integration test"
        }


class FakeMarketData:

    def get_price(self, symbol):
        return {
            "status": "SUCCESS",
            "price": 100.0
        }


class TestDemoPipelinePositionSizingIntegration(unittest.TestCase):

    def create_pipeline(self, max_position_percent=100.0):

        engine = DemoTradingEngine(
            starting_balance=1000
        )

        engine.market_data = FakeMarketData()

        engine.protection = TradeProtection(
            risk_per_trade_percent=0.5,
            reward_ratio=2.0,
            max_position_percent=max_position_percent
        )

        pipeline = DemoTradingPipeline(
            signal_engine=FakeSignalEngine(),
            demo_engine=engine
        )

        return engine, pipeline

    def test_pipeline_calculates_correct_position_size(self):

        engine, pipeline = self.create_pipeline()

        result = pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.assertEqual(result["status"], "DEMO_ONLY")

        trade = engine.open_trade

        self.assertAlmostEqual(
            trade["quantity"], 5.0, places=6
        )

        self.assertAlmostEqual(
            trade["position_value"], 500.0, places=6
        )

        self.assertAlmostEqual(
            trade["risk_amount"], 5.0, places=6
        )

        self.assertAlmostEqual(
            trade["risk_percent"], 0.5, places=4
        )

        self.assertAlmostEqual(
            trade["stop_loss"], 99.0, places=6
        )

        self.assertAlmostEqual(
            trade["take_profit"], 102.0, places=6
        )

    def test_position_size_respects_balance_limit(self):

        engine, pipeline = self.create_pipeline(
            max_position_percent=10.0
        )

        result = pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.assertEqual(result["status"], "DEMO_ONLY")

        trade = engine.open_trade

        self.assertAlmostEqual(
            trade["quantity"], 1.0, places=6
        )

        self.assertAlmostEqual(
            trade["position_value"], 100.0, places=6
        )

        self.assertAlmostEqual(
            trade["risk_amount"], 1.0, places=6
        )

        self.assertAlmostEqual(
            trade["risk_percent"], 0.1, places=4
        )

    def test_position_sizing_never_enables_real_trading(self):

        engine, pipeline = self.create_pipeline()

        result = pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.assertFalse(result["real_trading"])

        self.assertFalse(
            engine.open_trade["real_trading"]
        )

        self.assertEqual(
            engine.open_trade["mode"], "DEMO"
        )


if __name__ == "__main__":
    unittest.main()
