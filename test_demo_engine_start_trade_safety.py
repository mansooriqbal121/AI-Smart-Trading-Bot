import unittest
from copy import deepcopy

from demo_engine import DemoTradingEngine


class TestDemoEngineStartTradeSafety(unittest.TestCase):

    def setUp(self):
        self.engine = DemoTradingEngine(starting_balance=1000)

    def test_valid_trade_reserves_risk(self):
        result = self.engine.start_trade(
            symbol="BTCUSDT",
            entry=100.0,
            stop_loss=99.0
        )

        self.assertEqual(result["status"], "DEMO_ONLY")
        self.assertIsNotNone(self.engine.open_trade)
        self.assertGreater(
            self.engine.risk.reserved_risk_percent,
            0
        )
        self.assertFalse(result["real_trading"])

    def test_invalid_symbol_does_not_change_state(self):
        before_balance = self.engine.balance
        before_risk = self.engine.risk.get_status()

        result = self.engine.start_trade(
            symbol=" ",
            entry=100.0,
            stop_loss=99.0
        )

        self.assertEqual(result["status"], "ERROR")
        self.assertEqual(self.engine.balance, before_balance)
        self.assertIsNone(self.engine.open_trade)
        self.assertEqual(self.engine.risk.get_status(), before_risk)

    def test_invalid_prices_do_not_reserve_risk(self):
        invalid_prices = [
            (0, 99),
            (-1, 99),
            (100, 0),
            (100, -1),
            (True, 99),
            (100, False),
            (float("nan"), 99),
            (100, float("inf"))
        ]

        for entry, stop_loss in invalid_prices:
            with self.subTest(entry=entry, stop_loss=stop_loss):
                engine = DemoTradingEngine(starting_balance=1000)

                result = engine.start_trade(
                    "BTCUSDT",
                    entry,
                    stop_loss
                )

                self.assertEqual(result["status"], "BLOCKED")
                self.assertIsNone(engine.open_trade)
                self.assertEqual(
                    engine.risk.reserved_risk_percent,
                    0.0
                )

    def test_second_open_trade_is_rejected(self):
        first = self.engine.start_trade(
            "BTCUSDT",
            100.0,
            99.0
        )

        before_trade = deepcopy(self.engine.open_trade)
        before_risk = self.engine.risk.get_status()

        second = self.engine.start_trade(
            "ETHUSDT",
            200.0,
            198.0
        )

        self.assertEqual(first["status"], "DEMO_ONLY")
        self.assertEqual(second["status"], "ERROR")
        self.assertEqual(self.engine.open_trade, before_trade)
        self.assertEqual(self.engine.risk.get_status(), before_risk)

    def test_daily_risk_limit_blocks_new_trade(self):
        self.engine.risk.daily_pnl_percent = -1.5

        result = self.engine.start_trade(
            "BTCUSDT",
            100.0,
            99.0
        )

        self.assertEqual(result["status"], "BLOCKED")
        self.assertIsNone(self.engine.open_trade)
        self.assertEqual(
            self.engine.risk.reserved_risk_percent,
            0.0
        )

    def test_manual_stop_blocks_new_trade(self):
        self.engine.risk.stop_trading()

        result = self.engine.start_trade(
            "BTCUSDT",
            100.0,
            99.0
        )

        self.assertEqual(result["status"], "BLOCKED")
        self.assertIsNone(self.engine.open_trade)
        self.assertEqual(
            self.engine.risk.reserved_risk_percent,
            0.0
        )


if __name__ == "__main__":
    unittest.main()
