import unittest

from demo_engine import DemoTradingEngine
from demo_monitor_loop import run_monitor_loop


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


class TestDemoMonitorLoopIntegration(unittest.TestCase):

    def setUp(self):

        self.engine = DemoTradingEngine(
            starting_balance=1000
        )

        self.engine.market_data = FakeMarketData(
            [100.5, 99.0]
        )

        trade_result = self.engine.start_trade(
            symbol="BTCUSDT",
            entry=100.0,
            stop_loss=99.0
        )

        self.assertEqual(
            trade_result["status"],
            "DEMO_ONLY"
        )

    def test_loop_monitors_and_closes_real_demo_engine_trade(self):

        result = run_monitor_loop(
            demo_engine=self.engine,
            max_cycles=5,
            interval_seconds=0
        )

        self.assertEqual(
            result["status"],
            "COMPLETED"
        )

        self.assertEqual(
            result["cycles_completed"],
            2
        )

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
            "STOP_LOSS"
        )

        self.assertIsNone(self.engine.open_trade)

        self.assertEqual(
            len(self.engine.history),
            1
        )

        self.assertFalse(result["real_trading"])

        for item in result["results"]:
            self.assertFalse(item["real_trading"])

    def test_loop_uses_correct_trade_symbol(self):

        run_monitor_loop(
            demo_engine=self.engine,
            max_cycles=1,
            interval_seconds=0
        )

        self.assertEqual(
            self.engine.market_data.requested_symbols,
            ["BTCUSDT"]
        )

    def test_loop_stops_when_no_trade_is_open(self):

        engine = DemoTradingEngine(
            starting_balance=1000
        )

        engine.market_data = FakeMarketData([100.0])

        result = run_monitor_loop(
            demo_engine=engine,
            max_cycles=5,
            interval_seconds=0
        )

        self.assertEqual(
            result["results"][0]["status"],
            "NO_OPEN_TRADE"
        )

        self.assertEqual(
            result["cycles_completed"],
            1
        )

        self.assertFalse(result["real_trading"])


if __name__ == "__main__":
    unittest.main()
