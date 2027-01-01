import unittest
from unittest.mock import patch

from demo_pipeline import DemoTradingPipeline
from demo_engine import DemoTradingEngine


class FakeSignalEngine:

    def __init__(self, signal="BUY"):
        self.signal = signal

    def analyze_market(self, symbol, interval, limit):
        return {
            "status": "SUCCESS",
            "signal": self.signal,
            "reason": "Integration test signal"
        }


class FakeMarketData:

    def __init__(self, price=100.0):
        self.price = price

    def get_price(self, symbol):
        return {
            "status": "SUCCESS",
            "price": self.price
        }


class TestDemoPipelineEngineIntegration(unittest.TestCase):

    def setUp(self):

        self.demo_engine = DemoTradingEngine(
            starting_balance=1000
        )

        self.demo_engine.market_data = FakeMarketData(
            price=100.0
        )

        self.signal_engine = FakeSignalEngine()

        self.pipeline = DemoTradingPipeline(
            signal_engine=self.signal_engine,
            demo_engine=self.demo_engine
        )

    def test_demo_auto_buy_creates_real_demo_engine_trade(self):

        result = self.pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.assertEqual(result["status"], "DEMO_ONLY")
        self.assertIsNotNone(self.demo_engine.open_trade)
        self.assertEqual(
            self.demo_engine.open_trade["symbol"],
            "BTCUSDT"
        )
        self.assertEqual(
            self.demo_engine.open_trade["mode"],
            "DEMO"
        )
        self.assertFalse(
            self.demo_engine.open_trade["real_trading"]
        )

    def test_signal_mode_does_not_open_trade(self):

        result = self.pipeline.process(
            symbol="BTCUSDT",
            mode="SIGNAL"
        )

        self.assertEqual(result["status"], "SIGNAL_ONLY")
        self.assertIsNone(self.demo_engine.open_trade)

    def test_sell_signal_does_not_open_trade(self):

        self.signal_engine.signal = "SELL"

        result = self.pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.assertEqual(result["status"], "NO_TRADE")
        self.assertIsNone(self.demo_engine.open_trade)

    def test_hold_signal_does_not_open_trade(self):

        self.signal_engine.signal = "HOLD"

        result = self.pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.assertEqual(result["status"], "NO_TRADE")
        self.assertIsNone(self.demo_engine.open_trade)

    def test_second_trade_is_blocked_when_first_is_open(self):

        first = self.pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        second = self.pipeline.process(
            symbol="ETHUSDT",
            mode="DEMO_AUTO"
        )

        self.assertEqual(first["status"], "DEMO_ONLY")
        self.assertEqual(second["status"], "ERROR")
        self.assertEqual(
            self.demo_engine.open_trade["symbol"],
            "BTCUSDT"
        )

    def test_daily_risk_reservation_is_created(self):

        self.pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.assertAlmostEqual(
            self.demo_engine.risk.reserved_risk_percent,
            0.5,
            places=4
        )

    def test_invalid_mode_does_not_open_trade(self):

        result = self.pipeline.process(
            symbol="BTCUSDT",
            mode="LIVE"
        )

        self.assertEqual(result["status"], "ERROR")
        self.assertIsNone(self.demo_engine.open_trade)

    def test_invalid_market_price_does_not_open_trade(self):

        self.demo_engine.market_data = FakeMarketData(
            price=float("nan")
        )

        result = self.pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.assertEqual(result["status"], "ERROR")
        self.assertIsNone(self.demo_engine.open_trade)

    def test_invalid_signal_does_not_open_trade(self):

        self.signal_engine.signal = "UNKNOWN"

        result = self.pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.assertEqual(result["status"], "ERROR")
        self.assertIsNone(self.demo_engine.open_trade)

    def test_pipeline_keeps_real_trading_disabled(self):

        result = self.pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.assertFalse(result["real_trading"])
        self.assertEqual(result["mode"], "DEMO_AUTO")


if __name__ == "__main__":
    unittest.main()
