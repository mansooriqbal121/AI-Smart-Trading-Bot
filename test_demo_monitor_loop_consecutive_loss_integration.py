import unittest

from demo_engine import DemoTradingEngine
from demo_monitor_loop import run_monitor_loop


class FakeMarketData:

    def __init__(self, prices):
        self.prices = list(prices)

    def get_price(self, symbol):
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


class TestDemoMonitorLoopConsecutiveLossIntegration(unittest.TestCase):

    def create_engine(self, prices):

        engine = DemoTradingEngine(starting_balance=1000)

        engine.market_data = FakeMarketData(prices)

        return engine

    def open_demo_trade(self, engine):

        return engine.start_trade(
            symbol="BTCUSDT",
            entry=100.0,
            stop_loss=99.0
        )

    def monitor_trade(self, engine):

        return run_monitor_loop(
            demo_engine=engine,
            max_cycles=5,
            interval_seconds=0
        )

    def test_two_stop_losses_block_third_trade_through_monitor_loop(self):

        engine = self.create_engine([99.0])

        first = self.open_demo_trade(engine)

        self.assertEqual(first["status"], "DEMO_ONLY")
        self.assertFalse(first["real_trading"])

        first_result = self.monitor_trade(engine)

        self.assertEqual(first_result["status"], "COMPLETED")
        self.assertEqual(first_result["cycles_completed"], 1)
        self.assertEqual(
            first_result["results"][0]["exit_reason"],
            "STOP_LOSS"
        )

        self.assertEqual(engine.risk.consecutive_losses, 1)

        engine.market_data = FakeMarketData([99.0])

        second = self.open_demo_trade(engine)

        self.assertEqual(second["status"], "DEMO_ONLY")

        second_result = self.monitor_trade(engine)

        self.assertEqual(second_result["status"], "COMPLETED")
        self.assertEqual(second_result["cycles_completed"], 1)
        self.assertEqual(
            second_result["results"][0]["exit_reason"],
            "STOP_LOSS"
        )

        self.assertEqual(engine.risk.consecutive_losses, 2)
        self.assertTrue(engine.risk.daily_stop)

        third = self.open_demo_trade(engine)

        self.assertEqual(third["status"], "BLOCKED")
        self.assertFalse(third["real_trading"])

        self.assertIsNone(engine.open_trade)

        self.assertEqual(len(engine.history), 2)

        self.assertAlmostEqual(
            engine.risk.reserved_risk_percent,
            0.0
        )

        dashboard = engine.get_dashboard()

        self.assertEqual(dashboard["mode"], "DEMO")
        self.assertFalse(dashboard["real_trading"])
        self.assertEqual(
            dashboard["risk_status"]["consecutive_losses"],
            2
        )

    def test_monitor_loop_never_enables_real_trading(self):

        engine = self.create_engine([99.0])

        opened = self.open_demo_trade(engine)

        self.assertEqual(opened["status"], "DEMO_ONLY")

        result = self.monitor_trade(engine)

        self.assertFalse(result["real_trading"])

        for cycle_result in result["results"]:
            self.assertFalse(cycle_result["real_trading"])


if __name__ == "__main__":
    unittest.main()
