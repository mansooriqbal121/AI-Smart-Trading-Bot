import unittest

from risk_manager import RiskManager


class TestRiskManagerExtremeValues(unittest.TestCase):

    def test_huge_stop_loss_is_rejected_safely(self):
        risk = RiskManager()

        self.assertFalse(
            risk.can_trade(1e308, 110)
        )

    def test_huge_take_profit_is_rejected_safely(self):
        risk = RiskManager()

        self.assertFalse(
            risk.can_trade(95, 1e308)
        )

    def test_huge_planned_risk_is_rejected_safely(self):
        risk = RiskManager()

        self.assertFalse(
            risk.can_trade(95, 110, 1e308)
        )

    def test_infinite_values_are_rejected(self):
        risk = RiskManager()

        self.assertFalse(
            risk.can_trade(float("inf"), 110)
        )

        self.assertFalse(
            risk.can_trade(95, float("-inf"))
        )

    def test_nan_values_are_rejected(self):
        risk = RiskManager()

        self.assertFalse(
            risk.can_trade(float("nan"), 110)
        )

    def test_invalid_risk_does_not_change_reserved_budget(self):
        risk = RiskManager()
        risk.reserve_trade_risk(0.5)

        before = risk.reserved_risk_percent

        with self.assertRaises(ValueError):
            risk.reserve_trade_risk(1e308)

        self.assertEqual(
            risk.reserved_risk_percent,
            before
        )

    def test_huge_trade_result_is_rejected(self):
        risk = RiskManager()

        with self.assertRaises(ValueError):
            risk.record_trade(1e308)

        self.assertEqual(risk.trades_today, 0)

    def test_boolean_prices_are_rejected(self):
        risk = RiskManager()

        self.assertFalse(
            risk.can_trade(True, 110)
        )

    def test_extremely_large_integer_is_rejected_safely(self):
        risk = RiskManager()
        huge_value = 10 ** 1000

        self.assertFalse(
            risk.can_trade(huge_value, 110)
        )

        with self.assertRaises(ValueError):
            risk.reserve_trade_risk(huge_value)

        with self.assertRaises(ValueError):
            risk.record_trade(huge_value)

        self.assertEqual(risk.trades_today, 0)
        self.assertEqual(risk.reserved_risk_percent, 0.0)


if __name__ == "__main__":
    unittest.main()
