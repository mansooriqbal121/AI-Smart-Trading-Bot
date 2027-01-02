import unittest

from demo_engine import DemoTradingEngine
from demo_pipeline import DemoTradingPipeline
from demo_monitor_loop import run_monitor_loop


class FakeSignalEngine:

    def analyze_market(self, symbol, interval, limit):
        return {
            "status": "SUCCESS",
            "signal": "BUY",
            "reason": "Full lifecycle integration test"
        }


class FakeMarketData:

    def __init__(self, prices):
        self.prices = list(prices)
        self.requested_symbols = []

    def get_price(self, symbol):
        self.requested_symbols.append(symbol)

        if not self.prices:
            return {
                "status": "ERROR",
                "message": "No test price available"
            }

        return {
            "status": "SUCCESS",
            "symbol": symbol,
            "price": self.prices.pop(0),
            "source": "TEST",
            "trading_enabled": False
        }


class TestDemoFullLifecycleMonitorLoop(unittest.TestCase):

    def create_system(self, prices):

        engine = DemoTradingEngine(starting_balance=1000)

        engine.market_data = FakeMarketData(prices)

        pipeline = DemoTradingPipeline(
            signal_engine=FakeSignalEngine(),
            demo_engine=engine
        )

        return engine, pipeline

    def test_buy_to_take_profit_complete_lifecycle(self):

        engine, pipeline = self.create_system(
            [100.0, 100.5, 102.0]
        )

        opened = pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.assertEqual(opened["status"], "DEMO_ONLY")
        self.assertIsNotNone(engine.open_trade)
        self.assertFalse(opened["real_trading"])

        self.assertGreater(
            engine.risk.reserved_risk_percent,
            0
        )

        result = run_monitor_loop(
            demo_engine=engine,
            max_cycles=5,
            interval_seconds=0
        )

        self.assertEqual(result["status"], "COMPLETED")
        self.assertEqual(result["cycles_completed"], 2)

        self.assertEqual(
            result["results"][0]["status"],
            "MONITORING"
        )

        self.assertEqual(
            result["results"][1]["status"],
            "CLOSED"
        )

        self.assertEqual(
            result["results"][1]["exit_reason"],
            "TAKE_PROFIT"
        )

        self.assertIsNone(engine.open_trade)
        self.assertAlmostEqual(engine.balance, 1010.0)

        self.assertEqual(len(engine.history), 1)

        self.assertAlmostEqual(
            engine.risk.reserved_risk_percent,
            0.0
        )

        self.assertFalse(result["real_trading"])

        for item in result["results"]:
            self.assertFalse(item["real_trading"])

    def test_buy_to_stop_loss_complete_lifecycle(self):

        engine, pipeline = self.create_system(
            [100.0, 99.0]
        )

        opened = pipeline.process(
            symbol="BTCUSDT",
            mode="DEMO_AUTO"
        )

        self.assertEqual(opened["status"], "DEMO_ONLY")
        self.assertIsNotNone(engine.open_trade)

        result = run_monitor_loop(
            demo_engine=engine,
            max_cycles=5,
            interval_seconds=0
        )

        self.assertEqual(result["status"], "COMPLETED")
        self.assertEqual(result["cycles_completed"], 1)

        self.assertEqual(
            result["results"][0]["status"],
            "CLOSED"
        )

        self.assertEqual(
            result["results"][0]["exit_reason"],
            "STOP_LOSS"
        )

        self.assertIsNone(engine.open_trade)
        self.assertAlmostEqual(engine.balance, 995.0)

        self.assertEqual(len(engine.history), 1)

        self.assertAlmostEqual(
            engine.risk.reserved_risk_percent,
            0.0
        )

        self.assertFalse(result["real_trading"])

        self.assertFalse(
            result["results"][0]["real_trading"]
        )


if __name__ == "__main__":
    unittest.main()
