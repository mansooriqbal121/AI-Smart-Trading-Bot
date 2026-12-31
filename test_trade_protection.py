
import unittest

from trade_protection import TradeProtection


class TestTradeProtection(unittest.TestCase):

    def setUp(self):
        self.protection = TradeProtection()

    def test_correct_buy_calculation(self):
        result = self.protection.calculate_trade(
            balance=1000,
            entry_price=100,
            stop_loss=99
        )

        self.assertEqual(result["status"], "SUCCESS")
        self.assertEqual(result["mode"], "DEMO")
        self.assertFalse(result["real_trading"])
        self.assertEqual(result["risk_amount"], 5.0)
        self.assertEqual(result["take_profit"], 102.0)
        self.assertEqual(result["quantity"], 5.0)
        self.assertEqual(result["expected_profit"], 10.0)

    def test_stop_loss_above_entry_is_blocked(self):
        result = self.protection.calculate_trade(
            balance=1000,
            entry_price=100,
            stop_loss=101
        )

        self.assertEqual(result["status"], "BLOCKED")

    def test_stop_loss_equal_to_entry_is_blocked(self):
        result = self.protection.calculate_trade(
            balance=1000,
            entry_price=100,
            stop_loss=100
        )

        self.assertEqual(result["status"], "BLOCKED")

    def test_zero_balance_is_rejected(self):
        result = self.protection.calculate_trade(
            balance=0,
            entry_price=100,
            stop_loss=99
        )

        self.assertEqual(result["status"], "ERROR")

    def test_invalid_price_is_rejected(self):
        result = self.protection.calculate_trade(
            balance=1000,
            entry_price="invalid",
            stop_loss=99
        )

        self.assertEqual(result["status"], "ERROR")

    def test_position_size_respects_balance_limit(self):
        protection = TradeProtection(
            risk_per_trade_percent=1.0,
            reward_ratio=2.0,
            max_position_percent=50.0
        )

        result = protection.calculate_trade(
            balance=1000,
            entry_price=100,
            stop_loss=99
        )

        self.assertEqual(result["status"], "SUCCESS")
        self.assertLessEqual(result["position_value"], 500)

    def test_nan_balance_is_rejected(self):
        result = self.protection.calculate_trade(
            balance=float("nan"),
            entry_price=100,
            stop_loss=99
        )

        self.assertEqual(result["status"], "ERROR")

    def test_invalid_risk_configuration_is_rejected(self):
        protection = TradeProtection(
            risk_per_trade_percent=1.5
        )

        result = protection.calculate_trade(
            balance=1000,
            entry_price=100,
            stop_loss=99
        )

        self.assertEqual(result["status"], "ERROR")

    def test_tiny_position_size_is_blocked(self):
        result = self.protection.calculate_trade(
            balance=0.000001,
            entry_price=100,
            stop_loss=99
        )

        self.assertEqual(result["status"], "BLOCKED")
if __name__ == "__main__":
    unittest.main()
