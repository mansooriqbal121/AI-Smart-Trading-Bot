import unittest

from demo_engine import DemoTradingEngine
from demo_monitor_loop import run_monitor_loop


class FakeMarketData:

    def __init__(self, price):
        self.price = price
        self.requested_symbols = []

    def get_price(self, symbol):
        self.requested_symbols.append(symbol)

        return {
            "status": "SUCCESS",
            "symbol": symbol,
            "price": self.price,
            "source": "TEST",
            "trading_enabled": False
        }


class TestDemoMonitorLoopTakeProfit(unittest.TestCase):

    def setUp(self):

        self.engine = DemoTradingEngine(
            starting_balance=1000
        )

        self.engine.market_data = FakeMarketData(102.0)

        trade_result = self.engine.start_trade(
            symbol="BTCUSDT",
            entry=100.0,
            stop_loss=99.0
        )

        self.assertEqual(
            trade_result["status"],
            "DEMO_ONLY"
        )

    def test_loop_closes_trade_at_take_profit(self):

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
            1
        )

        trade_result = result["results"][0]

        self.assertEqual(
            trade_result["status"],
            "CLOSED"
        )

        self.assertEqual(
            trade_result["exit_reason"],
            "TAKE_PROFIT"
        )

        self.assertEqual(
            trade_result["exit_price"],
            102.0
        )

        self.assertIsNone(self.engine.open_trade)

        self.assertEqual(
            len(self.engine.history),
            1
        )

        self.assertFalse(result["real_trading"])

        self.assertFalse(
            trade_result["real_trading"]
        )

    def test_take_profit_uses_correct_symbol(self):

        run_monitor_loop(
            demo_engine=self.engine,
            max_cycles=1,
            interval_seconds=0
        )

        self.assertEqual(
            self.engine.market_data.requested_symbols,
            ["BTCUSDT"]
        )

    def test_take_profit_updates_demo_balance(self):

        original_balance = self.engine.balance

        run_monitor_loop(
            demo_engine=self.engine,
            max_cycles=5,
            interval_seconds=0
        )

        self.assertGreater(
            self.engine.balance,
            original_balance
        )

        self.assertIsNone(self.engine.open_trade)


if __name__ == "__main__":
    unittest.main()
