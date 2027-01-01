import unittest

from demo_pipeline import DemoTradingPipeline
from demo_engine import DemoTradingEngine


class FakeSignalEngine:

    def analyze_market(self, symbol, interval, limit):
        return {
            "status": "SUCCESS",
            "signal": "BUY",
            "reason": "Risk integration test"
        }


class FakeMarketData:

    def get_price(self, symbol):
        return {
            "status": "SUCCESS",
            "price": 100.0
        }


class TestDemoPipelineRiskIntegration(unittest.TestCase):

    def setUp(self):

        self.engine = DemoTradingEngine(
            starting_balance=1000
        )

        self.engine.market_data = FakeMarketData()

        self.pipeline = DemoTradingPipeline(
            signal_engine=FakeSignalEngine(),
            demo_engine=self.engine
        )

    def test_demo_buy_reserves_daily_risk(self):

        result = self.pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.assertEqual(
            result["status"],
            "DEMO_ONLY"
        )

        self.assertGreater(
            self.engine.risk.reserved_risk_percent,
            0
        )

        self.assertFalse(
            self.engine.open_trade["real_trading"]
        )

    def test_daily_risk_budget_blocks_new_trade(self):

        self.engine.risk.daily_pnl_percent = -1.0

        self.engine.risk.reserve_trade_risk(0.5)

        result = self.pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.assertEqual(
            result["status"],
            "BLOCKED"
        )

        self.assertIsNone(
            self.engine.open_trade
        )

    def test_manual_emergency_stop_blocks_trade(self):

        self.engine.risk.stop_trading()

        result = self.pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.assertEqual(
            result["status"],
            "BLOCKED"
        )

        self.assertIsNone(
            self.engine.open_trade
        )

    def test_signal_mode_never_opens_trade(self):

        result = self.pipeline.process(
            symbol="BTCUSDT",
            mode="SIGNAL"
        )

        self.assertEqual(
            result["status"],
            "SIGNAL_ONLY"
        )

        self.assertIsNone(
            self.engine.open_trade
        )

    def test_invalid_mode_does_not_open_trade(self):

        result = self.pipeline.process(
            symbol="BTCUSDT",
            mode="LIVE"
        )

        self.assertEqual(
            result["status"],
            "ERROR"
        )

        self.assertIsNone(
            self.engine.open_trade
        )

    def test_real_trading_remains_disabled(self):

        result = self.pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.assertFalse(
            result["real_trading"]
        )


if __name__ == "__main__":
    unittest.main()
