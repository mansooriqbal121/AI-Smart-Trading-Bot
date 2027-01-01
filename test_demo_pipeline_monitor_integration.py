import unittest

from demo_pipeline import DemoTradingPipeline
from demo_engine import DemoTradingEngine
from demo_monitor import monitor_once


class FakeSignalEngine:

    def analyze_market(self, symbol, interval, limit):
        return {
            "status": "SUCCESS",
            "signal": "BUY",
            "reason": "Integration test BUY signal"
        }


class FakeMarketData:

    def __init__(self, price=100.0):
        self.price = price

    def get_price(self, symbol):
        return {
            "status": "SUCCESS",
            "price": self.price
        }


class TestDemoPipelineMonitorIntegration(unittest.TestCase):

    def setUp(self):

        self.engine = DemoTradingEngine(
            starting_balance=1000
        )

        self.market = FakeMarketData(100.0)
        self.engine.market_data = self.market

        self.pipeline = DemoTradingPipeline(
            signal_engine=FakeSignalEngine(),
            demo_engine=self.engine
        )

    def test_pipeline_opens_demo_trade(self):

        result = self.pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.assertEqual(result["status"], "DEMO_ONLY")
        self.assertIsNotNone(self.engine.open_trade)
        self.assertFalse(
            self.engine.open_trade["real_trading"]
        )

    def test_monitor_keeps_trade_open_before_targets(self):

        self.pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.market.price = 100.5

        result = monitor_once(self.engine)

        self.assertEqual(result["status"], "MONITORING")
        self.assertIsNotNone(self.engine.open_trade)

    def test_stop_loss_closes_demo_trade(self):

        self.pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.market.price = 99.0

        result = monitor_once(self.engine)

        self.assertEqual(result["status"], "CLOSED")
        self.assertEqual(result["exit_reason"], "STOP_LOSS")
        self.assertIsNone(self.engine.open_trade)
        self.assertFalse(result["real_trading"])

    def test_take_profit_closes_demo_trade(self):

        self.pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.market.price = 102.0

        result = monitor_once(self.engine)

        self.assertEqual(result["status"], "CLOSED")
        self.assertEqual(result["exit_reason"], "TAKE_PROFIT")
        self.assertIsNone(self.engine.open_trade)
        self.assertFalse(result["real_trading"])

    def test_closed_trade_releases_reserved_risk(self):

        self.pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.assertGreater(
            self.engine.risk.reserved_risk_percent,
            0
        )

        self.market.price = 102.0

        result = monitor_once(self.engine)

        self.assertEqual(result["status"], "CLOSED")

        self.assertAlmostEqual(
            self.engine.risk.reserved_risk_percent,
            0.0,
            places=4
        )

    def test_monitor_reports_no_open_trade(self):

        result = monitor_once(self.engine)

        self.assertEqual(
            result["status"],
            "NO_OPEN_TRADE"
        )

    def test_invalid_market_price_does_not_close_trade(self):

        self.pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.market.price = float("nan")

        result = monitor_once(self.engine)

        self.assertEqual(result["status"], "ERROR")
        self.assertIsNotNone(self.engine.open_trade)

    def test_real_trading_always_disabled(self):

        self.pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.market.price = 102.0

        result = monitor_once(self.engine)

        self.assertFalse(result["real_trading"])


if __name__ == "__main__":
    unittest.main()
