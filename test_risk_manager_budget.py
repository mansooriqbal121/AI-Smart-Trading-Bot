import unittest

from risk_manager import RiskManager


class TestRiskManagerBudget(unittest.TestCase):

    def setUp(self):
        self.risk = RiskManager()

    def test_multiple_open_trades_share_daily_budget(self):
        self.risk.reserve_trade_risk(0.5)
        self.risk.reserve_trade_risk(0.4)

        self.assertAlmostEqual(
            self.risk.reserved_risk_percent,
            0.9
        )

        self.assertFalse(
            self.risk.can_trade(99, 102, 0.61)
        )

    def test_exact_daily_risk_limit_is_allowed(self):
        self.risk.daily_pnl_percent = -0.75
        self.risk.reserve_trade_risk(0.5)

        self.assertTrue(
            self.risk.can_trade(99, 102, 0.25)
        )

    def test_exceeding_daily_risk_limit_is_blocked(self):
        self.risk.daily_pnl_percent = -0.75
        self.risk.reserve_trade_risk(0.5)

        self.assertFalse(
            self.risk.can_trade(99, 102, 0.26)
        )

    def test_over_budget_reservation_changes_nothing(self):
        self.risk.reserve_trade_risk(1.0)
        before = self.risk.reserved_risk_percent

        with self.assertRaises(RuntimeError):
            self.risk.reserve_trade_risk(0.6)

        self.assertEqual(
            self.risk.reserved_risk_percent,
            before
        )

    def test_releasing_risk_preserves_remaining_reservation(self):
        self.risk.reserve_trade_risk(0.5)
        self.risk.reserve_trade_risk(0.4)

        self.risk.release_trade_risk(0.5)

        self.assertAlmostEqual(
            self.risk.reserved_risk_percent,
            0.4
        )

    def test_releasing_more_than_reserved_is_rejected(self):
        self.risk.reserve_trade_risk(0.5)
        before = self.risk.reserved_risk_percent

        with self.assertRaises(ValueError):
            self.risk.release_trade_risk(0.6)

        self.assertEqual(
            self.risk.reserved_risk_percent,
            before
        )

    def test_invalid_reservation_is_rejected(self):
        invalid_values = [
            True,
            False,
            0,
            -0.5,
            "invalid",
            float("nan"),
            float("inf"),
            float("-inf"),
        ]

        for value in invalid_values:
            with self.subTest(value=value):
                risk = RiskManager()

                with self.assertRaises(ValueError):
                    risk.reserve_trade_risk(value)

                self.assertEqual(
                    risk.reserved_risk_percent,
                    0.0
                )


if __name__ == "__main__":
    unittest.main()
