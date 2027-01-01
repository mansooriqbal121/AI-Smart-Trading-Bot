import unittest
from copy import deepcopy

from demo_engine import DemoTradingEngine


class TestDemoEngineAtomicClose(unittest.TestCase):

    def setUp(self):
        self.engine = DemoTradingEngine(starting_balance=1000)

        result = self.engine.start_trade(
            symbol="BTCUSDT",
            entry=100.0,
            stop_loss=99.0
        )

        self.assertEqual(result["status"], "DEMO_ONLY")

    def test_successful_close_updates_all_records(self):
        result = self.engine.close_trade(-0.25)

        self.assertEqual(result["symbol"], "BTCUSDT")
        self.assertEqual(result["pnl_percent"], -0.25)
        self.assertAlmostEqual(self.engine.balance, 997.5)
        self.assertIsNone(self.engine.open_trade)

        self.assertEqual(len(self.engine.history), 1)
        self.assertEqual(self.engine.risk.trades_today, 1)
        self.assertEqual(
            self.engine.risk.reserved_risk_percent,
            0.0
        )

    def test_failed_risk_close_preserves_engine_state(self):
        self.engine.open_trade["risk_percent"] = 10.0

        before_balance = self.engine.balance
        before_trade = deepcopy(self.engine.open_trade)
        before_history = deepcopy(self.engine.history)
        before_risk = self.engine.risk.get_status()

        result = self.engine.close_trade(-0.25)

        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(self.engine.balance, before_balance)
        self.assertEqual(self.engine.open_trade, before_trade)
        self.assertEqual(self.engine.history, before_history)
        self.assertEqual(
            self.engine.risk.get_status(),
            before_risk
        )

    def test_invalid_pnl_preserves_open_trade(self):
        before_balance = self.engine.balance
        before_trade = deepcopy(self.engine.open_trade)
        before_risk = self.engine.risk.get_status()

        result = self.engine.close_trade(float("nan"))

        self.assertEqual(result["status"], "ERROR")
        self.assertEqual(self.engine.balance, before_balance)
        self.assertEqual(self.engine.open_trade, before_trade)
        self.assertEqual(self.engine.history, [])
        self.assertEqual(
            self.engine.risk.get_status(),
            before_risk
        )

    def test_close_without_open_trade_is_rejected(self):
        self.engine.open_trade = None

        result = self.engine.close_trade(-0.25)

        self.assertEqual(result["status"], "ERROR")
        self.assertEqual(self.engine.balance, 1000)
        self.assertEqual(self.engine.history, [])


if __name__ == "__main__":
    unittest.main()
